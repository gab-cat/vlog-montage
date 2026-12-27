"""City cut: run the whole edit with one command, up to the point where Gab looks at it.
  python3 -I make.py <work> [--from STEP] [--to STEP] [--expo] [--render draft|high]
Steps, in order: cut, cutcheck, expo (only with --expo), prep, deflicker, mix, build. It stops at the first step that fails.
It doesn't render unless you ask, because Gab sees the edit first (preview or key frames).
Every step's time, CPU seconds and peak memory go to <work>/timings.jsonl, so a slow step shows up as a number."""
import datetime, json, os, pathlib, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
argv = sys.argv[1:]


def opt(name, default=None):
    if name not in argv:
        return default
    i = argv.index(name); v = argv[i + 1]; del argv[i:i + 2]
    return v


first, last, quality = opt("--from", "cut"), opt("--to", "build"), opt("--render")
expo = "--expo" in argv
work = [a for a in argv if not a.startswith("--")]
if not work:
    sys.exit(__doc__)
work = pathlib.Path(work[0]).resolve()
py = [sys.executable, "-I"]
steps = [("cut", [*py, work / "cut.py"]), ("cutcheck", [*py, HERE / "cutcheck.py", work / "edit.json"]),
         ("expo", [*py, HERE / "expo.py", work]), ("prep", [*py, HERE / "prep.py", work]),
         ("deflicker", [*py, HERE / "deflicker.py", work]), ("mix", [*py, HERE / "mix.py", work]), ("build", [*py, HERE / "build_city.py", work])]
names = [n for n, _ in steps]
for n in (first, last):
    if n not in names:
        sys.exit(f"no step called {n}; the steps are {', '.join(names)}")
if quality and quality not in ("draft", "high"):
    sys.exit("--render takes draft or high")
steps = [(n, c) for n, c in steps[names.index(first):names.index(last) + 1] if n != "expo" or expo or first == "expo"]
if ("expo", [*py, HERE / "expo.py", work]) in steps:  # cut.py puts the new offsets into edit.json, so it runs once more
    steps.insert([n for n, _ in steps].index("expo") + 1, ("cut", [*py, work / "cut.py"]))
if quality:
    (work / "drafts").mkdir(exist_ok=True)
    out = work / "final.mp4" if quality == "high" else work / f"drafts/draft{len(list((work / 'drafts').glob('draft*.mp4'))) + 1}.mp4"
    steps.append((f"render {quality}", [HERE.parent / "hf", "render", "--quality", quality, "-o", out, "--quiet"]))


def run(name, cmd):
    """Run one step and note what it used. The figures cover the step and every program it started and waited for."""
    t = time.time()
    pid = os.posix_spawnp(str(cmd[0]), [str(c) for c in cmd], os.environ)
    _, status, use = os.wait4(pid, 0)
    row = {"at": datetime.datetime.now().isoformat(timespec="seconds"), "step": name, "seconds": round(time.time() - t, 1),
           "cpu": round(use.ru_utime + use.ru_stime, 1), "peak_mb": round(use.ru_maxrss / 1e6), "load": round(os.getloadavg()[0], 1),
           "ok": status == 0}
    with open(work / "timings.jsonl", "a") as fh:
        fh.write(json.dumps(row) + "\n")
    print(f"-- {name}: {row['seconds']} s, {row['cpu']} CPU-s, largest process {row['peak_mb']} MB, load {row['load']}", flush=True)
    return status == 0


for name, cmd in steps:
    if name == "cut" and not (work / "cut.py").exists():
        continue
    print(f"\n== {name}", flush=True)
    if name.startswith("render"):
        os.chdir(work / "montage")
    if not run(name, cmd):
        sys.exit(f"{name} failed; fix it, then carry on with --from {name.split()[0]}" if not name.startswith("render") else f"{name} failed")
