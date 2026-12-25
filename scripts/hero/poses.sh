#!/bin/bash
# Poses of the hero picker. Usage: bash scripts/hero/poses.sh [Eagle Lion ...] [pictures]
# Solves the named characters, or all of them, three at a time, then packs every pose into HeroPoses.res.
cd "$(dirname "$0")/../.." || exit 1; export PYTHONDONTWRITEBYTECODE=1
export EXTRA=""; names=(); for a in "$@"; do [ "$a" = pictures ] && EXTRA=pictures || names+=("$a"); done
[ ${#names[@]} = 0 ] && names=(Tiger Tigress Bear SheBear Stag Doe TigerKurta TigressJacket Rhino Peahen Macaque Nilgai Buffalo Fox Goat Langur Lion Lioness Wolf BuffaloCow SheGoat LangurNurse SheWolf Eagle Parrot Peacock)
one() {
  case $1 in
    Tigress*|Peahen|Fox|Lioness|SheGoat|LangurNurse|SheWolf|Parrot) z="tigress Female";; Bear|Rhino|Buffalo) z="bear Bear";;
    SheBear|BuffaloCow) z="shebear SheBear";; Stag) z="stag Stag";; Doe) z="doe Doe";; *) z="tiger Male";;
  esac
  blender -b --factory-startup --python-exit-code 1 -P scripts/hero/poses.py -- "$1" $EXTRA $z >"tmp/poses/$1.log" 2>&1 || echo "FAILED $1"
  grep -E "^POSE|Error" "tmp/poses/$1.log"
}
export -f one; mkdir -p tmp/poses
printf '%s\n' "${names[@]}" | xargs -P 3 -I{} bash -c 'one {}' | tee tmp/poses/all.log
! grep -qE "FAILED|ISSUES|Error" tmp/poses/all.log || exit 1
godot --headless --path . --script scripts/hero/pack_poses.gd 2>&1 | grep -E "^PACKED|ERROR: [^0-9P]" 
