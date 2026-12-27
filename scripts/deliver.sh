#!/bin/bash
# Deliver a rendered film: full-quality copy, a phone copy under 30 MB, a loudness
# reading, and (with --photos) an import of the full-quality file into Photos.
#   deliver.sh <render.mp4> <out_dir> <slug> [--photos]
set -euo pipefail
src="$1"; out="$2"; slug="$3"; photos="${4:-}"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"; out="$(cd "$out" && pwd)"
cp "$src" "$out/$slug.mp4"
# Phone copy: aim for 26 MB so it always lands under the 30 MB limit, whatever the length (8 Mbps at most).
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out/$slug.mp4")
kbps=$(awk -v d="$dur" 'BEGIN{k = 26 * 8 * 1048.576 / d - 160; if (k > 8000) k = 8000; printf "%d", k}')
ffmpeg -v error -y -i "$out/$slug.mp4" -c:v libx264 -preset slow -b:v "${kbps}k" -maxrate "$((kbps * 3 / 2))k" \
  -bufsize "$((kbps * 5 / 2))k" -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$out/$slug-small.mp4"
ffmpeg -hide_banner -nostats -i "$out/$slug.mp4" -af ebur128=peak=true -f null - 2>&1 \
  | awk '/Summary/{s=1} s && /I:|Peak:/{print "  " $0}'
ls -l "$out/$slug.mp4" "$out/$slug-small.mp4" | awk '{printf "  %s  %.1f MB\n", $NF, $5/1048576}'
if [ "$photos" = "--photos" ]; then
  echo "  Photos: $(osascript -l JavaScript "$here/photos_import.js" "$out/$slug.mp4")"
fi
