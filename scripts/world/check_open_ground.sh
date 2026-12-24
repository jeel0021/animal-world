#!/bin/sh
# Drive the garage vehicles over the start square, the paving edge and the street.
set -eu
cd "$(dirname "$0")/../.."
mkdir -p tmp
log=tmp/open_ground.log
sh scripts/tools/mac_check.sh run "${GODOT_BIN:-godot}" --headless --fixed-fps 60 --script scripts/world/check_open_ground.gd >"$log" 2>&1 || { cat "$log"; exit 1; }
cat "$log"
