"""Dec 22, 2026: a nostalgic night around España, cut to Burnout from song 0:23. 79.92 s, no captions, two word bursts.
Still shots only: no zooms, no pans (Gab, after draft 1).
Each shot: (clip number in footage/ sorted by name, source in-point in seconds, song time it ends at, note,
and extras: "frame" (a tighter fixed framing, so the words sit on something dark), "speed", "still": False).
Shots start where the last one ended. Song times sit on the tracked beats, except the three places the music video's
word bursts set: 64.88 (burst 1), 84.80 (burst 2) and 91.04 (burst 2 lands on its last word)."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
FPS, T0, END = 25, 23.0, 79.92
clips = sorted(p.name for p in (HERE / "footage").glob("*.MP4"))
beats = json.loads((HERE / "song.json").read_text())["items"][0]["beats"]["times"]
FIXED = {64.88, 84.80, 91.04}
expo = json.loads((HERE / "expo.json").read_text()) if (HERE / "expo.json").exists() else {}


def film(t):
    """Film time of a song time: beats are cut one frame early, burst marks exactly on time, snapped to frames."""
    if t in FIXED:
        return round((t - T0) * FPS) / FPS
    near = min(beats, key=lambda b: abs(b - t))
    assert abs(near - t) < 0.02, f"{t} is not on a beat (nearest {near})"
    return (round((near - T0) * FPS) - 1) / FPS


S = [
    # Slow (Gab, after draft 2): long holds, nothing under 2.5 s. In-points sit where the camera is still, then prep.py locks them.
    # Opens on España Avenue (Gab, Dec 22): the road, the sign, then the overpass when the band comes in
    (8, 0.4, 26.72, "España from above, cars curving"),
    (6, 0.2, 30.01, "878 España"),
    # The band comes in at 30.0
    (9, 3.2, 34.27, "España from the overpass, band enters"),
    (2, 0.3, 37.56, "tricycle headlight, night street"),
    (13, 0.1, 40.42, "chrome jeepneys, slowed", {"speed": 0.6}),
    (29, 0.1, 42.96, "golden Christmas tree"),
    (16, 0.3, 46.23, "friends into the arcade, one looks back"),
    (22, 0.04, 49.81, "red light, España Blvd"),
    (17, 0.1, 53.12, "Cubao sign, someone walks by"),
    (18, 0.1, 56.35, "España Blvd sign, footbridge"),
    (19, 1.3, 61.79, "bus pulling in, people waiting"),
    (38, 0.3, 64.88, "countdown, checking the watch"),
    # Burst 1 over one long shot
    (10, 9.0, 69.33, "burst 1, headlights streaming", {"frame": {"zoom": 1.45, "at": [0.5, 0]}}),
    # Quiet things
    (32, 0.04, 72.61, "cat on the pavement"),
    (27, 0.0, 75.86, "University Tower neon"),
    (33, 0.04, 78.39, "golden bus stop"),
    (37, 0.0, 80.90, "walking down the tree-lined sidewalk", {"still": False}),
    (15, 1.0, 84.80, "Recto Ave, golden arches", {"speed": 0.85}),  # the camera only settles after 1 s
    # Burst 2 opens the chorus and lands on the golden footbridge
    (34, 0.4, 87.78, "burst 2, footbridge in gold lights", {"frame": {"zoom": 1.2, "at": [0.5, 0]}}),
    (28, 0.2, 91.04, "burst 2, row of lamps"),
    (31, 0.1, 95.72, "burst 2 lands, golden footbridge", {"frame": {"zoom": 1.3, "at": [0.5, 0]}}),
    # Ends on gold: the market lights, then the curtain of lights, slowed
    (4, 0.04, 98.28, "market under golden string lights"),
    (30, 0.0, None, "curtain of golden lights, slowed", {"speed": 0.75}),
]

shots, a = [], 0.0
for n, src_in, end, note, *x in S:
    x = x[0] if x else {}
    b = END if end is None else film(end)
    shots.append({"src": clips[n - 1], "n": n, "in": src_in, "start": round(a, 2), "duration": round(b - a, 2),
                  "speed": x.get("speed", 1.0), "move": None, "punch": None, "bump": None, "talk": False, "note": note, "frame": x.get("frame"), "still": x.get("still", True),
                  "expo": expo.get(f"{n}@{src_in}", 0), "lift": None})
    a = b

# The two bursts: when each word swaps, in song time, measured on the music video frame by frame. The words themselves
# are in bursts.json: {"1": {"line": ..., "words": [...]}, "2": {...}}; the last word is the one that holds.
SLOTS = {
    "1": ([64.88, 65.04, 65.20, 65.36, 65.52, 65.72, 65.88, 66.04, 66.20, 66.36, 66.56, 66.72, 66.88, 67.04], 69.33),
    "2": ([84.80, 85.04, 85.24, 85.44, 85.64, 85.84, 86.08, 86.28, 86.48, 86.68, 86.88, 87.12, 87.32, 87.52, 87.72, 87.96, 88.16,
           88.36, 88.56, 88.76, 89.00, 89.20, 89.40, 89.60, 89.80, 90.04, 90.24, 90.44, 90.64, 90.88, 91.04], 95.72),
}
TOP, SIZE = 50, 60  # in the middle of the frame, as in the music video, and small (Gab, Dec 22)
bursts = []
for key, w in json.loads((HERE / "bursts.json").read_text()).items():
    times, off = SLOTS[key]
    *flick, last = w["words"]
    seq = [flick[i % len(flick)] for i in range(len(times) - 1)] + [last]  # the list loops, as it does in the video
    bursts.append({"line": w["line"], "off": film(off), "top": TOP, "size": SIZE,
                   "words": [[round(round((t - T0) * FPS) / FPS, 2), s] for t, s in zip(times, seq)]})

edit = {
    "fps": FPS, "letterbox": False, "grade": "finish-lifted", "textShadow": 0.8,
    "lut": [str(HERE / "grade.cube")],  # grade.py: Gab's Nostalgic, taken down to the TikTok Gab sent
    "still": True,  # prep.py locks every shot off, like a tripod
    "music": {"src": "music/burnout.mp3", "note": "Burnout", "mediaStart": T0, "gain_db": -6.0, "duck_db": -15.0, "fadeOut": 3.0},
    "shots": shots, "text": [], "noText": list(range(1, len(shots) + 1)), "bursts": bursts, "end": {"hold": 0},
}
(HERE / "edit.json").write_text(json.dumps(edit, indent=1, ensure_ascii=False))
import subprocess
short = []
for i, s in enumerate(shots, 1):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(HERE / "footage" / s["src"])], capture_output=True, text=True).stdout)
    if s["in"] + s["duration"] * s["speed"] > d + 0.005:
        short.append(f"shot {i} (clip {s['n']}): needs {s['in'] + s['duration'] * s['speed']:.2f} s of {d:.2f}")
print(f"{len(shots)} shots from {len({s['n'] for s in shots})} clips, {a:.2f} s; bursts at",
      ", ".join(f"{b['words'][0][0]}-{b['off']}" for b in bursts), *short, sep="\n" if short else " ")
