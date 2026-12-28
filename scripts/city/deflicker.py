"""City cut, optional step after prep.py: take the light pulse out of shots filmed under 60 Hz lights.
  python3 -I deflicker.py <work> [--only N,N] [--dry]
At 25 fps, 60 Hz lights roll soft bands through the picture 5 times a second when the shutter was 1/50.
ffmpeg's own deflicker evens out whole frames, so it doesn't touch rolling bands. This fits the 5 Hz wave on every row
and divides it out. Only shots where the pulse is clear are rewritten; the rest stay as prep.py made them.
Each answer is kept next to the shot in <work>/cache/shots, so a shot is only checked once."""
import concurrent.futures as cf, json, os, pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # python -I leaves the script folder out
import findpython, heavy  # findpython comes before numpy
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
only = None
if "--only" in sys.argv:
    v = sys.argv[sys.argv.index("--only") + 1]
    only = {int(x) for x in v.split(",")}; args = [a for a in args if a != v]
if not args:
    sys.exit(__doc__)
HERE = pathlib.Path(args[0]).resolve()
edit = json.loads((HERE / "edit.json").read_text())
FPS, W, H = edit["fps"], 2304, 1296
HZ = abs(120 - FPS * round(120 / FPS))  # 120 light pulses a second, seen at this frame rate: 5 Hz at 25 fps, 0 at 30

heavy.turn("deflicker")


def wave(rows):  # rows: frames x height, mean brightness. Returns the complex 5 Hz wave per row and how clear it is
    n = len(rows); t = np.arange(n) / FPS
    l = np.log(rows + 4)
    X = np.column_stack([np.ones(n), t, t * t, np.cos(2 * np.pi * HZ * t), np.sin(2 * np.pi * HZ * t)])
    c, *_ = np.linalg.lstsq(X, l, rcond=None)
    k = 61; ker = np.hanning(k + 2)[1:-1]; norm = np.convolve(np.ones(H), ker, "same")
    a = np.convolve(c[3], ker, "same") / norm; b = np.convolve(c[4], ker, "same") / norm
    g = np.outer(np.cos(2 * np.pi * HZ * t), a) + np.outer(np.sin(2 * np.pi * HZ * t), b)
    rest = l - X @ c
    return g, 100 * np.hypot(a, b).mean(), np.hypot(a, b).mean() / (rest.std() + 1e-6)


def frames(f):
    """The shot's frames one at a time, as writable 8-bit YUV 4:2:0. A whole shot in memory was over 1 GB, three at once."""
    size = W * H * 3 // 2
    with subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-i", str(f), "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE) as p:
        while len(b := p.stdout.read(size)) == size:
            yield np.frombuffer(bytearray(b), np.uint8)
    if p.returncode:
        raise RuntimeError(f"ffmpeg couldn't read {f.name}")


def rows(f):  # mean brightness of every row of every frame
    return np.array([a[:W * H].reshape(H, W).mean(1) for a in frames(f)]).reshape(-1, H) - 16


def job(i):
    f = HERE / f"montage/assets/shots/s{i:02d}.mp4"
    r = rows(f); n = len(r)
    g, swing, clear = wave(r) if n else (None, 0, 0)
    if n < 10 or swing < 0.4 or clear < 0.5:
        return f"s{i:02d} pulse {swing:.1f}%, left alone"
    if "--dry" in sys.argv:
        return f"s{i:02d} pulse {swing:.1f}%, would fix"
    rng = np.random.default_rng(i); after = np.empty((n, H))
    tmp = f.with_suffix(".tmp.mp4")
    with subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "h264_videotoolbox", "-profile:v", "high", "-q:v", "88", "-g", "12", "-pix_fmt", "yuv420p",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                           "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE) as p:
        for k, a in enumerate(frames(f)):  # a little dither, so the gentle gain doesn't band the sky
            y = a[:W * H].reshape(H, W)
            y[:] = np.clip((y.astype(np.float32) - 16) * np.exp(-g[k])[:, None].astype(np.float32) + 16 + rng.random((H, W), np.float32), 0, 255)
            after[k] = y.mean(1) - 16; p.stdin.write(a)
        p.stdin.close()
    if p.returncode:
        tmp.unlink(missing_ok=True); raise SystemExit(f"s{i:02d}: ffmpeg could not write the fixed shot")
    tmp.replace(f)
    return f"s{i:02d} pulse {swing:.1f}% -> {wave(after)[1]:.2f}%"


CACHE = HERE / "cache/shots"
placed = json.loads((CACHE / "placed.json").read_text()) if (CACHE / "placed.json").exists() else {}


def once(make):
    """Keep each answer, and the fixed shot, next to the shot prep.py cached."""
    def kept(i):
        k = placed.get(f"s{i:02d}"); note = CACHE / f"{k}.flicker"
        if k and note.exists():
            return note.read_text() + " (checked before)"
        said = make(i)
        if k and "--dry" not in sys.argv:
            f, made = HERE / f"montage/assets/shots/s{i:02d}.mp4", CACHE / f"{k}.mp4"
            if not (made.exists() and f.samefile(made)):  # it was fixed: keep the fixed one
                part = CACHE / f"{k}.fixed{i}.mp4"; os.link(f, part); part.replace(made)
            note.write_text(said)
        return said
    return kept


job = once(job)
if HZ == 0:
    print(f"At {FPS} fps, 60 Hz lights don't pulse. Nothing to do.")
    sys.exit()
with cf.ThreadPoolExecutor(heavy.workers(3)) as ex:
    for r in ex.map(job, [i for i in range(1, len(edit["shots"]) + 1) if not only or i in only]):
        print(r, flush=True)
