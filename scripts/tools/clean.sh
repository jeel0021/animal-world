#!/bin/sh
# Empty this project's scratch folder. Add --builds to remove exported builds too. Touches nothing outside the project.
cd "$(dirname "$0")/../.." || exit 1
find tmp -mindepth 1 ! -name .gdignore -delete
[ "$1" = "--builds" ] && find build -mindepth 1 ! -name .gdignore -delete
find scripts -name __pycache__ -type d -prune -exec rm -rf {} +
sh scripts/tools/disk_check.sh
