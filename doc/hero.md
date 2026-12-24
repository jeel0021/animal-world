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

`animate.py` bakes one library per body size, `HeroMotion_<size>`, with the same 54 clip names. Heroes with the same joint positions share a library. New proportions need a new size: add it to `SIZES` in `specs.py`, `SIZE` in `check_hero.py`, and `HEROES` and `STRIDE` in `scripts/heroes.gd`.

`fit.py` measures a new hero from its pictures, with Tiger or Tigress as the template. You give a few landmark rows and widths, as in `bear()` in `specs.py`.

The tail rests on the centre line. `tail_k` in the spec sets its length, so the same motion serves short tails too. `tail_root` starts a short tail at the coat vent.

| Use | Clips |
|---|---|
| Moving | idle, walk, run, sprint, jump_start, jump_air, jump_land |
| Vehicles | enter_exit, drive_bike, drive_auto, drive_car, sit_passenger |
| Guard and steps, looping | fight_idle (32), fight_forward, fight_back, fight_left, fight_right (10 each) |
| Fighting | punch, punch_2, kick, block, dodge, hook (24), uppercut (28), heavy (34), parry (14), block_hit (12) |
| Street gestures | look_around (72), laugh (48), angry (48), wait (96), stretch (72) |
| Street loops | phone (72), clap (48), sit_bench (48), sweep (36), sell (60) |
| Hurt | hit_heavy (26), hit_front, hit_back, hit_left, hit_right, stumble, fall_back, fall_front, get_up, get_up_front |
| Afraid | scared, run_scared, hands_up |
| Acting | emote_roar, emote_wave, talk, pickup |

Lengths in parentheses count frames at 24 fps. Frame 0 is the starting pose. The last key of a loop repeats frame 0. The left hook lands at frame 9, the rear uppercut at 10 and the overhand at 16. Both ends of `block_hit` match frame 0 of `block`.

The guarded steps face forward and stay in place. The foot on the side of travel moves first. The [AIBA coaching manual](https://www.iba.sport/wp-content/uploads/2018/07/AIBA-Coach-Regulations-Manual_WEB.pdf) shows the footwork and punches in sections 2.5.2 and 2.5.3. These clips are hand keyed. The bench seat is 0.45 m above the ground. The phone and broom are implied by the hand poses.

Playback speed follows ground speed. `STRIDE` in `scripts/heroes.gd` holds the speed each clip covers. Update it from `check_motion.py` whenever a walk, run, sprint or guarded step changes.

## Build and check

```sh
sh scripts/hero/build.sh tiger Male            # or: tigress Female, bear Bear, stag Stag
sh scripts/hero/build.sh tiger Male --motion   # also rebakes that size's clips
python3 scripts/hero/check_hero.py
blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview.py -- "walk:side:0,6,12 drive_bike:back:0"
```

The builder fits the mesh to the source pictures and paints the atlas from them. Do not edit the atlas or the .blend by hand, since a rebuild replaces both.

## Changing clothes and townspeople

An outfit is a whole second model of the hero, and the player swaps complete outfits in the hero picker. This keeps one mesh and one material on screen. Tiger has a kurta and Tigress a zip jacket. The choice is saved.

`scripts/hero/build_person.py` builds outfits (`OUTFITS`) and townspeople (`PEOPLE`) from a front and a back picture:

`blender -b --factory-startup --python-exit-code 1 -P scripts/hero/build_person.py -- Fox TigerKurta`

- The outline is cut into head, body with arms, legs and feet, and each part is blown up like a balloon. The pictures are the paint.
- An outfit keeps the hero's own head, hands, feet and tail. Only the clothes are new.
- A townsperson has its own joints and borrows the clips of the body size whose hips stand as high.
- A new one also needs a line in `OUTFITS` or `PEOPLE` in `scripts/heroes.gd`. Look at it in several poses, not only standing.
- New colours of the same clothes need only a new texture.

## Walking and running

`walk`, `run`, `sprint` and `run_scared` come from recordings of real people, not from formulas. The author chose this on 2026-12-23. `mocap.py` turns a recording into one clean step in `gait.json`, measured in leg lengths, and `animate.py` fits it to each body.

- Source: CMU Graphics Lab Motion Capture Database, files 08_01 (walk) and 16_45 (run). Sold games may use it. The recordings themselves may not be resold, so never put the .bvh files in this project.
- Sprint is the run with a longer reach, more lean and more arm swing.
- Never play a step much faster than it was recorded. Short steps played fast is what looked wrong before. Raise `reach` instead.
- Changing between these clips keeps the same foot in front (`STEPS` in `scripts/character.gd`).

## Reactions

| File | Job |
|---|---|
| `scripts/character.gd` | A body that walks, falls and lands. The player and all other people extend it |
| `scripts/reactions.gd` | Attacks, dodge, flinch, falls, emotes. Only this file plays those clips |
| `scripts/upper_body.gd` | Plays a clip from the spine up while the legs keep walking |
| `scripts/bystander.gd` | A simple mind: brave ones hit back, timid ones run, hide or give up |
| `scripts/bumps.gd` | Vehicles knocking people over and scaring them |

Down beats hit, hit beats action, action beats emote. A body has `grit`. At zero it falls, away from the blow, and gets up again.

How a fight works:

- A press never gets lost. `ask()` keeps it for 0.25 s when the body is still busy. A dodge ends an own blow, and the stick works again as soon as the blow has landed.
- The player's blows start three frames into the clip and land after about 0.17 s. Everyone else plays the whole wind-up, so the player can see it coming.
- A blow that lands stops both bodies for a moment (`hold`), shakes the camera and pushes harder with more power.
- A guard raised within 0.22 s before a blow throws the attacker off balance (`parried`).
- An angry person keeps a distance of 2.3 m, circles, strikes one to four times or once with the slow `heavy` when it is their turn, and steps back. They notice a blow after 0.04 to 0.14 s, and then block, hop away or are too slow.
- Brave people within 12 m come to help. After two falls a person gives up. The practice partners always fight alone.

Falls and getting up are baked with the body resting on the ground on every frame, so a new body size needs its own bake like any other clip.

| Clips still to bake | When |
|---|---|
| dance | talking and emotes |
| bike_lean_L, bike_lean_R, bike_fall, look_back | riding |
| swim, climb_low, push | world |

## Verified

- Each hero's 77 joints match its motion library. Weights sum to one and the WebP masters are lossless.
- Lowest ground contact is within 21 mm of the ground for all six. The coat and tail root of a lying body may press deeper, unseen. Looping clips close exactly.
- The tail misses both stand-in vehicles on every drive frame. Middle finger joints stay within 19 mm of a vehicle surface.
- Godot loads every hero as one surface and every clip track finds its bone.

## Limits

- Eyes are painted, so eye and brow bones have no visible effect. Eyelids close and the jaw opens.
- Coat clipping was viewed on sample frames only.
- The game does not use enter_exit, sit_passenger, talk or pickup yet.
- Bear, SheBear, Stag and Doe were seen standing and in the picker on the emulator. Their walk, run and motorcycle poses were only viewed in Blender. Realme C21Y is untested.
