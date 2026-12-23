# Tasks for helpers

The lead agent gives out these tasks, checks every result again and merges it. A helper takes one task and nothing else.

## Rules without exceptions

1. Read `AGENTS.md`, `doc/workflow.md`, `doc/writing.md` and your task here before you touch anything.
2. Work only in your own checkout and only on the files your task owns. Need a change anywhere else? Do not make it. Describe it in your report.
3. Never edit, by hand or by script, a check or its limits: `check_model.py`, `quality.py`, `quality.json`, `check_motion.py`, `app_test.py`, `lint.sh`. A check that fails means the model is wrong. If you believe the check is wrong, prove it in the report and leave the item open. Running a check may change `quality.json` in your checkout. Do not commit that file.
4. Never make a thing pass by leaving a part out, hiding a face, shrinking it, swapping its picture, or painting it one flat colour.
5. The picture in `concept/` is the law: same shape, parts, colours and proportions. If a picture is unclear or missing something, say so. Never invent, and never change a picture.
6. Open every check picture and every render yourself. For each item write one line in the report: what you looked at, what was wrong, what you changed. "Passed" without that line counts as not done.
7. Fix the build script, not the output. Running the script from a clean checkout must give the same result.
8. No Godot window, no emulator, no app build, no downloads, no new tools or packages, no asset from the internet.
9. At most two Blender processes at once. Run `sh scripts/tools/disk_check.sh` before you start and stop at DISK STOP.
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

## A · Buildings

Owns `scripts/models/hull.py`, `scripts/models/island_houses.py`, and `assets/<name>/` and `blender/<name>/` for its buildings.

Every picture in `concept/buildings/` from batches 10 to 15 becomes a finished model through `island_houses.py`. The simple ones are measured by `Hull.bands()` and already look right. Known faults:

- `terminal`, `factory`: the front picture is slanted. `stadium`: rows of blue seats are torn, the roof has no trusses. `blue_shed`: dark smears on the roof, posts too pale.
- `mahal`: the big dome is a drum and the small domes are pinched. Budget 1,200 triangles, it has 2,926.
- `fort_gate`: the balcony picture is on the round towers, the towers need their own paint all round. The opening must stay at least 4 m wide and 5 m high, straight through. `city_gate`: opening at least 7 m wide and 6 m high.
- `lake_house`: the ladder became wide stairs and the space under the floor is closed. It stands on posts with one narrow ladder. `watch_hut`: the open windows are filled with a white patch, the ladder is missing, legs lean slightly.
- `beach_cafe`: a pale bar floats across the side. `beach_house`, `village_house`, `hill_lodge`, `farm_barn`, `lake_house`: porches and balconies are painted flat. Set the wall back and stand the posts in front, without painting a post twice.
- `storage_tank`, `lighthouse`, `chimney`, `fort_tower`: a door, stair or ladder shows more than once around the tower. It may show once.
- Steps, planters and awnings run the whole width of `office`, `mall`, `city_shops`, `hill_lodge`, `beach_house`, `village_hut`. Keep them as wide as in the front view.

Still to build: `port_crane`, `cargo_ship`, `airliner`, `small_plane`, `metro_station`.

Budgets: small house 350 triangles, tower or hall 500, landmark 1,200, ship, crane and airliner 1,500. One atlas of 1024 each. The origin is on the ground, in the middle of the front wall, front towards -Y. Every building has simple solid boxes (`solid()`) that match it. Doorways and passages stay open.

Done when each one is stamped by `inspect.sh`, looked at from front left and back right beside its picture, and has no fault from the list.

## B · Small things

Owns `scripts/models/props.py`, new `scripts/models/prop_kit.py`, new `scripts/models/island_props.py`, `assets/island_props/`, `blender/island_props/`.

1. Move the engine of `props.py` into `prop_kit.py`, so a set is only a list of things. `props.py` must still give the same 48 props, same names and the same triangle count.
2. Build the 60 things on the sheets of batches 9 to 15 in `island_props.py`: `road_edge`, `road_city`, `road_bridge`, `props_port`, `props_factory`, `props_airport`, `props_waiting`, `props_city`, `village_farm`, `village_home`, `water_boats`, `water_props`, `beach_fun`, `jungle_props`, `hill_props`. Names and real sizes are in `concept/prompts.md`.

They go in three sets, each one atlas and one material: `IslandRoad` (road, port, factory, airport, waiting, city), `IslandVillage` (village, water, beach), `IslandWild` (jungle, hill). If a sheet has flowers, nets or leaves, the set needs cut-out paint, see `flora.py`.

Budgets: 20 to 150 triangles each, vehicles and boats 400. Origin on the ground in the middle. The long side of rails, fences, walls, jetties and bridge pieces is exactly the size in the prompt, so pieces join without a gap.

Done when all sets are stamped, each thing was looked at beside its picture, and a table lists name, set, size and triangles.

## C · Far buildings

Owns new `scripts/models/far_houses.py`, `assets/far_houses/`, `blender/far_houses/`.

From 100 m on, a building is a very light copy. Today that is a plain coloured box. Make one set `FarHouses`: one atlas of 2048 for all, one mesh per building, named exactly like the picture (`village_house`, `tower_glass`, `shop_house`, ...). Include all 34 buildings of batches 10 to 15 and the six of the Old City (`shop_house`, `sweet_shop`, `garage`, `apartment`, `haveli`, `chai_tapri`).

- 10 to 40 triangles each, landmarks up to 80. The outline and main colours must match the near model at 100 m: pitched, hipped, thatched, domed, round and stepped shapes stay recognisable. Gates and sheds stay open.
- Same origin, size and direction as the near model. Take the numbers from `houses.py` and `island_houses.py`. `two_views()` in `hull.py` finds the two views.
- Give atlas space by how often and how large it is seen: towers and landmarks more, huts less. No dark or see-through edge at the joins.

Done when the set is stamped and each one was looked at beside a render of its near model from the same place, 100 m away.
