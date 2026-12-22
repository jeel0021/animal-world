# Tiger pair · painted single-atlas prototype

TigerLite and TigressLite sit beside the Phase 1 heroes. Nothing in Godot uses them yet.

| | Tiger | TigerLite | Tigress | TigressLite |
|---|---:|---:|---:|---:|
| Triangles | 7,316 | 4,946 | 7,496 | 4,950 |
| Mesh primitives | 31 | 1 | 31 | 1 |
| Materials | 5 | 1 | 5 | 1 |
| GLB bytes | 2,542,272 | 1,650,172 | 2,344,652 | 1,523,420 |
| Embedded clips | 12 | 0, shared | 12 | 0, shared |

One primitive is one draw-call candidate per pass. Actual draw calls and FPS are unmeasured.

## Build

```sh
blender -b blender/species_tiger/Tiger.blend -P blender/vice_tools/build_hero.py -- tiger
blender -b blender/species_tiger/Tigress.blend -P blender/vice_tools/build_hero.py -- tigress
python3 blender/vice_tools/check_hero.py
```

Paintings live in `concept/images/vice_source/`. `specs.py` holds each character's outline measurements in source pixels. `build_hero.py` fits the mesh to them, gives every face corner a source position, then rasterises the 1024 atlas from those positions. Do not paint the atlas by hand, since a rebuild replaces it. A new species needs six matching images and a new spec. Hooves, antlers or a short tail also need new part code.

The head uses front, side and back paintings and is mirrored. Legs, sleeves, hands, feet, ears and the jacket back are mirrored too. The jacket skirt is a separate thickness with a rear tail vent, inside the same mesh.

## Verified in Blender 5.3.1

- Both skins match `rest.json` and the JungleRig inverse bind bytes. Weights sum to one.
- All 12 JungleMotion clips resolve and play on every frame. The lowest point is 8 mm below ground, in enter_exit.
- The tail mesh does not cross either vehicle chassis on any drive_bike or drive_auto frame.
- WebP masters are lossless VP8L and match the PNG images embedded in the GLBs. The mask master is R roughness, G metallic, B occlusion. The embedded copy uses glTF ORM order.

## Limits

- Eyes are painted, so EyeL, EyeR, BrowL and BrowR do not move and the heroes cannot blink.
- Occlusion is constant 1.0. The paintings carry soft crease shading.
- JungleRig has longer arms and a shorter torso than the paintings. Proportions follow the rig.
- Ring and little fingers share the Ring bone.
- A faint join remains under Tiger's chin at close range.
- Coat and sleeve clipping was viewed in sample poses only.
- Godot import, Android and Realme C21Y are untested.
