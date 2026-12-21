# Monsoon · Open river valley

Open project.godot in Godot 4.7 and press F5. The opening view faces the falls from a radio station on the river. Walk through the middle opening onto the 24 m jetty. At the first junction turn left or right to reach land. Follow the trails to two open shelters or head off-trail into the hills, forests and waterways.

- Use WASD to move and drag the left mouse button to look around. Hold Shift to sprint and press Space to jump. In deep water you float automatically and Space pushes you up.
- Press 1 to return to the station and resume walking.
- Press 2 for the banyan, 3 for the falls or 4 to face the station. These are free cameras with Q and E for vertical movement.

## Editing

World/Monsoon.tscn assembles the valley and World/Station.tscn. Open Station.tscn to edit the architecture, radio desk, lounge, storage, jetty, lights and collisions. The station root is 26 cm above the river. World/finish.gd excludes intersecting bank props and Kit/scanned.gdshader lowers soil below the station. World/frontier.gd streams a 9 × 9 grid of 32 m tiles around the camera at runtime. The original static valley remains as an editor preview. Adjust the footprints in the terrain generator, shader and prop filter together if moving the building.

Design/Views contains eight 720p Godot captures. Design/pack.csv indexes the 592 supplied GLBs and marks the 39 used here. The selected files live in Kit/PSX. Godot imports the embedded textures on first open. No archive or generator is required to play.

Optional rebuild from the project root using Python 3. Tools/pack.py reads Design/selection.txt and the original sibling ZIP. Tools/station.py regenerates World/Station.tscn and overwrites manual edits to that scene. Save edits before regeneration. See Design/Sources.md for provenance.
