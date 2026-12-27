#!/usr/bin/env python3
"""Two contact sheets of every clip in a folder, to see which clips are sideways.

  python3 contact_sheet.py <clips_dir> <out_prefix> [--at SECONDS]

Writes <out_prefix>-tagged.png (as players show it, rotation tag applied) and
<out_prefix>-raw.png (rotation tag ignored), one tile per clip in filename order,
and prints the order with each clip's rotation tag. Look at both: whichever sheet
shows a clip upright tells you whether to keep or strip its tag in upright.py.
The Blackmagic Camera app wrote rotation=-90 on 13 of 14 landscape clips, which
showed them sideways; the one clip filmed in portrait needed its tag.
"""
import json, pathlib, subprocess, sys, tempfile

def rotation(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream_side_data=rotation:format=duration", "-of", "json", str(p)],
                         capture_output=True, text=True).stdout
    j = json.loads(out or "{}")
    rot = 0
    for s in j.get("streams", []):
        for sd in s.get("side_data_list") or []:
            rot = int(sd.get("rotation", rot))
    return rot, float(j.get("format", {}).get("duration", 2))

d, prefix = pathlib.Path(sys.argv[1]), sys.argv[2]
at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else None
clips = sorted(p for p in d.iterdir() if p.suffix.lower() in (".mov", ".mp4", ".m4v"))
box = "scale=320:320:force_original_aspect_ratio=decrease,pad=320:320:(ow-iw)/2:(oh-ih)/2:color=white"
with tempfile.TemporaryDirectory() as tmp:
    for mode, extra in (("tagged", []), ("raw", ["-display_rotation:v:0", "0"])):
        for i, c in enumerate(clips):
            rot, dur = rotation(c)
            t = at if at is not None else dur / 2
            subprocess.run(["ffmpeg", "-v", "error", "-y", *extra, "-hwaccel", "videotoolbox", "-ss", str(t), "-i", str(c),
                            "-frames:v", "1", "-vf", box, f"{tmp}/{mode}-{i:03d}.png"], check=True)
        cols = min(len(clips), 6)
        rows = (len(clips) + cols - 1) // cols
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", f"{tmp}/{mode}-%03d.png",
                        "-vf", f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1",
                        f"{prefix}-{mode}.png"], check=True)
for i, c in enumerate(clips, 1):
    print(f"{i:>2}  {c.name}  rotation={rotation(c)[0]}")
print(f"{prefix}-tagged.png\n{prefix}-raw.png")
