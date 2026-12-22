# Tiger pair · painted single-atlas heroes and HeroRig

TigerLite and TigressLite sit beside the Phase 1 heroes. Nothing in the game uses them yet.

| | Tiger | TigerLite | Tigress | TigressLite |
|---|---:|---:|---:|---:|
| Triangles | 7,316 | 5,010 | 7,496 | 5,014 |
| Mesh primitives | 31 | 1 | 31 | 1 |
| Materials | 5 | 1 | 5 | 1 |
| Joints | 49 | 77 | 49 | 77 |
| Clips | 12 embedded | 16 shared | 12 embedded | 16 shared |
| Designed height | | 1.80 m | | 1.68 m |

One primitive is one draw-call candidate per pass. Actual draw calls and FPS are unmeasured.

## HeroRig

`rig.py` holds one bone layout for every hero: jaw, eyelids, eyes, brows, ears, three-joint fingers, forearm twist, toes, four coat bones, eight tail bones and four sockets. Names and parents never change. Joint positions come from each character's spec.

`animate.py` bakes one library per body size, `HeroMotion_Male` and `HeroMotion_Female`, with the same 16 clip names. Heroes built with the same joint positions share a library. A new body size needs its own bake.

The tail rests straight on the centre line. Its rest angles are fixed and `tail_k` in the spec sets its length, so the same tail motion is meant to serve short tails too. Each clip gives the tail a height curve, a sideways curve and a wave.

## Build

```sh
blender -b --factory-startup -P blender/vice_tools/build_hero.py -- tiger      # or tigress
blender -b --factory-startup -P blender/vice_tools/animate.py -- tiger Male    # or tigress Female
python3 blender/vice_tools/check_hero.py
blender -b blender/hero_rig/HeroRig_Male.blend --python-exit-code 1 -P blender/vice_tools/check_motion.py
```

Paintings live in `concept/images/vice_source/`. `specs.py` holds each outline in source pixels, and `s` sets metres per pixel. Do not paint the atlas by hand, since a rebuild replaces it. A new species needs six matching images and a spec. Hooves and antlers also need new part code.

## Verified

- Each hero's 77 joints match its motion library. Weights sum to one and WebP masters are lossless.
- Lowest ground contact is 13 mm below ground, in walk. Looping clips close exactly.
- The tail misses both vehicles on every drive frame. Middle finger joints stay within 14 mm of a vehicle surface.
- In a separate Godot project, both heroes load as one surface and every clip track finds its bone.

## Limits

- Natural ground speed is about 1.0 m/s for walk, 3.0 for run and 4.8 for sprint. The game moves at 3.6, 6.6 and 9.2, so clip speed or movement speed must be matched when wiring these in.
- Eyes are painted, so eye and brow bones have no visible effect. Eyelids close and the jaw opens.
- Coat clipping was viewed on sample frames only.
- Short tails, Android and Realme C21Y are untested.
