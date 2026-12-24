#!/bin/sh
# Rebuild and check one hero. Usage: sh scripts/hero/build.sh tiger Male [--motion]
# --motion also rebakes the shared clip library for that body size.
set -e
cd "$(dirname "$0")/../.."; export PYTHONDONTWRITEBYTECODE=1
sh scripts/tools/disk_check.sh
run() { log="tmp/$1.log"; shift; "$@" >"$log" 2>&1 || { tail -15 "$log"; exit 1; }; grep -E "^(BUILT|SAVED|MOTION|CLIP)" "$log" || true; }
run "$1-build" blender -b --factory-startup --python-exit-code 1 -P scripts/hero/build_hero.py -- "$1"
if [ "$3" = "--motion" ]; then
  run "$1-motion" blender -b --factory-startup --python-exit-code 1 -P scripts/hero/animate.py -- "$1" "$2"
  mkdir -p tmp/pack
  echo 'config_version=5' >tmp/pack/project.godot
  run "$1-pack" godot --headless --path tmp/pack --script "$PWD/scripts/hero/pack.gd" -- "$PWD/tmp/HeroMotion_$2.glb" "$PWD/assets/heroes/motion/HeroMotion_$2.res" "$PWD/tmp/$2.csv"
  grep -q '^PACKED 105 ' "tmp/$1-pack.log" || { tail -12 "tmp/$1-pack.log"; exit 1; }
fi
run "$1-check" blender -b "blender/heroes/HeroRig_$2.blend" --python-exit-code 1 -P scripts/hero/check_motion.py
