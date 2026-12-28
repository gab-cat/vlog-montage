"""City cut, step 1: pick each shot's exposure fix for the LUT in edit.json and write expo.json ("clip@in" -> offset).
  python3 -I expo.py <work>
Then put the offsets into the shots as "expo" (cut.py does it when expo.json exists) and run prep.py.
An overexposed log shot comes out milky after the LUT; a pre-LUT offset (colorlevels d..1-d) pulls it down.
Aim: the darkest 10% of the graded frame (YLOW) at about 37, offset 0.12 at most, only where YLOW > 40."""
import json, subprocess, re, sys, pathlib, importlib.util, tempfile, concurrent.futures as cf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # python -I leaves the script folder out
import findpython, heavy  # findpython comes before numpy
import numpy as np
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
HERE = pathlib.Path(args[0]).resolve()  # the work folder: edit.json, footage/, montage/
SK = pathlib.Path(__file__).resolve().parents[2]  # this checkout, so a branch can be tested on its own
spec = importlib.util.spec_from_file_location("luts", SK / "scripts/luts.py"); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
e = json.loads((HERE / "edit.json").read_text())
heavy.turn("expo")
tmp = pathlib.Path(tempfile.mkdtemp())
links = []
for i, name in enumerate(e["lut"]):
    l = tmp / f"l{i}.cube"; l.symlink_to(pathlib.Path(L.resolve(name, tmp)).resolve()); links.append(l)
D = [0, 0.03, 0.06, 0.09, 0.12]
TARGET, MAXD = 37, 0.12
def measure(s):
    t = s["in"] + s["duration"] * s["speed"] / 2
    src = tmp / f"f{s['n']}_{s['in']}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-hwaccel", "videotoolbox", "-ss", f"{t:.2f}", "-i", str(HERE / "footage" / s["src"]), "-frames:v", "1",
                    "-vf", "scale=960:540", str(src)], check=True)
    lows, avgs = [], []
    for d in D:
        vf = ",".join(["scale=in_color_matrix=bt709:in_range=tv,format=gbrp16le"]
                      + ([f"colorlevels=rimin={d}:gimin={d}:bimin={d}:romax={1-d}:gomax={1-d}:bomax={1-d}"] if d else [])
                      + ([e["lutPre"]] if e.get("lutPre") else [])
                      + [f"lut3d=file={l}:interp=tetrahedral" for l in links]
                      + ["scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,signalstats,metadata=print"])
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-vf", vf, "-f", "null", "-"], capture_output=True, text=True).stderr
        g = lambda k: float(re.search(rf"lavfi.signalstats.{k}=([\d.]+)", r).group(1))
        lows.append(g("YLOW")); avgs.append(g("YAVG"))
    if lows[0] <= 40:
        return s, 0.0, lows[0], avgs[0]
    d = float(np.interp(-TARGET, [-x for x in lows], D))  # lows fall as d rises
    d = round(min(d, MAXD), 2)
    return s, d, float(np.interp(d, D, lows)), float(np.interp(d, D, avgs))
out = {}
with cf.ThreadPoolExecutor(heavy.workers(6)) as ex:
    for i, (s, d, lo, av) in enumerate(ex.map(measure, [s for s in e["shots"] if not s.get("photo")]), 1):
        out[f"{s['n']}@{s['in']}"] = d
        if d:
            print(f"{i:>2} c{s['n']:<3} {s['note'][:30]:30} expo {d:.2f} -> low {lo:.0f} avg {av:.0f}")
(HERE / "expo.json").write_text(json.dumps(out, indent=1))
print(f"{sum(1 for v in out.values() if v)} of {len(out)} shots get an exposure fix")
