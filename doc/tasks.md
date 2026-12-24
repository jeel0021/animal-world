# Tasks for helpers

The lead agent gives out these tasks, checks every result again and merges it. A helper takes one task and nothing else.

## Rules without exceptions

1. Read `AGENTS.md`, `doc/workflow.md`, `doc/writing.md` and your task here before you touch anything.
2. Work only in your own checkout and only on the files your task owns. Need a change anywhere else? Do not make it. Describe it in your report.
3. Never edit, by hand or by script, a check or its limits: `check_model.py`, `quality.py`, `quality.json`, `check_motion.py`, `app_test.py`, `lint.sh`. A check that fails means the model is wrong. If you believe the check is wrong, prove it in the report and leave the item open. Running a check may change `quality.json` in your checkout. Do not commit that file.
4. Never make a thing pass by leaving a part out, hiding a face, shrinking it, swapping its picture, or painting it one flat colour.
5. No model without all its views: front, right, back, left, top, and bottom when it can be seen. A missing view goes back to the lead. The pictures in `concept/` are the law: same shape, parts, colours and proportions. If a picture is unclear or missing something, say so. Never invent, and never change a picture.
6. Open every check picture and every render yourself. For each item write one line in the report: what you looked at, what was wrong, what you changed. "Passed" without that line counts as not done.
7. Fix the build script, not the output. Running the script from a clean checkout must give the same result.
8. No Godot window, no emulator, no app build, no downloads, no new tools or packages, no asset from the internet.
9. One Blender process at a time for each helper, started with `sh scripts/tools/mac_check.sh run ...`, which checks storage and memory before and after. Copy both lines into the report. Stop at DISK STOP. See Machine check in [the rules](../AGENTS.md).
10. Scratch goes in `tmp/`. No backup, old, test or v2 files. Nothing new in the project root.
11. Commit small steps in your checkout with plain messages that say what changed. No agent, tool or company name in commits, code or docs. Never push, rebase, reset or touch another branch.
12. Not finished is fine, hidden is not. List what is open, untested or guessed. A wrong "done" costs the whole task.

**The report**, at the end: branch and last commit, a table with every item (triangles, size in metres, background %, stretched %, looked at yes or no, state), what is open, what you need from others.

## Testers

A tester plays the app that is already installed on the emulator and reports what is wrong. Rules 1, 10 and 12 hold, and these replace the rest:

1. Change nothing: no code, assets, docs, checks or git. No build, install, download or push. Write only to `tmp/`.
2. Drive the app only by touch through `agent-device`. `adb` is only for reading logs.
3. Keep the emulator only for the time of the task. Stop when the lead asks for it back.
4. A fault counts when it is seen twice, or once with a picture or log line. Give for each: place, exact steps, what should happen, what happened, picture path, log line.
5. Never write PASS for something you did not do in this run. Copy the last lines of every script as they are.
6. Do not guess the cause and do not suggest that a fault is normal. The lead decides.

## D · Buildings to the quality of their pictures

The author looked at the island buildings and rejected them. The automatic check was green, so green is not enough. Three groups work at the same time, each owns only its group.

**Owns:** the functions of its own buildings in `scripts/models/island_houses.py` (group 1 also `houses.py`), and `assets/<name>/`, `blender/<name>/` for them. `kit.py`, `house.py`, `hull.py`, `exam.*` and all checks belong to the lead. A helper method you need goes above your functions in `island_houses.py`, with your group in its docstring.

**What is ready:** `hull.py` has `bar`, `rail`, `ladder` and `spiral` for real rails, ladders and round stairs, `timber`, `box`, `section`, `swatch` and `turret`. `flat()` paints every upward face from the top picture `concept/buildings/top_*.webp` as soon as it exists, front at the bottom. Leaning paint and eaten blue-grey paint are mended at the source.

**A building is done when all of this is true:**

1. Top: the roof is the roof of the top picture. Real parapet with thickness and a floor behind it, real slopes, hips, domes, sheets. Never wall paint, never blurry, never one empty colour.
2. Everything that stands out in the picture stands out in the model: stairs, ladders, rails, pipes, balconies, canopies, posts, brackets, planters, pots, chimneys, awnings, drums. It is built, at its place, once, and touches what carries it. Its flat drawing on the wall behind is covered with clean wall paint, so nothing shows twice.
3. Front and side renders lie on the picture: same outline within 2 percent, same windows and doors, straight lines straight.
4. Sides of posts, steps, planters and beams wear their own material, not a slice of wall or window. The back wears the back picture and the left side the left picture, `<name>_back.webp`. `back()` and `side()` take them by themselves once the file is there and `reach` is set.
5. No light lines, slits, floating slabs or torn corners between parts. Parts go into each other by 2 to 4 cm.
6. The paint is equally sharp everywhere a person can stand near. No piece is blown up.
7. Triangles: small house 700, tower or hall 1,000, landmark 1,800, ship, crane, airliner 2,000. Spend them on what is seen, not on hidden faces. One atlas of 1024. A landmark may use 2048 when 1024 is visibly blurred, say so.
8. Origin, size, direction, `solid()` boxes and open passages stay as they are: gates at least 4 x 5 m (`fort_gate`) and 7 x 6 m (`city_gate`). Real stairs that lead somewhere get solids too.

**How, one building at a time:** open the picture large and list its parts. Build. `sh scripts/models/exam.sh <name>` and open `tmp/ex/<name>.jpg`. Go through points 1 to 8 one by one, write down each fault, fix, look again. Expect three rounds or more. Then `sh scripts/models/inspect.sh <name>/<Model>`, commit, next. Do not judge from a small picture.

### Group 1 · City

`tower_flats` the front is ruined: balconies, cornices and door lean; balconies need real floors, fronts and rails. `tower_glass` light lines at the ledges, glass paint on sloped ledges. `tower_round` the glass corner is a round drum in the picture, here it is steps, roof smeared. `office` planter boxes need green on top, canopy brackets, side windows cut off at the bottom. `mall` red roof slab floats, back stretched, canopy side. `city_shops` light lines, pots smeared, door lines bent, base flares. `metro_station` real stair flights with rails and side walls, thick columns with capitals, planter plants stand up, broken corner at the side glass. `stadium` rows of seats with gaps for the stairs, trusses like the picture, roof too white and empty. `shop_house`, `sweet_shop`, `garage`, `apartment`, `haveli`, `chai_tapri` are older models: give `House(..., reach=...)` the footprint so the new roof is used, make rails and stairs real, otherwise keep them.

### Group 2 · Village, beach, hills, old stone

`village_house` tiles three times too large, two slopes with gable ends as in the side and top views, gap under the porch roof, posts. `village_hut` thatch cut at the hips, posts. `farm_barn` hole under the gable, floating patch in the loft. `lake_house` tiles too large, roof gap, middle posts and porch rail missing, one narrow ladder. `beach_house` posts are flat boards, arches cut by gaps, shutters. `beach_cafe` back is a stretched pot, floor smeared, steps. `hill_lodge` balcony drawn twice, wavy back roof, planters. `watch_hut` arches above the windows, rope ties, real ladder, brackets slant. `mahal` cupolas on real posts with arches between, balconies. `fort_gate` the broken wall top is a zigzag slab: build the broken battlements and the rubble steps of the side view, tower tops are open with a floor, the passage has its arch. `fort_tower` broken battlements, pavilion posts and arches, door once. `city_gate` side band blown up, upper walls bent, finials round. `hideout` see-through lines, warped timber, red lid on the rock.

### Group 3 · Industry, port, airport, towers

`storage_tank` the stair is only painted: real `spiral` once round the tank with yellow side, treads, rail and brackets, two real pipes with clamps, lid with rim, no seam or repeated stains. `chimney` real rail walks on brackets, real caged ladder, open flue, base sides. `lighthouse` gallery rail, dome smear, door frame. `control_tower` eight-sided cab, gallery rails, lines at every floor. `step_tower` light lines between storeys, stray door piece on the back. `dam` tapered buttresses, real winch, rails on all sides, sharp concrete. `factory` sawtooth roofs in metal sheet, frames stand out. `warehouse` roof, real lamps, back at natural scale. `blue_shed` ribbed sheet roof, beams under it, braces. `hangar` arched ribbed roof, windows on the side at the height of the picture, inside walls sharp. `terminal` repeated roof seams. `port_crane` jib and braces are plain yellow: rivets and wear as in the picture, scalloped arches between the legs missing, drum is a box, ladder with landings, rails. `cargo_ship` bridge wings torn, round funnel, hooks, masts, rails, windows on the roof. `airliner` torn tail edge, fin front, oval windows, wheels, wing tips. `small_plane` the wing has a rounded section, struts meet wing and body, propeller, torn nose.
