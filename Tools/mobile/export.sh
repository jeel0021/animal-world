#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
out="$PWD/build"
mkdir -p "$out"
touch "$out/.gdignore"
stage=$(mktemp -d "$out/.stage.XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
rsync -ac Assets Kit World "$stage/"
mkdir -p "$stage/Tools"
cp Tools/layout.gd "$stage/Tools/"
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
fi
cd "$stage"
godot --headless --path . --export-debug Android "$out/$2.apk" > "$out/$2-export.log" 2>&1
cd "$out"
shasum -a 256 "$2.apk" > "$2.apk.sha256"
