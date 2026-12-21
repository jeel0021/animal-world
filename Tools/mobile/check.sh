#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
out="$PWD/../mobile-review"
device(){ adb -s emulator-5554 "$@"; }
device wait-for-device
test "$(device emu avd name|head -1|tr -d '\r')" = Pixel_8_Pro
pkg=org.monsoon.world
mkdir -p "$out/$1"
device install --no-incremental -r "$out/$1.apk"
device shell am force-stop "$pkg"
device shell monkey -p "$pkg" 1 > "$out/$1/launch.log"
sleep 2
pid=$(device shell pidof "$pkg"|tr -d '\r')
for i in {1..145}; do
 device logcat --pid="$pid" -d -v brief > "$out/$1/game.log"
 if grep -q 'MON done' "$out/$1/game.log"; then break; fi
 if ! device shell pidof "$pkg" > /dev/null; then break; fi
 sleep 2
done
grep -E 'MON (view|done|ready)|ERROR|SCRIPT ERROR|FATAL' "$out/$1/game.log"|head -20
device shell dumpsys meminfo "$pkg" > "$out/$1/mem.txt"
grep -q "MON done" "$out/$1/game.log"
ids=()
if grep -q "MON level 2" "$out/$1/game.log" || ! grep -q "MON level" "$out/$1/game.log"; then ids+=({0..4}); fi
if grep -q "MON level 0" "$out/$1/game.log"; then ids+=({5..9}); fi
for i in "${ids[@]}"; do device exec-out run-as "$pkg" cat files/v$i.png > "$out/$1/$i.png"; done
