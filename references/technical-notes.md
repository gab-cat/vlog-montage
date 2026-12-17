# Technical notes

These are what went wrong or took a while on the first film, and the fix for each.
`build.py` already handles the ones marked (handled).

## Footage

- **Blackmagic Camera app clips:**
  - 1920x1440 (4:3), 30 fps, 10-bit 4:2:2 HEVC.
  - Landscape clips carry a wrong `rotation=-90` tag, so players and Photos show them sideways. Photos lists them as 1440x1920.
  - The one clip shot in portrait needed its tag.
  - `contact_sheet.py` shows both versions, and `upright.py --strip` drops the tag on chosen clips.
  - On ffmpeg 9, `-noautorotate` is ignored. The input option `-display_rotation:v:0 0` is what drops a tag.
- **Decoding:** the headless browser can't decode 10-bit 4:2:2 HEVC. `upright.py` writes 8-bit yuv420p H.264 at CRF 15.
- **4:3 in a 16:9 canvas (handled):**
  - The clip covers the canvas at 1920x1440 with top −180 px, so 180 px is spare above and below.
  - The 2.39:1 bars are 138 px each, which leaves 804 px visible.
  - At scale 1, `y` can move about ±180 px before an edge shows. A larger scale gives more room.
  - `build.py` checks every framing and warns.
- **Portrait clips** in a 16:9 film are a heavy crop. Pick the window carefully, or leave the clip out.
- **LUTs (D-Log, looks):** HyperFrames can't apply a .cube, so `upright.py --lut` bakes LUTs into the clip copies with ffmpeg 9's `lut3d` (tetrahedral).
  - The order matters: the YUV to RGB conversion uses the clip's own matrix (BT.709 when untagged) into 16-bit RGB, then the LUTs, then the BT.709 conversion to 8-bit 4:2:0. The output is tagged BT.709.
  - Applying a LUT to an already 8-bit copy, or letting ffmpeg guess the matrix, shifts colour and bands log footage.
  - LUT paths go through symlinks with plain names, because ffmpeg's filter parser breaks on spaces and `:` in paths, and working folders often have spaces.
  - `luts.py` needs numpy (installed). Run the scripts with `python3 -I`, since they read downloaded LUT files.
  - The details are in `references/luts.md`.
- **Osmo Pocket 4:** single-lens, 10-bit D-Log (no D-Log 2, which is the dual-lens 4P). Since firmware v01.03.14.04 (Sept 2026) D-Log also works in slow motion up to 4K/240.
  - An "HDR 10-bit" colour mode also exists. That is HLG, not log: no D-Log LUT on it.
  - No real Pocket 4 file had been seen by Dec 17, 2026. Check `luts.py check` and `ffprobe` on the first one and record its tags, rotation and colour tags here.

## Photos

- The library folder (`~/Pictures/*.photoslibrary`) is locked against direct reads. Use JXA through `osascript -l JavaScript`.
- **Listing:** read item properties in bulk (`items.id()`, `items.date()` and so on). Reading them one item at a time is slow on a big library.
- **Exporting:** export with `usingOriginals: true` to get the camera file.
- **Importing:** `Photos.import([Path(file)], {skipCheckDuplicates: true})` returns the new item. There is no scripted delete, so import finals only.

## HyperFrames

- **CLI:** version 0.10.46 at the time. Run it as `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs` (`$SK/scripts/hf`).
- **Grading:** grading goes through `hf media-treatment --project . --file index.html --selector <css> --grading <json or file> --apply --json`, never CSS filters.
  - A partial grade such as `{"adjust":{"exposure":0.1}}` merges into the existing grade. That is how the lifts work (handled).
  - `--clear` returned `ok:false`. Applying the full grade again replaces every value.
- **Choosing a look:** `hf grade-compare --for ref.png --grades grades.json --out sheet.png --json` renders candidate grades on a frame. Read `hf grade-compare --help` for the grades file shape.
- **Renderer bugs:**
  - An animated `--hf-color-grading-blur` combined with motion blur gave black frames.
  - Grading on an `<img>` renders black. A freeze frame must be a looped video (handled: `-freeze.mp4`, all-intra, with 5 spare frames).
  - Animated exposure variables don't show in renders.
- **Text contrast:** `hf check` fails the gold text when it sits over a bright background (2.5:1 on a daytime frame). `"textShadow": 0.8` in `edit.json` fixed it; the night festival film passed at the default 0.5.
- **Text swaps (handled):** each pair turns on and off with a 1 ms tween that ends exactly on the cut frame. A pair that starts at 0 s is visible in CSS.
  - Check swaps on a render with `frames.py`, not on snapshots.
  - An undo in the preview reverted a file once, which looked like a timing bug.
- **Lint:** a timed `<div>` with children triggers `nested_structure_needs_subcomposition`. Move it into `compositions/` and mount it with `data-composition-src`.
- **Snapshots:** `hf snapshot --at 1,2.5 --json` writes PNGs to `.hyperframes/artifacts/snapshots/<id>/frame-NN-at-Xs.png`.
- **Preview and history:**
  - `hf preview --background` starts the Studio preview; `--status` and `--stop` manage it.
  - In `hf history`, Gab's own edits show as "You" and file writes from scripts show as "Outside".
- **Render times** for a 26 s film: draft about 30 s and 15 MB; high quality about 35 s and 65 MB.

## Sound

- **Loudness:** the "360" master measured −7.7 LUFS with a +3 dBTP true peak. At `data-volume` 0.5 the film measured −14.4 LUFS integrated and −5 dBTP peak, so no normalising pass was needed. `deliver.sh` prints the reading.
- **Music file:** use the file Gab has. Copy it into `assets/music/`, since the render only serves files inside the project.

## Shell (Gab's Mac)

- **zsh:** the shell is zsh.
  - `$var:l` is read as a lowercase modifier, so write `${var}` before a colon.
  - Unquoted variables don't word-split, so use `while read` or `bash -c` for loops over lists.
- **`ls`:** `ls` is `eza` and rejects BSD flags; use `command ls -t`.
- **Tools:** use `rg`, `fd`, `sd` and `jq` (Gab's global rules), not grep, find or `sed -i`.
- **ffmpeg filters:** ffmpeg filter graphs with commas inside `eq()` break in zsh one-liners. The Python helpers avoid the quoting.
- **SendUserFile:** paths are relative to the session's working folder. Files over 30 MiB don't reach Gab's phone.
