#!/bin/sh
# Start the test emulator with the Mac graphics chip and install the app. Usage: sh scripts/tools/emulator.sh
# A plain budget phone in a normal window, like the author's own: Android 11, 720 x 1600, 60 Hz, 2 GB, 4 processor cores.
# RAM=1536 in front makes it smaller. BIG=1 is a new large phone: Android 17, 1344 x 2992, 120 Hz, 4 GB. Without "-gpu host" it draws on the CPU, and the game needs minutes to load.
cd "$(dirname "$0")/../.." || exit 1
sh scripts/tools/mac_check.sh || exit 1
SDK="${ANDROID_HOME:-$HOME/Library/Android/sdk}"; ADB="$SDK/platform-tools/adb -s emulator-5554"
export ADB
case "$ADB" in *" "*" "*" "*) echo "SDK path must not contain spaces"; exit 1;; esac
if [ -n "$BIG" ]; then AVD=Pixel_8_Pro; HZ=${HZ:-120}; RAM=${RAM:-4096}; else AVD=Budget_Phone; HZ=${HZ:-60}; RAM=${RAM:-2048}; fi
if ! pgrep -f qemu-system >/dev/null; then
  nohup "$SDK/emulator/emulator" -avd $AVD -port 5554 -cores 4 -no-audio -no-boot-anim -no-snapshot -no-metrics -gpu host -vsync-rate $HZ -memory $RAM > tmp/emulator.log 2>&1 &
fi
i=0
# A call made while the phone starts can hang for ever, so each one gets five seconds.
until [ "$(perl -e 'alarm 5; exec @ARGV' $ADB shell getprop sys.boot_completed 2>/dev/null)" = 1 ]; do
  i=$((i+1)); [ $i -gt 60 ] && { echo "FAIL: emulator did not start, see tmp/emulator.log"; exit 1; }; sleep 1
done
$ADB shell dumpsys SurfaceFlinger | grep GLES: | grep -q SwiftShader && { echo "FAIL: emulator draws on the CPU. Close it and run this again."; exit 1; }
# Always a fresh app: old data and shader cache hide slow launches, first-run stutter and low frame rates.
$ADB uninstall com.multicodegenius.junglecity >/dev/null 2>&1 || true
$ADB install build/JungleCity.apk | tail -1
