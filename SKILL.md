---
name: vlog-montage
description: Turns Gab's raw clips into a finished, chill 20–30 s vlog montage cut to a song, in Gab's settled style (still shots, straight cuts on the beat, gold serif story phrases left and right that swap on the cut, olive film grade, letterbox, static end title), from finding the clips in Photos to saving the final video back to Photos. Also handles D-Log footage from Gab's DJI Osmo Pocket 4 and LUTs (DJI's conversion LUT plus a library of creative and film looks). Use it whenever Gab shares or mentions videos or clips (attached videos or frames from them, "they're in my Photos", a folder of footage) and wants something made from them, such as a montage, vlog, edit, cinematic cut, reel, recap, highlight video, "something to post", "cut this to music" or "make this look good", even if Gab doesn't say montage or name a style.
---

# Vlog montage, Gab's way

Gab's goal is to hand over clips and get the finished video back without directing the edit.
Everything below was settled over six drafts of the Festival of Lights vlog (December 2026).
Each rule is something Gab asked for or rejected, so apply it without asking again.
`references/festival-of-lights.md` has the round-by-round history in Gab's own words, plus how Gab gives notes.
`references/technical-notes.md` has the gotchas: renderer bugs, the rotation fix, loudness, zsh and Photos.
`references/luts.md` covers D-Log and the LUT library: what each LUT expects, how to pick a look, and the tests behind it.

## Gab's style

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

Gab rejected these:
- busy cinematic transitions and sound effects;
- Poppins and other sans fonts;
- text near the bottom, and one line alternating sides;
- larger text;
- text fades;
- the zoom and slide at the end;
- slow push-ins;
- gaps between phrase pairs.

## Working with Gab

- Call Gab "Gab". Give short progress updates in plain words.
- Send every full draft render with SendUserFile as soon as it exists, because Gab watches on a phone.
  - Draft renders are about 15 MB.
  - Final renders are about 65 MB, and files over 30 MB don't reach the phone, so send the phone copy.
- Decide the edit yourself: clip choice, order, phrases, framing and grade. Write the phrases, and offer once to swap in Gab's own words.
- The one choice that is Gab's is the song.
  - If Gab didn't name one, use the last song Gab picked: Charli xcx "360", at `~/Downloads/Charli xcx - 360.mp3`. Say so in your first update, so Gab can name another.
  - Never download music.
  - Say once that a commercial song can get the post muted or claimed on Instagram, TikTok or YouTube, and that adding the song in the app avoids that.
- Gab can edit in the HyperFrames preview. `build.py` rewrites the project files, so before each rebuild run `hf history --limit 10 --json`.
  - Fold Gab's changes (the "You" entries) into `edit.json`.
  - An undo in the preview once reverted a file mid-session. If a file changes under you, check the history before redoing work.
- Don't run the HyperFrames usage beacon (`hyperframes events`). It was skipped and Gab didn't object.
- Don't use paid generation (ElevenLabs, Higgsfield, HeyGen) without asking.
- When is it done? The full-quality file is in Photos and the phone copy is sent. When Gab says to clean up, move the working files to the Trash (see step 11).

## Pipeline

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
    - Leave out `--photos` until the cut is final: Gab approved it, or asked for a hands-off run. Scripts can't delete items from Photos, so every import stays there.
    - Send the phone copy and say it's in Photos.
11. **Clean up when Gab asks.**
    - If you started a preview, stop it with `hf preview --stop`.
    - Move the job's folders (`footage`, `montage`, drafts, renders) to the Trash with `trash <path> ...`, not `rm`, so they can be restored. `/usr/bin/trash` ships with macOS.
    - The originals stay in Photos.

## If Gab wants something different

Do it for that video. When Gab says a change should stick, update this file and the history.
Gab's taste is the source of truth, not these defaults.
One offer is still open: Cormorant Garamond Light is a thinner serif than EB Garamond. It needs a font download, which needs Gab's OK. Gab didn't take it up, so don't push it.
