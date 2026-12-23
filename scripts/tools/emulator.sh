#!/bin/sh
# Start the test emulator with the Mac graphics chip and install the app. Usage: sh scripts/tools/emulator.sh
# HZ=60 or RAM=2048 in front imitates another phone. Without "-gpu host" it draws on the CPU, and the game needs minutes to load.
cd "$(dirname "$0")/../.." || exit 1
sh scripts/tools/disk_check.sh || exit 1
SDK="${ANDROID_HOME:-$HOME/Library/Android/sdk}"; ADB="$SDK/platform-tools/adb -s emulator-5554"
export ADB
case "$ADB" in *" "*" "*" "*) echo "SDK path must not contain spaces"; exit 1;; esac
if ! pgrep -f qemu-system >/dev/null; then
  nohup "$SDK/emulator/emulator" -avd Pixel_8_Pro -port 5554 -no-window -no-audio -no-boot-anim -no-snapshot -no-metrics -gpu host -vsync-rate "${HZ:-120}" -memory "${RAM:-4096}" > tmp/emulator.log 2>&1 &
fi
i=0
until [ "$($ADB shell getprop sys.boot_completed 2>/dev/null)" = 1 ]; do
  i=$((i+1)); [ $i -gt 60 ] && { echo "FAIL: emulator did not start, see tmp/emulator.log"; exit 1; }; sleep 1
done
$ADB shell dumpsys SurfaceFlinger | grep GLES: | grep -q SwiftShader && { echo "FAIL: emulator draws on the CPU. Close it and run this again."; exit 1; }
$ADB install -r build/JungleCity.apk | tail -1
