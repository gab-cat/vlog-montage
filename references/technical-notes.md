# Technical notes

These are what went wrong or took a while on the films so far, and the fix for each.
`build.py` and the `scripts/city` scripts already handle the ones marked (handled).

## Footage

- **Blackmagic Camera app clips:**
  - 1920x1440 (4:3), 30 fps, 10-bit 4:2:2 HEVC.
  - Landscape clips carry a wrong `rotation=-90` tag, so players and Photos show them sideways. Photos lists them as 1440x1920.
  - The one clip shot in portrait needed its tag.
  - `contact_sheet.py` shows both versions, and `upright.py --strip` drops the tag on chosen clips.
  - On ffmpeg 9, `-noautorotate` is ignored. The input option `-display_rotation:v:0 0` is what drops a tag.
- **Decoding:** the headless browser can't decode 10-bit 4:2:2 HEVC. `upright.py` writes 8-bit yuv420p H.264 at CRF 15.
- **Decode with the video hardware:** always put `-hwaccel videotoolbox` before `-i`, also for one frame. A 4K frame takes 0.5 CPU
  seconds instead of 3.9 and comes out the same, bit for bit. ffmpeg goes back to software by itself when it can't.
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
  - **Real files (Dec 19–20, 2026):** 3840x2160, 25 fps, HEVC Main 10, `yuv420p10le`, tagged BT.709 for matrix, transfer
    and primaries even though the picture is D-Log, encoder tag `DJI OsmoPocket4`. No rotation tag on the landscape clips.
    The colour tags say BT.709, but the file's `com.dji.camera.ColorGammaSxS` tag says `D-Log`. `scripts/camera_data.py` prints it.
  - The camera stores shutter, ISO and white balance for every frame in the `djmd` data track. `camera_data.py` reads it in
    under a minute for 236 clips. The field numbers were worked out from these files, so a firmware update may move them.
  - Names are `DJI_YYYYMMDDHHMMSS_NNNN_D.MP4`. The time in the name is when the clip was shot, which orders a day by itself.
  - A day out was 91 to 145 clips and 10 to 14 GB. Copy the card to `~/Movies/Osmo Pocket 4/<dates>/`, verify every file's size,
    and ask before wiping the card.
  - Photos from the camera are JPEGs, already normal colour. In a D-Log film they look different from the clips; Gab
    preferred clips of the same moment over photos when both exist (Dec 20, The Curator).
- **Which day of the week:** check with `cal <month> <year>` before writing "Saturday" or "Sunday" on screen.
  Dec 20, 2026 went out in three drafts as a Saturday; it was a Sunday.

## City cut pipeline (`scripts/city`, Dec 2026)

Each shot is cut straight out of the 4K file, so a whole day doesn't get converted first.
Work folder: `edit.json`, `footage/` (or a symlink to it), `montage/` (from `hf init`), the song in `music/`.

**One heavy job at a time:** `prep.py`, `deflicker.py`, `expo.py`, `still.py --scan`, `upright.py` and `hf render` wait for each other, also
across sessions (`scripts/heavy.py`), and run fewer jobs at once when the Mac is busy or short of memory. A new heavy script should do the same.

**All of it with one command:** `python3 -I $SK/scripts/city/make.py <work>` runs the steps below in order and stops before rendering,
because Gab sees the edit first. `--from mix` starts later, `--expo` adds step 2, `--render draft` or `--render high` renders at the end.
It writes each step's time, CPU seconds and peak memory to `<work>/timings.jsonl`. Look there before guessing what is slow.

1. `cut.py` (yours, per film; start from `assets/cut.city.example.py`) writes `edit.json`: per shot the clip, in-point,
   start, duration, and optionally `speed`, `move`, `punch`, `bump`, `talk`, `duckDb`, `duckEnd`, `talkEnd`, `expo`, `photo`.
2. `expo.py <work>` measures every shot through the LUT and picks an exposure pull for the bright ones (`expo.json`).
3. `prep.py <work> [--only N,N]` renders `sNN.mp4` at 2304x1296 from the originals, LUT and speed baked in, 0.24 s spare
   at the end. It flags a shot shorter than it needs. Run it on the whole film after any change: finished shots are kept in
   `<work>/cache/shots` and only the ones that really changed are made again, also after a reorder. `--force` redoes them.
   Then `deflicker.py <work>` for films with indoor or night shots: 60 Hz lights roll bands through 25 fps clips shot at 1/50.
   It rewrites only shots with a clear pulse. It was tested on 12 Dec 20 shots, not yet in a finished film.
4. `mix.py <work>` writes one soundtrack, `montage/assets/audio/mix.wav`, at −14 LUFS.
   When only the sound changed after a render, `remix.sh <work> <render.mp4> <out.mp4>` puts the new soundtrack on it in seconds.
5. `build_city.py <work>` writes the project, runs `hf check` and lists the frames to check in `check-frames.txt`.
6. Render with `hf render`, then check with `frames.py` on the frames in `check-frames.txt`.

- **Word bursts** (`"bursts"` in `edit.json`, first used Dec 22): one line stays up while the word under it swaps every 4 or 5
  frames, then the last word holds. They're timed to the song, not to shots, so put a cut on the first word and on the last.
  `{"line": "...", "off": 46.28, "words": [[41.88, "..."], [42.04, "..."]]}`, in film seconds; optional `size` (96 px) and `top` (50%).
  When Gab points at a burst in a music video, measure the swaps frame by frame, but the words have to come from Gab.
- **Stills only** (Gab, Dec 22: "really just stills"): run `still.py <work> --scan` first. It lists each clip's longest stretch
  where the camera is still. Put every in-point inside one, set `"move": null`, and set `"still": true` in `edit.json`, so
  `prep.py` locks each shot off like a tripod. It costs 1 to 6% of crop and leaves about 1 px of movement.
  - A pan locks badly even when it's slow: use only its still part, as a short shot. Gab wants those kept, not dropped.
  - Walking forward can't be locked at all. In `prep.py`'s output it shows as fewer than 20 patches agreeing, with CHECK.
- **Matching a reference grade:** read the reference's frames in the browser with a canvas, take each colour channel's spread
  and the colour strength, and bend our footage to the same numbers. This is one `.cube`, so `edit.json` takes it as `"lut"`.
  Give each shot an `expo` offset too (below 0 brightens), so none stands out. Keep the cube fixed when swapping single shots.
- **Quick contact sheets:** `python3 -I $SK/scripts/city/sheet.py <work> <scratch>/sheet --lut <NAME>` shows every clip, six frames
  each. It reads the camera's `.LRF` files, which are 720p copies in the same log with the same frames, and keeps each clip's strip,
  so a second sheet costs almost nothing. Copy the `.LRF` files from the card with the clips; they take a seventh of the space.
- **Dark night footage:** `expo.py` only darkens. To lift a whole film, set `"lutPre"` to a log curve that keeps the blacks, such as
  `curves=all='0/0 0.12/0.125 0.3/0.365 0.55/0.625 0.8/0.84 1/1'` (used with Gab's Nostalgic LUT on Dec 22).
- **Captions hidden from shot 55 on (handled):** shots use their number as z-index and the captions sat at 55, so on a
  77-shot film the later shots covered them. Captions now sit at 500 and the title at 600.
- **Phrases on faces:** check both sides of every cut, not just the middle of each shot. A selfie often starts with the face
  under the text and moves clear a moment later. Fixes, in order: leave that shot out of the pair's range, or start the
  shot slightly later.
- **Exposure offsets** (`expo.py`): the values are keyed by clip and in-point, so run it again after swapping a shot in;
  otherwise the new shot silently gets none. The offset darkens the whole frame, so check flat grey scenes by eye: an
  elevator was given 0.10 and needed 0.03.
- **Working copies use the Mac's encoder chip** (`h264_videotoolbox -q:v 85`), not x264. A second of film takes 2.3 CPU seconds
  instead of 13 and is closer to the graded picture (45.7 dB against 43.5), in files about 1.8 times larger. The film itself is
  still encoded by HyperFrames at the end.
- **Long frame lists:** tiling 114 frames in one ffmpeg `select` failed; about 75 per image works.
- **ffprobe frame counts** can print twice ("47\n\n47"); take the first word.
- **`signalstats`** prints nothing under `-v error`; use `-hide_banner` with `metadata=print`.
- **Frame tiles:** seeking past the end of a short clip fails, so ask for times inside it.

## Song film pipeline (Dec 30, 2026)

This film was made with ffmpeg and small Python and Swift scripts, without HyperFrames, because it has no text. The scripts are
kept with the film on Gab's Mac. What carried it, for the next one:

- **One ungraded master.** Every shot is cut in D-Log, with its own light and warmth added, and kept as a cached file named after its settings.
  The shots are joined without re-encoding, and the look goes on in one pass over the joined film. A change to one shot takes seconds,
  and a new look on the whole film took 47 to 57 s at 1080p.
- **Two looks in one pass:** `lut3d` takes `enable='between(t,a,b)'`, so stills can have their own look. Leave .01 s of room on each side.
- **Whole pictures:** start a clip on a whole picture (`floor(second * 25 + .5)`). Starting half-way between two showed every other picture twice.
- **Slow motion:** Apple's `VTFrameRateConversion` (VideoToolbox, macOS 15.4 or later) makes 8 pictures out of each one, at 4K too. At .375 speed
  the film takes every third of them, which moves evenly. It is far quicker than ffmpeg's `minterpolate`.
- **Speed curves:** work out the time of each picture from a smooth speed curve, then take the nearest interpolated picture.
- **The camera repeats a picture now and then** (3 times in this film). Look for them in the finished film: a difference
  to the next picture under 12% of the shot's middle value. Replace it with one interpolated from its two neighbours.
- **Ticks:** find them by matching the song's own tick sample on every half beat, not by loudness. Ticks under singing still show.
- **Movement:** rank clips by how far the picture shifts per second, to find grand moving shots quickly.

### Brightness

- Measure in lightness (0 to 100), three pictures a shot, on the graded picture. Compare each shot with the baseline shots.
- Lower the exposure in D-Log first. Clouds get their detail back, because log keeps it. .077 of the D-Log range is one stop.
- Lowering a whole shot leaves pale skies and sunlit faces pale and makes people dark. Pull down only the bright parts of the recording instead.
- A much lower ceiling in the look turns skies muddy brown. Small steps are fine (white at .86 or .80 of the range).
- A face or hand that is burnt out in the recording turns yellow when darkened. Use another clip.

### Faces

- **Find:** Apple's Vision finds faces and a person mask in every picture, about 33 pictures a second. Three parts side by side did
  2,818 pictures in 17 s. This ran on a plain conversion half a stop brighter,
  not on the graded picture, so dark faces are easier to find.
- **Measure:** take the middle of the face box, only skin between the 35th and 85th percentile of brightness (no hair, glasses or teeth), in Lab.
  Healthy skin in these films sits at hue 45 to 62 degrees and strength 23 to 36. In the shade the camera gave hue 0 to 30, which is pink,
  and strength about 10, which a cool look turns grey.
- **Correct in D-Log, before the look:** search for the tint that brings the graded skin to hue 50, and the light that brings it to
  about 45 of 100, at most about 1 stop. Aim through the real LUTs, not by theory.
- **Where:** light goes only inside a soft ellipse around the face, times the person mask, smoothed over time. Hair and bright
  spots get less. The tint covers the face fully and the rest of the picture by at most a third.
- **Leave alone:** silhouettes, and a shot with the sun in the lens. Tinting the flare turned the whole picture red.
- **Check:** before and after side by side for every corrected shot, then consecutive pictures of the ones whose light changes most.
  A step in light is often just the head turning.

### Finishing in 4K

- The drafts were 1080p. The final is cut again from the camera's 4K files with the same settings. Keep all sizes in one place, and
  measure the face corrections on the 1080p shots so the final gets exactly the approved ones.
- Grade it in four parts, two at a time, and join them without re-encoding. More at once doesn't fit in 16 GB beside other work.
- **Time:** 31 minutes for 113 s of film on a busy Mac: 24 for cutting the shots, 3 for the faces, 4 for the grade. The 31
  slow-motion shots take the longest, and full memory slowed everything. Tell Gab this before starting, and offer the 1080p version meanwhile.
- **File:** 10-bit HEVC at 42 Mbps came to 574 MB, and Photos took it without trouble.
- **Check:** compare it with the approved draft picture by picture at a small size. Half the pictures differed by less than .7 of 255,
  and the largest differences were the three mended pictures.
- `deliver.sh` doesn't make the picture smaller, so a phone copy of a 4K film needs its own `scale=1280:720`. Send that copy, and
  import the 4K file with `photos_import.js`.

## Music and speech

- **Beats:** `hf audio` can lock on half a beat off, and it did in the last chorus of "What The Hell". When a song's
  sections repeat, line the second one up with the first by the drum onsets (spectral flux) and carry the beat grid over.
- **No sections from `hf audio`:** it returned none for "Immortals". Find the chorus from the loudness envelope instead.
- **Joining two parts of a song:** cut both parts at the same point relative to the chorus hit, and join them with a 30 ms
  equal-power crossfade (`music.segments` in `edit.json`). Then check the level for a few tenths either side of the join.
- **A drop in level right before a chorus** can be in the song itself. Compare with the first chorus before "fixing" it.
- **Timing words:** `swift $SK/scripts/transcribe.swift <16 kHz wav>` prints each word with its start time, on this Mac,
  with no download (macOS 26 and up, the en-US model is installed). Use it to find where a line ends or a lyric starts.
  It mishears singing and speech under loud music, so transcribe the voice alone, or the mix after ducking.
  `SFSpeechRecognizer` needs a privacy prompt and returned nothing.
- **Talk levels:** the voice goes to −15 LUFS and the song drops 15 dB under it. A line that competes with sung lyrics
  needs the full 15 dB, even if it's short: at −10 dB, "thank you, Dr. Wine" was hard to make out over the outro vocals.
- **Leave room before a chorus:** end the talk about 0.2 s before the lyric starts and bring the music back over the talk's
  last syllable (`duckEnd`, `talkEnd`).

## Photos

- The library folder (`~/Pictures/*.photoslibrary`) is locked against direct reads. Use JXA through `osascript -l JavaScript`.
- **Listing:** read item properties in bulk (`items.id()`, `items.date()` and so on). Reading them one item at a time is slow on a big library.
- **Exporting:** export with `usingOriginals: true` to get the camera file.
- **Importing:** `Photos.import([Path(file)], {skipCheckDuplicates: true})` returns the new item. There is no scripted delete, so import finals only.

## HyperFrames

- **GPU:** Chrome already draws the frames on the GPU. `--gpu` only moves the encoding there. Timed on 10 s of the Dec 22 film (M5):
  draft 16 s against 14 s, high 22.5 s against 15.5 s, but the high file came out at less than half the bitrate. Leave it off.
  The slow part of a job is `prep.py` (tracking, grading and slow motion on the CPU), about 30 s a shot.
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
  - In `hf history`, Gab's own edits show as "You" and file writes from scripts show as "Outside". Claude's own
    `media-treatment` steps also show as "You", labelled "hyperframes media-treatment"; those aren't Gab's edits.
- **Render times** for a 26 s film: draft about 30 s and 15 MB; high quality about 35 s and 65 MB.
  A 60 s city cut is about 41 MB as a draft and 150–215 MB at high quality.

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
- **SendUserFile:** paths are relative to the session's working folder. Files over 30 MiB don't reach Gab's phone and show
  only in the desktop app. `deliver.sh` makes the phone copy at about 26 MB for any length (handled).
- **Google Drive:** see `references/private.md` (on Gab's Mac only).
