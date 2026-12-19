#!/bin/sh
# Run from project root with a unique pass name as the first argument.
set -eu
for h in ${2:-720 1080}; do
 for i in ${3:-0 1 2}; do
  base="res://Review/Phase1/$1-${h}p-$((i+1))"
  godot --headless -s Tools/visual_receiver.gd -- "$base.jsonl" &
  receiver=$!
  sleep 0.45
  godot --quit-after 440 --ignore-error-breaks --remote-debug tcp://127.0.0.1:6158 --position 50,80 --resolution 480x270 -s Tools/phase1.gd -- "$base" "$h" "$i"
  wait "$receiver"
 done
done
