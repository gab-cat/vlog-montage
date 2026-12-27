# The Dec 22, 2026 nostalgic night film: slow stills

España and the University Belt at night, D-Log, about 80 s to "Burnout" from 0:23. No story phrases and no end title,
only two word bursts. The cut file is `assets/cut.nostalgic.example.py`, the grade `assets/grade-nostalgic-night.cube`
(on Gab's Mac only: it is built from one of Gab's own LUTs).

## The brief

> this time, the vibe is nostalgic, golden lights, reminise something like those

> no usual caption this time

> maximum this time is 80 seconds

Gab asked for two bursts of text copied from the song's music video, in our font.

## Round by round

1. **Draft 1** was cut like a city vlog: small zooms, large bursts high in the frame, a bright LUT.
2. **Gab on draft 1**, with a TikTok as the grading reference:
   > please adjust the grading since this is still too bright for me

   > remove any panning in or whatsoever, then cutout the shots where I am moving the camera, I want this just to be still shots

   > The words bursts are too far high up, please copy the positioning, like in the middle, and its too large

   > no need to drop fully, you can just cut out the panning moments, and retain the moments when its still

   Draft 2: the grade measured against the TikTok, every shot locked, bursts at 60 px in the exact middle. 37 shots.
3. **Gab on draft 2:**
   > let me see the draft before rendereing always keep me in the loop of the progress

   > there were shots that were very short and was just very fast so like take it slow a bit

   > its okay to keep also the walking shot

   > also begin with the road/espana avenue insert the first 2 clips elsewhere

   Draft 3: 23 shots, most about 3.3 s, none under 2.5 s, opening on the wide road. The walking shot keeps its own movement.

4. **Draft 3:** one word corrected in the second burst, then the full render. Gab approved it as the final on Dec 23, 2026
   and it went to Photos as `dec22-nostalgic.mp4`.

## What to do from the start next time

- Slow: 3 to 4 s a shot, nothing under 2.5 s, about 23 shots for 80 s. No flashback runs of short cuts.
- Locked stills (`"still": true`), no zooms. A walking shot may stay as it is (`"still": false` on the shot).
- Open on the widest shot of the place, not on a detail.
- Dark: middle brightness about 31 of 255, brown shadows, signs and lamps standing out. Ask for a reference early.
- A clip whose still part is short can be slowed to 0.6 to 0.85 with in-between frames (`"speed"`). Check moving people and cars.
- Bursts: 60 px, exact middle. Give those shots a higher fixed framing (`"frame"`) so the words sit on something dark.
- When the burst words are song lyrics, ask Gab to type them in the first message. Claude can't copy lyrics from a video.
  Gab was happy to have the changing words written for them.
- Send a rough cut (the prepared shots joined with the song) as soon as the shots are ready. Gab asked to see it while
  checks were still running.
