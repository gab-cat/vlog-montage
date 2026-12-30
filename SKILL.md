---
name: vlog-montage
description: Turns Gab's raw clips into a finished vlog cut to a song, in one of Gab's settled styles: a chill 20–30 s vlog (still shots, letterbox, olive grade), a dynamic 60 s city cut (cuts on the beat, a LUT look, the song ducked when people talk), a slow nostalgic film (locked stills, dark golden grade, word bursts), or a song film (a day cut to most of a song, no text, slow motion on key moments, stills on the ticks). The first two have gold serif story phrases and a static end title. Covers everything from finding the clips in Photos or on the camera to saving the final back to Photos. Also handles D-Log footage from Gab's DJI Osmo Pocket 4 and LUTs. Use it whenever Gab shares or mentions videos or clips (attached videos or frames, "they're in my Photos", an Osmo or a folder of footage) and wants something made from them, such as a montage, vlog, edit, cinematic cut, reel, recap, highlight video, "something to post", "cut this to music" or "make this look good", even if Gab doesn't say montage or name a style.
---

# Vlog montage, Gab's way

Gab's goal is to hand over clips and get the finished video back without directing the edit.
Everything below was settled over the videos of December 2026. Each rule is something Gab asked for or rejected,
so apply it without asking again. Before planning a cut, read the history for the style you're making:
- `references/festival-of-lights.md`: the chill vlog, round by round in Gab's own words, plus how Gab gives notes.
- `references/city-vlogs-dec-2026.md`: the two dynamic city days (Dec 19 and 20), round by round, and what to do
  differently from the start.
- `references/nostalgic-night-dec-2026.md`: the slow, dark night film (Dec 22), round by round.
- `references/road-trip-dec-2026.md`: the song film (Dec 30), round by round: pacing toward a chorus, stills on the ticks,
  the brightness baseline and correcting faces.
- `references/cinematic-guide.md`: what published guides and Gab's own footage say about rhythm, joining shots, sound and
  colour, plus the filming tips for Gab. Read Part 1 before writing a city cut.
- `references/technical-notes.md`: the gotchas, including the city cut pipeline, timing music and speech, renderer bugs,
  loudness, zsh and Photos.
- `references/luts.md`: D-Log and the LUT library, what each LUT expects, how to pick a look, and the tests behind it.

## Which cut

- **City cut:** when Gab says dynamic, cool, city or 60 seconds, names part of a song, or films a whole day out.
  The Dec 19 and 20 videos are this.
- **Chill vlog:** when Gab says chill or vlog, or for one short event.
- **Nostalgic film:** when Gab says nostalgic, golden lights or reminiscing. Slow locked stills of 3 to 4 s, a dark warm grade,
  no story phrases, no end title. Use the city cut pipeline and read `references/nostalgic-night-dec-2026.md` first.
- **Song film:** when Gab names a long part of a song (a verse through the 2nd chorus) or a theme for the day. See "The song film" below.
- If the brief doesn't say, make the city cut and say so in the first update, so Gab can switch.

## The chill vlog

The vibe is chill, like Gab vlogging a day out. When a choice is unclear, take the simpler option.
Every round of notes removed an effect; none asked for one.

- **Length:** 20–30 s. 26 s worked: 22 s of shots plus a 4 s end hold.
- **Sound:** Gab's own song is the only audio, and the clips are muted.
  - No sound effects (whooshes, hits, risers).
  - The music starts on its first downbeat and sits at about −14 LUFS. `data-volume` 0.5 did that for a loud pop master.
  - The music fades out over the last 2.5 s.
- **Cuts:** straight cuts on the beat.
  - Shots are 1.5–2.5 s (3–5 beats at 120 BPM).
  - Put the strongest reveal on the song's drop.
  - No transitions of any kind: no whips, zoom-throughs, flashes, dips to black, light leaks or crossfades.
- **Camera:** every shot is still, with one fixed framing each.
  - A slight crop (scale 1.02–1.07) and a vertical offset place the subject between the letterbox bars.
  - No push-ins, drifts, tilts, punch-ins or Ken Burns, and no zoom at the end.
- **Look:** the olive film grade in `assets/grade-olive-film.json`:
  - matte, lifted blacks and soft highlights;
  - greens pulled toward a muted olive;
  - cool shadows and warm highlights, plus light grain and a vignette.
  - Each shot gets a small exposure and shadow lift if it is dark or backlit.
  - 2.39:1 letterbox.
- **D-Log and LUTs:** from December 2026 Gab shoots on a DJI Osmo Pocket 4 in D-Log and wants LUTs used.
  - D-Log clips always get DJI's conversion LUT first (`camera/dji-osmo-pocket-4/dlog-to-rec709-v2`), baked in by `upright.py --lut`.
  - Then a LUT look from `assets/luts/looks`, usually at 50–80% strength, with `"grade": "finish"` (grain and vignette only). Lean toward the olive taste: matte, muted greens, warm highlights.
  - If no LUT beats it, the conversion LUT plus the olive grade is the safe default.
  - Never stack a LUT look and the olive grade. Gab's own LUTs (`looks/gab`) are log LUTs: they replace the DJI LUT, never follow it.
- **Story text:** two phrases on screen at once.
  - The first half of a sentence sits on the left and the second half on the right, both centred vertically.
  - Type: EB Garamond Regular, 46 px, warm gold `#f8cb45`, with a soft dark shadow.
  - Each pair stays up for its whole scene (one shot, or several shots of the same thing). It swaps straight to the next pair on the cut, with no gap between pairs.
  - No fades, blur, slides, stagger or typing effects.
  - Every scene gets a pair. Leave a shot without text only when it really has nothing to say.
- **Phrase voice:** casual first person, like Gab telling a friend about the day.
  - Short, and specific to what's on screen. The last pair can land a small joke.
  - Sentence case, no hype, no em dashes.
  - What worked: "Saturday at / Ayala Triangle Gardens", "The whole park / went full Harry Potter", "An owl / on duty", "Then the real star / showed up", "Head of Slytherin, / obviously".
- **End:** the last shot's final frame holds for about 4 s under a static title on the left.
  - The event name is 84 px, on two lines. The place and date are 30 px. Same serif and gold as the phrases.
  - The title appears at the freeze and stays to the last frame.
  - No zoom, slide, dark scrim or fade to black. Only the music fades.
- **Names:** get the event and venue right. If a sign or banner shows them, confirm with a web search.

Gab rejected these for the chill vlog:
- busy cinematic transitions and sound effects;
- Poppins and other sans fonts;
- text near the bottom, and one line alternating sides;
- larger text;
- text fades;
- the zoom and slide at the end;
- slow push-ins;
- gaps between phrase pairs.

## The city cut

Same as the chill vlog, except:

- **Length:** exactly 60 s when Gab says 60. Use a lot of the footage: about 75 shots from different clips, mostly 1–2 beats each,
  with talk and big landmarks longer. Gab called 56 shots "a bit low".
- **Rhythm:** vary the shot length. No more than about 8 same-length shots in a row, one shot held 4–8 beats in each section,
  and cuts that get shorter into the drop. Change shot size and keep the direction of movement across cuts.
  `scripts/city/cutcheck.py <work>/edit.json` flags the misses. This comes from research, not from a note by Gab.
- **Song:** Gab names the song and where it starts, and may want two parts joined (for example 0:31–0:44, then the last chorus).
  Join them just before a chorus hit, and put a strong shot on every drop.
- **Motion:** small moves inside a shot are fine here: a slow push or pull (1.0 to 1.07), a punch-in on a beat (to 1.15–1.2),
  and a zoom that settles on a drop (from 1.08–1.12). Still no transitions, no sound effects.
- **Frame:** full 16:9, no letterbox. The end title sits at the top (`titleTop` 96), clear of faces.
- **Talking to camera:** those shots keep their own sound, and the song drops 15 dB under them.
  - The talk ends about 0.2 s before the next sung line, and the music is back at full by then. Gab wants the lyric heard.
  - Pick the line that matters. If the last clip has one ("thank you, Dr. Wine"), start on that line, let it finish, then
    freeze for about 1.2 s. The title comes on with that last shot. Without a line, hold the usual 4 s or so.
- **Look:** Gab picks the LUT. Open the picker with all of Gab's own LUTs (`looks/gab`) and read `lut-choice.json` before the
  first prep and before every render. Run `expo.py` for that LUT so no shot stands out. Gab notices when one does.
- **Story:** the day in order, with its real places, and clips rather than photos of the same moment.
- **Faces:** keep selfies and close-ups outside the phrase pairs. A pair covers every shot in its range.

## The song film

Settled on the Dec 30, 2026 road trip. The people and the colour carry it. Read `references/road-trip-dec-2026.md` first.

- **Made of:** colour, straight cuts and slow motion only. No text, title, overlay, border, glow or motion graphic unless Gab asks.
- **Theme first:** name a world for the film, with real references, then the colour follows. Show three looks on Gab's own shots.
- **Pace:** build toward each chorus in story order at real speed. Save the two or three best shots for the chorus.
- **Slow motion:** on key moments only, as a speed curve that eases in. Never speed people up. Never freeze a clip.
- **Stills:** only on the ticking run before a chorus, one per tick, from one clip step by step. Plain cuts, no effect.
- **Colour:** vivid, thick blacks, natural skin, one look on every shot.
- **Brightness:** ask which shots set the baseline, name them back by time, bring every other shot to that level, and measure.
- **Faces:** check skin in every shot before the first draft, and correct dark, grey or pink faces shot by shot.
- **Clips:** use many, and leave out empty ones.

## Working with Gab

- Call Gab "Gab". Give short progress updates in plain words.
- Show Gab the edit before rendering it, and keep Gab in the loop the whole way (Gab, Dec 22, 2026: "let me see the draft before
  rendering, always keep me in the loop of the progress").
  - After each build, send a sheet of key frames with SendUserFile (it reaches the phone) and open the live preview with
    `hf preview --background --open`, in Gab's own browser. The app's browser pane blocks the preview's player and stays blank.
    Say what changed, then render when Gab is happy with it.
  - During long steps, show something at each stage (a grade sheet, the new framings), not only a line of text.
- Send every render with SendUserFile the moment it exists, before checking it, captioned "Not checked yet" (Gab, Dec 29, 2026).
  Then check it and report what the check found. Gab watches on a phone.
  - Draft renders are about 15 MB.
  - Finals are 65–215 MB, and files over 30 MB don't reach the phone, so send the phone copy (`deliver.sh` keeps it under 30 MB).
- Decide the edit yourself: clip choice, order, phrases, framing and grade. Write the phrases, and offer once to swap in Gab's own words.
- The choices that are Gab's are the song and, for D-Log footage, the LUT (see `references/luts.md`).
  - If Gab didn't name a song, use Charli xcx "360" (`~/Downloads/Charli xcx - 360.mp3`) for a chill vlog, or the last city song,
    Fall Out Boy "Immortals", for a city cut. Say so in your first update, so Gab can name another.
  - Never download music.
  - Say once that a commercial song can get the post muted or claimed on Instagram, TikTok or YouTube, and that adding the song in the app avoids that.
- Gab can edit in the HyperFrames preview. `build.py` rewrites the project files, so before each rebuild run `hf history --limit 10 --json`.
  - Fold Gab's changes (the "You" entries) into `edit.json`.
  - An undo in the preview once reverted a file mid-session. If a file changes under you, check the history before redoing work.
- Don't run the HyperFrames usage beacon (`hyperframes events`). It was skipped and Gab didn't object.
- Don't use paid generation (ElevenLabs, Higgsfield, HeyGen) without asking.
- When is it done? The full-quality file is in Photos and the phone copy is sent. When Gab says to clean up, move the working files to the Trash (see step 11).

## Pipeline

**City cut:** do steps 1–4 below (skip `upright.py`; the camera's files are used as they are), then follow "City cut pipeline" in
`references/technical-notes.md`: `cut.py` from `assets/cut.city.example.py`, then `expo.py`, `prep.py`, `mix.py` and `build_city.py`
in `scripts/city`. Steps 7–11 apply to both cuts.
Start with `python3 -I $SK/scripts/camera_data.py <work>/footage`: it lists each clip's colour mode, shutter, ISO and white balance.
Run `cutcheck.py` after `cut.py`, and `deflicker.py` after `prep.py` when the film has indoor or night shots.

Set `SK=~/.claude/skills/vlog-montage`; the scripts are in `$SK/scripts`.
`$SK/scripts/hf` runs the HyperFrames CLI; run it from the project folder.
Work in one folder for the job, called `<work>` below. The session's scratch folder is fine.
Put the project in `<work>/montage` and the exported originals in `<work>/footage`.
`build.py` already follows the HyperFrames render contract. Load the `hyperframes` skill before changing anything `build.py` doesn't write.

1. **Find the clips.**
   - Videos attached in chat often arrive as still frames. Use them to learn which clips there are and how many, then take the real videos from Photos.
   - `osascript -l JavaScript $SK/scripts/photos_list.js 30` lists videos from the last 30 days, oldest first. Find the burst that matches by time and count.
   - `osascript -l JavaScript $SK/scripts/photos_export.js <work>/footage <id> <id> ...` exports the originals. macOS may ask Gab once to allow it.
   - If Gab gives files or a folder instead, use those.
2. **Straighten and convert.**
   - Run `python3 $SK/scripts/contact_sheet.py <work>/footage <scratch>/sheet` and look at both sheets it writes.
   - Then run `python3 $SK/scripts/upright.py <work>/footage <work>/montage/assets/clips --strip <clips upright only in the raw sheet>`. `--strip-all --keep <name>` also works.
   - This also converts the 10-bit HEVC originals to H.264 that the renderer can decode.
   - **D-Log footage** (Osmo Pocket 4 files are named `DJI_…`): run `python3 -I $SK/scripts/luts.py check <work>/footage`. It flags flat, grey clips; log looks washed out on the contact sheet, and Gab saying "D-Log" settles it.
   - Make a look sheet on one typical shot: `python3 -I $SK/scripts/luts.py sheet <clip> <scratch>/looks.png --camera camera/dji-osmo-pocket-4/dlog-to-rec709-v2 --looks <about 10 candidates>`. `references/luts.md` lists good candidates for Gab's taste. Read the image and pick one look for the whole video.
   - When Gab wants to choose the look, open the LUT picker: a page in the browser pane that plays a 10 s cut through any camera LUT and look, with strength, compare and thumbnails. "Use this look" saves `lut-choice.json` with the `upright.py --lut` arguments to use. How to start it is in `references/luts.md`.
   - Add the LUTs to the `upright.py` call, in order: `--lut camera/dji-osmo-pocket-4/dlog-to-rec709-v2 looks/film/kodak-portra-400@0.7`. Add `--lut-only DJI_` when phone clips are mixed in. Then set `"grade": "finish"` in `edit.json`.
   - Say which look you used in the first update, and send the look sheet with the first draft, so Gab can name another number.
3. **Watch the footage.** For each clip, run `python3 $SK/scripts/frames.py <clip> <out.png> 0,15,30,45,...` (one frame every 0.5 s) and read the image.
   - Note the best steady 1.5–2.5 s window in each clip and what it shows.
   - Drop shaky, weak or near-duplicate clips. Going from 14 clips to 11 shots was right.
4. **Map the song.**
   - Find the file with `mdfind` or `fd` in `~/Downloads` and `~/Music`, and copy it to `assets/music/`.
   - Run `hf audio assets/music/<file> --only bpm,beats,downbeats,sections,loudness,envelope --hop-ms 250 --json > <work>/song.json`.
   - Then run `python3 $SK/scripts/beats.py <work>/song.json --film 30`. It prints the music's `mediaStart`, the beat grid in film time and the drop.
5. **Write `<work>/edit.json`.** Copy `assets/edit.example.json`; it is the approved film and documents every field.
   - **Order:** tell a small story: arrival, the place, the highlights, then the payoff (a person, an animal, a moment) to end on.
   - **Durations:** multiples of the beat (0.5 s at 120 BPM), mostly 1.5–2.5 s. Put the cut to the best shot on the drop.
   - **`mediaStart`:** the start of each clip's best window. The last shot's final frame becomes the freeze, so end it on a good frame.
   - **Text:** one phrase pair per scene, plus the end title with event, place and date.
   - **Framing:** set `y`, `scale` and `origin` to place each subject.
   - **`lift`:** add one for each dark or backlit shot.
   - **`grade`:** leave it out for the olive grade. Use `"finish"` when the clips carry a LUT look.
6. **Build.**
   - Once, in `<work>`, run `hf init montage --skip-skills --skill=hyperframes`.
   - Then run `python3 $SK/scripts/build.py <work>/montage <work>/edit.json`. It writes the root and scene files, makes the freeze clip, applies the grade and lifts, runs `hf check`, and prints the frames to inspect.
   - Fix every warning it prints: a framing that shows a clip edge, a shot without text, a duration off the beat grid.
   - On bright daytime shots, `hf check` can fail the gold text's contrast. Set `"textShadow": 0.8` in `edit.json` (0.5 is the approved default); that passed on a bright daytime frame. Keep the gold.
7. **Look.**
   - Run `hf snapshot --at <the middle of each shot> --json`, tile the frames with `tile.py`, and read the image.
   - Fix subjects cut off by the bars, or text over a face, in `edit.json`, then rebuild.
8. **Draft.**
   - Run `hf render --quality draft -o <work>/drafts/draftN.mp4 --quiet`.
   - Run `frames.py` on the frames `build.py` printed. Check that each pair shows on both sides of every swap with no blank frame, and that the title is on the freeze.
   - Check the render, not snapshots: only the render is ground truth.
   - Send the draft.
9. **Notes.** Apply each of Gab's notes literally and everywhere it fits. For example, "remove the push-ins on the other shots too" meant no camera motion anywhere. Update `edit.json`, rebuild, render and send.
10. **Final.**
    - Run `hf render --quality high -o <work>/final.mp4 --quiet`.
    - Then run `bash $SK/scripts/deliver.sh <work>/final.mp4 <work> <slug> --photos`. It writes the full-quality copy and the phone copy, prints loudness (expect about −14 LUFS and peaks below −1 dBTP), and imports the full-quality file into Photos.
    - A film made with ffmpeg alone, without HyperFrames, can be finished in 4K from the camera's files. See "Finishing in 4K" in
      `references/technical-notes.md`.
    - Leave out `--photos` until the cut is final: Gab approved it, or asked for a hands-off run. Scripts can't delete items from Photos, so every import stays there. Name a later version `<slug>-v2`.
    - Send the phone copy and say it's in Photos.
    - Gab also wants finals in the personal Google Drive, in the layout Gab set on Dec 29, 2026.
      See `references/private.md` for where and how.
11. **Clean up when Gab asks.**
    - If you started a preview, stop it with `hf preview --stop`.
    - Move the job's folders (`footage`, `montage`, drafts, renders) to the Trash with `trash <path> ...`, not `rm`, so they can be restored. `/usr/bin/trash` ships with macOS.
    - The originals stay in Photos.

## If Gab wants something different

Do it for that video. When Gab says a change should stick, update this file and the history.
Gab's taste is the source of truth, not these defaults.
One offer is still open: Cormorant Garamond Light is a thinner serif than EB Garamond. It needs a font download, which needs Gab's OK. Gab didn't take it up, so don't push it.
