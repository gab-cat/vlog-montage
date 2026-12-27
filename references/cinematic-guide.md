# What makes a cut cinematic: the guide

Researched December 22, 2026: published guides, plus measurements on Gab's own Dec 19 and 20 footage (236 clips, two finals).
Part 1 is for whoever cuts the film. Part 2 is for Gab when filming.
Most guides are editors' opinions, so numbers from them are starting points. Lines marked **Measured** come from Gab's footage.
Where a guide and Gab's taste disagree, Gab wins; see "Where the guides and Gab disagree".

## Part 1: cutting

### Which cut to make

Walter Murch's order for judging a cut: emotion (51%), story (23%), rhythm (10%), where the eye is looking (7%), then screen
direction (5%) and real space (4%). The order matters more than the numbers. [1][2]
In practice: keep the shot where someone laughs, even if a prettier shot fits the beat better.

### Rhythm

- **Vary the shot length.** Same-length shots let people predict the cut and stop looking at the picture. [3][4]
  **Measured:** Dec 19 has 21 shots of 0.56 s in a row, from 0:34 to the chorus at 0:45, so the chorus has nothing to speed up from.
  Dec 20 mixes 0.6, 1.2 and 1.8 s, and its longest same-length run is 9.
- **Give each section one long shot:** 4 to 8 beats on the best image, with short ones around it. [4]
- **Build, then release.** One guide's version: a cut every bar or two in the verse, then every two beats, then every beat
  into the chorus, which gets the biggest change of picture. Then ease off. [5][6] Gab likes it busier than that, so keep the
  shape and shorten the numbers.
- **Cut on strong beats and new phrases,** not on every beat. A shot can start between beats and resolve on the next downbeat. [3][5]
- **Cut slightly early.** Guides say 1 to 4 frames before the beat. [4][5] Gab's approved films use one frame. Keep one.
- **Put the action on the beat.** A hand landing, a door opening or a turn of the head on the beat feels tighter than the
  cut itself on the beat. Choose the in-point for that. [3][5]
- Check with `scripts/city/cutcheck.py <work>/edit.json`. It reports same-length runs over 8.

### Joining two shots

- **Change the shot size.** Wide, then medium, then detail. Two similar sizes in a row look like a mistake. [7][8]
- **Keep the eye in place.** Put the next subject where the last one was on screen. This matters more the faster the cut. [6]
  Viewers' gaze gathers most tightly right after a cut, so the first frames of a shot must read at once. [9]
- **Keep the direction.** If the picture moves left, the next should move left or be still. A flip feels like a bump, so
  save it for a change of place. **Measured:** about 3 clear flips in Dec 20 and 4 in Dec 19. `cutcheck.py` lists them.
- **Still next to moving looks wrong.** Give the still shot a slow 2–5% push. [6]
- **Cut mid-action.** Reach for a door in one shot, the door swings open in the next. [8][10]
- **Match shapes or movement** across places: a round clock to a round plate, a step to a step. One or two per film. [10]

### Opening

- The strongest image goes first, and something new comes at 2–3 s. [11] Aim to have shown a wide, a medium and a detail by
  about four seconds. [12]
- The percentages in "hook" articles come from marketing blogs and contradict each other. Don't quote them.

### Sound

- **Let a place be heard.** Guides agree natural sound is what makes a montage feel like being there: market noise, a train
  arriving, glasses at dinner. Bring the next place's sound in about 0.5–1 s before its picture. [6][12][13]
- This is real sound from the clip, not added effects. Gab has only turned down added effects, and hasn't been offered this.
  Offer it once: 2 or 3 moments at low level, in the gaps between sung lines.
- When someone talks, the cut follows the words, not the beat. [4]

### Colour

- Order: fix exposure, then white balance and skin, match neighbouring shots, then add the look. A LUT can't fix
  exposure. [14][15]
- People look at faces first, so skin decides whether two shots match. [14]
- **Measured:** no cut in either final jumps more than 40 of 255 in brightness, so the exposure matching works.
- **Light pulse:** run `scripts/city/deflicker.py <work>` after `prep.py` on any film with indoor or night shots. **Measured:**
  40 of 151 clips had soft bands rolling through them 5 times a second, about ±1 to 2% brightness. In three Dec 20 shots it
  took them from about ±2% to ±0.3%. ffmpeg's own `deflicker` did nothing, because the bands roll.

### Where the guides and Gab disagree

| Guides say | Gab's rule |
| --- | --- |
| Whip pans, speed ramps and masks between places | Straight cuts. Transitions filmed in camera (Part 2) are still straight cuts, so they can be tried |
| Whooshes and hits on cuts | No sound effects |
| 20 s beats 50 s for retention | Gab asks for the full 60 s |
| Shoot 24 fps | Keep one rate for the whole film. 25 is what Gab shoots |

## Part 2: filming, for Gab

### Camera settings on the Osmo Pocket 4

1. **Indoors and at night: shutter 1/60, anti-flicker 60 Hz.** The guides say 1/50, but they're written for countries with
   50 Hz power. The Philippines runs on 60 Hz, and lights there pulse 120 times a second. 1/60 covers two full pulses at 25 fps.
   **Measured:** 35 of the 40 pulsing clips were at 1/50. The exact menu wording wasn't confirmed in DJI's manual, and 1/60
   hasn't been tried on this camera yet. Film a 10 s test under a lamp first.
2. **In daylight: an ND filter.** The guide shutter is about twice the frame rate, so 1/50 or 1/60. [16][17]
   **Measured:** 61 clips were faster than 1/200, the fastest 1/5982. That looks crisp and a bit jittery, with no motion blur.
   By the arithmetic, most needed ND16 or ND32, some ND8 or ND64. Those are sold as clip-on sets for this camera.
3. **Lock white balance per place.** **Measured:** in 42 clips the colour moved by more than 500 K during the shot.
4. **B-roll at 4K 50 fps, shutter 1/100 or 1/120;** talking at 25 fps. [17] Every clip so far is 25 fps, so there is no
   smooth slow motion to use. 50 fps plays at half speed cleanly (`"speed": 0.5`). Use it for hair, water, crowds, one gesture.
5. **Keep ISO low at night.** **Measured:** 22 clips sat at the ISO 6400 limit. Move people next to a shop window or a sign.
6. **Keep D-Log, with texture −2 and noise reduction −2.** [16] One clip's camera data seems to show both at −2 already.
7. **Gimbal:** Follow mode, slow speed. Tilt Locked for walking straight in or sideways. [18]

### How to film a clip

- **Hold still before and after every move,** about 2 seconds each. One move per clip. [20] **Measured:** half of the Dec 19 clips were under
  3.3 s, and 33 were under 2 s, which leaves almost no choice of cut point. On Dec 20 half were over 9.4 s.
- **Walk slower than feels natural,** knees bent, heel to toe. [19][20][21]
- **Five shots per place:** the whole place, a friend in it, what they're doing, a detail (hands, food, a sign), a face
  reacting. [7]
- **Moves worth having:** walk in past something close to the lens, slide past a wall to reveal the place, walk behind or in
  front of a friend, tilt up a building. [19][20][21]
- **10 seconds of just sound** in each place, standing still. [12]
- **At night:** wet streets, neon and shop windows. Just after sunset gives a night look with much more light. [22]

### Pairs that cut together by themselves

Film the end of one place and the start of the next as a pair. The cut hides itself, with no effect added. [10][21]

- **Hand over the lens** in one place, hand comes off in the next. The easiest one.
- **Walk into something dark** (a pillar, a jacket, a doorway), then out of something dark.
- **Someone walks past close to the lens,** in both places, in the same direction.
- **Start an action here, finish it there:** sit down, open a door, raise a glass.
- **Fast turn right** to end one clip, fast turn right to start the next. Same speed; film it three times.

## Sources

1. StudioBinder, Rule of Six: https://www.studiobinder.com/blog/walter-murch-rule-of-six/
2. PremiumBeat, Murch's percentages: https://www.premiumbeat.com/blog/cutting-on-the-blink-editing-tips-from-walter-murch
3. No Film School, Larry Jordan on montage: https://nofilmschool.com/2014/09/larry-jordan-teaches-us-how-create-video-montage-set-music
4. Bardiyah, cutting to the beat: https://bardiyah.com/en/blog/cutting-to-the-beat-without-making-an-advert
5. Kudoflix, cut to the beat (sells an editor): https://kudoflix.com/blog/2026/10/27/cut-to-the-beat/
6. No Film School, travel videos: https://nofilmschool.com/editing-techniques-better-travel-videos
7. Adorama, shooting in sequences: https://www.adorama.com/alc/create-better-videos-shooting-in-sequences
8. Ulanzi, B-roll for vloggers (sells gear): https://www.ulanzi.com/blogs/guides/b-roll-filming-guide-vloggers
9. Eye-tracking study on film scenes, search abstract only: https://doi.org/10.16910/jemr.11.2.10
10. Edit at Ease, in-camera transitions: https://editatease.com/blogs/in-camera-transitions
11. Creator Lane, Reels openings: https://creatorlanehq.com/blog/the-second-line-why-reels-die-at-three-seconds-2026
12. Livecounts, Casey Neistat's B-roll: https://livecounts.io/blog/case-studies/the-visual-grammar-of-casey-neistats-b-roll-cuts
13. J-cut guides, search summary only, for example Vimeo: https://vimeo.com/blog/post/j-cuts-l-cuts
14. Uppbeat, a colourist's six lessons, search summary only: https://uppbeat.io/blog/creators/tomas-pollen-stavik-6-lessons-on-how-to-approach-color-grading
15. CineD, manual log grading, search summary only: https://www.cined.com/quick-tip-easy-manual-log-grading/
16. Roman Fox, Pocket 4 settings: https://www.snapsbyfox.com/blog/the-correct-dji-pocket-4-video-settings
17. Julia Trotti, Pocket 4: https://juliatrotti.com/blogs/photography/dji-osmo-pocket-4
18. The Camera School, Pocket 4 settings: https://thecamera.school/learn/hubs/cameras/dji-osmo-pocket-4-best-settings
19. Hohem, phone gimbal B-roll (sells gimbals): https://store.hohem.com/blogs/news/cinematic-b-roll-shots-phone-gimbal-tutorial
20. Swain UK, gimbal moves: https://swainuk.com/blog/gimbal-moves-for-commercial-video
21. DocFilm Academy, gimbal shots: https://www.docfilmacademy.com/blog/cinematic-gimbal-techniques
22. FilmDaft, filming at night: https://filmdaft.com/10-pro-tips-on-how-to-film-in-the-dark-of-night-to-reduce-grain/
