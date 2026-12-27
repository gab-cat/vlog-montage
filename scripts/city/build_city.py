"""City cut, step 4: build the HyperFrames project (<work>/montage), reusing the skill's build.py templates.
  python3 -I build_city.py <work> [--no-check]
Differences from build.py (Gab's brief for the Dec 2026 city videos: dynamic, no letterbox, talk with ducked music):
- shots are pre-cut segments (prep.py), LUT and speed baked in, so every mediaStart is 0;
- no letterbox; the root carries data-fps;
- per-shot motion: move (slow push or pull), punch (a cut-in on a beat), bump (a zoom that settles on the cut);
- the soundtrack is one pre-mixed file (mix.py), so the video elements stay muted;
- "bursts": word bursts timed to the song instead of to shots. One line stays up while the word under it swaps:
  {"line": ..., "off": s, "words": [[on_s, word], ...], "size": 96, "top": 50}. Film seconds; the last word holds to "off".
- no "title" in "end" means no end title."""
import html, importlib.util, json, math, pathlib, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
HERE = pathlib.Path(args[0]).resolve()  # the work folder: edit.json, footage/, montage/
SK = pathlib.Path(__file__).resolve().parents[2]  # this checkout, so a branch can be tested on its own
spec = importlib.util.spec_from_file_location("build", SK / "scripts/build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.BAR = 0
num, esc = B.num, B.esc
W, H = B.W, B.H

project = HERE / "montage"
edit = json.loads((HERE / "edit.json").read_text())
fps = int(edit["fps"])
SHADOW = str(round(float(edit.get("textShadow", 0.8)) * 100))
warnings = []

shots = []
for i, s in enumerate(edit["shots"], 1):
    clip = f"assets/shots/s{i:02d}.mp4"
    if not (project / clip).exists():
        sys.exit(f"shot {i}: {clip} missing, run prep.py")
    shots.append({"i": i, "clip": clip, "start": float(s["start"]), "dur": float(s["duration"]),
                  "f": {"x": 0.0, "y": 0.0, "scale": 1.0, "origin": "50% 50%"},
                  "move": s.get("move"), "punch": s.get("punch"), "bump": s.get("bump"), "note": s["note"]})
body_end = shots[-1]["start"] + shots[-1]["dur"]
end = edit.get("end") or {}
hold = float(end.get("hold", 0))
total = body_end + hold

css = []
for s in shots:
    w, h = B.probe(project / s["clip"])
    k = max(W / w, H / h)
    dw, dh = w * k, h * k
    ids = f"#v{s['i']}" + (f", #f{s['i']}" if hold and s is shots[-1] else "")
    css.append(f"      {ids} {{\n        left: {num((W - dw) / 2)}px;\n        top: {num((H - dh) / 2)}px;\n"
               f"        width: {num(dw)}px;\n        height: {num(dh)}px;\n      }}")
    lo = min([1.0] + (s["move"] or []) + [p[1] for p in (s["punch"] or [])])
    if lo < 1.0:
        warnings.append(f"shot {s['i']}: a scale below 1 shows the clip's edge")

freeze = None
if hold:
    last = shots[-1]
    freeze = "assets/shots/freeze.mp4"
    B.make_freeze(project, last["clip"], round(last["dur"] * fps) - 1, math.ceil(hold * fps) + 5, fps, freeze)

pairs, covered = [], set()
for p in edit.get("text", []):
    a_, b_ = p["shots"] if len(p["shots"]) == 2 else (p["shots"][0], p["shots"][0])
    rng = set(range(a_, b_ + 1))
    if rng & covered:
        sys.exit(f"text {p}: overlaps")
    covered |= rng
    pairs.append({"left": p["left"], "right": p["right"], "on": shots[a_ - 1]["start"],
                  "off": shots[b_ - 1]["start"] + shots[b_ - 1]["dur"]})
pairs.sort(key=lambda p: p["on"])
for n, p in enumerate(pairs, 1):
    p["n"] = n
for s in shots:
    if s["i"] not in covered and s["i"] not in set(edit.get("noText", [])):
        warnings.append(f"shot {s['i']} has no phrase")

BURST_CSS = """<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    /* A fixed line with one word under it, centred. The words share a grid cell, so a swap never moves the line. */
    .burst {
      position: absolute;
      left: 0;
      right: 0;
      display: grid;
      justify-items: center;
      transform: translateY(-50%);
      font-family: __FONT__;
      font-weight: 400;
      line-height: 1.08;
      letter-spacing: 0.005em;
      text-align: center;
      white-space: nowrap;
      color: var(--story-yellow, __GOLD__);
      text-shadow: 0 0 18px rgb(0 0 0 / __SHADOW__%), 0 1px 3px rgb(0 0 0 / __SHADOW__%);
    }
    .line,
    .word {
      opacity: 0;
    }
    .word {
      grid-area: 2 / 1;
    }
  </style>
"""
bursts = edit.get("bursts") or []
for n, b in enumerate(bursts, 1):
    ons = [w[0] for w in b["words"]] + [b["off"]]
    if any(y - x < 1 / fps - 1e-6 for x, y in zip(ons, ons[1:])):
        sys.exit(f"burst {n}: word times must rise by at least a frame")
    if b["off"] > total + 1e-6:
        sys.exit(f"burst {n}: ends after the film")

# ---- index.html
o = [B.ROOT_HEAD.replace("__VIDEO_CSS__", "\n".join(css))]
o.append(f'  <body>\n    <div id="root" data-composition-id="main" data-start="0" data-duration="{num(total)}" '
         f'data-width="1920" data-height="1080" data-fps="{fps}" data-motion-blur="on">\n      <div id="ground"></div>\n')
for s in shots:
    track = 1 if s["i"] % 2 else 2
    o.append(f"      <!-- {s['i']} · {num(s['start'])}s · {esc(s['note'])} -->\n")
    o.append(f'      <div id="cam{s["i"]}" class="cam" style="z-index: {s["i"]}" data-layout-allow-overflow="">\n')
    o.append(f'        <video id="v{s["i"]}" class="clip" src="{esc(s["clip"])}" data-start="{num(s["start"])}" '
             f'data-duration="{num(s["dur"])}" data-media-start="0" data-track-index="{track}" muted playsinline></video>\n')
    if freeze and s is shots[-1]:
        o.append(f'        <video id="f{s["i"]}" class="clip" src="{esc(freeze)}" data-start="{num(body_end)}" '
                 f'data-duration="{num(hold)}" data-track-index="{track}" muted playsinline></video>\n')
    o.append("      </div>\n")
if pairs:
    o.append(f'\n      <!-- Story phrases, left and right -->\n'
             f'      <div id="story" data-composition-id="story" data-composition-src="compositions/story.html" '
             f'data-start="0" data-duration="{num(body_end)}" data-track-index="4" data-track-kind="graphics" '
             f'data-width="1920" data-height="1080" style="z-index: 500"></div>\n')
if bursts:
    o.append(f'\n      <!-- Word bursts, timed to the song -->\n'
             f'      <div id="bursts" data-composition-id="bursts" data-composition-src="compositions/bursts.html" '
             f'data-start="0" data-duration="{num(total)}" data-track-index="6" data-track-kind="graphics" '
             f'data-width="1920" data-height="1080" style="z-index: 550"></div>\n')
title_at = float(end.get("titleAt", body_end))
if hold and end.get("title"):
    o.append(f'\n      <!-- End title: on from {num(title_at)} s to the last frame -->\n'
             f'      <div id="endtitle" data-composition-id="endtitle" data-composition-src="compositions/endtitle.html" '
             f'data-start="{num(title_at)}" data-duration="{num(total - title_at)}" data-track-index="5" data-track-kind="graphics" '
             f'data-width="1920" data-height="1080" style="z-index: 600"></div>\n')
song_from = edit["music"]["segments"][0][0] if edit["music"].get("segments") else edit["music"]["mediaStart"]
o.append(f'\n      <!-- Soundtrack: {esc(edit["music"].get("note", "the song"))} from {song_from} s, ducked under the talk, '
         f'with the talk mixed in (mix.py) -->\n'
         f'      <audio id="music" src="assets/audio/mix.wav" data-start="0" data-duration="{num(total)}" '
         f'data-track-index="10" data-volume="1"></audio>\n')
o.append("    </div>\n    <script>\n      const tl = gsap.timeline({ paused: true });\n")
o.append("      // Each shot is framed at 0, then moves only inside its own time on screen.\n")
for s in shots:
    sel, a, d = f"#cam{s['i']}", s["start"], s["dur"]
    mv, bump = s["move"], s["bump"]
    base = mv[0] if mv else 1.0
    o.append(f'      tl.set("{sel}", {{ scale: {num(base)}, transformOrigin: "50% 50%" }}, 0);\n')
    if bump and mv:
        o.append(f'      tl.fromTo("{sel}", {{ scale: {num(bump)} }}, {{ scale: {num(mv[1])}, duration: {num(d)}, '
                 f'ease: "expo.out", immediateRender: false }}, {num(a)});\n')
    elif bump:
        o.append(f'      tl.fromTo("{sel}", {{ scale: {num(bump)} }}, {{ scale: 1, duration: 0.45, '
                 f'ease: "expo.out", immediateRender: false }}, {num(a)});\n')
    elif mv:
        o.append(f'      tl.fromTo("{sel}", {{ scale: {num(mv[0])} }}, {{ scale: {num(mv[1])}, duration: {num(d)}, '
                 f'ease: "none", immediateRender: false }}, {num(a)});\n')
    for at, sc in (s["punch"] or []):
        o.append(f'      tl.set("{sel}", {{ scale: {num(sc)} }}, {num(a + at)});\n')
o.append('      window.__timelines["main"] = tl;\n    </script>\n  </body>\n</html>\n')
(project / "index.html").write_text("".join(o))

# ---- compositions (the skill's own story and end title)
comp = project / "compositions"
comp.mkdir(exist_ok=True)
(comp / "letterbox.html").unlink(missing_ok=True)
vis = [p for p in pairs if p["on"] == 0]
visible = "".join(f"    #p{p['n']}l,\n    #p{p['n']}r {{\n      opacity: 1;\n    }}\n" for p in vis)
vars_ = []
for p in pairs:
    lab = f"{num(p['on'])}–{num(p['off'])} s"
    vars_ += [{"id": f"p{p['n']}l", "type": "string", "label": f"{lab}, left", "default": p["left"]},
              {"id": f"p{p['n']}r", "type": "string", "label": f"{lab}, right", "default": p["right"]}]
st = [B.STORY_CSS.replace("__FONT__", B.FONT).replace("__GOLD__", B.GOLD).replace("__SHADOW__", SHADOW).replace("__VISIBLE__", visible)]
st.append(f'  <div\n    id="root"\n    data-composition-id="story"\n    data-width="1920"\n    data-height="1080"\n'
          f'    data-composition-variables="{esc(json.dumps(vars_, ensure_ascii=False))}"\n  >\n')
for side in ("left", "right"):
    st.append(f'    <div id="col-{side}" class="col">\n')
    for p in pairs:
        k = f"p{p['n']}{side[0]}"
        st.append(f'      <div id="{k}" class="phrase" data-var-text="{k}">{esc(p[side])}</div>\n')
    st.append("    </div>\n")
rows = "".join(f"      [{p['n']}, {num(p['on'])}, {num(p['off'])}],\n" for p in pairs)
st.append("  </div>\n  <script>\n    const tl = gsap.timeline({ paused: true });\n"
          f"    const pairs = [\n{rows}    ];\n"
          "    pairs.forEach(([n, on, off]) => {\n"
          "      const pair = [`#p${n}l`, `#p${n}r`];\n"
          "      if (on > 0) {\n"
          '        tl.fromTo(pair, { opacity: 0 }, { opacity: 1, duration: 0.001, ease: "none", immediateRender: false }, on - 0.001);\n'
          "      }\n"
          '      tl.to(pair, { opacity: 0, duration: 0.001, ease: "none" }, off - 0.001);\n'
          "    });\n"
          '    window.__timelines["story"] = tl;\n  </script>\n</template>\n')
(comp / "story.html").write_text("".join(st))
if end.get("title"):
    ti = end["title"]
    fields = [("line1", "et-l1", "Title, line 1"), ("line2", "et-l2", "Title, line 2"), ("place", "et-place", "Place"),
              ("date", "et-date", "Date")]
    vs, lines = [], []
    for key, el, lab in fields:
        if ti.get(key):
            vs.append({"id": key, "type": "string", "label": lab, "default": ti[key]})
            lines.append(f'        <span id="{el}" data-var-text="{key}">{esc(ti[key])}</span>')
    (comp / "endtitle.html").write_text(
        B.ENDTITLE.replace("__FONT__", B.FONT).replace("__GOLD__", B.GOLD).replace("__SHADOW__", SHADOW)
        .replace("__VARS__", esc(json.dumps(vs, ensure_ascii=False))).replace("__LINES__", "\n".join(lines))
        .replace("align-items: center;", f"align-items: start;\n      padding-top: {int(end['titleTop'])}px;" if end.get("titleTop") else "align-items: center;", 1))
if bursts:
    vs, body, rows = [], [], []
    for n, b in enumerate(bursts, 1):
        vs.append({"id": f"b{n}", "type": "string", "label": f"{num(b['words'][0][0])}–{num(b['off'])} s, line", "default": b["line"]})
        body.append(f'    <div id="burst{n}" class="burst" style="top: {num(float(b.get("top", 50)))}%; font-size: {num(float(b.get("size", 96)))}px">\n'
                    f'      <div id="b{n}" class="line" data-var-text="b{n}">{esc(b["line"])}</div>\n')
        for k, (on, word) in enumerate(b["words"], 1):
            off = b["words"][k][0] if k < len(b["words"]) else b["off"]
            vs.append({"id": f"b{n}w{k}", "type": "string", "label": f"{num(on)}–{num(off)} s", "default": word})
            body.append(f'      <div id="b{n}w{k}" class="word" data-var-text="b{n}w{k}">{esc(word)}</div>\n')
            rows.append(f'      ["#b{n}w{k}", {num(on)}, {num(off)}],\n')
        rows.append(f'      ["#b{n}", {num(b["words"][0][0])}, {num(b["off"])}],\n')
        body.append("    </div>\n")
    (comp / "bursts.html").write_text(
        BURST_CSS.replace("__FONT__", B.FONT).replace("__GOLD__", B.GOLD).replace("__SHADOW__", SHADOW)
        + f'  <div\n    id="root"\n    data-composition-id="bursts"\n    data-width="1920"\n    data-height="1080"\n'
          f'    data-composition-variables="{esc(json.dumps(vs, ensure_ascii=False))}"\n  >\n' + "".join(body) + "  </div>\n"
        "  <script>\n    const tl = gsap.timeline({ paused: true });\n    // Straight swaps, no fades: each word is on for its own frames.\n"
        f"    const words = [\n{''.join(rows)}    ];\n"
        "    words.forEach(([el, on, off]) => {\n"
        "      tl.set(el, { opacity: 1 }, Math.max(0, on - 0.001));\n"
        "      tl.set(el, { opacity: 0 }, off - 0.001);\n    });\n"
        '    window.__timelines["bursts"] = tl;\n  </script>\n</template>\n')
else:
    (comp / "bursts.html").unlink(missing_ok=True)

# ---- grade: the LUT sets the colour, so only grain and vignette here
grade = edit.get("grade", "finish")
gfile = SK / f"assets/grade-{grade}.json"
r = B.hf(project, "media-treatment", "--project", ".", "--file", "index.html", "--selector", "video",
         "--grading", str(gfile), "--apply", "--json")
if '"ok":true' not in r.stdout.replace(" ", ""):
    sys.exit(f"grade failed: {r.stdout[-400:]} {r.stderr[-400:]}")
for s_ed, s in zip(edit["shots"], shots):
    if s_ed.get("lift"):
        sel = f"#v{s['i']}" + (f", #f{s['i']}" if freeze and s is shots[-1] else "")
        r = B.hf(project, "media-treatment", "--project", ".", "--file", "index.html", "--selector", sel,
                 "--grading", json.dumps({"adjust": s_ed["lift"]}), "--apply", "--json")
        if '"ok":true' not in r.stdout.replace(" ", ""):
            sys.exit(f"lift on shot {s['i']} failed: {r.stdout[-400:]}")

print(f"Built {len(shots)} shots, {len(pairs)} phrase pairs, {len(bursts)} bursts, {num(total)} s ({num(body_end)} s + {num(hold)} s hold)")
marks = sorted({round(s["start"] * fps) for s in shots[1:]} | {round(p["on"] * fps) for p in pairs if p["on"] > 0}
               | {round(x * fps) for b in bursts for x in (b["words"][0][0], b["words"][-1][0], b["off"]) if 0 < x < total}
               | ({round(body_end * fps)} if hold else set()))
look = [0] + [x for m_ in marks for x in (m_ - 1, m_)] + [round(total * fps) - 1]
(HERE / "check-frames.txt").write_text(",".join(str(x) for x in look))
print(f"Frames to check: {len(look)} written to check-frames.txt")
for w_ in warnings:
    print("WARNING", w_)
if "--no-check" not in sys.argv:
    r = B.hf(project, "check", "--json")
    try:
        c = json.loads(r.stdout)
        print(f"hyperframes check: ok={c.get('ok')}")
        for k, v in c.items():
            if isinstance(v, dict) and v.get("ok") is False:
                print(f"  {k}: {json.dumps(v)[:900]}")
        ok = bool(c.get("ok"))
    except json.JSONDecodeError:
        print("hyperframes check (raw):", r.stdout[-1200:], r.stderr[-400:])
        ok = False
    if not ok:
        sys.exit("the project didn't pass the check, so don't render it yet")
