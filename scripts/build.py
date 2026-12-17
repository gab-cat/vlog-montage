#!/usr/bin/env python3
"""Build Gab's vlog montage as a HyperFrames project from one edit file.

  python3 build.py <project_dir> <edit.json> [--no-grade] [--no-check]

Writes index.html and compositions/{story,endtitle,letterbox}.html, makes the freeze
clip for the ending, applies the grade and each shot's lift with
`hyperframes media-treatment`, runs `hyperframes check`, and prints the frame numbers
to look at in the render (both sides of every cut and every text swap).

Everything Gab settled on is built in: still shots (no push-ins), straight cuts,
2.39:1 letterbox, gold EB Garamond phrase pairs left and right that swap on the cut
with no fades and no gaps, a static end title on the held last frame, music as the
only sound with a fade-out, and the olive film grade.

Re-running rewrites those files from the edit file, so fold any change Gab made in
the HyperFrames preview back into edit.json first (`hyperframes history`).
See assets/edit.example.json for the format.
"""
import argparse
import html
import json
import math
import pathlib
import subprocess
import sys

SKILL = pathlib.Path(__file__).resolve().parent.parent
CLI = pathlib.Path.home() / ".claude/skills/hyperframes/scripts/plugin-cli.mjs"
W, H = 1920, 1080
BAR = 138  # 2.39:1 letterbox bar, top and bottom
GOLD = "#f8cb45"  # warm gold; neon yellow looks cheap
FONT = '"EB Garamond", serif'  # bundled with HyperFrames; Gab chose it over Poppins


def num(x):
    return f"{round(float(x), 4):g}"


def esc(s):
    return html.escape(str(s), quote=True)


def die(msg):
    sys.exit(f"build.py: {msg}")


def hf(project, *args):
    return subprocess.run(["node", str(CLI), *args], cwd=project, capture_output=True, text=True)


def probe(path):
    """Display size of a clip (a ±90° rotation tag swaps width and height)."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:stream_side_data=rotation", "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    rot = 0
    for sd in s.get("side_data_list") or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if abs(rot) % 180 == 90:
        w, h = h, w
    return w, h


def pct(origin):
    a, b = origin.replace("%", "").split()
    return float(a) / 100, float(b) / 100


def covers(rect, f):
    """True when the framed video still fills the picture between the bars."""
    left, top, dw, dh = rect
    s, x, y = f["scale"], f["x"], f["y"]
    ox, oy = pct(f["origin"])
    ox, oy = ox * W, oy * H
    L = ox + s * (left - ox) + x
    R = ox + s * (left + dw - ox) + x
    T = oy + s * (top - oy) + y
    B = oy + s * (top + dh - oy) + y
    return L <= 0.5 and R >= W - 0.5 and T <= BAR + 0.5 and B >= H - BAR - 0.5


def make_freeze(project, clip, frame_index, frames, fps, out):
    vf = f"select=eq(n\\,{frame_index}),loop=loop={frames - 1}:size=1:start=0,setpts=N/{fps}/TB"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(project / clip), "-an", "-vf", vf,
         "-frames:v", str(frames), "-r", str(fps), "-c:v", "libx264", "-crf", "15",
         "-preset", "slow", "-g", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
         str(project / out)], check=True)


ROOT_HEAD = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1920, height=1080">
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {
        --ground: #000;
      }
      * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }
      html,
      body {
        margin: 0;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: var(--ground);
      }
      #root {
        position: relative;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
      }
      #ground {
        position: absolute;
        inset: 0;
        background: var(--ground);
      }
      /* Camera wrappers: untimed, framed once by the timeline. Each clip covers the canvas. */
      .cam {
        position: absolute;
        inset: 0;
      }
      .cam > video {
        position: absolute;
        object-fit: cover;
      }
__VIDEO_CSS__
    </style>
  </head>
"""

LETTERBOX = """<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      pointer-events: none;
    }
    #lb-top,
    #lb-bottom {
      position: absolute;
      left: 0;
      width: 1920px;
      height: __BAR__px;
      background: #000;
    }
    #lb-top {
      top: 0;
    }
    #lb-bottom {
      bottom: 0;
    }
  </style>
  <div id="root" data-composition-id="letterbox" data-width="1920" data-height="1080" data-no-timeline>
    <div id="lb-top"></div>
    <div id="lb-bottom"></div>
  </div>
</template>
"""

STORY_CSS = """<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    /* Two columns, one each side of the subject. Every phrase sits in the same grid cell,
       so it stays vertically centred however many lines it wraps to. */
    .col {
      position: absolute;
      top: 0;
      bottom: 0;
      width: 560px;
      display: grid;
      align-items: center;
    }
    #col-left {
      left: 200px;
      justify-items: start;
      text-align: left;
    }
    #col-right {
      right: 200px;
      justify-items: end;
      text-align: right;
    }
    .phrase {
      grid-area: 1 / 1;
      max-width: 560px;
      text-wrap: balance;
      font-family: __FONT__;
      font-weight: 400;
      font-size: 46px;
      line-height: 1.12;
      letter-spacing: 0.005em;
      color: var(--story-yellow, __GOLD__);
      text-shadow: 0 0 18px rgb(0 0 0 / __SHADOW__%), 0 1px 3px rgb(0 0 0 / __SHADOW__%);
      opacity: 0;
    }
__VISIBLE__  </style>
"""

ENDTITLE = """<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      color: __GOLD__;
    }
    /* Centres the title block vertically, on the left, without animating anything. */
    #et-col {
      position: absolute;
      left: 200px;
      top: 0;
      bottom: 0;
      width: 720px;
      display: grid;
      align-items: center;
    }
    #et-block {
      text-shadow: 0 0 18px rgb(0 0 0 / __SHADOW__%), 0 1px 3px rgb(0 0 0 / __SHADOW__%);
    }
    #et-l1,
    #et-l2 {
      display: block;
      font-family: __FONT__;
      font-weight: 400;
      font-size: 84px;
      line-height: 1;
      letter-spacing: 0;
    }
    #et-place,
    #et-date {
      display: block;
      font-family: __FONT__;
      font-weight: 400;
      font-size: 30px;
      line-height: 1.35;
    }
    #et-place {
      margin-top: 30px;
    }
  </style>
  <div
    id="root"
    data-composition-id="endtitle"
    data-width="1920"
    data-height="1080"
    data-composition-variables="__VARS__"
  >
    <div id="et-col">
      <div id="et-block">
__LINES__
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    // No animation: the title is on for its whole clip, from the freeze to the last frame.
    tl.set("#et-block", { opacity: 1 }, 0);
    window.__timelines["endtitle"] = tl;
  </script>
</template>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("project")
    ap.add_argument("edit")
    ap.add_argument("--no-grade", action="store_true")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args()
    project = pathlib.Path(a.project).resolve()
    edit = json.loads(pathlib.Path(a.edit).read_text())
    # text shadow opacity, 0–1; 0.5 was approved. Raise it (0.75) when daytime shots fail the contrast check.
    SHADOW = str(round(float(edit.get("textShadow", 0.5)) * 100))
    fps = int(edit.get("fps", 30))
    warnings = []

    # Shots run back to back from 0: start = end of the previous shot, so there is never a gap.
    shots, t = [], 0.0
    for i, s in enumerate(edit["shots"], 1):
        clip = s["clip"]
        if not (project / clip).exists():
            die(f"shot {i}: {clip} not found in {project}")
        dur = float(s["duration"])
        if abs(dur * 2 - round(dur * 2)) > 1e-6:
            warnings.append(f"shot {i}: {num(dur)} s is off the half-second beat grid")
        f = {"x": float(s.get("x", 0)), "y": float(s.get("y", 0)),
             "scale": float(s.get("scale", 1)), "origin": s.get("origin", "50% 50%")}
        shots.append({"i": i, "clip": clip, "start": t, "dur": dur,
                      "ms": float(s.get("mediaStart", 0)), "f": f,
                      "lift": s.get("lift"), "note": s.get("note", "")})
        t += dur
    body_end = t

    end = edit.get("end") or {}
    hold = float(end.get("hold", 0)) if end else 0.0
    total = body_end + hold

    # Size each clip to cover the canvas, then check its framing never shows an edge.
    sizes, css = {}, []
    for s in shots:
        if s["clip"] not in sizes:
            sizes[s["clip"]] = probe(project / s["clip"])
        w, h = sizes[s["clip"]]
        k = max(W / w, H / h)
        dw, dh = w * k, h * k
        s["rect"] = ((W - dw) / 2, (H - dh) / 2, dw, dh)
        ids = f"#v{s['i']}" + (f", #f{s['i']}" if hold and s is shots[-1] else "")
        css.append(f"      {ids} {{\n        left: {num(s['rect'][0])}px;\n        top: {num(s['rect'][1])}px;\n"
                   f"        width: {num(dw)}px;\n        height: {num(dh)}px;\n      }}")
        if not covers(s["rect"], s["f"]):
            warnings.append(f"shot {s['i']}: framing y={num(s['f']['y'])} scale={num(s['f']['scale'])} "
                            "shows an edge of the clip; raise scale or move y toward 0")
        if h > w:
            warnings.append(f"shot {s['i']}: {s['clip']} is portrait; in a 16:9 film it is a heavy crop")

    # Freeze: the exact frame the last shot ends on, held under the end title.
    freeze = None
    if hold:
        last = shots[-1]
        stem = pathlib.Path(last["clip"]).stem
        freeze = str(pathlib.Path(last["clip"]).with_name(f"{stem}-freeze.mp4"))
        idx = round((last["ms"] + last["dur"]) * fps) - 1
        make_freeze(project, last["clip"], idx, math.ceil(hold * fps) + 5, fps, freeze)

    # Phrase pairs cover whole scenes (one or more shots) and swap on the cut.
    pairs, covered = [], set()
    for n, p in enumerate(edit.get("text", []), 1):
        a_, b_ = p["shots"] if len(p["shots"]) == 2 else (p["shots"][0], p["shots"][0])
        if not (1 <= a_ <= b_ <= len(shots)):
            die(f"text pair {n}: shots {p['shots']} out of range")
        rng = set(range(a_, b_ + 1))
        if rng & covered:
            die(f"text pair {n}: overlaps another pair on shots {sorted(rng & covered)}")
        covered |= rng
        pairs.append({"n": n, "left": p["left"], "right": p["right"],
                      "on": shots[a_ - 1]["start"], "off": shots[b_ - 1]["start"] + shots[b_ - 1]["dur"]})
    pairs.sort(key=lambda p: p["on"])
    for i, p in enumerate(pairs, 1):
        p["n"] = i
    no_text = set(edit.get("noText", []))
    for s in shots:
        if s["i"] not in covered and s["i"] not in no_text:
            warnings.append(f"shot {s['i']} has no phrase; give it one, or list it in noText "
                            "if the scene really has nothing to say")

    # ---- index.html
    o = [ROOT_HEAD.replace("__VIDEO_CSS__", "\n".join(css))]
    o.append(f'  <body>\n    <div id="root" data-composition-id="main" data-start="0" data-duration="{num(total)}" '
             f'data-width="1920" data-height="1080" data-motion-blur="on">\n      <div id="ground"></div>\n')
    for s in shots:
        track = 1 if s["i"] % 2 else 2
        o.append(f"      <!-- {s['i']} · {num(s['start'])}s · {esc(s['note'])} -->\n")
        o.append(f'      <div id="cam{s["i"]}" class="cam" style="z-index: {s["i"]}" data-layout-allow-overflow="">\n')
        o.append(f'        <video id="v{s["i"]}" class="clip" src="{esc(s["clip"])}" data-start="{num(s["start"])}" '
                 f'data-duration="{num(s["dur"])}" data-media-start="{num(s["ms"])}" data-track-index="{track}" '
                 f"muted playsinline></video>\n")
        if freeze and s is shots[-1]:
            o.append(f'        <video id="f{s["i"]}" class="clip" src="{esc(freeze)}" data-start="{num(body_end)}" '
                     f'data-duration="{num(hold)}" data-track-index="{track}" muted playsinline></video>\n')
        o.append("      </div>\n")
    o.append(f'\n      <!-- 2.39:1 letterbox over the whole film -->\n'
             f'      <div id="letterbox" data-composition-id="letterbox" data-composition-src="compositions/letterbox.html" '
             f'data-start="0" data-duration="{num(total)}" data-track-index="3" data-track-kind="graphics" '
             f'data-width="1920" data-height="1080" data-no-timeline="" style="z-index: 50"></div>\n')
    if pairs:
        o.append(f'\n      <!-- Story phrases, left and right -->\n'
                 f'      <div id="story" data-composition-id="story" data-composition-src="compositions/story.html" '
                 f'data-start="0" data-duration="{num(body_end)}" data-track-index="4" data-track-kind="graphics" '
                 f'data-width="1920" data-height="1080" style="z-index: 55"></div>\n')
    if hold and end.get("title"):
        o.append(f'\n      <!-- End title over the freeze -->\n'
                 f'      <div id="endtitle" data-composition-id="endtitle" data-composition-src="compositions/endtitle.html" '
                 f'data-start="{num(body_end)}" data-duration="{num(hold)}" data-track-index="5" data-track-kind="graphics" '
                 f'data-width="1920" data-height="1080" style="z-index: 60"></div>\n')
    m = edit.get("music")
    if m:
        o.append(f'\n      <!-- Music: {esc(m.get("note", ""))}. Starts on its first downbeat, so cuts land on beats. -->\n'
                 f'      <audio id="music" src="{esc(m["src"])}" data-start="0" data-duration="{num(total)}" '
                 f'data-media-start="{num(m.get("mediaStart", 0))}" data-track-index="10" '
                 f'data-volume="{num(m.get("volume", 0.5))}" data-fade-out="{num(m.get("fadeOut", 2.5))}"></audio>\n')
    o.append("    </div>\n    <script>\n      const tl = gsap.timeline({ paused: true });\n"
             "      // Every shot is still: one fixed framing each, no push-ins, drifts or tilts. Cuts are straight.\n"
             "      const frames = {\n")
    for s in shots:
        f = s["f"]
        o.append(f'        "#cam{s["i"]}": {{ x: {num(f["x"])}, y: {num(f["y"])}, scale: {num(f["scale"])}, '
                 f'transformOrigin: "{f["origin"]}" }},\n')
    o.append("      };\n      Object.entries(frames).forEach(([el, f]) => tl.set(el, f, 0));\n"
             '      window.__timelines["main"] = tl;\n    </script>\n  </body>\n</html>\n')
    (project / "index.html").write_text("".join(o))

    # ---- compositions
    comp = project / "compositions"
    comp.mkdir(exist_ok=True)
    (comp / "letterbox.html").write_text(LETTERBOX.replace("__BAR__", str(BAR)))
    if pairs:
        vis = [p for p in pairs if p["on"] == 0]
        visible = "".join(f"    #p{p['n']}l,\n    #p{p['n']}r {{\n      opacity: 1;\n    }}\n" for p in vis)
        vars_ = []
        for p in pairs:
            lab = f"{num(p['on'])}–{num(p['off'])} s"
            vars_ += [{"id": f"p{p['n']}l", "type": "string", "label": f"{lab}, left", "default": p["left"]},
                      {"id": f"p{p['n']}r", "type": "string", "label": f"{lab}, right", "default": p["right"]}]
        s = [STORY_CSS.replace("__FONT__", FONT).replace("__GOLD__", GOLD).replace("__SHADOW__", SHADOW).replace("__VISIBLE__", visible)]
        s.append(f'  <div\n    id="root"\n    data-composition-id="story"\n    data-width="1920"\n    data-height="1080"\n'
                 f'    data-composition-variables="{esc(json.dumps(vars_, ensure_ascii=False))}"\n  >\n')
        for side in ("left", "right"):
            s.append(f'    <div id="col-{side}" class="col">\n')
            for p in pairs:
                k = f"p{p['n']}{side[0]}"
                s.append(f'      <div id="{k}" class="phrase" data-var-text="{k}">{esc(p[side])}</div>\n')
            s.append("    </div>\n")
        rows = "".join(f"      [{p['n']}, {num(p['on'])}, {num(p['off'])}],\n" for p in pairs)
        s.append("  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });\n"
                 "    // Each pair is on for its whole scene and swaps straight to the next one on the cut.\n"
                 "    // No fades, no gaps. [pair, on, off] in film seconds; this scene starts at 0.\n"
                 f"    const pairs = [\n{rows}    ];\n"
                 "    // 1 ms changes that finish exactly on the cut frame. A pair that starts at 0 is visible in CSS.\n"
                 "    pairs.forEach(([n, on, off]) => {\n"
                 "      const pair = [`#p${n}l`, `#p${n}r`];\n"
                 "      if (on > 0) {\n"
                 '        tl.fromTo(pair, { opacity: 0 }, { opacity: 1, duration: 0.001, ease: "none", immediateRender: false }, on - 0.001);\n'
                 "      }\n"
                 '      tl.to(pair, { opacity: 0, duration: 0.001, ease: "none" }, off - 0.001);\n'
                 "    });\n"
                 '    window.__timelines["story"] = tl;\n  </script>\n</template>\n')
        (comp / "story.html").write_text("".join(s))
    if hold and end.get("title"):
        ti = end["title"]
        fields = [("line1", "et-l1", "Title, line 1"), ("line2", "et-l2", "Title, line 2"),
                  ("place", "et-place", "Place"), ("date", "et-date", "Date")]
        vars_, lines = [], []
        for key, el, lab in fields:
            if ti.get(key):
                vars_.append({"id": key, "type": "string", "label": lab, "default": ti[key]})
                lines.append(f'        <span id="{el}" data-var-text="{key}">{esc(ti[key])}</span>')
        (comp / "endtitle.html").write_text(
            ENDTITLE.replace("__FONT__", FONT).replace("__GOLD__", GOLD).replace("__SHADOW__", SHADOW)
            .replace("__VARS__", esc(json.dumps(vars_, ensure_ascii=False))).replace("__LINES__", "\n".join(lines)))

    # ---- grade: the base look on every video, then each shot's lift on top (lifts merge).
    if not a.no_grade:
        # "grade": a short name (olive-film, finish) for assets/grade-<name>.json, a path, or inline JSON.
        grade = edit.get("grade") or "olive-film"
        if isinstance(grade, dict):
            grade = json.dumps(grade)
        elif (SKILL / f"assets/grade-{grade}.json").exists():
            grade = str(SKILL / f"assets/grade-{grade}.json")
        r = hf(project, "media-treatment", "--project", ".", "--file", "index.html", "--selector", "video",
               "--grading", grade, "--apply", "--json")
        if '"ok":true' not in r.stdout.replace(" ", ""):
            die(f"grade failed: {r.stdout[-400:]} {r.stderr[-400:]}")
        for s in shots:
            if s["lift"]:
                sel = f"#v{s['i']}" + (f", #f{s['i']}" if freeze and s is shots[-1] else "")
                r = hf(project, "media-treatment", "--project", ".", "--file", "index.html", "--selector", sel,
                       "--grading", json.dumps({"adjust": s["lift"]}), "--apply", "--json")
                if '"ok":true' not in r.stdout.replace(" ", ""):
                    die(f"lift on shot {s['i']} failed: {r.stdout[-400:]} {r.stderr[-400:]}")

    # ---- report
    print(f"Built {len(shots)} shots, {len(pairs)} phrase pairs, {num(total)} s"
          + (f" ({num(body_end)} s of shots + {num(hold)} s end hold)" if hold else ""))
    for s in shots:
        p = next((p for p in pairs if p["on"] <= s["start"] < p["off"]), None)
        txt = f'"{p["left"]} / {p["right"]}"' if p else "(no text)"
        print(f"  {s['i']:>2}  {num(s['start']):>5}–{num(s['start'] + s['dur']):<5} {s['clip']:<28} {txt}")
    marks = sorted({round(s["start"] * fps) for s in shots[1:]} | {round(p["on"] * fps) for p in pairs if p["on"] > 0}
                   | ({round(body_end * fps)} if hold else set()))
    look = [0] + [x for m_ in marks for x in (m_ - 1, m_)] + [round(total * fps) - 1]
    print("Frames to check in the render (both sides of every cut and text swap):")
    print("  " + ",".join(str(x) for x in look))
    for w_ in warnings:
        print(f"WARNING {w_}")
    if not a.no_check:
        r = hf(project, "check", "--json")
        try:
            c = json.loads(r.stdout)
            print(f"hyperframes check: ok={c.get('ok')}")
            for k, v in c.items():
                if isinstance(v, dict) and v.get("ok") is False:
                    print(f"  {k}: {json.dumps(v)[:600]}")
        except json.JSONDecodeError:
            print("hyperframes check (raw):", r.stdout[-800:], r.stderr[-400:])


if __name__ == "__main__":
    main()
