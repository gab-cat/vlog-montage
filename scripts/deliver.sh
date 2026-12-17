#!/bin/bash
# Deliver a rendered film: full-quality copy, a phone copy under 30 MB, a loudness
# reading, and (with --photos) an import of the full-quality file into Photos.
#   deliver.sh <render.mp4> <out_dir> <slug> [--photos]
set -euo pipefail
src="$1"; out="$2"; slug="$3"; photos="${4:-}"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"; out="$(cd "$out" && pwd)"
cp "$src" "$out/$slug.mp4"
ffmpeg -v error -y -i "$out/$slug.mp4" -c:v libx264 -preset slow -crf 19 -maxrate 8M -bufsize 16M \
  -pix_fmt yuv420p -c:a copy -movflags +faststart "$out/$slug-small.mp4"
ffmpeg -hide_banner -nostats -i "$out/$slug.mp4" -af ebur128=peak=true -f null - 2>&1 \
  | awk '/Summary/{s=1} s && /I:|Peak:/{print "  " $0}'
ls -l "$out/$slug.mp4" "$out/$slug-small.mp4" | awk '{printf "  %s  %.1f MB\n", $NF, $5/1048576}'
if [ "$photos" = "--photos" ]; then
  echo "  Photos: $(osascript -l JavaScript "$here/photos_import.js" "$out/$slug.mp4")"
fi
