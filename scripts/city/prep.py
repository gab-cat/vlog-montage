"""City cut, step 2: cut each shot of edit.json out of the 4K D-Log originals, with the LUTs baked in.
  python3 -I prep.py <work> [--only N,N]
Writes montage/assets/shots/sNN.mp4 (2304x1296, 25 fps, H.264, no audio). Speed is baked in.
The LUT chain is the same as upright.py: source matrix -> 16-bit RGB -> lut3d (tetrahedral) -> BT.709 8-bit."""
import concurrent.futures as cf, importlib.util, json, pathlib, subprocess, sys, tempfile

args = [a for a in sys.argv[1:] if not a.startswith("--")]
only = None
if "--only" in sys.argv:
    v = sys.argv[sys.argv.index("--only") + 1]
    only = {int(x) for x in v.split(",")}
    args = [a for a in args if a != v]
if not args:
    sys.exit(__doc__)
HERE = pathlib.Path(args[0]).resolve()  # the work folder: edit.json, footage/, montage/
SK = pathlib.Path(__file__).resolve().parents[2]  # this checkout, so a branch can be tested on its own
edit = json.loads((HERE / "edit.json").read_text())
out_dir = HERE / "montage/assets/shots"
out_dir.mkdir(parents=True, exist_ok=True)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


luts = load("luts", SK / "scripts/luts.py")
still = load("still", SK / "scripts/city/still.py") if edit.get("still") else None  # "still": true locks every shot off
tmp = pathlib.Path(tempfile.mkdtemp())
links = []
for i, name in enumerate(edit["lut"]):
    link = tmp / f"lut{i}.cube"
    link.symlink_to(pathlib.Path(luts.resolve(name, tmp)).resolve())
    links.append(link)

FPS = edit["fps"]
W, H = 2304, 1296
WORK = 2880  # grade and lock at this width, not at the camera's 3840: 1.5 times the film's 1920 keeps the same fine detail
PAD = 0.24  # spare frames at the end of each segment


def job(i, s):
    out = out_dir / f"s{i:02d}.mp4"
    speed = float(s.get("speed") or 1)
    src_len = (s["duration"] + PAD) * speed
    lock, note = None, ""
    # A tighter framing needs more of the camera's pixels, up to all of them.
    ww = min(3840, round(WORK * ((s.get("frame") or {}).get("zoom") or 1) / 32) * 32); wh = ww * 9 // 16
    if still and s.get("still", True) and not s.get("photo"):  # "still": false on a shot keeps its own movement
        lock, m = still.track(HERE / "footage" / s["src"], s["in"], round(s["duration"] * speed * FPS) + 1,
                              vw=ww, vh=wh, **(s.get("frame") or {}))  # "frame": {"zoom": 1.3, "at": [0.5, 0]}
        note = f"  held still: moved {m['moved']:.0f} px, crop {m['crop']:.1%}, {m['agree']} patches agree"
        if m["crop"] > 0.12 or m["agree"] < 20:
            note += "  CHECK"
    # expo: an exposure change (a plain offset in log) before the LUT; above 0 darkens, below 0 brightens
    x = float(s.get("expo") or 0)
    expo = [":".join(["colorlevels=" + ":".join(f"{c}{'i' if x > 0 else 'o'}min={abs(x)}:{c}{'o' if x > 0 else 'i'}max={1 - abs(x)}" for c in "rgb")])]
    vf = ",".join(
        [f"scale={ww}:{wh}:flags=lanczos:in_color_matrix=bt709:in_range=tv,format=gbrp16le"]
        + (expo if x else [])
        + ([edit["lutPre"]] if edit.get("lutPre") else [])
        + [f"lut3d=file={l}:interp=tetrahedral" for l in links]
        # the lock-off runs on the graded 8-bit picture at the working size, before the scale down
        + ([f"fps={FPS},scale=out_color_matrix=bt709:out_range=tv,format=yuv444p", lock, "scale=in_color_matrix=bt709:in_range=tv"] if lock else [])
        + [f"setpts=(PTS-STARTPTS)/{speed}", f"fps={FPS}",
           f"scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv", "format=yuv420p"])
    if speed < 1:  # slow motion: build the in-between frames instead of repeating frames
        vf = vf.replace(f"fps={FPS},", "") + f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    if s.get("photo"):
        # A photo (already Rec.709, not log): no LUT, a light lift, held for the shot. "src" is then an absolute path.
        vf = (f"scale={W}:{H}:flags=lanczos:in_range=pc:out_range=tv:out_color_matrix=bt709,"
              "eq=contrast=1.04:saturation=1.08,format=yuv420p")
        src_args = ["-loop", "1", "-framerate", str(FPS), "-t", f"{s['duration'] + PAD:.3f}", "-i", s["src"]]
    else:
        src_args = ["-hwaccel", "videotoolbox", "-ss", f"{s['in']:.3f}", "-t", f"{src_len:.3f}",
                    "-i", str(HERE / "footage" / s["src"])]
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *src_args, "-an", "-vf", vf,
                    "-frames:v", str(round((s["duration"] + PAD) * FPS)),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-g", "12", "-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                    "-movflags", "+faststart", str(out)], capture_output=True, text=True)
    if r.returncode:
        return f"s{i:02d} FAILED: {r.stderr[:300]}"
    n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.split()[0]
    need = round(s["duration"] * FPS)
    flag = "" if int(n) >= need else f"  SHORT: {n} < {need} frames"
    return f"s{i:02d} {pathlib.Path(s['src']).name[13:19]} in {s['in']} x{speed} -> {n} frames{note}{flag}"


with cf.ThreadPoolExecutor(4) as ex:
    futs = [ex.submit(job, i, s) for i, s in enumerate(edit["shots"], 1) if not only or i in only]
    for f in futs:
        print(f.result(), flush=True)
if any(" FAILED" in f.result() or "  SHORT" in f.result() for f in futs):
    sys.exit("some shots failed or came out short")
