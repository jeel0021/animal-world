#!/bin/sh
# Storage and memory of this machine before and after heavy work: Blender, bakes, builds, tests, the emulator.
# Usage: sh scripts/tools/mac_check.sh              say how it is, fail when the disk is short
#        sh scripts/tools/mac_check.sh wait         also wait for a turn: at most 4 Blenders on the whole machine, 2 beside the emulator, and enough free memory
#        sh scripts/tools/mac_check.sh run <cmd>    must be used for heavy work: wait, check, run the command, check again and say what it used
#        sh scripts/tools/mac_check.sh phone        storage and memory of the connected emulator or phone
#        sh scripts/tools/mac_check.sh watch        one line every 30 seconds until stopped
DISK=15     # GB that must stay free
MEMORY=20   # percent that must stay free
PHONE=1500  # MB of storage a phone or emulator needs for a new app and its logs
BLENDERS=4
QUIET="/Users/$(id -un)/.monsoon_quiet"   # while this file is there and under 15 minutes old, the lead is timing the game

look() {
  FREE=$(df -Pk "$(dirname "$0")" | awk 'NR==2 {print int($4 / 1048576)}')
  if [ "$(uname)" = Darwin ]; then
    MEM=$(memory_pressure -Q | awk '/percentage/ {print int($NF)}')
    SWAP=$(sysctl -n vm.swapusage | awk '{print int($6)}')
    LOAD=$(sysctl -n vm.loadavg | awk '{print $2}')
  else
    MEM=$(awk '/^MemTotal/ {t=$2} /^MemAvailable/ {a=$2} END {print int(a * 100 / t)}' /proc/meminfo)
    SWAP=$(awk '/^SwapTotal/ {t=$2} /^SwapFree/ {f=$2} END {print int((t - f) / 1024)}' /proc/meminfo)
    LOAD=$(cut -d' ' -f1 /proc/loadavg)
  fi
  BUSY=$(pgrep -x Blender | wc -l | tr -d ' ')
  LIMIT=$BLENDERS
  pgrep -f qemu-system >/dev/null && LIMIT=2   # the emulator needs the processor too
  [ -n "$(find "$QUIET" -mmin -15 2>/dev/null)" ] && LIMIT=0
  LINE="disk ${FREE} GB free, memory ${MEM}% free, ${SWAP} MB swapped, ${BUSY} Blender, load ${LOAD}"
}

verdict() {
  if [ "$FREE" -lt "$DISK" ]; then
    echo "DISK STOP: $LINE. ${DISK} GB required. Run sh scripts/tools/clean.sh, then ask the author."; return 1
  fi
  [ "$MEM" -lt "$MEMORY" ] && echo "MEMORY LOW: $LINE. Close heavy work first." || echo "MAC OK: $LINE"
  return 0
}

if [ "$1" = phone ]; then
  ADB=$(command -v adb || echo "$HOME/Library/Android/sdk/platform-tools/adb")
  LEFT=$("$ADB" shell df -k /data | awk 'NR==2 {print int($4 / 1024)}')
  [ -z "$LEFT" ] && { echo "NO PHONE: nothing connected"; exit 1; }
  RAM=$("$ADB" shell cat /proc/meminfo | awk '/^MemTotal/ {t=$2} /^MemAvailable/ {a=$2} END {print int(a / 1024) " of " int(t / 1024)}')
  LINE="storage $LEFT MB free, memory $RAM MB free"
  [ "$LEFT" -lt "$PHONE" ] && { echo "PHONE STOP: $LINE. $PHONE MB of storage required."; exit 1; }
  echo "PHONE OK: $LINE"; exit 0
fi

look
if [ "$1" = watch ]; then
  while :; do echo "$(date +%H:%M:%S) $LINE"; sleep 30; look; done
fi
if [ "$1" = wait ] || [ "$1" = run ]; then
  TRY=0
  while [ "$BUSY" -ge "$LIMIT" ] || [ "$MEM" -lt "$MEMORY" ]; do
    TRY=$((TRY + 1))
    [ "$TRY" -gt 120 ] && { echo "MAC BUSY after 20 minutes: $LINE"; exit 2; }
    sleep $((8 + $$ % 5)); look
  done
fi
if [ "$1" = run ]; then
  shift
  echo "BEFORE $(verdict)"; verdict >/dev/null || exit 1
  WAS=$FREE
  "$@"; CODE=$?
  look; echo "AFTER $(verdict)"; echo "USED $((WAS - FREE)) GB of disk"
  verdict >/dev/null || { [ "$CODE" = 0 ] && CODE=3; }
  exit "$CODE"
fi
verdict
