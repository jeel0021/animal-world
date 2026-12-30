# Empty the app before a test: no old save, no shader cache, nothing left from the last run. Run it before every
# launch that is looked at or measured. Usage: sh scripts/tools/fresh_app.sh [save.json]
# With a save, the file is put back afterwards, only so the test can reach a place.
ADB=${ADB:-$HOME/Library/Android/sdk/platform-tools/adb}
P=com.multicodegenius.junglecity
$ADB shell am force-stop $P
$ADB shell pm clear $P >/dev/null || exit 1
if [ -n "$1" ]; then
  $ADB root >/dev/null && $ADB wait-for-device
  $ADB shell "mkdir -p /data/data/$P/files"
  $ADB shell "cat > /data/data/$P/files/save.json" < "$1"
  $ADB shell "chown -R \$(stat -c %u:%g /data/data/$P) /data/data/$P/files"
fi
