"""City cut: see every clip of a day at a glance, six frames each, through the film's LUT.
  python3 -I sheet.py <work> <out_prefix> [--lut NAME|FILE ...] [--clips N,N] [--frames 6]
Writes <out_prefix>-1.jpg, -2.jpg and so on, 15 clips a page, numbered in filename order like cut.py counts them.
It reads the camera's own 720p copies (.LRF, same log colour, copied from the card with the clips) and falls back to the 4K
file. Each clip's strip is kept in <work>/cache/strips, so a second sheet of some of the clips decodes nothing."""
import concurrent.futures as cf, hashlib, importlib.util, pathlib, subprocess, sys, tempfile

ROW, PAGE = (320, 180), 15
SK = pathlib.Path(__file__).resolve().parents[2]
args, opts, name = [], {}, None
for a in sys.argv[1:]:
    if a.startswith("--"):
        name = a; opts[name] = []
    elif name and (name == "--lut" or not opts[name]):
        opts[name].append(a)
    else:
        args.append(a)
if len(args) != 2:
    sys.exit(__doc__)
work, prefix = pathlib.Path(args[0]).resolve(), args[1]
N = int((opts.get("--frames") or ["6"])[0])
spec = importlib.util.spec_from_file_location("luts", SK / "scripts/luts.py"); luts = importlib.util.module_from_spec(spec); spec.loader.exec_module(luts)
tmp = pathlib.Path(tempfile.mkdtemp()); links = []
for i, l in enumerate(opts.get("--lut", [])):
    link = tmp / f"l{i}.cube"; link.symlink_to(pathlib.Path(luts.resolve(l, tmp)).resolve()); links.append(link)
look = hashlib.sha1(b"".join(l.read_bytes() for l in links) + str((N, ROW)).encode()).hexdigest()[:10]
strips = work / "cache/strips"; strips.mkdir(parents=True, exist_ok=True)
clips = sorted((work / "footage").glob("*.MP4"))
pick = [int(x) for x in opts["--clips"][0].split(",")] if opts.get("--clips") else range(1, len(clips) + 1)


def strip(k):
    clip = clips[k - 1]; small = clip.with_suffix(".LRF"); src = small if small.exists() else clip
    out = strips / f"{clip.stem}-{look}.jpg"; part = out.with_suffix(".part.jpg")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout or 0)
    if not out.exists():
        # Seek to each frame: decoding a whole clip for six frames was the slow part.
        ins, g = [], ""
        for j in range(N):
            t = max(0, min(dur * (j + .5) / N, dur - .1))  # a tap on the record button makes a one-frame clip
            ins += ["-hwaccel", "videotoolbox", "-ss", f"{t:.2f}", "-i", str(src)]
            g += f"[{j}:v]trim=end_frame=1,scale={ROW[0]}:{ROW[1]}:in_color_matrix=bt709:in_range=tv,format=gbrp16le" + "".join(f",lut3d=file={l}:interp=tetrahedral" for l in links) + f"[f{j}];"
        g += "".join(f"[f{j}]" for j in range(N)) + f"hstack={N},scale=out_color_matrix=bt709:out_range=pc,format=yuvj420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", g, "-frames:v", "1", "-q:v", "3", str(part)], check=True)
        part.replace(out)  # fails here if ffmpeg wrote nothing, and a half-made strip is never kept
    return k, clip.name, dur, out, src is small


with cf.ThreadPoolExecutor(3) as ex:
    rows = list(ex.map(strip, pick))
for p in range(0, len(rows), PAGE):
    page = rows[p:p + PAGE]; g = "".join(f"[{i}]null[r{i}];" for i in range(len(page))) + "".join(f"[r{i}]" for i in range(len(page)))
    g += f"vstack={len(page)}" if len(page) > 1 else "null"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *[x for r in page for x in ("-i", str(r[3]))], "-filter_complex", g, "-frames:v", "1", "-q:v", "3", f"{prefix}-{p // PAGE + 1}.jpg"], check=True)
    print(f"{prefix}-{p // PAGE + 1}.jpg, top to bottom: " + ", ".join(f"c{k} ({d:.1f} s)" for k, _, d, _, _ in page))
if not all(r[4] for r in rows):
    print("some clips had no .LRF next to them, so their 4K file was read; copy the .LRF files from the card too")
