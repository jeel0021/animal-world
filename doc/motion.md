# Motion measurements

| Body | Original GLB bytes | Compressed library bytes | Charge m/s |
|---|---:|---:|---:|
| Male | 3819036 | 1180658 | 3.55 |
| Female | 3833752 | 1179129 | 3.42 |
| Bear | 3834528 | 1182930 | 3.52 |
| SheBear | 3823120 | 1180002 | 3.51 |
| Stag | 3814624 | 1179534 | 3.55 |
| Doe | 3820568 | 1180653 | 3.38 |

Total size went from 22,945,628 bytes for 67 clips to 6,058,226 bytes for 86 then 6,502,144 bytes for 93 and 7,082,906 bytes for 105.

In separate runs of headless Godot 4.7.2, retaining all six libraries increased static memory by 22,600,720 bytes before and 22,917,252 bytes with all 105 clips. The total key count fell from 441,571 to 398,313. This measures the resources in isolation. Device memory and exported app size were outside the test.

Use `scripts/hero/memory.gd` in a scratch Godot project containing all six libraries at the root. Pass `-- --legacy` for the imported original GLBs.

## Shops and larger vehicles

Use 24 fps and zero-based frames. The listed lengths exclude the duplicate last key of loops. Start and release the standing loops with a 0.15 second blend. Keep the prop on the moving hand during the blend. For a full bite or sip, release just before frame 48.

| Clip | Frames | Playback and contact |
|---|---:|---|
| eat | 48 | Loop. A right-hand bite at frame 17 followed by chewing. |
| drink_tea | 48 | Loop. The glass rises to the muzzle at 17, tilts at 23 and returns by 39. |
| hand_over, take_item | 32 each | Start together 1.04 m apart, facing one another. Transfer the item on frame 16. Both grips close on the same handle at frames 16 and 17. |
| sit_down, stand_up | 24 each | One way each. The chair centre is the motion origin and the seat is 0.45 m high. The feet stay in front of the chair. |
| sit_bench | 48 | Existing loop for chairs and benches. Start at frame zero after sitting down. |
| sit_salon | 48 | Loop on the same seat, chin up and eyes relaxed. Blend from and to the seated pose over 0.2 seconds. |
| repair | 36 | Existing low wheel repair loop. Use a tool between the right hand and the hub. |
| repair_engine | 36 | Loop. Left hand braced at 0.94 m, right hand works a tool under the open bonnet. |
| cab_up, cab_down | 34 each | One way each. Start at ground level for entry and at the top for exit. The same ground origin is used in both directions. |
| drive_truck | 48 | Loop for a truck, bus or tractor with a broad, shallow steering wheel. |
| drive_scooter | 48 | Loop with both feet close on a flat footboard. |

The seated transition starts standing 0.38 times the body scale in front of the chair centre. Body scale is the rest height of Hips divided by 0.906 m. Place the visual origin at the chair before entering the clip and compensate that offset on release. The step animation carries the body 0.65 m forward and 0.60 m up. Place treads at 0.30 and 0.60 m, starting 0.29 and 0.61 m forward. The lead foot loads at frame 11, the other at 23, then both stand on the landing at 31. The rail lies 0.32 m to the left and 0.50 m forward.

For the exchange, centre a horizontal 32 mm diameter handle over the midpoint at 1.12 m height. The grips are 0.12 m either side of centre. While eating or drinking, follow the animated right hand without overriding its pose with the static carry pose. The glass axis points from PinkyR towards IndexR. Position the TeaGlass origin 6 mm along this axis from the grip centre.

### Driver socket references

These are neutral targets for fitting, measured from Socket_Seat_Driver in metres. The actual Socket_Grip_L/R and Socket_Peg_L/R nodes drive the existing contact modifier. Keep the seat offset at 0.625 m. Mirror the lateral distances for the other side.

| Clip | Grip sideways, forward, above seat | Foot sideways, forward, below seat | Rim radius at fingers |
|---|---|---|---:|
| drive_truck | 0.225, 0.45, 0.41 | 0.17, 0.49, 0.435 | 16 mm |
| drive_scooter | 0.27, 0.55242, 0.20412 | 0.098, 0.40, 0.455 | 19 mm |

The first traffic models on main (c0a6190) share their sockets with the jeep and motorcycle. On the bus, cargo truck and tractor the current wheel has a 0.185 m radius. The steering modifier draws the arms down and inward from the wider pose above. On DeliveryScooter the current motorcycle pegs are 0.47 m apart. They override the close stance in the clip. To keep the feet together, the vehicle owner needs a common footboard with its two peg sockets 0.196 m apart at the scooter foot targets above.

A headless Godot 4.7.2 test applied the existing contact modifier to each saved driving loop at every 24 fps key. It used the driver, grip and peg positions from CityBus, CargoTruck, Tractor and DeliveryScooter. At neutral and both limits (0.70 radians for wheels and 0.22 for handlebars), all six sizes reached the sockets. The largest distance from the computed grip centre to its target was 0.15 mm. This measures reach to the socket, not finger clearance from the steering mesh.

## Sharing local rotations

Tracks present in all six sizes, compared with Male at each 24 fps key. A shared track must match every size within its angular tolerance after key reduction.

- Fingers match on 0 of 2772 tracks.
- Facial tracks match on 114 of 236 tracks.
- Tails match on 805 of 840 tracks.

Each size retains its own library, shared by every character of that size. No complete group of rotations can be substituted across all sizes within tolerance. The saved libraries omit scale and rest tracks and retain one key for a fixed pose that differs from rest.

## Largest change across all six sizes

Godot samples the original and reloaded reduced animations at 48 Hz. Each column gives the worst local joint error for that clip, including half frames.

| Clip | Position mm | Rotation degrees | Fingers and tail degrees |
|---|---:|---:|---:|
| angry | 0.157135 | 0.074320 | 0.238684 |
| back_kick | 0.000120 | 0.073286 | 0.223836 |
| balance | 0.279637 | 0.074665 | 0.235235 |
| bike_cheer | 0.000000 | 0.031980 | 0.237584 |
| bike_trick_side | 0.363052 | 0.074710 | 0.239282 |
| bike_trick_up | 0.363052 | 0.074592 | 0.239281 |
| block | 0.269651 | 0.074760 | 0.000016 |
| block_hit | 0.342080 | 0.074411 | 0.000016 |
| cab_down | 0.000123 | 0.074997 | 0.237072 |
| cab_up | 0.000133 | 0.074994 | 0.237072 |
| carry_box | 0.262395 | 0.074691 | 0.237453 |
| charge | 0.000060 | 0.025924 | 0.237312 |
| clap | 0.377264 | 0.074820 | 0.237453 |
| claw_left | 0.038981 | 0.074968 | 0.239836 |
| claw_right | 0.101805 | 0.074078 | 0.239853 |
| climb_low | 0.000062 | 0.068445 | 0.229996 |
| climb_up | 0.000238 | 0.071624 | 0.237937 |
| dance | 0.344023 | 0.070537 | 0.237080 |
| dig | 0.000060 | 0.074999 | 0.229941 |
| dodge | 0.000060 | 0.074285 | 0.198796 |
| drink_tea | 0.376370 | 0.074846 | 0.237005 |
| drive_auto | 0.349760 | 0.074861 | 0.231087 |
| drive_bike | 0.349760 | 0.074921 | 0.239342 |
| drive_car | 0.349760 | 0.074685 | 0.231085 |
| drive_scooter | 0.000000 | 0.072876 | 0.231079 |
| drive_truck | 0.000000 | 0.073814 | 0.231081 |
| eat | 0.376370 | 0.074704 | 0.237005 |
| emote_roar | 0.320022 | 0.074841 | 0.236640 |
| emote_wave | 0.376980 | 0.074893 | 0.239657 |
| enter_exit | 0.340641 | 0.074862 | 0.239652 |
| fall_back | 0.160895 | 0.072894 | 0.239372 |
| fall_front | 0.346452 | 0.064016 | 0.239998 |
| fight_back | 0.000060 | 0.070486 | 0.226764 |
| fight_forward | 0.000060 | 0.070482 | 0.226764 |
| fight_idle | 0.289895 | 0.074919 | 0.237261 |
| fight_left | 0.000060 | 0.070482 | 0.226764 |
| fight_right | 0.000060 | 0.070486 | 0.226764 |
| fly_flap | 0.337839 | 0.073462 | 0.236905 |
| fly_glide | 0.365496 | 0.074982 | 0.233211 |
| get_up | 0.367968 | 0.074029 | 0.239415 |
| get_up_front | 0.316940 | 0.074768 | 0.239269 |
| hand_over | 0.335667 | 0.074968 | 0.238027 |
| hands_up | 0.376980 | 0.074893 | 0.239662 |
| headbutt | 0.192642 | 0.074592 | 0.239439 |
| heavy | 0.093102 | 0.075001 | 0.234855 |
| hit_back | 0.000061 | 0.074981 | 0.224080 |
| hit_front | 0.000060 | 0.074599 | 0.226119 |
| hit_heavy | 0.000179 | 0.074437 | 0.230200 |
| hit_left | 0.000060 | 0.074212 | 0.171115 |
| hit_right | 0.000060 | 0.069907 | 0.171115 |
| hook | 0.227851 | 0.074790 | 0.239913 |
| idle | 0.360147 | 0.074757 | 0.239624 |
| jump_air | 0.145903 | 0.074904 | 0.000015 |
| jump_land | 0.000060 | 0.000020 | 0.181488 |
| jump_run | 0.000060 | 0.066666 | 0.238220 |
| jump_start | 0.000119 | 0.042041 | 0.181488 |
| kick | 0.175819 | 0.073036 | 0.232224 |
| land_hard | 0.000060 | 0.067430 | 0.238605 |
| land_roll | 0.000060 | 0.069822 | 0.233212 |
| laugh | 0.379562 | 0.074965 | 0.238684 |
| leap_air | 0.345469 | 0.073321 | 0.239594 |
| leap_high | 0.312269 | 0.074826 | 0.238924 |
| look_around | 0.375286 | 0.074990 | 0.235655 |
| parry | 0.000179 | 0.074083 | 0.232901 |
| phone | 0.360147 | 0.074757 | 0.239624 |
| pick_up | 0.367078 | 0.074254 | 0.237076 |
| pickup | 0.204531 | 0.074701 | 0.238331 |
| pounce | 0.353456 | 0.071183 | 0.237923 |
| punch | 0.127652 | 0.074755 | 0.234379 |
| punch_2 | 0.127652 | 0.074747 | 0.234379 |
| put_down | 0.367078 | 0.074255 | 0.237079 |
| repair | 0.000000 | 0.074444 | 0.238225 |
| repair_engine | 0.364896 | 0.074793 | 0.238231 |
| run | 0.000060 | 0.065445 | 0.227851 |
| run_scared | 0.000060 | 0.016831 | 0.212057 |
| run_start | 0.000060 | 0.070313 | 0.235422 |
| run_stop | 0.000060 | 0.073922 | 0.239813 |
| salute | 0.376463 | 0.066233 | 0.234378 |
| scared | 0.000002 | 0.045026 | 0.232366 |
| sell | 0.369226 | 0.074984 | 0.239589 |
| sit_bench | 0.000000 | 0.066381 | 0.231092 |
| sit_down | 0.200311 | 0.074645 | 0.165153 |
| sit_passenger | 0.000000 | 0.074088 | 0.231092 |
| sit_salon | 0.000000 | 0.074999 | 0.231092 |
| slam | 0.288308 | 0.074872 | 0.237923 |
| slide | 0.000000 | 0.072849 | 0.221150 |
| slide_end | 0.000060 | 0.069825 | 0.231486 |
| spin_kick | 0.000067 | 0.073286 | 0.238482 |
| sprint | 0.000060 | 0.028269 | 0.212052 |
| stand_up | 0.200311 | 0.074646 | 0.165156 |
| stretch | 0.000000 | 0.073658 | 0.235655 |
| stumble | 0.000119 | 0.074414 | 0.233995 |
| sweep | 0.305497 | 0.074978 | 0.239600 |
| tail_sweep | 0.000075 | 0.073286 | 0.238482 |
| take_item | 0.335668 | 0.074998 | 0.238027 |
| take_photo | 0.294516 | 0.074942 | 0.239952 |
| talk | 0.360147 | 0.074757 | 0.239624 |
| teach | 0.000000 | 0.073567 | 0.238708 |
| throw_fish | 0.310120 | 0.074745 | 0.238094 |
| turn_180 | 0.000060 | 0.074074 | 0.231800 |
| uppercut | 0.104904 | 0.074948 | 0.238697 |
| vault | 0.000238 | 0.028192 | 0.235935 |
| wait | 0.360366 | 0.074983 | 0.238664 |
| walk | 0.000060 | 0.060468 | 0.237725 |
| wing_slap | 0.039101 | 0.074967 | 0.237087 |
