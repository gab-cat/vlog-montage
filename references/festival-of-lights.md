# The Festival of Lights vlog: how Gab's style was settled

Made December 17, 2026, from 14 clips Gab filmed on November 28, 2026 at the Harry Potter Festival of Lights, Ayala Triangle Gardens, Makati.
The clips were shot with the Blackmagic Camera app (1920x1440, 30 fps).
The approved edit is `assets/edit.example.json`, and `build.py` rebuilds it pixel for pixel.

## How Gab works

- Gab gives short, lowercase, direct notes in reaction to the latest draft.
  - Each note is a correction. Apply it literally, then apply the same idea everywhere it fits. Gab shouldn't have to say it twice.
- Gab wants to see drafts as they come and watches them on a phone.
- Gab likes simple and calm. Every round removed something showy.
- Gab wants work done without hand-holding. From Gab's global instructions: never hand Gab a step Claude could do itself; if it needs an OK, ask for the OK, then do it.
- Gab's first message gives the brief in a few words, for example: "montage / cinematic using these clips 20 to 30 second, add color grading and cool cuts".
  - "Cinematic" and "cool cuts" turned out to mean the grade and clean cutting on the beat, not effects.

## Round by round

1. **Request:**
   > Can you create me like a montage / cinematic using these clips 20 to 30 second, add color grading and cool cuts please.

   It came with 14 attached images, which were still frames. Then:
   > These videos are in my photos app for context as well

   Gab also asked to see draft renders along the way:
   > just to add when you are creating draft renders let me view it from time to time
2. **Drafts 1–2:** a cinematic cut with whip pans, a zoom-through, a white flash, dips to black, whoosh and impact sound effects, and the clips' own ambience. Gab's note:
   > the vibe should be chill so it shouldnt have that much transitions the sfx are also throwing me off, and then please download music or something first, then we can just match it to the music, my preferred music is downloaded charlixcx 360 please use that, its like im vlogging and add words or like story telling in yellow font like in the left and right side

   The song was already in `~/Downloads`, so nothing was downloaded.
3. **Draft 3:** a calm beat cut to "360" with a slow push-in on every shot, and yellow Poppins lines alternating lower left and lower right. Gab's notes:
   > i dont like the font , use serif and thinner and then search for referenes please, and make the grading more cinematic

   > also two phrase at the same time  and a bit smaller and then it should be centered vertically not near the bottom
4. **Draft 4:** EB Garamond pairs in warm gold, centred, fading and blurring in; the olive grade; the end freeze zooming and sliding right. Gab's note:
   > the texts should not have fade or transition in or out and then I hate that zooming at the end, just keep it very simple
5. **Draft 5:** text cutting on one beat after each shot cut, which left short gaps; a static ending; push-ins still on. Gab's note:
   > remove the slow push-ins on the other shots too, also just swap the texts do not add gap between text changes, like for example a text is for a scene then make that appear as long as the scene, like no short gaps just still, only exception for scenes that really has no words or phrase to add
6. **Draft 6:** all shots still, and the pairs swap on the cut with no gaps. The banners shot, the one scene without text, got "Slytherin pride, / everywhere". Approved, with:
   > save the full quality in the photos

## Choices made without Gab and kept

- **Grade:** four looks were tested on real frames with `hf grade-compare`.
  - Teal and amber turned the trees almost black.
  - A glow version came out dark and hazy.
  - A faded film look was washed out.
  - Olive film won. Gab called nothing out after it.
- **Gold:** `#f8cb45` rather than pure yellow. The type references (Filmora, Kapwing, CapCut) warn that neon yellow looks cheap and thin serifs shimmer, so a soft shadow halo keeps the text readable over bright sky.
- **Letterbox:** 2.39:1 letterbox, which Gab never questioned.
- **Song timing:** the song starts on its first downbeat (0.265 s), so film seconds 0, 2, 4 and so on are bar lines. The drop at 8.0 s lands on the crest tree shot.
- **Phrase voice:** Gab didn't change any phrase.

## After the film: D-Log and LUTs (Dec 17, 2026)

Gab's words: "the next time I will be shooting in d logs so make sure to integrate this as well like I want to use luts", with a link to github.com/isaacrowntree/color-grade-ai, then "make sure to get luts, a lot of variety, I will be shooting in my dji osmo pocket 4".

What was done: DJI's Pocket 4 D-Log LUTs, the color-grade-ai set, slay's looks, 40 film stocks and Gab's own 10 LUTs went into `assets/luts` (90 in all). `upright.py --lut` bakes them in, and `luts.py` checks footage and makes look sheets. See `luts.md`. Gab wants variety to choose from, so send a look sheet with the first draft of a D-Log video.
