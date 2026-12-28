#!/bin/bash
# Runs the city cut's own steps on two short made-up 4K clips, so a change can be tested without footage.
#   bash tests/smoke.sh [keep]     about 30 s on an idle Mac; "keep" leaves the work folder for a look
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
w="$(mktemp -d)"; [ "${1:-}" = keep ] && echo "work folder: $w" || trap 'rm -rf "$w"' EXIT
mkdir -p "$w/footage" "$w/montage" "$w/music"
# A still scene with grain, swaying a few pixels like a hand-held camera; the second clip also pulses like 60 Hz lights.
scene="testsrc2=s=960x540:r=25:d=1,trim=end_frame=1,loop=60:1,scale=4000:2250,noise=alls=6:allf=t"
sway="crop=3840:2160:'80+14*sin(n/9)':'45+8*cos(n/7)'"
enc="-c:v hevc_videotoolbox -b:v 60M -tag:v hvc1 -profile:v main10 -pix_fmt p010le -colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -v error -y -f lavfi -i "$scene,$sway" -t 2 $enc "$w/footage/DJI_20260101000000_0001_D.MP4"
ffmpeg -v error -y -f lavfi -i "$scene,$sway,eq=brightness='0.03*sin(2*PI*5*t)':eval=frame" -t 2 $enc "$w/footage/DJI_20260101000100_0002_D.MP4"
for f in "$w"/footage/*.MP4; do ffmpeg -v error -y -i "$f" -vf scale=1280:720 -c:v hevc_videotoolbox -b:v 6M -tag:v hvc1 -f mp4 "${f%.MP4}.LRF"; done
ffmpeg -v error -y -f lavfi -i "sine=440:d=5" "$w/music/song.wav"
python3 -I - "$w" <<'PY'
import json, pathlib, sys
w = pathlib.Path(sys.argv[1]); n = 9; r = range(n)
(w / "look.cube").write_text(f"LUT_3D_SIZE {n}\n" + "".join(f"{x/(n-1)*.9:.5f} {y/(n-1)*.85:.5f} {z/(n-1)*.8:.5f}\n" for z in r for y in r for x in r))
a, b = "DJI_20260101000000_0001_D.MP4", "DJI_20260101000100_0002_D.MP4"
shot = lambda i, src, at, start, dur, **k: {"n": i, "src": src, "in": at, "start": start, "duration": dur, "speed": 1.0, "note": "", "expo": 0, **k}
shots = [shot(1, a, .2, 0, 1.2), shot(2, b, .1, 1.2, 1.2, expo=.03, still=False), shot(1, a, .5, 2.4, .8, speed=.75, frame={"zoom": 1.2, "at": [.5, 0]})]
(w / "edit.json").write_text(json.dumps({"fps": 25, "still": True, "lut": [str(w / "look.cube")], "lutPre": None, "shots": shots,
                                         "music": {"src": "music/song.wav", "mediaStart": 0}, "end": {"hold": 0}}))
PY
echo "== prep";      python3 -I "$repo/scripts/city/prep.py" "$w" | tee "$w/prep.txt"
echo "== deflicker"; python3 -I "$repo/scripts/city/deflicker.py" "$w" | tee "$w/deflicker.txt"
echo "== mix";       python3 -I "$repo/scripts/city/mix.py" "$w" | tee "$w/mix.txt"
fail() { echo "FAIL: $1"; exit 1; }
# Apple's Python has no numpy, and python3 can mean that one: the scripts have to switch by themselves.
[ ! -x /usr/bin/python3 ] || PATH="/usr/bin:$PATH" /usr/bin/python3 -I "$repo/scripts/city/cutcheck.py" "$w/edit.json" > /dev/null || fail "cutcheck didn't switch to a Python with numpy"
! rg -q "FAILED|SHORT" "$w/prep.txt" || fail "a shot failed or came out short"
for x in 1:36 2:36 3:26; do
  n=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$w/montage/assets/shots/s0${x%:*}.mp4" | head -1)
  [ "$n" -ge $((${x#*:} - 1)) ] || fail "shot ${x%:*} has $n frames"
done
rg -q "s02 pulse .* -> 0\." "$w/deflicker.txt" || fail "the 60 Hz pulse in shot 2 was not removed"
rg -q -- "-1[34]\.[0-9] LUFS" "$w/mix.txt" || fail "the soundtrack is not at -14 LUFS"
echo "smoke test passed"
