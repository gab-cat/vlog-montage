# The December 2026 city vlogs: how the city cut was settled

Two days out in Manila, both shot on the DJI Osmo Pocket 4 in D-Log and cut on December 20–21, 2026.
The approved edits are `assets/edit.city-dec20.json` and `assets/edit.city-dec19.json` (on Gab's Mac only).
`assets/cut.city.example.py` is the cut script behind Dec 19, kept as the starting point for the next one.

| | Dec 20, Sunday | Dec 19, Saturday |
| --- | --- | --- |
| Day | Legazpi Sunday Market, coffee at The Curator, a walk through Makati, Poblacion, Dr. Wine | España, jeepney, a mall at Christmas, train, MOA, dinner, bowling, taxi home |
| Song | Avril Lavigne, "What The Hell": 0:31.6–0:44.7, then the last chorus from 2:53 | Fall Out Boy, "Immortals", from 0:00 |
| Look | `looks/gab/vivid`, with a small lift before it | `looks/gab/cinema-teal@0.9` |
| Shots (clips filmed that day) | 52 (91) | 77 (145) |
| Drafts | 5 | 2 |
| End title | "Sunday / in the city", Makati | "Saturday / in the city", Metro Manila |

## The brief

Gab's words for Dec 20, reused for Dec 19 ("just the same"):

> I want you to be very dynamic in editing and cool, like there are also moments that like if we are talking to the camera, then lower down the music, basically, the vibe is city aesthethic, city girls cool

> let me also select the luts to be used, no letterbox as well, impress me

And during the work: "maximize the 60 secs".

"Dynamic" meant fast cuts on the beat with small moves inside a shot. Gab never asked for transitions or sound effects,
and the straight cuts, the gold serif pairs and the static title carried over from the chill vlog without a note.

## Dec 20, round by round

1. **Drafts 1–2:** Gab picked Vivid in the LUT picker. Draft 1 had text on faces, fixed in draft 2 without a note from Gab:
   the end title over a face (moved to the top of the frame), a phrase over a wink and one over a night portrait.
2. **Gab on draft 2:**
   > Why is the first video like it is not vivid compared to the rest?

   The first shot was about 1.5 stops overexposed in log, so Vivid came out milky. Six shots got an exposure pull before
   the LUT. Gab notices when one shot's colour doesn't match the others.
   > so use the first 0:31 - 0:44 then use the last chorus at 2:53 onwards

   The two song parts are joined just before the chorus hit, and every cut after it sits on the last chorus's own beats.
3. **Gab on draft 3:**
   > for the last clip, make it finish saying thank you dr wine, then freeze, prioritize the clip over freeze, make it 60 secs, after that make it final

   > after legazpi sunday market we went to the curator for the coffees, so can you add just some pics of that

   > I think we have good clips from the curator so i think no need to use photos?

   So: when a last clip has a line in it, the line finishes, and the freeze after it is short (1.2 s).
   Gab wants the places of the day in the video, and prefers moving clips to stills.
4. **Gab on the first final:**
   > the part where I say Pobla before the chorus, I felt that we should move that clip back around 0.5 sec, because starting from All my life has been good, that should be audible

   > i think there was not enough space at the end of the first clip because it immediately played the chorus

   > the ending clip is too long, just the thank you dr wine, do not include the before it

   The talk now ends 0.2 s before the lyric, with the music back at full by then. The last clip starts on "thank you",
   and the 4.8 s that freed went to three more night shots, not to a longer freeze.
5. **Draft 5:** "Make it final". Because the earlier final was already in Photos, the new one is named `-v2`.

## Dec 19, round by round

1. **Setup:** "also provide me the option to select luts". Gab saved Cinema teal at 90% in the picker and said "use cinematic
   teal already with 90%". Draft 1 still went out in Vivid, because nobody had read the saved choice.
2. **Gab on draft 1** (56 shots from 55 clips, cut to a different song):
   > change song to immortals, I alkready downloaded it, start at 0:00 for the song and then i felt that footage utilization was a bit low, please use a bit more footage

   > and it was saturday on Dec 19

   Draft 2 had 77 shots from 76 clips, mostly 1–2 beats each. The weekday was wrong in both videos at first.
3. **Draft 2:** "Render the final", with no notes.
4. A check after the final found one phrase crossing Gab's face for 0.1 s at the start of a selfie. The check had only
   looked at the middle of each shot.

## What to do from the start next time

- Plan about 75 shots from different clips for 60 s. Look at each clip at its planned in-point before writing the cut.
- Offer the LUT picker with all of Gab's own LUTs on the sheet, and read `lut-choice.json` before the first prep and
  before each render.
- Run `expo.py` for the chosen LUT. Offsets belong to one LUT; a new LUT needs new ones.
- Keep talk clear of the next lyric, and transcribe both with `transcribe.swift` to time them.
- Check every phrase against faces on the first, middle and last frame of its shot, and on both sides of every cut.
- Check the weekday with `cal`, and name the real places, confirmed by a sign or a web search.
