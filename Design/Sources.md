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

## River station

The user supplied PSX Mega Pack v3.2.1.zip. See pack.csv for the exact archive path and embedded image names per model. The 39 selected GLBs were extracted unchanged. The archive included no license file. Verify the pack terms before redistribution. The structure layout, guide lights and collisions were made for this project.

## Itch.io forest assets

Both original ZIPs are local in Sources/Itch, excluded from Git and Godot imports. The scene uses the selected files in Kit and loads without the archives.

| Source | Archive | Models | License |
|---|---|---|---|
| [Polyy.AI, 3D Deciduous Trees Pack](https://polyyai.itch.io/3d-deciduous-trees-pack) | woodland.zip | 01 Umbrella Canopy, 08 Columnar Green, 09 Round Green, 12 Oak Green | CC0 1.0, see Sources/Itch/Woodland-LICENSE.txt |
| [Okki, Mossy Forest Floor sample 1.2](https://okkigoesout.itch.io/free-psx-forest-props-sample) | forest.zip | TreeStump, FallenLog, RockMossy | CC0 1.0, see Sources/Itch/Forest-README.txt |

The four original GLBs in Kit/Canopy have opaque geometry and 1K base colour, tangent normal, occlusion and metallic-roughness textures. The far_tree meshes use the corresponding full model materials. To regenerate those geometry files from the project root use `blender --background --factory-startup --python Sources/Itch/proxy.py`. The Blender reduction protects the lower trunk. Near and far variants switch at 21 m.

World/frontier.gd builds folded leaves and grass locally, and uses the existing scanned bark and rock materials on the three small props in Kit/Grove. The existing station pack has separate terms as described above.

## Moated castle

- [Avramania’s Castle & Siege](https://avramania.itch.io/castle-siege), free edition, CC0 1.0. Sources/Fort contains the original archive and license. Kit/Fort uses eleven GLBs for the walls, gate, portcullis, stairs, towers, banners and braziers.
- [Castle Brick 01](https://polyhaven.com/a/castle_brick_01) at 2K and [Mossy Cobblestone](https://polyhaven.com/a/mossy_cobblestone) at 1K by Poly Haven, [CC0](https://polyhaven.com/license). Both use diffuse, OpenGL normal and packed occlusion, roughness and metallic maps. The custom triplanar stone shader uses the occlusion and roughness channels and treats masonry as nonmetallic.
- The bridge and landscape were built for Monsoon. Rails reuse bark_willow. The courtyard uses the previously supplied wooden crate.
