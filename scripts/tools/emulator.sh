#!/bin/sh
# Start the test emulator with the Mac graphics chip and install the app. Usage: sh scripts/tools/emulator.sh
# It is a plain budget phone in a normal window: 720 x 1600, 60 Hz, 2 GB, 4 processor cores. For a big phone put
# SIZE=1344x2992 HZ=120 RAM=4096 in front. Without "-gpu host" it draws on the CPU, and the game needs minutes to load.
cd "$(dirname "$0")/../.." || exit 1
sh scripts/tools/disk_check.sh || exit 1
SDK="${ANDROID_HOME:-$HOME/Library/Android/sdk}"; ADB="$SDK/platform-tools/adb -s emulator-5554"
export ADB
case "$ADB" in *" "*" "*" "*) echo "SDK path must not contain spaces"; exit 1;; esac
if ! pgrep -f qemu-system >/dev/null; then
  nohup "$SDK/emulator/emulator" -avd Pixel_8_Pro -port 5554 -skin "${SIZE:-720x1600}" -cores 4 -no-audio -no-boot-anim -no-snapshot -no-metrics -gpu host -vsync-rate "${HZ:-60}" -memory "${RAM:-2048}" > tmp/emulator.log 2>&1 &
fi
i=0
until [ "$($ADB shell getprop sys.boot_completed 2>/dev/null)" = 1 ]; do
  i=$((i+1)); [ $i -gt 60 ] && { echo "FAIL: emulator did not start, see tmp/emulator.log"; exit 1; }; sleep 1
done
$ADB shell dumpsys SurfaceFlinger | grep GLES: | grep -q SwiftShader && { echo "FAIL: emulator draws on the CPU. Close it and run this again."; exit 1; }
case "${SIZE:-720x1600}" in 720x*) $ADB shell wm density 280;; *) $ADB shell wm density reset;; esac
$ADB install -r build/JungleCity.apk | tail -1
