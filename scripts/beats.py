#!/usr/bin/env python3
"""Summarise a song analysis into the numbers the edit needs.

  hf audio assets/music/song.mp3 --only bpm,beats,downbeats,sections,loudness,envelope --hop-ms 250 --json > song.json
  python3 beats.py song.json [--film 30]

Prints the tempo, the first downbeat (use it as the music's mediaStart so film time 0
is a bar line), beats and bar lines in film time, the sections, and the drop (the
biggest jump in loudness) in film time. Put the strongest shot on the drop.
"""
import json, sys

j = json.load(open(sys.argv[1]))["items"][0]
film = float(sys.argv[sys.argv.index("--film") + 1]) if "--film" in sys.argv else 30.0
bpm = j["bpm"]["value"] if isinstance(j["bpm"], dict) else j["bpm"]
beats = j["beats"]["times"] if isinstance(j["beats"], dict) else j["beats"]
downs = j["downbeats"]["times"] if isinstance(j["downbeats"], dict) else j["downbeats"]
t0 = downs[0] if downs else beats[0]
ft = lambda t: round(t - t0, 3)
print(f"tempo {bpm} BPM, beat every {round(60 / bpm, 3)} s")
print(f"music mediaStart = {t0} (first downbeat; film 0 s is a bar line)")
print("bar lines (film s):", [ft(t) for t in downs if 0 <= t - t0 <= film])
print("beats (film s):", [ft(t) for t in beats if 0 <= t - t0 <= film])
spans = (j.get("sections") or {}).get("spans", [])
print("sections (film s):", [(s["label"], ft(s["start"]), ft(s["end"])) for s in spans if s["end"] - t0 > 0 and s["start"] - t0 < film])
env = j.get("envelope") or {}
vals, hop = env.get("values") or [], (env.get("hopMs") or 250) / 1000
if vals:
    w = max(1, round(2 / hop))  # compare 2 s before with 2 s after
    best, at = 0, None
    for i in range(w, len(vals) - w):
        t = i * hop
        if not (0 < t - t0 <= film):
            continue
        before = sum(vals[i - w:i]) / w
        after = sum(vals[i:i + w]) / w
        if after - before > best:
            best, at = after - before, t
    if at is not None:
        near = min(downs, key=lambda d: abs(d - at)) if downs else at
        print(f"drop ≈ film {ft(near)} s (song {near} s, the bar line nearest the loudness jump at {round(at, 2)} s)")
loud = j.get("loudness") or {}
print("song loudness:", {k: loud.get(k) for k in ("lufsIntegrated", "truePeakDb")},
      "(data-volume 0.5 brought a -7.7 LUFS master to about -14 LUFS in the film)")
