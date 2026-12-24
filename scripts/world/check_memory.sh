#!/bin/sh
# Each optional argument selects an action. With no arguments run the full soak.
set -eu
cd "$(dirname "$0")/../.."
mkdir -p tmp
log=tmp/memory_soak.log
if ! sh scripts/tools/mac_check.sh run "${GODOT_BIN:-godot}" --headless --fixed-fps 60 --script scripts/world/check_memory.gd -- "$@" >"$log" 2>&1; then
  cat "$log"
  exit 1
fi
cat "$log"
if grep -Eq 'ERROR:|previously freed' "$log"; then
  exit 1
fi
grep -q '^Memory soak completed' "$log"
