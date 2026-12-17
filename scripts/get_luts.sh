#!/bin/bash
# Fetch DJI's LUTs, which are free from DJI but not redistributed in this repo.
#   bash scripts/get_luts.sh [luts_dir]    (default: assets/luts next to this script)
# Your own LUTs go in assets/luts/looks/gab/ (log-input) by hand.
set -euo pipefail
L="${1:-$(cd "$(dirname "$0")/.." && pwd)/assets/luts}"
P4='https://terra-1-g.djicdn.com/851d20f7b9f64838a34cd02351370894/HG214%20Lut/DJI%20OSMO%20Pocket%204%20'
mkdir -p "$L/camera/dji-osmo-pocket-4" "$L/camera/dji-osmo-pocket-3" "$L/looks/dji"
get() { curl -sSfL --max-time 120 -A "Mozilla/5.0" -o "$2" "$1"; head -c 4096 "$2" | grep -q LUT_3D_SIZE || { echo "not a LUT: $2" >&2; exit 1; }; echo "  $2"; }
get "${P4}D-Log%20to%20Rec.709%20V2.0.cube" "$L/camera/dji-osmo-pocket-4/dlog-to-rec709-v2.cube"
get "${P4}D-Log%20to%20Rec.709%20V1.0.cube" "$L/camera/dji-osmo-pocket-4/dlog-to-rec709-v1.cube"
get "${P4}D-Log%20to%20Rec.709%20vivid%20V2.0.cube" "$L/camera/dji-osmo-pocket-4/dlog-to-rec709-vivid-v2.cube"
get "${P4}D-Log%20to%20Rec.709%20vivid%20V1.0.cube" "$L/camera/dji-osmo-pocket-4/dlog-to-rec709-vivid-v1.cube"
get 'https://www-dl.djicdn.com/5e45168b46b342d5b88f72c458ba6e79/OP3%20LUT%E6%96%87%E4%BB%B6%E7%89%B9%E6%AE%8A%E5%A4%84%E7%90%86/DJI%20OSMO%20Pocket%203%20D-Log%20M%20to%20Rec.709%20V1.cube' \
    "$L/camera/dji-osmo-pocket-3/dlogm-to-rec709.cube"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
curl -sSfL --max-time 120 -A "Mozilla/5.0" -o "$T/looks.zip" 'https://terra-1-g.djicdn.com/851d20f7b9f64838a34cd02351370894/AC204%E8%BD%AF%E4%BB%B6/%E5%A4%A7%E5%B8%88%E6%BB%A4%E9%95%9C/DJI%20OSMO%20Pocket%203%20Rec.709%20to%20Color%20Grading%20LUTs.zip'
unzip -q -j "$T/looks.zip" '*.cube' -d "$T/x"
for s in Spring Summer Autumn Winter; do
  cp "$T/x/DJI OSMO Pocket 3 $s Pro.cube" "$L/looks/dji/$(echo "$s" | tr '[:upper:]' '[:lower:]')-pro.cube"; echo "  $L/looks/dji/$s"; done
echo "Done. DJI's LUTs are in $L"
