#!/bin/sh
# Godot can exit zero after script errors. Treat them as failures.
set -eu
cd "$(dirname "$0")/../.."
mkdir -p tmp
if ! sh scripts/tools/mac_check.sh run "${GODOT_BIN:-godot}" --headless --fixed-fps 60 --script scripts/world/check_lifetimes.gd > tmp/lifetimes.log 2>&1; then
  cat tmp/lifetimes.log
  exit 1
fi
cat tmp/lifetimes.log
if grep -Eq 'ERROR:|previously freed' tmp/lifetimes.log; then
  exit 1
fi
grep -q '^Lifetime check passed' tmp/lifetimes.log
