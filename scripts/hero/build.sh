#!/bin/sh
# Rebuild and check one hero. Usage: sh scripts/hero/build.sh tiger Male [--motion]
# --motion also rebakes the shared clip library for that body size.
set -e
cd "$(dirname "$0")/../.."; export PYTHONDONTWRITEBYTECODE=1
sh scripts/tools/disk_check.sh
run() { log="tmp/$1.log"; shift; "$@" >"$log" 2>&1 || { tail -15 "$log"; exit 1; }; grep -E "^(BUILT|SAVED|MOTION|CLIP)" "$log" || true; }
run "$1-build" blender -b --factory-startup --python-exit-code 1 -P scripts/hero/build_hero.py -- "$1"
[ "$3" = "--motion" ] && run "$1-motion" blender -b --factory-startup --python-exit-code 1 -P scripts/hero/animate.py -- "$1" "$2"
run "$1-check" blender -b "blender/heroes/HeroRig_$2.blend" --python-exit-code 1 -P scripts/hero/check_motion.py
