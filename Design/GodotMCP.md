# Godot AI · local setup

The v4.6.2 archive matched the recorded SHA-256. Managed Python 3.13.14 was installed through uv. All optional domains are disabled. Monsoon/.codex/config.toml limits Codex to three inspection tools. The global Codex config was left unchanged. The local stdio bridge read /Monsoon with 12 children and /Monsoon/Terrain with 42. The editor registered a debug helper. Use the isolated Android export workflow to omit it.

The archive SHA-256 was `3b47ea425873a76de25b67d1920913290d5ac59dafdf6a3f84046e53d436b9b3`. The [MIT-licensed plugin](https://github.com/hi-godot/godot-ai/releases/tag/v4.6.2) uses a local Python server. Keep telemetry and automatic client repair disabled. The editor can execute code with the current user’s permissions.

To disconnect, close the editor and remove the local Godot AI entry from .codex/config.toml and override.cfg. Check project.godot for the plugin and its helper before removing addons/godot_ai. Use Git for tracked changes. The private configuration snapshots were discarded during cleanup.
