# Animal World: Jungle City · rules for every agent

An Indian open-world action game for phones, in the spirit of GTA, with many playable animal heroes. Godot 4.7, Compatibility renderer.

## Before you start

1. Read [status](doc/status.md), then the doc for your job: [workflow](doc/workflow.md) for any asset, [hero](doc/hero.md) for characters, rig and animation, [map](concept/map.md) for the world, [coding](doc/coding.md) for scripts, [testing](doc/testing.md) before calling anything done.
2. Run `git status`. If someone else's changes are there, stop and ask. One agent edits at a time.
3. Run `sh scripts/tools/disk_check.sh`. If it says DISK STOP, stop.

## Rules

**Disk.** The Mac must always keep at least 15 GB free. Check before builds, bakes, exports and downloads. Clear your scratch with `sh scripts/tools/clean.sh` when you finish. Never delete anything outside this project to make room. Tell the author what is large and let them decide.

**Folders.** Every file has one home. Nothing new goes in the project root.

| Folder | Holds |
|---|---|
| `concept/` | game design, map plan and approved images |
| `blender/<name>/` | saved .blend sources |
| `assets/<name>/` | what the game loads: model, textures, material |
| `world/` | ground, map tiles and world scenes |
| `scripts/` | game code |
| `scripts/hero/`, `scripts/tools/` | reusable build and check tools |
| `tests/` | automated checks |
| `app/`, `host/` | Android app shell and its Godot bridge |
| `tmp/` | your one-off scripts, renders and logs. Ignored by git, can be wiped any time |
| `build/` | exported APKs only. Ignored by git |

A script that will be used again goes in `scripts/`. Everything else goes in `tmp/`. No backup, review, old or v2 folders, because git keeps history.

**Images.** The image agent only makes pictures, from a prompt the author passes on. Mesh, UV, rig, materials, animation and code are built in this project. Do not write or send image prompts until the author asks.

**Git.** Small commits on `main`, with a plain message saying what changed. Never put an agent or AI name in commits, code or docs credits lines. Push only when the author asks.

**Honesty.** Look at a render or screenshot before you say something looks good. Report what you measured and on which device. Mark the rest as untested. See [writing](doc/writing.md).

**Replacing.** When a new asset replaces an old one, delete the old files, code and docs in the same commit.

**Locked.** The hero style, HeroRig bone names, clip names and socket names are shared by everything. Change them only when the author asks.
