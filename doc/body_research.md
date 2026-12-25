# Body research: shoulder and arm

What we looked up about bodies that keep their shape in motion, and what we do with it. Written on 25 December 2026 from search results. The figures are common values, not strict rules. How it is built is in [hero](hero.md).

## What we found

- **The shoulder blade helps the arm.** Over a full raise the blade turns about 1° for every 2° of the arm. Studies measured anything from 1.25 to 7.3, so it is a guide. [1]
- **The first 30° are almost only the arm.** After that the arm and the blade move together. [2]
- **The turning point sits further in** than the middle of the round shoulder muscle, near where the blade meets the collarbone. [3]
- **Weights alone are not enough.** Shoulder, armpit, knee and groin are the places where a skinned body goes wrong. The usual cure is a correction shape made in the bent pose and blended in by the angle of the arm. [4]
- **Mesh lines should follow the muscle**, from the bottom of the chest up to the outer end of the shoulder, with enough lines under the armpit. [5]
- **Test with hard poses**: arms straight up, and the strong man pose. [3]

## What we do

| Finding | In our game |
|---|---|
| The blade helps the arm | `pose` in `animate.py` lifts the blade by up to 21° and starts at 25° of arm raise |
| Weights alone are not enough | shapes ArmUpL and ArmUpR from `raised` in `shoulders.py`, blended by `scripts/shoulder_shape.gd` from 40° to 140° |
| Shape made in the bent pose | made in the real pose of the clip `hands_up`. The arm keeps its full thickness up to its root |
| Test with hard poses | look at `hands_up`, `emote_wave` and `stretch` from the side, from behind and in front |

One rig and one shoulder serve all 26 characters. A new character gets both from the build.

## Not done yet

- Mesh lines on the heroes run straight around the chest, not along the muscle. This is worth changing only if we ever build a new body.
- Hips and knees have no correction shape. Look at them in deep crouch and kick first.

## References

1. [Scapulohumeral rhythm, Physiopedia](https://www.physio-pedia.com/Scapulohumeral_Rhythm)
2. [Shoulder elevation, University of Oklahoma](https://ouhsc.edu/bserdac/dthompso/web/namics/scapryme.htm)
3. [Shoulder rigging talks, Blender Artists](https://blenderartists.org/t/rigging-buff-characters/617255)
4. [Pose space deformations, Autodesk](https://help.autodesk.com/cloudhelp/2016/ENU/Maya/files/GUID-00699C13-8CA1-450C-937D-57C7B3DFD8C6.htm)
5. [Shoulder topology, Blender Artists](https://blenderartists.org/t/character-topology-shoulder/1149455)
