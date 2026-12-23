#!/bin/sh
# Large check by eye. sh scripts/models/exam.sh name ... -> tmp/ex/<name>.jpg, two buildings at a time.
# Above: the concept picture and its top picture. Middle: model from the front, the side and straight above. Below: front corner and back corner.
cd "$(dirname "$0")/../.." || exit 1; mkdir -p tmp/ex
one() {
  p=tmp/ex/$1; blender -b blender/$1/*.blend --python-exit-code 1 -P scripts/models/exam.py -- $p >/dev/null 2>&1 || { echo "NO PICTURE $1"; return; }
  python3 -c "import re,sys
for i,r in enumerate(eval(re.search(r'TOPS = (.*?\)\))   #',open('scripts/models/house.py').read(),re.S).group(1))):
    if sys.argv[1] in r: j=r.index(sys.argv[1]); print(f'concept/buildings/top_{i+1}.webp {j%2*768}:{j//2*512}')" $1 > $p.txt
  read -r f o < $p.txt; if [ -f concept/buildings/$1_top.webp ]; then f=concept/buildings/$1_top.webp; c="scale=1140:760:force_original_aspect_ratio=decrease,pad=1140:760:-1:-1:gray,"; elif [ -f "$f" ]; then c="crop=768:512:$o,"; else f=concept/buildings/$1.webp; c="drawbox=t=fill:c=gray,"; fi
  ffmpeg -v error -y -i concept/buildings/$1.webp -i $f -i ${p}_front.png -i ${p}_side.png -i ${p}_top.png -i ${p}_fc.png -i ${p}_bc.png -filter_complex "[0]scale=1140:760,setsar=1[a];[1]${c}scale=1140:760,setsar=1[t];[a][t]hstack[r];[2]setsar=1[b];[3]setsar=1[c];[4]setsar=1[d];[b][c][d]hstack=3[m];[5]scale=1140:1140,setsar=1[e];[6]scale=1140:1140,setsar=1[f];[e][f]hstack[l];[r][m][l]vstack=3" -frames:v 1 -q:v 3 $p.jpg
}
i=0; for n in "$@"; do one $n & i=$((i+1)); [ $((i%2)) = 0 ] && wait; done; wait
