# Animal World: Jungle City · rules for every agent

An Indian open-world action game for phones, in the spirit of GTA, with many playable animal heroes. Godot 4.7, Compatibility renderer.

## Before you start

1. Read [status](doc/status.md) and the [plan](doc/plan.md), then the doc for your job: [workflow](doc/workflow.md) for any asset, [hero](doc/hero.md) for characters, rig and animation, [skins](doc/skins.md) for costumes by colour and event costumes, [map](concept/map.md) for the world, [coding](doc/coding.md) for scripts, [interface](doc/interface.md) for anything on screen, [testing](doc/testing.md) before calling anything done.
2. Run `git status`. If someone else's changes are there, stop and ask. One agent edits a folder at a time. Helpers work in their own checkout, see Helpers.
3. Run `sh scripts/tools/mac_check.sh`. If it says DISK STOP, stop. Follow the Machine check rule below for everything heavy.

## Rules

**Machine check.** Must follow, by the author's order, on the Mac and on every other machine. Storage and memory are checked **before and after** every heavy run: Blender, bake, build, export, install, download, long check, emulator and phone test.

- Start it with `sh scripts/tools/mac_check.sh run <command>`. It waits for its turn, checks storage and memory, runs the command, checks again and says how much disk it used. The app build and the touch tests do this by themselves.
- On an emulator or phone: `sh scripts/tools/mac_check.sh phone` before installing and after testing.
- DISK STOP or PHONE STOP: do not start, or stop at once. MEMORY LOW: close heavy work first. Limits are 15 GB of disk and 20 % of memory free. Never lower them.
- If a run used more than 1 GB, clear your scratch or say in the report what stays and why.
- Put the BEFORE and AFTER lines in your report. A heavy run without them does not count as done.

**Disk.** The Mac must always keep at least 15 GB free. Check before builds, bakes, exports and downloads. Clear your scratch with `sh scripts/tools/clean.sh` when you finish. Never delete anything outside this project to make room. Tell the author what is large and let them decide.

**Folders.** Every file has one home. Nothing new goes in the project root.

| Folder | Holds |
|---|---|
| `concept/` | game design, map plan and approved images |
| `blender/<name>/` | saved .blend sources |
| `assets/<name>/` | what the game loads: model, textures, material |
| `world/` | ground, map tiles and world scenes |
| `scripts/` | game code |
| `scripts/hero/`, `scripts/models/`, `scripts/tools/` | reusable build and check tools: heroes, everything else that is modelled, app |
| `app/` | the app: all interface code and interface art |
| `host/` | the Godot side of the link between app and game |
| `tmp/` | your one-off scripts, renders and logs. Ignored by git, can be wiped any time |
| `build/` | exported APKs only. Ignored by git |

A script that will be used again goes in `scripts/`. Everything else goes in `tmp/`. No backup, review, old or v2 folders, because git keeps history.

**Interface.** Every button, menu, HUD, label, icon and splash is made in the app, in `app/src/ui/`, with its art in `app/assets/`. Never build interface in Godot. Godot draws only the 3D world and the 3D hero turntable. This is the author's final decision. The look is our own minimal style: smoked-glass circles and pills, thin cream line icons, one marigold accent. Follow [interface](doc/interface.md), and never copy another game or kit.

**Reuse.** By the author's order, use what the game already has before making anything. Every object is in [things](doc/things.md): place it, turn it, recolour it, combine it. Shops, streets, missions and vehicles share the same objects, and nothing is modelled twice. Only when something is truly missing, and nothing we own can stand in for it, may a new one be made, after a yes from the lead agent, and then so that it can be reused everywhere. After adding one, run `python3 scripts/models/catalogue.py`.

**Images.** Pictures come first, for everything: concept, then model, then its place in the game. A picture is made from a prompt that the author passes on or the lead agent sends. Mesh, UV, rig, materials, animation and code are built in this project. Prompts wait in [prompts](concept/prompts.md).

**All views.** Must follow, for every object in the game, by the author's order. Before anything is modelled, the image agent draws it with its image tool as an engineering drawing: **front, right, back, left and top**, and the **bottom** whenever it can be seen from below. All views at one scale and matching each other. A view that is missing is ordered first. No agent guesses it, stretches another view over it, or mirrors a side instead. See [source pictures](doc/workflow.md#source-pictures).

**Quality.** This applies to every object in the game, without being asked. Build by the drawing rules and pass the quality check in [workflow](doc/workflow.md): closed corners, clean mask, even UV, nothing sticking out. The app does not build while a model is unchecked. Look at its check picture from all four corners before calling it done, and never loosen the check to pass.

**Contact.** Everything a body uses or stands on is really touched: hands, feet, hips, wheels and ground. Follow Contact in [workflow](doc/workflow.md) for every new thing.

**Testing.** Test only the real app on the Android emulator, by touch, as in [testing](doc/testing.md). Do not open Godot or run the game on the Mac to test. This is the author's decision.

**Helpers.** One lead agent plans, checks, tests and merges. Builders make assets, testers test the app. Each takes one task from [tasks](doc/tasks.md) and keeps its rules. Only the lead builds the app and decides that something is done. One agent uses the emulator at a time, and a tester uses it only while the lead has handed it over.

**Phases.** Work on one phase of the [plan](doc/plan.md) at a time. Finish it, show the author, and wait for a yes.

**Git.** Small commits on `main`, with a plain message saying what changed. Never put an agent or AI name in commits, code or docs credits lines. Push only when the author asks.

**Honesty.** Look at a render or screenshot before you say something looks good. Report what you measured and on which device. Mark the rest as untested. See [writing](doc/writing.md).

**Replacing.** When a new asset replaces an old one, delete the old files, code and docs in the same commit.

**Locked.** The hero style, HeroRig bone names, clip names and socket names are shared by everything. Change them only when the author asks.
