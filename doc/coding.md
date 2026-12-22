# Coding

- Read the whole file before changing it. Match its style.
- Make the smallest change that fully solves the task. Fix the cause, not the symptom.
- Use typed GDScript: snake_case for functions and variables, PascalCase for classes, typed parameters and returns.
- One job per script. Past about 400 lines, split it. `game_ui.gd` and `vehicle_controller.gd` are already over, so split them when you next work on them.
- Data goes in one table, not in `if` chains. Heroes live in `scripts/heroes.gd`. A new hero, vehicle or district should be one new entry.
- Use signals when other scenes need to know something happened.
- Load shared things once. Never create nodes, materials or meshes every frame. Pool anything spawned often.
- Comments explain why. Delete dead code, unused files and old names. Search for a path before deleting or renaming it, including `export_presets.cfg` and `app/`.
- Tools in `scripts/hero` and `scripts/tools` run from the project folder, write scratch only to `tmp/`, and exit with an error when something fails.
- Prefer what Godot already has. Ask the author before adding a dependency, plugin or outside asset.
- The React Native app talks to Godot through `host/bridge.gd`. Change both sides in the same commit.

Finish with the [tests](testing.md). An error in the log is a failure even when the exit code is zero.
