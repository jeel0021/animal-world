# Monsoon credits

See [world assets and licence records](Design/Sources.md) for the terrain, vegetation, castle and supplied station models. The station pack terms remain unverified.

## Audio in Assets/ThirdParty

[NOX Sound Design, Essentials Series](https://nox-sound-design.itch.io/essentials-series-sfx-nox-sound) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) · Nature Essentials, 2026-12-21. Stereo loops transcoded to 32 kHz Vorbis.

Game file | Source WAV
---|---
NOX/birds.ogg | Ambiance_Forest_Birds_Loop_Stereo.wav
NOX/cicadas.ogg | Ambiance_Cicadas_Loop_Stereo.wav
NOX/river.ogg | Ambiance_River_Moderate_Loop_Stereo.wav
NOX/falls.ogg | Ambiance_Waterfall_Calm_Loop_Stereo.wav
NOX/wind.ogg | Ambiance_Wind_Forest_Loop_Stereo.wav
NOX/rain.ogg | Ambiance_Rain_Strong_Loop_Stereo.wav

[CluckFox, Rain and Thunder](https://cluckfox.itch.io/rain-and-thunder) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) · 2026-12-21. CluckFox/thunder.wav uses seconds 23–30 of 01 - CluckFox - Porch 1.flac, low-pass filtered, faded and mixed to mono at 24 kHz.

> You can use these sounds for personal and commercial projects. All sounds are released under CC0, allowing you to use them freely without attribution or restrictions. — NOX Sound Design

> The recordings may be freely used in any way without attribution. — CluckFox

## Undershot waterwheel · 2026-12-21

Original Monsoon asset based on Concept 01, generated with OpenAI image generation and approved by the project owner. [Blender source](Sources/Waterwheel.blend) and [generator](Sources/waterwheel.py) include original geometry and a procedural 1024×1024 wet teak, moss and iron atlas. No third-party models or textures.

## Animal World · Jungle City — Batch 1

Original Blender meshes, rig, motion and material layouts for Tiger and Tigress. OpenAI image generation produced the approved character sheet and the painted Bengal Workshop and Amber texture artwork from original UV guides. Colour masks derive from those textures. No third-party character assets used.

## Animal World · Jungle City — Batch 2

Original Blender geometry for the seven environment kits and five nature kits follows approved sheets 02, 03, 05 and 06. OpenAI image generation produced the Town and Grove atlases. Each kit carries its own lossless WebP master. Lettering uses Blender's built-in font converted to geometry. No external asset packs.

## Animal World · Jungle City — Batch 3

Original Sloth Bear and Chital meshes and material layouts follow Sheet 01. OpenAI image generation produced the Fauna atlas. The characters reuse this project's Batch 1 JungleRig, JungleMotion, mechanic clothing geometry, eye meshes and Amber and Jade eye artwork. No third-party character assets.

## Animal World · Jungle City — Batch 4

Original commuter motorcycle, auto-rickshaw, booster and monster tyre meshes based on approved Sheet 04. OpenAI image generation produced the shared Workshop enamel, steel, rubber and leather atlas. The Tiger shown in fit previews comes from Batch 1. No third-party vehicle assets.

## Jungle City material polish

OpenAI image generation supplied the original shading layer, asphalt swatch and meadow painting used with the existing Bengal, Fauna, Town and Grove artwork. No additional third-party assets.

## Animal World · Jungle City — Batch 5

OpenAI image generation produced the title lettering, tiger launcher art, palm background, splash and UI glyphs using the project's Sheet 09 and polished tiger design. The six portraits are Blender Cycles renders of the project's Batch 1 and 3 characters after the material pass. No external icon packs or font files were added.

## Animal World · Jungle City — Phase 1 Godot integration

All 20 sound effects and ambience loops under `assets/audio_vehicles/`, `assets/audio_ambience/`, and `assets/audio_ui_sfx/` were synthesized procedurally via `scripts/tools/generate_audio.py` (original waveforms, zero third-party audio). UI uses Godot 4.7's built-in default font (no third-party font files added).
