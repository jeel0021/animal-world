# Step A — Godot AI review, 2026-12-21

Review only. No plugin, server, runtime or configuration changes were made. Monsoon uses Godot 4.7.2 and gl_compatibility. No game test was run.

## Compatibility and scope

- [Godot AI v4.6.2](https://github.com/hi-godot/godot-ai/releases/tag/v4.6.2) is [MIT licensed](https://github.com/hi-godot/godot-ai/blob/v4.6.2/LICENSE). Commercial use and modification are allowed. Retain the copyright and permission notice in copies or substantial portions.
- The [v4 guide](https://github.com/hi-godot/godot-ai/blob/v4.6.2/docs/README.md) requires Godot 4.7 or later within 4.x for new installs. The [server](https://github.com/hi-godot/godot-ai/blob/v4.6.2/pyproject.toml) needs Python 3.11 through 3.14. Local uv and uvx exist. Offline discovery found only 3.9.6 and 3.15.2.
- The editor add-on launches a Python server. Codex uses a stdio bridge to authenticated HTTP on port 8642. The editor connection uses a separate authenticated local WebSocket on 9500. Other editors can share the server. Confirm the project before each write.
- Connected clients can inspect and edit scenes, scripts and files, run code and tests, and capture editor or game output. Code can act with the editor user's OS permissions. Local authentication does not sandbox tools. Content returned to Codex can enter model context. See the [security model](https://github.com/hi-godot/godot-ai/blob/v4.6.2/docs/plugin-architecture.md).
- The [Codex adapter](https://github.com/hi-godot/godot-ai/blob/v4.6.2/plugin/addons/godot_ai/clients/codex.gd) targets the user configuration under CODEX_HOME or ~/.codex. Automatic client repair can rewrite settings. Default telemetry includes installation ID, usage, errors, timing and platform/version data.

## Proposed installation only after approval

1. Back up project.godot and the active Codex config.toml, keeping the config backup private and outside Git. Check for conflicting entries and ports. Close other Godot projects.
2. Use uv to provision the supported Python runtime requested by the pinned launcher. Allow the matching godot-ai server and its Python dependencies in the uv cache. Leave system Python unchanged.
3. Stage godot-ai-v4-plugin.zip from the linked release outside Monsoon. Compare shasum -a 256 against the release digest below. Inspect the archive paths and copy only addons/godot_ai into Monsoon. Verify addons/godot_ai/plugin.cfg.
4. From Monsoon run GODOT_AI_DISABLE_TELEMETRY=true godot --editor --path . and enable Godot AI under Project → Project Settings → Plugins. Keep telemetry disabled in the editor and bridge. Disable automatic client repair in Clients & Tools → Settings. Keep networking local.
5. Under Clients & Tools select Codex → Run this manually. Review the generated command, preserving version, Python selection and dependency cutoff. Merge only the generated [mcp_servers.godot-ai] entry into the active Codex config with telemetry disabled. Restart Codex. Verify the active editor and compare the read-only World/Monsoon.tscn tree with the Scene dock. Do not run the game on Mac.
6. Keep editor tooling out of APK exports and inspect the export file list before distribution. For rollback, disconnect Codex, restore only the affected configuration entry, disable the add-on, close the editor and remove only the installed add-on files. A managed Python runtime and cached packages may remain.

Release SHA-256 for godot-ai-v4-plugin.zip

    3b47ea425873a76de25b67d1920913290d5ac59dafdf6a3f84046e53d436b9b3

The digest comes from GitHub release metadata. No archive was fetched or verified locally.

## Installed locally

The v4.6.2 archive matched the recorded SHA-256. Managed Python 3.13.14 was installed through uv. All optional domains are disabled. Monsoon/.codex/config.toml limits Codex to three inspection tools. The global Codex config was left unchanged. The local stdio bridge read /Monsoon with 12 children and /Monsoon/Terrain with 42. The editor registered a debug helper. Use the isolated Android export workflow to omit it.

### Rollback

1. Close the Monsoon editor and disconnect its bridge. Move the local .codex/config.toml and addons/godot_ai folder outside the project.
2. Remove the godot_ai plugin entry and _mcp_game_helper autoload from project.godot. Preserve subsequent project changes.
3. With Godot closed, remove only the added godot_ai settings from the editor settings file. Original copies of project.godot, editor_settings-4.7.tres and config.toml are in ../mobile-review/backup. Compare before restoring to avoid overwriting later changes.
4. If no other project needs the managed interpreter, run uv python uninstall 3.13.14. Do not clear shared caches.
