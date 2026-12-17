#!/usr/bin/env python3
"""Tile every frame-*.png in a `hyperframes snapshot` folder into one sheet.

  python3 tile.py <snapshot_dir> <out.png> <columns>

Snapshots land in .hyperframes/artifacts/snapshots/<id>/; the newest folder is
$(command ls -td .hyperframes/artifacts/snapshots/*/ | head -1).
"""
import glob, subprocess, sys
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
files = sorted(glob.glob(d.rstrip("/") + "/frame-*.png"))
args, f = [], ""
for i, p in enumerate(files):
    args += ["-i", p]
    f += f"[{i}]scale=640:360[s{i}];"
rows = []
for r in range(0, len(files), cols):
    idx = list(range(r, min(r + cols, len(files))))
    while len(idx) < cols:
        f += f"color=white:s=640x360:d=1[p{len(rows)}{len(idx)}];"
        idx.append(f"p{len(rows)}{len(idx)}")
    labels = "".join(f"[s{i}]" if isinstance(i, int) else f"[{i}]" for i in idx)
    f += f"{labels}hstack={cols}[r{len(rows)}];"
    rows.append(f"[r{len(rows)}]")
f += "".join(rows) + (f"vstack={len(rows)}" if len(rows) > 1 else "null")
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f, "-frames:v", "1", out], check=True)
print(len(files), "tiled")
