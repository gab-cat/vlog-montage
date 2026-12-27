"""City cut, step 0: the cut as a list, turned into edit.json. Copy this into the work folder as cut.py and rewrite S.
This is the approved Dec 19, 2026 film (77 shots from 76 clips, 59.9 s), kept as the example of pacing and order.
Each shot: (clip number in footage/ sorted by name, source in-point in seconds, length in beats, extras).
Extras: note (required, unique, used to place text), move [from, to], punch [[at_s, scale]], bump, speed, talk,
duckDb, duckEnd, talkEnd (film seconds, see mix.py), lift. expo.json (from expo.py) adds the exposure fix per shot.
Beats come from `hf audio <song> --only bpm,beats,... --json > song-immortals.json`. Cuts land one frame before each beat.
Check a beat you can hear (here the chorus) with an assert, because the tracker can be half a beat off."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
FPS = 25
clips = sorted(p.name for p in (HERE / "footage").glob("*.MP4"))
it = json.loads((HERE / "song-immortals.json").read_text())["items"][0]
beats = [b if isinstance(b, (int, float)) else b.get("t") for b in (it["beats"] if isinstance(it["beats"], list) else it["beats"]["times"])]
B = [0.0] + beats
CHORUS = 81
assert abs(B[CHORUS] - 45.495) < 0.02, B[CHORUS]
expo = json.loads((HERE / "expo.json").read_text()) if (HERE / "expo.json").exists() else {}


def at(k):
    """Film time of beat k, one frame early (except 0), snapped to the frame grid."""
    return 0.0 if k == 0 else (round(B[k] * FPS) - 1) / FPS


S = [
    # Pickup and intro: Saturday afternoon on España
    (1, 1.0, 1, {"note": "walking España, wires and towers", "move": [1.0, 1.05]}),
    (4, 0.0, 2, {"note": "878 España"}),
    (6, 0.6, 2, {"note": "España Boulevard, bikes"}),
    (3, 1.0, 1, {"note": "street, tall buildings"}),
    (2, 0.3, 1, {"note": "walking behind a friend"}),
    (5, 0.6, 2, {"note": "shopfronts"}),
    # Verse: jeepney, the walk to the mall, then talk (music ducks)
    (9, 1.2, 2, {"note": "jeepney selfie"}),
    (8, 0.3, 2, {"note": "jeepney mirror, mall building"}),
    (7, 1.0, 1, {"note": "jeepney mirror"}),
    (11, 1.2, 1, {"note": "jeepney mirror, billboards"}),
    (10, 1.0, 1, {"note": "crowd and old buildings"}),
    (13, 0.8, 2, {"note": "skyline from the bridge", "move": [1.0, 1.05]}),
    (14, 0.6, 1, {"note": "skyline, mirror"}),
    (16, 1.5, 1, {"note": "plaza path, trees"}),
    (19, 0.3, 1, {"note": "big acacia"}),
    (18, 2.0, 1, {"note": "Christmas tree behind the trees"}),
    (17, 0.3, 1, {"note": "Christmas tree over traffic"}),
    (20, 0.1, 1, {"note": "crossing to the mall"}),
    (37, 10.9, 5, {"note": "mall selfie, talking", "talk": True}),
    # The mall at Christmas
    (22, 0.6, 2, {"note": "Christmas atrium", "bump": 1.08, "move": [1.0, 1.06]}),
    (25, 2.0, 1, {"note": "SM Store"}),
    (24, 1.0, 1, {"note": "escalator up"}),
    (27, 0.2, 2, {"note": "escalator over the Christmas tree"}),
    (28, 0.3, 1, {"note": "atrium ceiling, Christmas stars"}),
    (30, 0.02, 2, {"note": "the giant Christmas bear", "speed": 0.8, "punch": [[0.555, 1.15]]}),
    (31, 0.3, 1, {"note": "burger menu boards"}),
    (33, 0.6, 1, {"note": "cinema lobby"}),
    (35, 1.0, 1, {"note": "ticket queue"}),
    (34, 0.3, 1, {"note": "peace sign selfie"}),
    (23, 1.0, 1, {"note": "selfie at the mall"}),
    # Train and the footbridge at sunset
    (39, 1.0, 1, {"note": "station stairs"}),
    (41, 13.0, 1, {"note": "station platform"}),
    (42, 6.0, 2, {"note": "train pulling in"}),
    (42, 12.0, 1, {"note": "train, red ads"}),
    (43, 1.5, 2, {"note": "footbridge at dusk", "move": [1.0, 1.05]}),
    (44, 0.3, 1, {"note": "traffic below at dusk"}),
    (45, 0.5, 1, {"note": "footbridge arches"}),
    (47, 0.2, 1, {"note": "looking out over the traffic"}),
    (46, 0.1, 1, {"note": "footbridge palms at night"}),
    # Bus to MOA as the lights come on
    (55, 3.0, 1, {"note": "bus selfie"}),
    (51, 0.5, 1, {"note": "covered walkway, palms"}),
    (53, 1.0, 2, {"note": "low angle, evening sky"}),
    (54, 0.6, 2, {"note": "bus window, night traffic", "move": [1.0, 1.06]}),
    (56, 0.8, 1, {"note": "walking under the lights"}),
    (52, 0.3, 1, {"note": "footbridge, red sign"}),
    (57, 2.0, 1, {"note": "selfie at MOA"}),
    # MOA crowds, dinner at Chili's
    (59, 0.3, 1, {"note": "MOA inside, plants"}),
    (62, 6.0, 1, {"note": "MOA crowd"}),
    (65, 2.4, 1, {"note": "escalator down, crowd"}),
    (67, 0.1, 1, {"note": "MOA crowd, wide"}),
    (68, 0.1, 1, {"note": "Chili's"}),
    (71, 0.1, 1, {"note": "Chili's terrace lights"}),
    (72, 0.3, 1, {"note": "dinner crowd under the lights"}),
    (78, 0.8, 1, {"note": "ribs and fries"}),
    (79, 6.0, 1, {"note": "lava cake"}),
    # Pre-chorus: gadgets, books, bowling
    (82, 0.0, 1, {"note": "ROG store"}),
    (89, 0.8, 1, {"note": "bookstore"}),
    (92, 0.3, 1, {"note": "bookstore aisle"}),
    (98, 1.2, 1, {"note": "Game Park"}),
    (100, 35.0, 1, {"note": "Bowling neon"}),
    (104, 0.5, 1, {"note": "bowling run-up"}),
    (105, 3.0, 1, {"note": "bowling, the throw"}),
    (103, 2.0, 1, {"note": "bowling lanes"}),
    (110, 7.6, 1, {"note": "results screen"}),
    # Chorus: MOA by night, the bay, the taxi home
    (58, 1.5, 2, {"note": "MOA lit up red, the chorus", "bump": 1.12, "move": [1.0, 1.06]}),
    (124, 0.2, 1, {"note": "red pillars, crowd"}),
    (125, 0.2, 1, {"note": "palms by the bay"}),
    (127, 0.2, 1, {"note": "the MOA globe at night"}),
    (121, 0.3, 1, {"note": "SM sign, Christmas facade"}),
    (120, 4.2, 1, {"note": "Christmas arch"}),
    (131, 9.5, 1, {"note": "the MOA Eye"}),
    (130, 8.5, 1, {"note": "Conrad"}),
    (133, 0.5, 1, {"note": "taxi, red light"}),
    (134, 3.5, 1, {"note": "taxi dashboard, traffic"}),
    (142, 15.2, 4, {"note": "walk home selfie, talking", "talk": True}),
    (143, 1.0, 1, {"note": "elevator, G to 9"}),
    (145, 9.3, 2, {"note": "opening the door", "lift": {"exposure": 0.2, "shadows": 0.3}}),
]
END = 59.9

shots, k = [], 0
for n, src_in, nb, x in S:
    a, b = at(k), at(k + nb)
    k += nb
    shots.append({"src": clips[n - 1], "n": n, "in": src_in, "start": round(a, 2), "duration": round(b - a, 2),
                  "beats": nb, "speed": x.get("speed", 1.0), "move": x.get("move"), "punch": x.get("punch"),
                  "bump": x.get("bump"), "talk": bool(x.get("talk")), "note": x["note"],
                  "expo": expo.get(f"{n}@{src_in}", 0), "lift": x.get("lift"),
                  "duckDb": x.get("duckDb"), "duckEnd": x.get("duckEnd"), "talkEnd": x.get("talkEnd")})
    if "chorus" in x["note"]:
        assert k - nb == CHORUS, (k - nb, CHORUS)
for i in range(1, len(shots)):
    assert abs(shots[i]["start"] - (shots[i - 1]["start"] + shots[i - 1]["duration"])) < 1e-6, i

idx = {s["note"]: i for i, s in enumerate(shots, 1)}
span = lambda a, b: [idx[a], idx[b]]
body = shots[-1]["start"] + shots[-1]["duration"]
edit = {
    "fps": FPS,
    "letterbox": False,
    "lut": ["looks/gab/cinema-teal@0.9"],
    "music": {"src": "music/immortals.mp3", "note": "Fall Out Boy, Immortals", "mediaStart": 0.0,
              "gain_db": -6.0, "duck_db": -15.0, "fadeOut": 2.5},
    "shots": shots,
    "text": [
        {"shots": span("walking España, wires and towers", "shopfronts"), "left": "Saturday afternoon", "right": "around España"},
        {"shots": span("jeepney mirror, mall building", "crossing to the mall"), "left": "Jeepney ride", "right": "to the mall"},
        {"shots": span("Christmas atrium", "peace sign selfie"), "left": "The mall", "right": "went full Christmas"},
        {"shots": span("station stairs", "footbridge palms at night"), "left": "Then the train", "right": "into the sunset"},
        {"shots": span("covered walkway, palms", "selfie at MOA"), "left": "Bus to MOA", "right": "as the lights came on"},
        {"shots": span("MOA inside, plants", "MOA crowd, wide"), "left": "MOA, along with", "right": "half of Manila"},
        {"shots": span("Chili's", "lava cake"), "left": "Dinner at Chili's,", "right": "lava cake included"},
        {"shots": span("ROG store", "results screen"), "left": "Some shopping,", "right": "then bowling"},
        {"shots": span("MOA lit up red, the chorus", "taxi dashboard, traffic"), "left": "MOA by night,", "right": "then a taxi home"},
    ],
    "noText": [idx[x] for x in ("jeepney selfie", "mall selfie, talking", "selfie at the mall", "bus selfie",
                                "walk home selfie, talking", "elevator, G to 9", "opening the door")],
    "end": {"hold": round(END - body, 2), "titleTop": 96,
            "title": {"line1": "Saturday", "line2": "in the city", "place": "Metro Manila", "date": "Dec 19, 2026"}},
}
(HERE / "edit.json").write_text(json.dumps(edit, indent=1, ensure_ascii=False))
print(f"{len(shots)} shots from {len({s['n'] for s in shots})} clips, {k} beats, body {body:.2f} s, "
      f"total {body + edit['end']['hold']:.2f} s, chorus at {shots[idx['MOA lit up red, the chorus'] - 1]['start']:.2f} s")
