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

## Poses in the hero picker

Every character has its own pose, a breathing loop of four seconds in `assets/heroes/HeroPoses.res`. The picker plays a short entrance (`ENTRANCES` in `scripts/commands.gd`) and then the pose. `scripts/hero/poses.py` solves each pose on the real body, so hands rest on the hip, the chest, the other arm or the chin, and it refuses a pose with a hand in the body, a stretched arm or a lifted foot.

- Change a pose: pick another name in `POSES`, or edit its function. `FLIP` swaps left and right.
- Build: `bash scripts/hero/poses.sh Eagle pictures` for one, no name for all 26 (about 30 seconds). Pictures go to `tmp/poses/`. Look at them.
- Build all of them again after a change to the bodies or the joints.

The townspeople rest with their palms turned 54 degrees. Their hand bones turn with the hand, so a clip gives them the same hand as a hero. `pack.gd` therefore writes a hand key into every clip, also where the export leaves it out.

## HeroRig

`scripts/hero/rig.py` holds one bone layout for every hero, 77 bones: jaw, eyelids, eyes, brows, ears, three-joint fingers, forearm twist, toes, four coat bones, eight tail bones and four sockets. Names and parents never change. Joint positions come from each hero's spec.

**Shoulders.** One shoulder serves every body and is added by the builds. `scripts/hero/shoulders.py` has two parts. `settle` shares the cloth between chest, shoulder blade and arm, and keeps the elbow bend short. `raised` makes the shapes ArmUpL and ArmUpR, which are made in the real pose of `hands_up`: the arm keeps its full thickness up to its root and the cloth around it follows in a soft curve. After changing `hands_up` or the shoulder blade, rebuild the characters. `scripts/shoulder_shape.gd` blends them in from the final pose. Street meshes have no shapes. In the clips the shoulder blade lifts and turns with the arm, in `pose` of `animate.py`. A sleeve starts with the coat's own colour at the armhole, never with the dark gap of the picture. A loose vest gets its painted edge as `vest` in `build_person.py`. Look at raised arms from the side and from behind after every new character. Why it is built this way is in [body research](body_research.md).

`animate.py` bakes one library per body size, `HeroMotion_<size>`, with the same 107 clip names. Heroes with the same joint positions share a library. New proportions need a new size: add it to `SIZES` in `specs.py`, `SIZE` in `check_hero.py`, and `HEROES` and `STRIDE` in `scripts/heroes.gd`.

`fit.py` measures a new hero from its pictures, with Tiger or Tigress as the template. You give a few landmark rows and widths, as in `bear()` in `specs.py`.

Birds are different: their wings wait inside the arms, along the bones, and their tail inside the hips. Both only grow out with open wings or the peacock's display (`hidden()` in `scripts/hero/wings.py`). Birds in the street fly too, see `world/bird_hop.gd`.

The tail rests on the centre line. `tail_k` in the spec sets its length, so the same motion serves short tails too. `tail_root` starts a short tail at the coat vent.

| Use | Clips |
|---|---|
| Shop loops | eat (48), drink_tea (48), sit_salon (48), repair_engine (36) |
| Shop actions | sit_down and stand_up (24 each), hand_over and take_item (32 each) |
| Cab steps | cab_up and cab_down (34 each) |
| Driving loops | drive_truck and drive_scooter (48 each) |
| Runner | run_start (12), run_stop (14), turn_180 (12) |
| Work | pick_up (32), put_down (32), take_photo (48), teach (60), salute (36) |
| Work and dance loops | carry_box (48), repair (36), dig (48), throw_fish (48), dance (48) |
| Animal moves | pounce (26), slam (34), leap_high (34) |
| Animal loops | fly_flap (14), fly_glide (32), charge (16) |
| Water loops | swim (44, breaststroke), swim_fast (28, crawl), swim_idle (48), wade (24). The surface is 0.34 m above the resting hips |
| Moving | idle, walk, run, sprint, jump_start, jump_air, jump_land |
| Parkour | vault (16), climb_up (30), climb_low (18), jump_run (10), land_roll (22), land_hard (18), slide_end (10) |
| Parkour loops | leap_air (20), slide (20), balance (32) |
| Motorcycle loops | bike_trick_up (20), bike_trick_side (20), bike_cheer (20) |
| Vehicles | enter_exit, drive_bike, drive_auto, drive_car, sit_passenger |
| Guard and steps, looping | fight_idle (32), fight_forward, fight_back, fight_left, fight_right (10 each) |
| Animal finishers | headbutt (20), claw_left and claw_right (18 each), back_kick (21), tail_sweep (23), wing_slap (19), spin_kick (23) |
| Fighting | punch, punch_2, kick, block, dodge, hook (24), uppercut (28), heavy (34), parry (14), block_hit (12) |
| Street gestures | look_around (72), laugh (48), angry (48), wait (96), stretch (72) |
| Street loops | phone (72), clap (48), sit_bench (48), sweep (36), sell (60) |
| Hurt | hit_heavy (26), hit_front, hit_back, hit_left, hit_right, stumble, fall_back, fall_front, get_up, get_up_front |
| Afraid | scared, run_scared, hands_up |
| Acting | emote_roar, emote_wave, talk, pickup |

Lengths in parentheses count frames at 24 fps. Frame 0 is the starting pose. The last key of a loop repeats frame 0. The left hook lands at frame 9, the rear uppercut at 10 and the overhand at 16. Both ends of `block_hit` match frame 0 of `block`.

The fourth attack after `punch`, `punch_2` and `hook` comes from `finisher` in `abilities.gd`. If an animal has an `alternate`, it switches after each fourth attack. Both players and bystanders can start the next blow seven frames after contact. A heavy attack still works independently.

| Animal | First finisher and contact frame | Alternate and contact frame |
|---|---|---|
| Tiger, Tigress, Lion, Lioness, Bear, SheBear, Wolf | claw_left (8) | claw_right (8) |
| Stag, Buffalo, Rhino, Goat | headbutt (10) | |
| Nilgai | headbutt (10) | back_kick (10) |
| Doe | back_kick (10) | |
| Fox | back_kick (10) | tail_sweep (12) |
| Langur, Macaque | tail_sweep (12) | spin_kick (12) |
| Peahen | wing_slap (9) | |

The motion checker compares the lead toe with its starting point and the sole with the ground on every finisher frame. It checks hand triangles against the other hand, torso, head, coat, legs and tail.

The guarded steps face forward and stay in place. The foot on the side of travel moves first. The [AIBA coaching manual](https://www.iba.sport/wp-content/uploads/2018/07/AIBA-Coach-Regulations-Manual_WEB.pdf) shows the footwork and punches in sections 2.5.2 and 2.5.3. These clips are hand keyed. The bench seat is 0.45 m above the ground. The phone and broom are implied by the hand poses.

Playback speed follows ground speed. `STRIDE` in `scripts/heroes.gd` holds the speed each clip covers. Update it from `check_motion.py` whenever a walk, run, sprint, guarded step or beam walk changes.

## Placing the parkour clips

Use normalized playback time. The frame numbers below start at zero. Distances are in metres. Forward means the direction the character faces. Blender uses −Y forward and +Z up.

- **Vault** over a rail 1.00 high and 0.19 deep. Move the visual origin from 1.00 before the centre to 1.00 past it at a constant rate, at floor level. The pose already supplies the arc. The left palm rests on the rail on frames 6 through 9 and releases at 10. Its wrist is 0.56 left of centre and 0.055 behind the rail centre. Playback over 0.32 to 0.50 seconds covers 6.25 to 4.00 m/s.
- **Climbs** use a fixed visual origin at the final standing position, on top, 0.46 past the lip. Both wrists are 0.255 each side of centre and 0.07 past the lip. The palms stay on the top from frame 0 through 18 for the 2.20 wall and through 6 for the 1.20 wall. The high clip starts hanging with feet clear of the floor. The low one starts with the trailing foot near the ground. Play over 0.85 and 0.45 seconds respectively.
- On climbs the wrist joint is 0.048 above the surface, or 0.054 for Bear. For the narrower vault rail, lower that joint by 0.010 for Bear and 0.007 for Stag. The checker measures hand vertices directly above the obstacle. Offset the visible model relative to the moving collision body if the gameplay path differs. Adding a second climb or arc to these clips moves the hands off the edge.
- **Roll** plays in place. At 1.3 speed it takes 0.705 seconds. Translation comes from gameplay. The ground fit includes coat and tail through the turn.
- **Motorcycle** tricks use the same grip sockets as riding. The side and rear extensions free both feet. The cheer frees the left hand and keeps the feet on the pegs.

## Motion storage

The Blender source keeps all 24 fps poses. The build exports an intermediate GLB to `tmp/`. Headless Godot runs `scripts/hero/pack.gd` to save a compressed native AnimationLibrary per size. The game loads each library once. No proxy mesh, scene or importer is needed in the game for these resources.

The packer removes scale and rest channels. A held pose different from rest needs one key, for example a closed fist. For other channels it removes intermediate keys until the remaining line segments or quaternion arcs meet the error budget. It reloads the saved resource and compares every frame and half frame. The Blender contact check reads those saved tracks back in Godot and applies them to the weighted mesh. See [measurements by clip](motion.md).

## Playing the new moves

See [shop actions and driver sockets](motion.md#shops-and-larger-vehicles) for prop positions, handoff timing and entry transitions.

- The controller selects `run_start` and `turn_180` after moving the body. The clips supply the pivot and lean. Releasing the stick, walking or starting an action can interrupt either clip immediately.
- Hold an object while walking with `upper.play(anim_player.get_animation("carry_box"), true)`. Call `upper.stop()` to release it. Use `pick_up` and `put_down` for the whole body. The original `pickup` is a separate clip.
- `set_character` installs the upper-body layer, gaze, sleeve clearance and vehicle contact in that order. A held object attaches last and overrides the carrying arm in idle and walk. Gaze runs during free movement and skips vehicle poses and actions. Only the player selects targets. It updates the nearest four visible people every 0.2 seconds.

- The flap lasts 14 frames. Switch to `fly_glide` after one beat while aloft. Preserve the special clip when ordinary movement would switch to `jump_air` or `leap_air`.
- For `pounce`, start the spring at frame 4. Hands land on frame 16, after 0.5 seconds in flight. If physics starts immediately, seek the animation to frame 4. The ground impact of `slam` is frame 16 at normal speed or 0.444 seconds at 1.5 speed.
- For `leap_high`, start the spring at frame 5. The remaining 29 frames take 1.208 seconds. The charge uses the measured speed in STRIDE.

## Build and check

```sh
sh scripts/hero/build.sh tiger Male            # or: tigress Female, bear Bear, stag Stag
sh scripts/hero/build.sh tiger Male --motion   # also rebakes that size's clips
python3 scripts/hero/check_hero.py  # after all six --motion builds, before clearing tmp
blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview.py -- "walk:side:0,6,12 drive_bike:back:0"
```

The builder fits the mesh to the source pictures and paints the atlas from them. Do not edit the atlas or the .blend by hand, since a rebuild replaces both.

## Changing clothes and townspeople

The same clothes in other colours, and costumes for events, need no new model or picture. See [skins](skins.md).

An outfit is a whole second model of the hero, and the player swaps complete outfits in the hero picker. This keeps one mesh and one material on screen. Tiger has a kurta and Tigress a zip jacket. The choice is saved.

`scripts/hero/build_person.py` uses the shared 77-bone HeroRig. Pick a size in `specs.py` and keep its motion library. Fit the shoulder and wrist to the sleeve, then check reach in every vehicle. The driver uses a clothing fold for each seat shape. A street mesh keeps the same paint and has no seat folds.

| Step | Files and commands |
| --- | --- |
| Draw and measure | Put the front and back in `concept/people/npc_<key>.webp`, both sides and top in `npc_<key>_views.webp`. Enter the landmarks in `PEOPLE` in `scripts/hero/build_person.py`. |
| Reuse parts | Choose a boot, sandal, slipper or split hoof in `footwear.py`, or use the size’s paws. Fingers come from the size’s hero. The head uses shared jaw, eye and lid weights. `OUTFITS` keeps the original head, hands, feet and tail. |
| Build | Run `blender -b --factory-startup --python-exit-code 1 -P scripts/hero/build_person.py -- Rhino`. Substitute the new name for Rhino throughout. |
| Test shape and motion | Use the same command with `silhouette.py -- Rhino RhinoStreet`, then `check_person.py -- Rhino`. Inspect `people/Rhino` and `people/RhinoStreet` individually with `sh scripts/models/inspect.sh`. Review both corner sheets. |
| Fit held objects | For a carrier in `scripts/models/check_hand_bits.py`, run `blender -b --factory-startup --python-exit-code 1 -P scripts/hero/fit_grips.py -- fit Rhino`. Check the packed offsets with `scripts/models/check_hand_bits.py -- verify Rhino`. |
| Register | Add the size in `scripts/heroes.gd`, traits in `scripts/abilities.gd` and a portrait and clothes in `app/src/ui/looks.js`. Clothing names start with the wearer's name. |
| Picker | Render with `blender -b blender/heroes/HeroRig_Bear.blend -P scripts/hero/preview.py -- --person Rhino idle:portrait:0` using the chosen size. Copy the portrait to `app/assets/Rhino.webp`. Run `python3 scripts/hero/picker.py` after changing abilities and add women to the filter in `looks.js`. |

TigerKurta fits Tiger and TigressJacket fits Tigress. Fox, Goat, Buffalo and Langur each have two extra colours that use their own mesh. After any change of one of these four, run `scripts/hero/people_colours.py`. The app does not build while the colours are older than the body. The other townspeople use their original clothes.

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

Powers: every animal is good at what its real model is good at. The table in `scripts/abilities.gd` gives each one its running, jumping, strength, toughness, climbing reach and special move. Clothes change nothing. The special moves are in `scripts/special.gd`: Roar, Pounce, Slam, Charge, Leap and Fly. A new animal gets its row there before it is playable, and its icon in `app/assets/icons` when the move is new.

Water: `scripts/swim.gd`. The hero wades slowly, swims where the feet leave the ground, goes faster with Sprint and climbs or leaps out with Jump. No fighting in the water. A bird that comes down on water swims, and Fly lifts it off again. `Island.water()` gives the height of the sea, the lake and the calm parts of the rivers. A vehicle in deep water still goes back to the last dry place.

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
| bike_lean_L, bike_lean_R, bike_fall, look_back | riding |
| swim, push | world |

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
