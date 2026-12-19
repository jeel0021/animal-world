# Monsoon
Open project.godot with Godot 4.7.2 and press F5. Start in World/Monsoon.tscn. Only this project is active. Old source and prototype releases are in ../Recovery/previous.zip.

## Editing
The root composes eleven independent scenes. Open a child .tscn directly to edit it. Save custom work as a separate scene before running generators, which replace their outputs. No generation is needed to play.

| Scene | Responsibility |
|---|---|
| Terrain | Ground tiles, 32 m grid with partial edges |
| River | Two waterfall lips, foam, basalt shelves and pool |
| Banks | Boulder, bamboo and fern groups |
| Banyan | Hero tree and roots |
| Canopy | Near trees |
| Ridge | Escarpment and simplified forest |
| Light | One shadowed sun, fog, sky and ACES |
| Crossing | Shallow ford collision and navigation strip |
| Player | Capsule, camera and viewpoint controls |
| Atmosphere | Reflected camera, spray, foreground ferns and hillside trees |
| Arrival | Brief title and fade while the scene renders before movement begins |

1 returns to the ford. Walk with WASD and drag to look. Keys 2, 3 and 4 switch to free cameras at the fig, falls and ridge. Use Q and E for height there. The ford is the only walkable route. Free cameras may cross scenery.

## Sources and ownership
ImageGen created the two reference boards under Concepts. The scene combines the original generated terrain, vegetation, water and shaders with five CC0 Poly Haven sources. See Design/Sources.md for attribution and changes. No plugin code ships in the scene. Development used the Claude router and Godot guides from awesome-gamedev-agent-skills, cache revision 47ad654288b1. Godot is the runtime. The installed plugins are optional for editing.

## Regeneration
Run from this folder. Tools/forms.gd defines geometry. Tools/kit.gd writes the 24 engine-native mesh resources, shared texture set and Kit/assets.json. Tools/layout.gd defines placement, and Tools/compose.gd partitions the layout and serializes the modules. Run composition with graphics enabled because Godot's dummy renderer drops MultiMesh transforms.

```sh
godot --headless -s Tools/kit.gd
godot -s Tools/compose.gd
godot -s Tools/check.gd
godot --resolution 384x288 -s Tools/silhouettes.gd
godot --disable-vsync --resolution 1280x720 -s Tools/audit.gd
godot --disable-vsync --resolution 1280x720 -s Tools/traverse.gd
```

The bake and compose tools are developer commands. Run only on a copy if preserving hand edits. Review and Concepts are excluded from Godot import. See Design/Art.md and Review/current.html.

Run godot --headless -s Tools/roots.gd to regenerate the 7,766-triangle river fig after kit changes. Use Tools/cap.gd for the current 720p edition. See Review/current.html.
