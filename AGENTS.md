# Monsoon

Read [status](doc/status.md) first. Follow [coding](doc/coding.md), [testing](doc/testing.md), [optimization](doc/optimization.md) and [writing](doc/writing.md).

One agent edits at a time. Check the working tree before starting. Use small local commits on main for rollback. Keep generated files in build/. Do not create backup or review folders. Do not write or send agent prompts until the author asks.

## Author's wish and rebuild plan

Clear Monsoon and rebuild from a new concept, keeping Git history so the committed world stays recoverable. Keep and trim `doc/`, `AGENTS.md` and `CREDITS.md`. Wait for the author's new concept (a line or two, or a reference image) before deleting or starting the rebuild.

| Owner | Stages |
|---|---|
| Astra | concept image → Blender → materials |
| Gemini Helium | optimization → Godot → Android testing |

Target modular layout (each asset self-contained so it can be changed or deleted without touching others):

```text
Monsoon/
  concept/
  blender/
  assets/<name>/   model, material, textures, scene
  world/
  scripts/
  tests/
  doc/
```
