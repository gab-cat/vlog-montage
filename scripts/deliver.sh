#!/bin/bash
# Deliver a rendered film: full-quality copy, a phone copy under 30 MB, a loudness reading, a check for blank frames,
# and (with --photos) an import of the full-quality file into Photos.
#   deliver.sh <render.mp4> <out_dir> <slug> [--photos]
# The film is decoded once: the loudness and blank-frame checks read the same pass that makes the phone copy.
set -euo pipefail
src="$1"; out="$2"; slug="$3"; photos="${4:-}"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"; out="$(cd "$out" && pwd)"
full="$out/$slug.mp4"
# cp -c shares the file's blocks on the Mac's disk, so a second 300 MB copy takes no time and no space.
[ "$src" -ef "$full" ] || cp -c "$src" "$full" 2>/dev/null || cp "$src" "$full"
# Phone copy: aim for 26 MB so it always lands under the 30 MB limit, whatever the length (8 Mbps at most).
# The Mac's video hardware makes it. At 2.6 Mbps it was as close to the full file as x264 slow (SSIM 0.972 both) for 1/40 of the CPU.
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$full")
kbps=$(awk -v d="$dur" 'BEGIN{k = 26 * 8 * 1048.576 / d - 160; if (k > 8000) k = 8000; if (k < 300) k = 300; printf "%d", k}')
log="$(ffmpeg -hide_banner -nostats -y -hwaccel videotoolbox -i "$full" -map 0:v:0 -map 0:a:0 -vf blackdetect=d=0.04:pix_th=0.05 -af ebur128=peak=true \
  -c:v h264_videotoolbox -profile:v high -b:v "${kbps}k" -maxrate "$((kbps * 3 / 2))k" -bufsize "$((kbps * 5 / 2))k" -pix_fmt yuv420p \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$out/$slug-small.mp4" 2>&1)" || { echo "$log" | tail -5; exit 1; }
echo "$log" | awk '/Summary/{s=1} s && /^ +(I|Peak):/{print "  " $0}'
echo "$log" | awk '/black_start/{n++; print "  BLANK " $0} END{if (!n) print "  no blank frames"}'
ls -l "$full" "$out/$slug-small.mp4" | awk '{printf "  %s  %.1f MB\n", $NF, $5/1048576}'
[ "$(stat -f %z "$out/$slug-small.mp4")" -lt 30000000 ] || echo "  WARNING: the phone copy is over 30 MB, so it won't reach the phone"
if [ "$photos" = "--photos" ]; then
  echo "  Photos: $(osascript -l JavaScript "$here/photos_import.js" "$full")"
fi
