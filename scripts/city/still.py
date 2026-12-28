"""City cut: hold a handheld shot perfectly still, as if it were on a tripod (Gab, Dec 22, 2026: "really just stills").
  python3 still.py <work> --scan [N,N]    how much the camera moves in each clip, and its longest still stretch
prep.py calls track() for every shot when edit.json has "still": true.

It follows about 100 patches of the picture against one frame of the shot, keeps the ones that agree on a single camera
movement (so cars and people are ignored), and returns the corners for ffmpeg's perspective filter on every frame.
A slow drift costs a few percent of crop. A real pan can't be held still: leave those clips out, --scan shows them."""
import concurrent.futures as cf, os, pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # python -I leaves the script folder out
import findpython  # comes before numpy
import numpy as np

W, H, P, STEP = 1280, 720, 160, 80  # tracking size, patch size, patch spacing
GX, GY = np.meshgrid(np.arange(0, W - P + 1, STEP), np.arange(0, H - P + 1, STEP))
TL = np.column_stack([GX.ravel(), GY.ravel()])
WIN = np.outer(np.hanning(P), np.hanning(P)).astype(np.float32)
FY, FX = np.meshgrid(np.fft.fftfreq(P), np.fft.rfftfreq(P), indexing="ij")
SOFT = np.exp(-(FX ** 2 + FY ** 2) / (2 * 0.12 ** 2)).astype(np.float32)  # ignore the finest detail: it is mostly noise


def load(src, start=None, frames=None):
    a = ["ffmpeg", "-v", "error"] + (["-hwaccel", "videotoolbox", "-ss", f"{start:.3f}"] if start is not None else []) + ["-i", str(src)]
    a += ["-an", "-vf", f"fps=25,scale={W}:{H}:flags=area,format=gray"] + (["-frames:v", str(frames)] if frames else [])
    raw = subprocess.run(a + ["-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)  # kept as bytes: a minute of 720p as floats is 5 GB


TONE = np.log(np.arange(256, dtype=np.float32) + 12)  # brightness on a log scale, looked up one frame at a time


def patches(img, off):
    o = np.clip(TL + off, 0, [W - P, H - P])
    p = np.stack([img[y:y + P, x:x + P] for x, y in o])
    return np.fft.rfft2((p - p.mean((1, 2), keepdims=True)) * WIN), o


def shifts(ref, img, off):
    """Displacement of each patch from ref to img, and how sure it is. off: a whole-pixel first guess per patch."""
    A, oa = ref; B, ob = patches(img, off)
    X = B * np.conj(A); X = X / (np.abs(X) + 1e-3 * np.abs(X).max((1, 2), keepdims=True) + 1e-9) * SOFT
    c = np.fft.irfft2(X, (P, P)); n = len(c); k = c.reshape(n, -1).argmax(1); ky, kx = k // P, k % P; i = np.arange(n)
    v = c[i, ky, kx]

    def sub(m, p):
        d = m - 2 * v + p
        return np.where(np.abs(d) > 1e-9, 0.5 * (m - p) / np.where(np.abs(d) > 1e-9, d, 1), 0)
    dy = ky + sub(c[i, (ky - 1) % P, kx], c[i, (ky + 1) % P, kx]); dx = kx + sub(c[i, ky, (kx - 1) % P], c[i, ky, (kx + 1) % P])
    wrap = lambda d: np.where(d > P / 2, d - P, d)
    return np.column_stack([wrap(dx), wrap(dy)]) + (ob - oa), v / (c.std((1, 2)) + 1e-9)


def basis(pts):
    """Camera motion of a far scene: slide, turn, zoom and the keystone a small pan or tilt adds (8 numbers)."""
    x, y = (pts[:, 0] - W / 2) / 640, (pts[:, 1] - H / 2) / 640; o, z = np.ones_like(x), np.zeros_like(x)
    return np.stack([np.column_stack([o, z, x, y, z, z, x * x, x * y]), np.column_stack([z, o, z, z, x, y, x * y, y * y])], 1)


RIDGE = np.diag([0, 0, 1, 1, 1, 1, 4, 4]) * 0.05


def fit(pts, d, q, rng, thr=0.6):
    ok = np.flatnonzero(q > 7)
    if len(ok) < 8:
        return np.zeros(8), 0
    # The movement most patches agree on, then a careful fit on those only.
    best = max((np.hypot(*(d[ok] - d[j]).T) < 2.5).sum() * 1000 - j * 0 for j in ok)
    j = next(j for j in ok if (np.hypot(*(d[ok] - d[j]).T) < 2.5).sum() * 1000 == best)
    keep = ok[np.hypot(*(d[ok] - d[j]).T) < 6]; M = basis(pts); m = np.zeros(8); m[:2] = np.median(d[ok[np.hypot(*(d[ok] - d[j]).T) < 2.5]], 0)
    for t in (4, 2, 1, thr, thr, thr):
        e = np.hypot(*(d[ok] - M[ok] @ m).T); keep = ok[e < t]
        if len(keep) < 8:
            break
        w = 1 / (1 + (e[e < t] / 0.3) ** 2); A = M[keep].reshape(-1, 8); ww = np.repeat(w, 2)
        m = np.linalg.solve(A.T @ (A * ww[:, None]) + RIDGE, A.T @ (ww * d[keep].ravel()))
    return m, len(keep)


def follow(a, ref):
    """Camera movement of every frame against frame ref: 8 numbers a frame, and the number of patches that agreed."""
    R = patches(TONE[a[ref]], np.zeros(2, int)); pts = TL + P / 2; M = basis(pts); rng = np.random.default_rng(0)
    out = np.zeros((len(a), 8)); n = np.full(len(a), len(TL))
    for order in (range(ref + 1, len(a)), range(ref - 1, -1, -1)):
        m = np.zeros(8)
        for i in order:
            img = TONE[a[i]]
            for _ in range(2):  # the second look starts from the first answer, so the patches line up
                d, q = shifts(R, img, np.rint(M @ m).astype(int))
                m2, k = fit(pts, d, q, rng)
                near = k >= 20 and np.abs(M @ (m2 - m)).max() <= 1  # they lined up already: a second look moves nothing
                if k >= 8:
                    m = m2
                if near:
                    break
            out[i], n[i] = m, k
    return out, n


def smooth(m, s=float(os.environ.get('STILL_SMOOTH', 1.2))):  # light: only the tracking noise, so quick hand shakes are followed
    k = np.arange(-6, 7); g = np.exp(-k ** 2 / (2 * s * s)); g /= g.sum()
    return np.stack([np.convolve(np.pad(m[:, j], 6, mode="reflect", reflect_type="odd"), g, "valid") for j in range(8)], 1) if len(m) > 13 else m


CORN = np.array([[0, 0], [W, 0], [0, H], [W, H]], float)


def track(src, start, frames, vw=3840, vh=2160, zoom=1.0, at=(0.5, 0.5)):
    """The perspective filter that holds this stretch still, and a note on what it took.
    zoom and at: a tighter fixed framing cut from the 4K, at (0.5, 0) keeping the top of the picture."""
    small = pathlib.Path(src).with_suffix(".LRF")  # the camera's own 720p copy has the same frames, at the size tracked here
    src = small if small.exists() else src
    a = load(src, start, frames); ref = len(a) // 2; m, n = follow(a, ref); m = smooth(m)
    D = lambda p: (basis(p) @ m.T).transpose(2, 0, 1)  # frames x points x 2
    # Largest 16:9 window that every frame covers.
    c = D(CORN); lo = np.maximum(0, -np.array([c[:, [0, 2], 0].min(), c[:, [0, 1], 1].min()])) + 0.5
    hi = np.array([W, H]) - np.maximum(0, np.array([c[:, [1, 3], 0].max(), c[:, [2, 3], 1].max()])) - 0.5
    size = min((hi[0] - lo[0]) / W, (hi[1] - lo[1]) / H); half = np.array([W, H]) * size / 2
    mid = np.clip(np.array([W, H]) / 2, lo + half, hi - half); mid = mid + (np.array(at) * 2 - 1) * half * (1 - 1 / zoom); half = half / zoom
    quad = mid + (CORN / [W, H] * 2 - 1) * half
    s = (quad + D(quad)) * [vw / W, vh / H]

    def expr(v):  # one value per frame; ffmpeg counts "on" from 1 and refuses sums nested deeper than about 100
        if np.ptp(v) < 0.02:
            return f"{v[0]:.2f}"
        t = [f"eq(on\\,{i})*{x:.2f}" for i, x in enumerate(v, 1)] + [f"gt(on\\,{len(v)})*{v[-1]:.2f}"]
        return "+".join("(" + "+".join(t[i:i + 16]) + ")" for i in range(0, len(t), 16))
    f = "perspective=" + ":".join(f"x{k}={expr(s[:, k, 0])}:y{k}={expr(s[:, k, 1])}" for k in range(4)) + ":interpolation=cubic:sense=source:eval=frame"
    return f, {"moved": float(np.hypot(*np.ptp(c.reshape(-1, 2) - c.reshape(len(a), 4, 2)[ref].repeat(1, 0).mean(0), axis=0)) * 1.5),
               "crop": 1 - size, "agree": int(n.min())}


def scan(f):
    a = load(f); m = np.zeros((len(a), 2)); n = []
    pts = TL + P / 2; rng = np.random.default_rng(0)
    for i in range(1, len(a)):  # frame to frame, so even a pan can be followed
        d, q = shifts(patches(TONE[a[i - 1]], np.zeros(2, int)), TONE[a[i]], np.zeros(2, int)); v, k = fit(pts, d, q, rng)
        m[i] = m[i - 1] + v[:2]; n.append(k)
    m *= 1.5  # to 1920 wide
    best = (0, 0, 0)  # longest stretch that stays inside 45 px
    j = 0
    for i in range(len(m)):
        while np.hypot(*np.ptp(m[j:i + 1], axis=0)) > 45:
            j += 1
        if i - j > best[0]:
            best = (i - j, j, i)
    return f, len(a) / 25, np.ptp(m, axis=0), best, int(np.median(n))


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not args or "--scan" not in sys.argv:
        sys.exit(__doc__)
    F = sorted((pathlib.Path(args[0]) / "footage").glob("*.LRF")) or sorted((pathlib.Path(args[0]) / "footage").glob("*.MP4"))
    pick = [int(x) for x in args[1].split(",")] if len(args) > 1 else range(1, len(F) + 1)
    import heavy
    heavy.turn("still --scan")
    with cf.ThreadPoolExecutor(heavy.workers(6)) as ex:
        for k, (f, d, r, b, n) in zip(pick, ex.map(scan, [F[k - 1] for k in pick])):
            print(f"c{k:02d} {d:5.2f} s  moves {r[0]:5.0f} x {r[1]:4.0f} px, still from {b[1] / 25:5.2f} to {b[2] / 25:5.2f} s ({b[0] / 25:.2f} s), {n} patches agree", flush=True)
