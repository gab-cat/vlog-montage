#!/usr/bin/env python3
"""Tile chosen frames of a video into one image, 6 per row, to look at cuts and text swaps.

  python3 frames.py <video> <out.png> <frame,frame,...>

Frame numbers are 0-based at the video's frame rate (30 fps: second s is frame 30*s).
"""
import subprocess, sys
src, out, frames = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
sel = "+".join(f"eq(n\\,{f})" for f in frames)
cols = min(len(frames), 6)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-hwaccel", "videotoolbox", "-i", src, "-vf",
                f"select='{sel}',scale=384:-2,tile={cols}x{(len(frames) + 5) // 6}:padding=4:color=white",
                "-frames:v", "1", "-fps_mode", "passthrough", out], check=True)
print(out)
