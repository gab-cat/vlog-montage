"""City cut: check the rhythm of a cut before and after rendering.
  python3 -I cutcheck.py <work>/edit.json [render.mp4]
From edit.json: shot lengths, the longest run of same-length shots, and cuts per 10 s. With a render it also lists, per cut,
left/right direction flips and big brightness jumps. Motion is a rough estimate from small frames: look at a flagged cut
before changing it. Aim: no more than about 8 same-length shots in a row, except on purpose (a fast run into a drop)."""
import collections, json, pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # python -I leaves the script folder out
import findpython  # comes before numpy
import numpy as np

if len(sys.argv) < 2:
    sys.exit(__doc__)
e = json.load(open(sys.argv[1])); S = e["shots"]; FPS = e.get("fps", 25)
start, t = [], 0.0
for s in S:
    start.append(s.get("start", t)); t = start[-1] + s["duration"]
d = [s["duration"] for s in S]
print(f"{len(S)} shots in {sum(d):.1f} s, median {np.median(d):.2f} s, shortest {min(d):.2f}, longest {max(d):.2f}")
print("lengths:", ", ".join(f"{k:.1f} s x{n}" for k, n in collections.Counter(round(x, 1) for x in d).most_common(6)))
runs, i = [], 0
while i < len(d):
    j = i
    while j + 1 < len(d) and abs(d[j + 1] - d[i]) < 0.06:
        j += 1
    runs.append((j - i + 1, i)); i = j + 1
for n, i in sorted(runs, reverse=True)[:3]:
    if n > 8:
        print(f"SAME LENGTH: {n} shots of {d[i]:.2f} s in a row from {start[i]:.1f} s (shot {i + 1}). Hold one for 2-4 beats.")
bins = collections.Counter(int(x // 10) for x in start)
print("cuts per 10 s:", [bins[k] for k in range(max(bins) + 1)])
if len(sys.argv) > 2:
    W, H = 160, 90
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-i", sys.argv[2], "-vf",
                                      f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout,
                      np.uint8).reshape(-1, H, W).astype(float)
    win = np.outer(np.hanning(H), np.hanning(W))

    def dx(p, q):
        F, G = (np.fft.rfft2((x - x.mean()) * win) for x in (p, q)); X = G * np.conj(F)
        x = np.fft.irfft2(X / (np.abs(X) + 1e-6), (H, W)).argmax() % W
        return (x - W if x > W / 2 else x) * 1920 / W

    def speed(i, j):  # px per frame at 1920 wide, picture moving right is positive
        v = [dx(a[k], a[k + 3]) / 3 for k in range(max(i, 0), min(j, len(a)) - 3)]
        return float(np.median(v)) if v else 0.0

    for i in range(1, len(S)):
        c = round(start[i] * FPS); u, v = speed(c - 11, c - 1), speed(c + 1, c + 11)
        jump = a[min(c + 2, len(a) - 1)].mean() - a[c - 3].mean()
        out = ([f"direction flips ({u:+.0f} to {v:+.0f} px a frame)"] if u * v < 0 and min(abs(u), abs(v)) >= 8 else []) + \
              ([f"brightness jumps {jump:+.0f}"] if abs(jump) > 35 else [])
        if out:
            print(f"  {start[i]:5.1f} s, shot {i} to {i + 1}: " + "; ".join(out))
