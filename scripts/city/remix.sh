#!/bin/bash
# City cut: put a new soundtrack on a film that is already rendered, without rendering the picture again.
#   remix.sh <work> <render.mp4> <out.mp4>
# For changes that only touch sound: the song's level, how far it ducks, the fade out, a talk line's timing.
# If a cut, a word or a shot moved, render instead: this keeps the picture exactly as it was.
set -euo pipefail
[ $# -eq 3 ] || { sed -n '2,5p' "$0"; exit 1; }
work="$(cd "$1" && pwd)"; src="$2"; out="$3"
here="$(cd "$(dirname "$0")" && pwd)"
[ "$src" -ef "$out" ] && { echo "write to a new file, so the earlier version stays"; exit 1; }
python3 -I "$here/mix.py" "$work"
wav="$work/montage/assets/audio/mix.wav"
secs() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
awk -v a="$(secs "$src")" -v b="$(secs "$wav")" 'BEGIN{d = a - b; if (d < 0) d = -d; if (d > 0.1) {printf "the film is %.2f s and the soundtrack %.2f s, so the cut changed: render it instead\n", a, b; exit 1}}'
rate=$(ffprobe -v error -select_streams a:0 -show_entries stream=bit_rate -of csv=p=0 "$src"); [ "${rate:-0}" -ge 128000 ] 2>/dev/null || rate=192000
ffmpeg -v error -y -i "$src" -i "$wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a "$rate" -movflags +faststart "$out"
echo "$out  same picture, new sound"
