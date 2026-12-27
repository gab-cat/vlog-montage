#!/usr/bin/env python3
"""Make upright 8-bit H.264 copies of camera clips that the renderer can decode,
optionally baking LUTs in (D-Log conversion, then a look).

  python3 upright.py <src_dir> <dst_dir> [--strip NAME ... | --strip-all] [--keep NAME ...]
                     [--lut LUT ...] [--lut-only NAME ...] [--width 1920]

Camera originals (10-bit HEVC from the Blackmagic Camera app or a DJI Osmo Pocket 4)
don't decode in the headless browser, so every clip becomes yuv420p H.264 at CRF 15.

--strip   drops a clip's rotation tag (for clips contact_sheet.py showed sideways);
          every other clip keeps its tag, which ffmpeg bakes into the pixels.
--lut     applies .cube LUTs in order, in 16-bit RGB, before the 8-bit encode. A LUT is
          a file path or a library name (camera/dji-osmo-pocket-4/dlog-to-rec709-v2,
          looks/film/kodak-portra-400; see `luts.py list`), optionally at a strength:
          looks/slay/film@0.6. For D-Log footage the camera conversion LUT comes first.
--lut-only limits the LUTs to clips whose names match (for shoots that mix D-Log and
          normal clips); the other clips are copied without LUTs.
--width   scales clips wider than this down to it (default 1920; 0 keeps the size).
NAME matches any part of a filename. Blackmagic names (A001_11281430_C034.mov) become
c034.mp4; others keep their stem. Originals stay untouched in src_dir.
"""
import json, pathlib, re, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import heavy  # python -I leaves the script folder out

LIB = pathlib.Path(__file__).resolve().parent.parent / "assets/luts"
args = sys.argv[1:]
if len(args) < 2 or args[0] in ("-h", "--help"):
    sys.exit(__doc__)
src, dst = pathlib.Path(args[0]), pathlib.Path(args[1])


def names(flag):
    out, on = [], False
    for x in args[2:]:
        if x.startswith("--"):
            on = x == flag
        elif on:
            out.append(x)
    return out


def lut_path(n):
    """Library name or path, with optional @strength (looks/slay/film@0.6); resolved by luts.py."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("luts", pathlib.Path(__file__).resolve().parent / "luts.py")
    luts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(luts)
    return pathlib.Path(luts.resolve(n, tmp)).resolve()


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=color_space,color_range", "-of", "json", str(f)],
                         capture_output=True, text=True).stdout
    return (json.loads(out or "{}").get("streams") or [{}])[0]


MATRIX = {"bt709": "bt709", "bt2020nc": "bt2020", "bt2020c": "bt2020", "smpte170m": "smpte170m",
          "bt470bg": "bt470", "fcc": "fcc", "smpte240m": "smpte240m"}

strip_all, strip, keep = "--strip-all" in args, names("--strip"), names("--keep")
tmp = pathlib.Path(tempfile.mkdtemp())
luts, lut_only = [lut_path(n) for n in names("--lut")], names("--lut-only")
width = int(names("--width")[0]) if names("--width") else 1920
dst.mkdir(parents=True, exist_ok=True)
heavy.turn("upright")
links = []
for i, l in enumerate(luts):  # plain paths keep ffmpeg's filter escaping out of the way
    link = tmp / f"lut{i}.cube"
    link.symlink_to(l)
    links.append(link)

for f in sorted(p for p in src.iterdir() if p.suffix.lower() in (".mov", ".mp4", ".m4v")):
    m = re.search(r"_C(\d+)$", f.stem)
    out = dst / (f"c{m.group(1)}.mp4" if m else f"{f.stem.lower()}.mp4")
    do_strip = (strip_all or any(n in f.name for n in strip)) and not any(n in f.name for n in keep)
    rot = ["-display_rotation:v:0", "0"] if do_strip else []
    use_lut = bool(links) and (not lut_only or any(n in f.name for n in lut_only))
    size = f"scale=w='if(gt(iw,{width}),{width},iw)':h=-2" if width else "scale=w=iw:h=ih"
    if use_lut:
        s = probe(f)
        rng = "pc" if s.get("color_range") == "pc" else "tv"
        vf = ",".join([f"scale=in_color_matrix={MATRIX.get(s.get('color_space') or '', 'bt709')}:in_range={rng},format=gbrp16le"]
                      + [f"lut3d=file={l}:interp=tetrahedral" for l in links]
                      + [size + ":out_color_matrix=bt709:out_range=tv", "format=yuv420p"])
        tag = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    else:
        vf, tag = size + ",format=yuv420p", []
    subprocess.run(["ffmpeg", "-v", "error", "-y", *rot, "-hwaccel", "videotoolbox", "-i", str(f), "-map", "0:v:0", "-map", "0:a:0?",
                    "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                    "-profile:v", "high", *tag, "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", str(out)], check=True)
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0:s=x", str(out)],
                        capture_output=True, text=True).stdout.split()[0]
    lut_note = (" + " + " → ".join(l.stem for l in luts)) if use_lut else ""
    print(f"{f.name} -> {out.name}  {'tag stripped' if do_strip else 'tag kept'}{lut_note}  {wh}")
