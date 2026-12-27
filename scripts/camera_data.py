"""Read what the Osmo Pocket 4 recorded about each clip: colour mode, shutter, ISO and white balance.
  python3 -I camera_data.py <footage folder> [out.json]
Prints one line per clip with a warning where the settings will show in the edit, then a summary.
The data sits in the clip's own "djmd" track (one entry per frame), so nothing is decoded: about 20 s for 200 clips.
Warnings: FAST = shutter faster than 1/200, little motion blur; ISO = 3200 or more, noisy;
PULSE? = shutter that isn't a multiple of 1/120, so 60 Hz lights (the Philippines) can roll bands through the shot;
WB = white balance moved more than 500 K inside the shot."""
import concurrent.futures as cf, json, pathlib, struct, subprocess, sys

if len(sys.argv) < 2:
    sys.exit(__doc__)


def var(b, i):
    v = s = 0
    while True:
        c = b[i]; v |= (c & 127) << s; i += 1; s += 7
        if c < 128:
            return v, i


def fields(b):
    i, out = 0, {}
    while i < len(b):
        k, i = var(b, i); f, w = k >> 3, k & 7
        if w == 0: v, i = var(b, i)
        elif w == 1: v = b[i:i + 8]; i += 8
        elif w == 5: v = struct.unpack("<f", b[i:i + 4])[0]; i += 4
        elif w == 2: n, i = var(b, i); v = b[i:i + n]; i += n
        else: raise ValueError(f"wire type {w}")
        out.setdefault(f, []).append(v)
    return out


def read(f):
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags:stream=index,codec_tag_string",
                                   "-of", "json", str(f)], capture_output=True, text=True).stdout)
    row = {"clip": f.name, "seconds": round(float(p["format"]["duration"]), 1),
           "colour": p["format"].get("tags", {}).get("com.dji.camera.ColorGammaSxS", "?")}
    track = next((s["index"] for s in p["streams"] if s.get("codec_tag_string") == "djmd"), None)
    if track is None:
        return row
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", "10", "-i", str(f), "-map", f"0:{track}", "-c", "copy", "-f", "data", "-"],
                         capture_output=True).stdout
    iso, sh, wb = [], [], []
    try:
        for fr in fields(raw).get(3, []):
            c = fields(fields(fr)[2][0])
            i, w = fields(c[9][0])[1][0], fields(c[24][0])[1][0]
            pair = fields(c[10][0])[1][0]  # packed [1, 50] = 1/50 s
            sh.append(var(pair, var(pair, 0)[1])[0]); iso.append(i); wb.append(w)
    except (KeyError, IndexError, ValueError, struct.error):
        pass  # a firmware update can move the fields: then the line shows no settings
    if sh:
        row |= {"shutter": sorted(sh)[len(sh) // 2], "iso": round(max(iso)), "wb": [min(wb), max(wb)]}
        w = []
        if row["shutter"] > 200: w.append("FAST")
        if row["iso"] >= 3200: w.append("ISO")
        if row["shutter"] <= 200 and 120 % row["shutter"]: w.append("PULSE?")
        if row["wb"][1] - row["wb"][0] > 500: w.append("WB")
        row["warn"] = w
    return row


files = sorted(p for p in pathlib.Path(sys.argv[1]).iterdir() if p.suffix.lower() == ".mp4")
with cf.ThreadPoolExecutor(8) as ex:
    rows = list(ex.map(read, files))
for r in rows:
    s = f"1/{r['shutter']:<5} ISO {r['iso']:<5} {r['wb'][0]}-{r['wb'][1]} K  {' '.join(r['warn'])}" if "shutter" in r else "no camera data"
    print(f"{r['clip'][4:24]:<21}{r['seconds']:>6} s  {r['colour']:<7} {s}")
got = [r for r in rows if "shutter" in r]
print(f"\n{len(rows)} clips, {len(got)} with camera data. " + ", ".join(f"{k}: {sum(k in r['warn'] for r in got)}" for k in ("FAST", "ISO", "PULSE?", "WB")))
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(json.dumps(rows, indent=1))
