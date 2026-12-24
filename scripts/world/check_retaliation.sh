#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
mkdir -p tmp
for fps in 30 60; do
  log="tmp/retaliation_$fps.log"
  if ! sh scripts/tools/mac_check.sh run "${GODOT_BIN:-godot}" --headless --fixed-fps "$fps" --script scripts/world/check_retaliation.gd >"$log" 2>&1; then
    grep -E '^(BEFORE|AFTER|SUMMARY|ERROR|SCRIPT ERROR)' "$log"
    exit 1
  fi
  grep -E '^(BEFORE|AFTER|SUMMARY|Retaliation check passed)' "$log"
  if grep -Eq 'ERROR:|previously freed' "$log" || ! grep -q '^Retaliation check passed' "$log"; then
    exit 1
  fi
done
