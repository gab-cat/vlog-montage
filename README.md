# vlog-montage

A Claude Code skill that turns raw clips into a vlog cut to a song, in four styles:
- a chill 20–30 s vlog: still shots, an olive film grade, a 2.39:1 letterbox;
- a dynamic 60 s city cut: fast cuts on the beat, a LUT look, full frame, and the song ducked when people talk to camera;
- a slow nostalgic film: locked stills, a dark golden grade, word bursts;
- a song film: a whole day cut to most of a song, with no text, slow motion on key moments and stills on the ticks.

The first two use gold serif story phrases left and right that swap on the cut, and end on a static title.
The first three are built with HyperFrames. The song film is made with ffmpeg. All are saved back to Apple Photos.

`SKILL.md` is the skill itself. It holds the style rules, the working agreements and the 11-step pipeline.
`references/` has the history behind each rule, technical gotchas and the LUT guide.

## Install

```bash
git clone git@github.com:gab-cat/vlog-montage.git ~/.claude/skills/vlog-montage
bash ~/.claude/skills/vlog-montage/scripts/get_luts.sh
```

`get_luts.sh` downloads DJI's LUTs from DJI. DJI offers them free but doesn't grant redistribution, so they aren't in the repo.
The script fetches the Osmo Pocket 4 D-Log, Pocket 3 D-Log M and Pocket 3 seasonal looks.
Put your own log LUTs in `assets/luts/looks/gab/`.

It needs macOS, ffmpeg, Python 3 with numpy, Node and the HyperFrames skill. If `python3` turns out to be Apple's, which has no numpy,
the scripts switch to one that has it (`scripts/findpython.py`). A new script that needs numpy should import that first.

## What's inside

- `scripts/build.py` writes the HyperFrames project from an `edit.json`; see `assets/edit.example.json`.
- `scripts/upright.py` fixes rotation and converts to H.264. With `--lut` it bakes LUTs in with ffmpeg, D-Log conversion first.
- `scripts/luts.py` checks footage for log, makes look comparison sheets, blends LUT strength and converts HaldCLUTs.
- `scripts/lut_picker/` is a local page that previews a clip live through any camera LUT and look (WebGL). It saves the pick for the next build.
- `scripts/city/` builds the city cut: exposure per shot, shots cut from 4K with the LUT baked in, the ducked soundtrack,
  and the project. `assets/cut.city.example.py` is the cut list to start from.
- `scripts/camera_data.py` lists what the Pocket 4 recorded per clip: colour mode, shutter, ISO, white balance.
- `scripts/city/cutcheck.py` checks a cut's rhythm, and `scripts/city/deflicker.py` removes the pulse of 60 Hz lights.
- `references/cinematic-guide.md` is the editing and filming guide, with sources.
- `scripts/transcribe.swift` times spoken words and lyrics on the Mac, with nothing to download (macOS 26 or later).
- The other scripts list, export and import with Photos (JXA), and handle beats, frames and delivery.

## Working on it

- Branch, change, then run `bash tests/smoke.sh`. It makes two short 4K clips and runs the city cut's steps on them.
- The scripts find the rest of the skill next to themselves, so a branch in its own `git worktree` can be tested without
  touching the installed copy in `~/.claude/skills`.
- `scripts/city/make.py <work>` runs a whole edit and logs what each step cost in `<work>/timings.jsonl`.
- The repo is public. Footage, finished edits, Gab's own LUTs and account notes stay out of it (see `.gitignore`).

## LUTs and licences

| Folder | Source | Licence |
| --- | --- | --- |
| `assets/luts/looks/film` | RawTherapee Film Simulation Collection (Pat David, Pavlov Dmitry, Michael Ezra), converted from HaldCLUT | CC BY-SA 4.0 |
| `assets/luts/looks/slay` | [slaycamera/luts](https://github.com/slaycamera/luts) | CC BY 4.0 |
| `assets/luts/looks/color-grade-ai` | [isaacrowntree/color-grade-ai](https://github.com/isaacrowntree/color-grade-ai) | MIT |
| `assets/luts/camera/*`, `assets/luts/looks/dji` | DJI, fetched by `get_luts.sh` | DJI's terms, not included |

Each included folder carries its licence file. `assets/luts/CREDITS.md` has the details.
Film names only describe the look; there is no link to the film makers.
