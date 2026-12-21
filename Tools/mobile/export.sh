#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
out="$PWD/../mobile-review"
stage="$out/stage"
mkdir -p "$stage"
rsync -ac Assets Kit World "$stage/"
cp Tools/layout.gd "$stage/"
mkdir -p "$stage/Tools"
mv "$stage/layout.gd" "$stage/Tools/"
cp export_presets.cfg "$stage/"
sed -e '/^_mcp_game_helper=/d' -e '/^enabled=.*godot_ai/d' project.godot > "$stage/project.godot"
if ! grep -q 'textures/vram_compression/import_etc2_astc' "$stage/project.godot"; then
 printf '\n[rendering]\ntextures/vram_compression/import_etc2_astc=true\n' >> "$stage/project.godot"
fi
if [ "$1" = bench ]; then
 sed -i '' '2i\
var benchmark_move=0.
' "$stage/World/walk.gd"
 sed -i '' 's/key(KEY_S)-key(KEY_W)/key(KEY_S)-key(KEY_W)+benchmark_move/' "$stage/World/walk.gd"
 cp Tools/mobile/probe.gd "$stage/"
 printf '\n[autoload]\nMobileProbe="*res://probe.gd"\n' >> "$stage/project.godot"
elif [ -f "$stage/probe.gd" ]; then
 mv "$stage/probe.gd" "$out/last-probe.gd"
fi
cd "$stage"
godot --headless --path . --export-debug Android "$out/$2.apk" > "$out/$2-export.log" 2>&1
