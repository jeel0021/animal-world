#!/bin/sh
# Inspect models: mask, UV, corners. Usage: sh scripts/models/inspect.sh folder/Name [folder/Name ...]
# Three run at a time. Then look at every tmp/check_<Name>.png.
cd "$(dirname "$0")/../.." || exit 1
one() {
  n=${1#*/}; blender -b --factory-startup --python-exit-code 1 -P scripts/models/check_model.py -- "$1" 2>&1 | grep -E "^CHECK|^   |Error|line [0-9]"
  p=tmp/check_$n; ffmpeg -loglevel error -y -i ${p}_00.png -i ${p}_01.png -i ${p}_02.png -i ${p}_03.png -i ${p}_10.png -i ${p}_11.png -i ${p}_12.png -i ${p}_13.png -i ${p}_uv.png -filter_complex "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack[c];[8]scale=1040:1040[d];[c][d]hstack" $p.png && rm -f ${p}_*.png
}
i=0; for m in "$@"; do one "$m" & i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait
