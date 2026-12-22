#!/bin/sh
# Stop before heavy work if the Mac has less than 15 GB free. Usage: sh scripts/tools/disk_check.sh
MIN=15
FREE=$(df -g "$(dirname "$0")" | awk 'NR==2 {print $4}')
if [ "$FREE" -lt "$MIN" ]; then
  echo "DISK STOP: ${FREE} GB free, ${MIN} GB required. Run sh scripts/tools/clean.sh, then ask the author."; exit 1
fi
echo "DISK OK: ${FREE} GB free (minimum ${MIN} GB)"
