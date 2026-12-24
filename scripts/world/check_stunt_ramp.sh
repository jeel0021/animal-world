#!/bin/sh
# Run the stock bike through the stunt start at two tick rates.
set -eu
cd "$(dirname "$0")/../.."
mkdir -p tmp
for rate in 30 60; do
	log="tmp/stunt_ramp_${rate}.log"
	if ! sh scripts/tools/mac_check.sh run "${GODOT_BIN:-godot}" --headless --fixed-fps "$rate" --script scripts/world/check_stunt_ramp.gd -- "$rate" >"$log" 2>&1; then
		cat "$log"
		exit 1
	fi
	cat "$log"
	if grep -Eq 'ERROR:|previously freed' "$log"; then
		exit 1
	fi
done
