#!/bin/sh
# Compile every game script without running the game. The app build does not stop at a script error, so build_app.py calls this first.
cd "$(dirname "$0")/../.." || exit 1
G="${GODOT_BIN:-godot}"; bad=0
for f in $(git ls-files -co --exclude-standard 'world/*.gd' 'scripts/*.gd' 'host/*.gd'); do echo "$f"; done | xargs -P 6 -I{} sh -c "'$G' --headless --path . --check-only --script {} 2>&1 | grep -A1 -E 'SCRIPT ERROR|Parse Error|Compile Error'" > tmp/lint.log
[ -s tmp/lint.log ] && { sort -u tmp/lint.log | head -20; echo "SCRIPTS HAVE ERRORS"; exit 1; }; echo "SCRIPTS OK"
