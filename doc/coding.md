# Coding

- Read the whole file before changing it. Match its style.
- Make the smallest change that fully solves the task. Fix the cause, not the symptom.
- Use typed GDScript: snake_case for functions and variables, PascalCase for classes, typed parameters and returns.
- One job per script. Past about 400 lines, split it. `vehicle_controller.gd` is already over, so split it when you next work on it.
- Data goes in one table, not in `if` chains. Heroes live in `scripts/heroes.gd`. A new hero, vehicle or district should be one new entry.
- Use signals when other scenes need to know something happened.
- Load shared things once. Never create nodes, materials or meshes every frame. Pool anything spawned often.
- A new shader or a new kind of material goes into the list in `world/first_look.gd`. The phone prepares each kind the first time it is drawn, and that stops the picture for about 2 seconds on the emulator. The list draws all of them behind the loading picture. Prefer an existing shader.
- Comments explain why. Delete dead code, unused files and old names. Search for a path before deleting or renaming it, including `export_presets.cfg` and `app/`.
- Tools in `scripts/hero` and `scripts/tools` run from the project folder, write scratch only to `tmp/`, and exit with an error when something fails.
- Prefer what Godot already has. Ask the author before adding a dependency, plugin or outside asset.

## Interface

All interface lives in the app (`app/src/ui/`, plain JavaScript). Godot has no buttons, menus, labels or icons. The look and layout rules are in [interface](interface.md).

1. Draw the control in `app/src/ui/`. It calls `command(action, value)`.
2. `host/bridge.gd` checks the value and emits the matching signal in `scripts/commands.gd`.
3. The game acts on the signal. Text for the player goes back with `commands.say()`, and live values go in the bridge's state message.

Change all sides in the same commit.

Finish with the emulator [test](testing.md). An error in the log is a failure even when the exit code is zero.

## Plants

Every plant is a real model made with `scripts/models/plant.py`: solid trunk, forked branches, closed leaf masses inside, and leafy twigs that grow out of them. No whole plant pressed on crossed cards.

- `Name` has every twig. `Name_Mid` is the light model of the same tree, at most 120 triangles. Farther away stands its picture.
- `world/island.gd` draws the few trees right around the camera with every twig, one group for each kind (`DETAIL`), and all others as `Name_Mid`. The shader hides the light model where the detailed one stands.
- Plants of the Old City and the practice park lie joined in one mesh (`Things.merge`). `UV2` holds the place of each tree, so the same swap works there.
- Wind is in the corner colours, read by `assets/island/Tree.gdshader`: R the whole plant (0 at the foot, 1 at the top), G the branch (0 at its fork, 1 at its end), B the leaf edge (0 on wood), A a number of its own for every branch, always 0.05 to 0.90. A thing without colours stands still.
- Try one plant and look at it from six sides: `sh scripts/tools/mac_check.sh run sh scripts/models/plant_try.sh nature neem`, then open `tmp/try/Neem.png` and `tmp/try/Neem_Mid.png`.

Nearby ground cover lives in `world/grass.gd`. It reuses Grass_Mid and RiceTuft in three fixed MultiMeshes for wild grass, green paddy and ripe grain. Ground height, water, slope, roads, paved lanes and building footprints decide placement; quality changes reach and density. The old foot scatter keeps only leaves and pebbles.
