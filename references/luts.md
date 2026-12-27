# LUTs and D-Log

Gab shoots on a DJI Osmo Pocket 4, in D-Log from December 2026 on, and wants LUTs used (asked Dec 17, 2026, pointing at
github.com/isaacrowntree/color-grade-ai). The library is in `assets/luts/`, 90 LUTs and about 93 MB, gathered that day.
`scripts/luts.py list` prints it.

## How the pieces fit

D-Log footage is flat and grey on purpose. It needs two things, in this order:

1. **A camera LUT** that turns D-Log into normal video (Rec.709). It is specific to the camera and the log curve, so
   use DJI's own one for the Pocket 4. Nothing else in the library does this job for D-Log.
2. **A look**: a creative LUT on top, usually at 50–80% strength. The olive HyperFrames grade is the alternative.

LUTs are baked into the clip copies by `upright.py --lut` (ffmpeg `lut3d`, tetrahedral, in 16-bit RGB before the 8-bit
encode). HyperFrames `media-treatment` has no LUT input, so the HyperFrames grade then runs on top. That grade is
either `olive-film` (the approved look) or `finish` (grain and vignette only, when a LUT sets the colour).
Never grade twice: a LUT look plus the olive grade double the contrast and colour shifts.

## The library

| Folder | What | Input it expects | Source and license |
| --- | --- | --- | --- |
| `camera/dji-osmo-pocket-4` | DJI's D-Log to Rec.709 LUTs for the Pocket 4, V1.0 and V2.0, natural and vivid | Pocket 4 D-Log | DJI download center (HG214 files), free from DJI for use with their cameras |
| `camera/dji-osmo-pocket-3` | DJI's D-Log M to Rec.709 for the Pocket 3 | Pocket 3 D-Log M (not Pocket 4 D-Log) | DJI download center, free from DJI |
| `camera/apple-log2` | Apple Log 2 to Rec.709 (Gab's "Rec 709 Neutral.cube") | iPhone Apple Log 2 only | From Gab's iCloud Downloads/LUTS |
| `looks/gab` | Gab's 10 Resolve LUTs: cinema-teal, day-night, dusty, monochrome, nature, nostalgic, paloma, rift, vivid, warm-fade | **Log** (they convert and grade in one step, most likely made for Apple Log) | Gab's iCloud Downloads/LUTS |
| `looks/slay` | 5 looks: amber, fade, film, neon, portrait | Rec.709 | github.com/slaycamera/luts, CC BY 4.0 (credit "slay, slaycamera.com" if a video using one is posted) |
| `looks/dji` | DJI's 4 seasonal looks for the Pocket 3: spring, summer, autumn, winter pro | Rec.709 | DJI download center ("Pocket 3 Rec.709 to Color Grading LUTs"), free from DJI |
| `looks/color-grade-ai` | 26 correction and look LUTs (warm-shift, golden-warm, film-contrast, black-lift, sat-boost, cinema-dark, studio-film-baked…) | Rec.709 | github.com/isaacrowntree/color-grade-ai, MIT. Its Sony-only `sgamut3_to_cine` was left out |
| `looks/film` | 40 film stocks converted from RawTherapee's HaldCLUT film simulations: Portra 160/400/800, Fuji 400H, Superia, Ektar, Kodachrome, Velvia, Provia, Polaroid, Tri-X, HP5… | Rec.709 | RawTherapee Film Simulation Collection (Pat David, Pavlov Dmitry, Michael Ezra) via github.com/Jack4B/Retro-Film-LUTs tag `luts-v1`, CC BY-SA 4.0, checksums verified |

The license files sit next to each group. Film names only describe the look; there is no link to Kodak, Fuji and so on.

**Which DJI LUT:** V2.0 is DJI's corrected version (firmware v01.03.14.04, Sept 2026). Use `dlog-to-rec709-v2` by
default. The vivid one has more saturation and fights the muted olive taste; use it only for a punchy video.

**Gab's own looks are log LUTs.** Measured on a grey ramp they add 1.4–2.2× contrast and 1.7–2.4× saturation, like DJI's
converter. Rec.709 looks stay near 1.0×. So:
- on D-Log footage, use one *instead of* the DJI LUT (`--lut looks/gab/dusty`). They come out about a stop dark on Pocket 4
  footage, because they were built for a different log curve. Two worked on real footage in December 2026:
  - **Vivid** (Dec 20, Gab's pick): a small lift before the LUT, `"lutPre": "curves=all='0/0.06 1/1'"` in `edit.json`.
  - **Cinema teal at 90%** (Dec 19, Gab's pick): no lift. It is a little darker than Vivid with its lift.
  - Overexposed daylight shots come out milky through any log LUT. `scripts/city/expo.py` picks a pull for each one; the
    values belong to one LUT, so run it again after changing the LUT;
- never put one after the DJI LUT or on normal footage. It crushes blacks and oversaturates.

## Commands

```bash
python3 -I $SK/scripts/luts.py check <work>/footage            # per clip: camera, transfer, flat/grey hint
python3 -I $SK/scripts/luts.py sheet <clip> <out.png> --camera camera/dji-osmo-pocket-4/dlog-to-rec709-v2 \
    --looks looks/slay,looks/film/kodak-portra-400@0.7,looks/gab   # one frame through each look, 5 across
python3 -I $SK/scripts/upright.py <work>/footage <work>/montage/assets/clips --strip-all \
    --lut camera/dji-osmo-pocket-4/dlog-to-rec709-v2 looks/film/kodak-portra-400@0.7 --lut-only DJI_
```

- `@0.7` blends any LUT at 70% (`luts.py mix` writes such a copy). A whole group takes it too: `--looks looks/film@0.6`.
- `--lut-only DJI_` applies the LUTs only to matching files, for shoots that mix D-Log and phone clips.
- Gab's own looks go on the D-Log clip directly, so leave `--camera` out of the sheet when comparing them.
- The sheet prints the tile order. Tile 1 is the camera LUT alone (or no LUT). ffmpeg here has no drawtext, so
  tiles carry no labels; quote the numbers.
- `luts.py hald2cube <hald.png> <out.cube>` converts more RawTherapee film stocks. The full set (260 HaldCLUT PNGs,
  378 MB) is at the same repo and tag; only 40 were taken.

## The LUT picker (Gab chooses)

`scripts/lut_picker/` is a local page for when Gab wants to choose the look rather than get a sheet. It plays a short
cut of the footage live through any camera LUT and any look, with a strength slider, a before/after divider, a 2.39:1
letterbox toggle, search, thumbnails of every look, and arrow keys to step through them. Gab's log LUTs automatically
skip the camera LUT. The preview uses the GPU's trilinear interpolation; the bake uses tetrahedral, so it's close but
not bit-identical.

1. Cut 10 s of a typical clip to 8-bit H.264, still in log, with no LUT:
   `ffmpeg -ss <t> -i <clip> -t 10 -an -c:v libx264 -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart <work>/lut-test/clip/<name>.mp4`
2. Add a `.claude/launch.json` entry in the session folder: `runtimeExecutable` `python3`, `runtimeArgs`
   `["-I", "<SK>/scripts/lut_picker/serve.py", "<clip>", "--camera", "<camera LUT id>", "--port", "8765"]`, `port` 8765.
   Use absolute paths. Then open it with `preview_start` by name.
3. When Gab clicks "Use this look", the server writes `lut-choice.json` next to the clip folder. It holds
   `upright_lut_args` (paste after `upright.py <src> <dst>`) and `edit_grade` for `edit.json`.
4. Stop the server with `preview_stop` when done.

The first test (Dec 17, 2026) used Gordon Laing's Pocket 3 D-Log M sample from vimeo.com/885589033 ("Feel free to
download for personal use"). Vimeo blocks scripted downloads, so it came through the page's Download button in the
browser pane and landed in `~/Downloads`. DJI publishes no sample footage.

## Choosing a look for a D-Log video

Gab likes to choose the look: for the Dec 2026 city cuts Gab used the LUT picker both times. Offer it first, with every
LUT in `looks/gab`, and read `lut-choice.json` before the first prep and again before each render (on Dec 19 a draft
went out in the wrong look because nobody had). To choose without Gab:

1. Run `luts.py check`, then the contact sheet. D-Log looks washed out and grey. Gab saying "D-Log" settles it. HLG/HDR
   files (transfer `arib-std-b67`) are not log: no D-Log LUT.
2. Make one sheet on a typical shot with the DJI V2 LUT and about 10 candidates near Gab's taste (matte, muted greens,
   warm highlights, lifted blacks): `film/kodak-portra-400@0.7`, `film/kodak-portra-160@0.7`, `film/fuji-400h@0.7`,
   `film/fuji-160c@0.7`, `slay/fade@0.8`, `slay/film@0.6`, `color-grade-ai/golden-warm@0.6`, plus `gab/dusty` and
   `gab/warm-fade` with no camera LUT.
3. Pick one for the whole video and use `"grade": "finish"` in `edit.json`. Per-shot `lift` still works on top.
   If no LUT beats it, keep the DJI LUT alone plus the default olive grade.
4. Send the sheet with the first draft, say which number was used, and that Gab can name another. Don't stop to ask.

## Tests run on Dec 17, 2026

- An identity LUT through `upright.py`: average Y, U and V matched the no-LUT copy within 0.01 of a code value, so the
  matrix handling causes no colour shift (PSNR 44 dB, encoder noise).
- `hald2cube` against ffmpeg's own `haldclut` filter on the same film: 46 dB PSNR.
- A simulated D-Log clip (a festival clip pushed through the inverse of DJI's curve, 10-bit ProRes): `check` called
  it flat and grey, the DJI V2 LUT brought it back to 36.5 dB PSNR of the original, and every look rendered sensibly.
- A two-shot project with LUT-baked clips and `"grade": "finish"` built and passed `hf check`, apart from the gold
  end title failing contrast over a bright daytime frame (see technical-notes.md).
- The first real Pocket 4 D-Log shoots were Dec 19 and 20, 2026: 145 and 91 clips. The colour tags say BT.709 even though
  they're log; `scripts/camera_data.py` reads the camera's own tag, which says `D-Log`.
