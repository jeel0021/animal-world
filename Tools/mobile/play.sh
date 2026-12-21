#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
dir="$PWD/../mobile-review"
device(){ adb -s emulator-5554 "$@"; }
device wait-for-device
test "$(device emu avd name|head -1|tr -d '\r')" = Pixel_8_Pro
pkg=org.monsoon.world
mkdir -p "$dir/$1"
device install --no-incremental -r "$dir/$1.apk"
device shell am force-stop "$pkg"
device shell am start -n "$pkg/com.godot.game.GodotAppLauncher"
sleep 2
pid=$(device shell pidof "$pkg"|tr -d '\r')
for i in {1..30}; do
 device logcat --pid="$pid" -d -v brief > "$dir/$1/game.log"
 if grep -q 'MON playable' "$dir/$1/game.log"; then break; fi
 sleep 3
done
sleep 3
device exec-out screencap -p > "$dir/$1/start.png"
device shell dumpsys meminfo "$pkg" > "$dir/$1/mem.txt"
grep -E 'ERROR|MON playable|FATAL' "$dir/$1/game.log"|head
