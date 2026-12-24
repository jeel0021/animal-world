# Build some plants and take their pictures: sh scripts/tools/mac_check.sh run sh scripts/models/plant_try.sh nature neem
# Then open tmp/try/<Name>.png and look: front, right, back; left, top, and as a hero sees it.
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup --python-exit-code 1 -P scripts/models/plant_try.py -- "$@" 2>&1 | grep -E "Error|File|line"
$B -b --factory-startup -P scripts/models/plant_views.py -- tmp/try/Try.glb tmp/try 2>&1 | grep -E "PLANT|Error"
