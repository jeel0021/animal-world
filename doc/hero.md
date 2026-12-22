# Heroes, HeroRig and animation

| Hero | Triangles | Body size |
|---|---:|---|
| Tiger, 1.80 m | 5,010 | Male |
| Tigress, 1.68 m | 5,014 | Female |
| Bear | 5,016 | Bear |
| SheBear | 5,024 | SheBear |
| Stag | 5,068 | Stag |
| Doe | 4,860 | Doe |

Each hero is one surface with one material.

## HeroRig

`scripts/hero/rig.py` holds one bone layout for every hero, 77 bones: jaw, eyelids, eyes, brows, ears, three-joint fingers, forearm twist, toes, four coat bones, eight tail bones and four sockets. Names and parents never change. Joint positions come from each hero's spec.

`animate.py` bakes one library per body size, `HeroMotion_<size>`, with the same 16 clip names. Heroes with the same joint positions share a library. New proportions need a new size: add it to `SIZES` in `specs.py`, `SIZE` in `check_hero.py`, and `HEROES` and `STRIDE` in `scripts/heroes.gd`.

`fit.py` measures a new hero from its pictures, with Tiger or Tigress as the template. You give a few landmark rows and widths, as in `bear()` in `specs.py`.

The tail rests on the centre line. `tail_k` in the spec sets its length, so the same motion serves short tails too. `tail_root` starts a short tail at the coat vent.

| Use | Clips |
|---|---|
| Moving | idle, walk, run, sprint, jump_start, jump_air, jump_land |
| Vehicles | enter_exit, drive_bike, drive_auto, sit_passenger |
| Acting | emote_roar, emote_wave, talk, punch, pickup |

Playback speed follows ground speed. `STRIDE` in `scripts/heroes.gd` holds the speed each clip covers. Update it from `check_motion.py` whenever a walk, run or sprint clip changes.

## Build and check

```sh
sh scripts/hero/build.sh tiger Male            # or: tigress Female, bear Bear, stag Stag
sh scripts/hero/build.sh tiger Male --motion   # also rebakes that size's clips
python3 scripts/hero/check_hero.py
blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview.py -- "walk:side:0,6,12 drive_bike:back:0"
```

The builder fits the mesh to the source pictures and paints the atlas from them. Do not edit the atlas or the .blend by hand, since a rebuild replaces both.

## Changing clothes

Not built yet. Clothes are part of each hero's single mesh, so an outfit is a whole second model of that hero, and the player swaps complete outfits. This keeps one mesh and one material on screen.

- **New colours** of the same suit need only a new texture.
- **New clothes** need two pictures and a spec. Joints stay the same, so all clips work without a new bake. `build_hero.py` only knows an open coat today. A closed kurta and a short jacket need new functions.
- Load only the outfit being worn. The chosen outfit is saved with the hero.

## Next: reaction system

Not built yet. Plan:

- One script, `scripts/reactions.gd`, on every hero and NPC. Anything can call `react(kind, from_direction, strength)`. It picks the clip, and nothing else plays reaction clips.
- Priority: knocked down, then hit, then vehicle, then action, then face, then movement. A higher one interrupts a lower one.
- Upper body and legs play separately, so a hero can flinch or wave while walking. The head turns to look at whoever is talking or honking.
- Face uses `Jaw`, `Lid`, `Ear` and `Tail` bones, so mood shows without new textures.

| Clips still to bake | When |
|---|---|
| hit_front, hit_back, hit_left, hit_right | punched or bumped |
| stumble, fall_front, fall_back, get_up | hit by a vehicle, bad landing |
| dodge, block, kick, punch_2 | fighting |
| scared, run_scared, hands_up | gunshot, police, reckless driving |
| angry, laugh, dance | talking and emotes |
| bike_lean_L, bike_lean_R, bike_fall, look_back | riding |
| swim, climb_low, push | world |

## Verified

- Each hero's 77 joints match its motion library. Weights sum to one and the WebP masters are lossless.
- Lowest ground contact is within 15 mm of the ground for all six. Looping clips close exactly.
- The tail misses both stand-in vehicles on every drive frame. Middle finger joints stay within 19 mm of a vehicle surface.
- Godot loads every hero as one surface and every clip track finds its bone.

## Limits

- Eyes are painted, so eye and brow bones have no visible effect. Eyelids close and the jaw opens.
- Coat clipping was viewed on sample frames only.
- The game does not use enter_exit, sit_passenger, wave, talk, punch or pickup yet.
- Bear, SheBear, Stag and Doe were seen standing and in the picker on the emulator. Their walk, run and motorcycle poses were only viewed in Blender. Realme C21Y is untested.
