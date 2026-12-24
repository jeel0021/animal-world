#!/bin/sh
# Makes the sounds of the game, a few at a time, then checks every one. Blender is only used to write OGG.
cd "$(dirname "$0")/../.." || exit 1
B=/Applications/Blender.app/Contents/MacOS/Blender
[ $# = 0 ] && set -- effects vehicles places jungle city old_city coast factory night drive chase fight endings
mkdir -p tmp/sound && rm -f tmp/sound/*.fail
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c '"$0" -b --factory-startup --python-exit-code 1 --python scripts/sound/build.py -- {} > tmp/sound/{}.log 2>&1 || touch tmp/sound/{}.fail' "$B"
grep -hE " KB$|Error" tmp/sound/*.log
if ls tmp/sound/*.fail 2>/dev/null; then exit 1; fi
P=$(ls /Applications/Blender.app/Contents/Resources/*/python/bin/python3* | grep -v config | head -1)
"$P" scripts/sound/check.py
