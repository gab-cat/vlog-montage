#!/usr/bin/env python3
"""LUT tools for Gab's vlog montage. The library lives in ../assets/luts (index: references/luts.md).

  luts.py list
      Every LUT in the library, by group.
  luts.py check <clips_dir>
      Per clip: camera tags, transfer tag, and black level, contrast and saturation measured
      on five frames, with a guess whether it is log footage (flat and grey) or HDR (HLG/PQ).
      Confirm by eye on the contact sheet: log looks washed out and grey.
  luts.py sheet <clip_or_image> <out.png> [--camera NAME] [--looks GROUP|NAME,...] [--at SECONDS]
      One frame through the camera LUT (if any) and then each look, tiled 5 across.
      The first tile is the frame with the camera LUT only. Prints the tile order.
      NAME is a library path without .cube, e.g. camera/dji-osmo-pocket-4/dlog-to-rec709-v2,
      looks/film/kodak-portra-400; GROUP is a folder such as looks/film. Add @0.6 to any
      LUT for 60% strength (looks/slay/film@0.6); a whole GROUP takes it too (looks/film@0.5).
  luts.py mix <lut> <strength> <out_dir>
      Write a copy of a LUT blended with no-change at that strength (0–1).
  luts.py hald2cube <hald.png> <out.cube> [--size 33]
      Convert a HaldCLUT image (RawTherapee film simulations) to a .cube 3D LUT.

Applying LUTs to clips is done by upright.py --lut (baked into the H.264 copies).
"""
import json, math, pathlib, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # python -I leaves the script folder out
import findpython  # comes before numpy
import numpy as np

LIB = pathlib.Path(__file__).resolve().parent.parent / "assets/luts"


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def resolve(name, tmp=None):
    """A library name or .cube path, with an optional strength: looks/slay/film@0.6."""
    name, _, s = name.partition("@")
    p = pathlib.Path(name)
    if not (p.suffix == ".cube" and p.exists()):
        p = LIB / (name if name.endswith(".cube") else name + ".cube")
        if not p.exists():
            sys.exit(f"luts.py: no LUT {name} (looked for {p})")
    if not s or float(s) == 1:
        return p
    return mix(p, float(s), pathlib.Path(tmp or tempfile.mkdtemp()))


def read_cube(path):
    size, rows = None, []
    for line in open(path, errors="ignore"):
        t = line.split()
        if not t:
            continue
        if t[0] == "LUT_3D_SIZE":
            size = int(t[1])
        elif len(t) == 3 and t[0][0] in "-.0123456789":
            rows.append([float(x) for x in t])
    if not size or len(rows) != size ** 3:
        sys.exit(f"luts.py: {path} is not a 3D .cube LUT")
    return size, np.array(rows)


def mix(path, strength, tmp):
    """Blend a LUT with the identity: strength 0 = no change, 1 = full LUT."""
    n, rows = read_cube(path)
    g = np.linspace(0, 1, n)
    B, G, R = np.meshgrid(g, g, g, indexing="ij")
    ide = np.stack([R, G, B], -1).reshape(-1, 3)
    out = tmp / f"{path.stem}@{strength:g}.cube"
    with open(out, "w") as fh:
        fh.write(f"LUT_3D_SIZE {n}\n")
        for r, g_, b in ide + strength * (rows - ide):
            fh.write(f"{r:.6f} {g_:.6f} {b:.6f}\n")
    return out


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,pix_fmt,color_space,color_transfer,color_primaries,color_range,r_frame_rate"
                          ":format=duration:format_tags:stream_tags", "-of", "json", str(path)],
                         capture_output=True, text=True).stdout
    j = json.loads(out or "{}")
    s = (j.get("streams") or [{}])[0]
    f = j.get("format", {})
    tags = {**(f.get("tags") or {}), **(s.get("tags") or {})}
    return s, float(f.get("duration") or 0), tags


def matrix(s):
    cs = (s.get("color_space") or "").lower()
    return {"bt709": "bt709", "bt2020nc": "bt2020", "bt2020c": "bt2020", "smpte170m": "smpte170m",
            "bt470bg": "bt470", "fcc": "fcc", "smpte240m": "smpte240m"}.get(cs, "bt709")


def frame16(src, out, at=None):
    """Grab one frame as a 16-bit RGB PNG, converting with the clip's own matrix (BT.709 if untagged)."""
    s, dur, _ = probe(src)
    if s.get("codec_type") == "image" or pathlib.Path(src).suffix.lower() in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "format=rgb48be", str(out)])
        return
    t = at if at is not None else dur / 2
    rng = "pc" if s.get("color_range") == "pc" else "tv"
    run(["ffmpeg", "-v", "error", "-y", "-hwaccel", "videotoolbox", "-ss", str(t), "-i", str(src), "-frames:v", "1", "-vf",
         f"scale=in_color_matrix={matrix(s)}:in_range={rng},format=rgb48be", str(out)])


def cmd_list():
    for d in sorted(p for p in LIB.rglob("*") if p.is_dir()):
        cubes = sorted(d.glob("*.cube"))
        if cubes:
            rel = d.relative_to(LIB)
            print(f"{rel}  ({len(cubes)})")
            print("   " + ", ".join(c.stem for c in cubes))


def cmd_check(d):
    clips = sorted(p for p in pathlib.Path(d).iterdir() if p.suffix.lower() in (".mov", ".mp4", ".m4v"))
    for c in clips:
        s, dur, tags = probe(c)
        bits = 10 if "10" in (s.get("pix_fmt") or "") else 8
        vals = {"YLOW": [], "YHIGH": [], "SATAVG": []}
        for k in range(5):
            t = dur * (k + 0.5) / 5
            out = subprocess.run(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{t:.2f}", "-i", str(c), "-frames:v", "1", "-vf",
                                  "signalstats,metadata=print:file=-", "-f", "null", "-"],
                                 capture_output=True, text=True).stdout
            for line in out.splitlines():
                for key in vals:
                    if line.startswith(f"lavfi.signalstats.{key}="):
                        vals[key].append(float(line.split("=")[1]))
        mx = (1 << bits) - 1
        lo = np.median(vals["YLOW"]) / mx if vals["YLOW"] else float("nan")
        hi = np.median(vals["YHIGH"]) / mx if vals["YHIGH"] else float("nan")
        sat = np.median(vals["SATAVG"]) / mx if vals["SATAVG"] else float("nan")
        cam = " ".join(dict.fromkeys(str(v) for k, v in tags.items()
                                     if k.lower() in ("com.apple.quicktime.model", "model", "encoder", "handler_name",
                                                      "com.apple.quicktime.make", "make") or "dji" in str(v).lower()))[:48]
        trc = s.get("color_transfer") or "?"
        if trc in ("arib-std-b67", "smpte2084"):
            guess = "HDR (HLG/PQ), not log: no D-Log LUT"
        elif sat < 0.03 and hi - lo < 0.45:
            guess = "flat and grey: likely LOG"
        else:
            guess = "normal contrast"
        print(f"{c.name:30} {s.get('width')}x{s.get('height')} {s.get('pix_fmt')} {s.get('r_frame_rate')} "
              f"transfer={trc} cam='{cam}'  black10%={lo:.2f} white90%={hi:.2f} sat={sat:.3f}  {guess}")
    print("A hint only: confirm on the contact sheet. Log looks washed out and grey; Gab saying D-Log settles it.")


def cmd_sheet(src, out, camera=None, looks=None, at=None):
    names = []
    if looks:
        for item in looks.split(","):
            base_name, at_s, s = item.partition("@")
            p = LIB / base_name
            if p.is_dir():
                names += [str(c.relative_to(LIB).with_suffix("")) + at_s + s for c in sorted(p.glob("*.cube"))]
            else:
                names.append(item)
    with tempfile.TemporaryDirectory() as tmp:
        chain0 = [resolve(camera, tmp)] if camera else []
        base = f"{tmp}/frame.png"
        frame16(src, base, at)
        tiles = [("(camera LUT only)" if camera else "(no LUT)", chain0)]
        tiles += [(n, chain0 + [resolve(n, tmp)]) for n in names]
        for i, (label, chain) in enumerate(tiles):
            links = {}
            for j, l in enumerate(chain):
                link = pathlib.Path(tmp) / f"l{i}_{j}.cube"
                link.symlink_to(l.resolve())
                links[j] = link
            vf = ",".join([f"lut3d=file={links[j]}:interp=tetrahedral" for j in range(len(chain))]
                          + ["scale=480:-2", "format=rgb24"])
            run(["ffmpeg", "-v", "error", "-y", "-i", base, "-vf", vf, f"{tmp}/t{i:03d}.png"])
        cols = min(len(tiles), 5)
        rows = math.ceil(len(tiles) / cols)
        run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", f"{tmp}/t%03d.png", "-vf",
             f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1", out])
    for i, (label, _) in enumerate(tiles, 1):
        print(f"{i:>3}  {label}")
    print(out)


def cmd_hald2cube(png, out, size=33):
    s, _, _ = probe(png)
    raw = run(["ffmpeg", "-v", "error", "-i", str(png), "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"]).stdout
    px = np.frombuffer(raw, "<u2").reshape(-1, 3).astype(np.float64) / 65535.0
    n = round(len(px) ** (1 / 3))
    if n ** 3 != len(px):
        sys.exit(f"luts.py: {png} is not a HaldCLUT ({s.get('width')}x{s.get('height')})")
    lut = px.reshape(n, n, n, 3)  # [b][g][r], red fastest
    x = np.linspace(0, n - 1, size)
    i0 = np.floor(x).astype(int)
    i1 = np.minimum(i0 + 1, n - 1)
    f = x - i0
    B, G, R = np.meshgrid(np.arange(size), np.arange(size), np.arange(size), indexing="ij")
    res = np.zeros((size, size, size, 3))
    for bb in (0, 1):
        for gg in (0, 1):
            for rr in (0, 1):
                bi = (i1 if bb else i0)[B]; gi = (i1 if gg else i0)[G]; ri = (i1 if rr else i0)[R]
                w = (f[B] if bb else 1 - f[B]) * (f[G] if gg else 1 - f[G]) * (f[R] if rr else 1 - f[R])
                res += lut[bi, gi, ri] * w[..., None]
    title = pathlib.Path(out).stem
    with open(out, "w") as fh:
        fh.write(f'TITLE "{title}"\n# Converted from HaldCLUT {pathlib.Path(png).name} (grid {n}) by luts.py\n')
        fh.write(f"LUT_3D_SIZE {size}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
        for r, g, b in np.clip(res, 0, 1).reshape(-1, 3):
            fh.write(f"{r:.6f} {g:.6f} {b:.6f}\n")
    print(f"{out}  (from grid {n})")


def opt(args, flag, default=None):
    return args[args.index(flag) + 1] if flag in args else default


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
    elif a[0] == "list":
        cmd_list()
    elif a[0] == "check":
        cmd_check(a[1])
    elif a[0] == "sheet":
        at = opt(a, "--at")
        cmd_sheet(a[1], a[2], opt(a, "--camera"), opt(a, "--looks"), float(at) if at else None)
    elif a[0] == "mix":
        print(mix(resolve(a[1]), float(a[2]), pathlib.Path(a[3])))
    elif a[0] == "hald2cube":
        cmd_hald2cube(a[1], a[2], int(opt(a, "--size", 33)))
    else:
        sys.exit(__doc__)
