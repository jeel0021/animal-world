# Monsoon / 720p edition
Poly Haven · CC0 1.0 · https://polyhaven.com/license

| Source | Use | Art rules |
|---|---|---|
| https://polyhaven.com/a/rock_moss_set_01 | One 5,000 triangle hero rock instanced 39 times near the river. Procedural rocks remain outside the focus area. | 1,3,4 |
| https://polyhaven.com/a/fern_02 | 784 and 816 triangle fronds. Separate alpha map packed into base color. | 1,3,4 |
| https://polyhaven.com/a/forest_floor | Ground tiles with world-space texture projection | 2,4,5 |
| https://polyhaven.com/a/bark_willow | Bark material on generated banyan and evergreen forms. A visual substitute, not a botanical match. | 3,4 |
| https://polyhaven.com/a/rock_face_03 | Basalt cliff and bank surface treatment | 2,3,4 |

The original glTF and 1K maps live under Sources, excluded from import. Download metadata and source checksums are stored there. Run python3 Sources/get.py to verify or restore sources and godot --headless -s Tools/scans.gd to rebuild Kit/Scans. The scan collection uses 512 and 1024 px textures with mipmaps. The hero rock uses a fixed mesh. Fern detail falls back to procedural foliage beyond 24 m by group center. World/finish.gd applies materials and instances when the world loads. Press F5 to see the runtime arrangement. The experimental Island Tree download was excluded from the game and package.

Run godot -s Tools/cap.gd for four native screenshots and 360 frames of traversal. Append -- uncapped to test headroom for that process only. The shipped cap is 60. Timing includes frame limiting unless explicitly disabled. The older Review/index.html covers the earlier procedural prototype.

## Relay 07

The user supplied PSX Mega Pack v3.2.1.zip. See pack.csv for the exact archive path and embedded image names per model. The 39 selected GLBs were extracted unchanged. The archive included no license file. Verify the pack terms before redistribution. The structure layout, signage, guide lights and collisions were made for this project.
