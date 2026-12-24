#!/bin/sh
# Disk and memory of the Mac before heavy work: Blender, bakes, builds, the emulator.
# Usage: sh scripts/tools/mac_check.sh          say how it is, fail when the disk is short
#        sh scripts/tools/mac_check.sh wait     also wait for a turn: at most 4 Blenders on the whole Mac, 2 beside the emulator, and enough free memory
#        sh scripts/tools/mac_check.sh watch    one line every 30 seconds until stopped
DISK=15     # GB that must stay free
MEMORY=20   # percent that must stay free
BLENDERS=4
QUIET="/Users/$(id -un)/.monsoon_quiet"   # while this file is there and under 15 minutes old, the lead is timing the game

look() {
  FREE=$(df -g "$(dirname "$0")" | awk 'NR==2 {print $4}')
  MEM=$(memory_pressure -Q | awk '/percentage/ {print int($NF)}')
  SWAP=$(sysctl -n vm.swapusage | awk '{print int($6)}')
  BUSY=$(pgrep -x Blender | wc -l | tr -d ' ')
  LIMIT=$BLENDERS
  pgrep -f qemu-system >/dev/null && LIMIT=2   # the emulator needs the processor too
  [ -n "$(find "$QUIET" -mmin -15 2>/dev/null)" ] && LIMIT=0
  LINE="disk ${FREE} GB free, memory ${MEM}% free, ${SWAP} MB swapped, ${BUSY} Blender, load $(sysctl -n vm.loadavg | awk '{print $2}')"
}
look
if [ "$1" = watch ]; then
  while :; do echo "$(date +%H:%M:%S) $LINE"; sleep 30; look; done
fi
if [ "$1" = wait ]; then
  TRY=0
  while [ "$BUSY" -ge "$LIMIT" ] || [ "$MEM" -lt "$MEMORY" ]; do
    TRY=$((TRY + 1))
    [ "$TRY" -gt 120 ] && { echo "MAC BUSY after 20 minutes: $LINE"; exit 2; }
    sleep $((8 + $$ % 5)); look
  done
fi
if [ "$FREE" -lt "$DISK" ]; then
  echo "DISK STOP: $LINE. ${DISK} GB required. Run sh scripts/tools/clean.sh, then ask the author."; exit 1
fi
[ "$MEM" -lt "$MEMORY" ] && echo "MEMORY LOW: $LINE. Close heavy work first." || echo "MAC OK: $LINE"
exit 0
