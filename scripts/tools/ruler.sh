#!/bin/sh
# A piece of a concept picture, enlarged, under a ruler. Read outlines and landmarks from this, never from the whole picture.
# sh scripts/tools/ruler.sh <picture> <left> <top> <width> <height> [mm between lines] [mm per pixel]   ->  tmp/ruler.png
# Lines: 10 mm for most things, 5 for face, hands and feet, 2 for eyes and lips. One pixel of a head picture is about 0.67 mm.
# Every fifth line is red. The answer says how to turn a place on the enlarged piece back into the picture.
set -e
[ $# -ge 5 ] || { sed -n 2,5p "$0"; exit 1; }
mm=${6:-10}; size=${7:-0.67}
zoom=$(awk "BEGIN{z=int(12*$size/$mm*2+.999); print (z<4 ? 4 : z)}")
step=$(awk "BEGIN{print int($mm/$size*$zoom+.5)}")
ffmpeg -v error -y -i "$1" -vf "crop=$4:$5:$2:$3,scale=iw*$zoom:ih*$zoom:flags=neighbor,drawgrid=w=$step:h=$step:t=1:c=yellow@0.5,drawgrid=w=$((step*5)):h=$((step*5)):t=2:c=red" -update 1 tmp/ruler.png
echo "tmp/ruler.png: place in the picture = $2 + x/$zoom, $3 + y/$zoom. Lines are $mm mm apart."
