# Sound and music

Every sound and every piece of music is our own. It is calculated by the scripts in `scripts/sound/`, so there is no recorded hiss, no licence and no copy of another game.

| What | Made by | Files |
|---|---|---|
| Steps, blows, doors, menu | `effects.py` | `assets/sound/step`, `act`, `ui` |
| Engines, horns, tyres, siren | `vehicles.py` | `assets/sound/vehicle` |
| Places, rain, thunder, bells | `places.py` | `assets/sound/place` |
| Music, written in sargam | `music.py` | `assets/sound/music` |

## In the game

- `scripts/audio_manager.gd` plays single sounds. One line in `SOUNDS` holds file, number of takes, volume and reach. Give a sound several takes, the game never plays the same one twice in a row.
- What happens to the player is heard at both ears. Everything else is heard from its place.
- `scripts/engine_sound.gd` mixes a slow and a fast engine loop by speed. `scripts/place_sound.gd` blends the sound of the place around the player. `scripts/music.gd` picks the piece for the place, the chase and the fight.
- Sounds follow the picture: steps come from the walking clip, wing beats from the flying clip, blows from the moment of contact.
- The player switches Music and Sound on or off in the Phone menu of the app.

## Making or changing one

1. Change its script, then run `sh scripts/tools/mac_check.sh run sh scripts/sound/make.sh effects` (or `vehicles`, `places`, the name of a piece). Without a name it makes all.
2. `check.py` runs at the end. It refuses hiss, clicks, cut waves, a loop that can be heard joining, and a wrong level. Never loosen it.
3. Short sounds are WAV, so they start at once. Loops and music are OGG.
4. Listen in the real app too: loud and quiet together, engine from standing to top speed, a walk through every kind of place.

There are no voices of characters yet. They are the next part.
