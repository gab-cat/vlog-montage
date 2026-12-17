# vlog-montage

A Claude Code skill that turns raw clips into a chill 20–30 s vlog montage cut to a song.
It uses still shots and straight cuts on the beat, with gold serif story phrases left and right that swap on the cut.
The grade is an olive film look or a LUT look, under a 2.39:1 letterbox, ending on a static title.
The film is built with HyperFrames and saved back to Apple Photos.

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

It needs macOS, ffmpeg, Python 3 with numpy, Node and the HyperFrames skill.

## What's inside

- `scripts/build.py` writes the HyperFrames project from an `edit.json`; see `assets/edit.example.json`.
- `scripts/upright.py` fixes rotation and converts to H.264. With `--lut` it bakes LUTs in with ffmpeg, D-Log conversion first.
- `scripts/luts.py` checks footage for log, makes look comparison sheets, blends LUT strength and converts HaldCLUTs.
- `scripts/lut_picker/` is a local page that previews a clip live through any camera LUT and look (WebGL). It saves the pick for the next build.
- The other scripts list, export and import with Photos (JXA), and handle beats, frames and delivery.

## LUTs and licences

| Folder | Source | Licence |
| --- | --- | --- |
| `assets/luts/looks/film` | RawTherapee Film Simulation Collection (Pat David, Pavlov Dmitry, Michael Ezra), converted from HaldCLUT | CC BY-SA 4.0 |
| `assets/luts/looks/slay` | [slaycamera/luts](https://github.com/slaycamera/luts) | CC BY 4.0 |
| `assets/luts/looks/color-grade-ai` | [isaacrowntree/color-grade-ai](https://github.com/isaacrowntree/color-grade-ai) | MIT |
| `assets/luts/camera/*`, `assets/luts/looks/dji` | DJI, fetched by `get_luts.sh` | DJI's terms, not included |

Each included folder carries its licence file. `assets/luts/CREDITS.md` has the details.
Film names only describe the look; there is no link to the film makers.
