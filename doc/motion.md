# Motion measurements

| Body | Original GLB bytes | Compressed library bytes | Charge m/s |
|---|---:|---:|---:|
| Male | 3819036 | 1083160 | 3.55 |
| Female | 3833752 | 1084478 | 3.42 |
| Bear | 3834528 | 1085820 | 3.52 |
| SheBear | 3823120 | 1083185 | 3.51 |
| Stag | 3814624 | 1081644 | 3.55 |
| Doe | 3820568 | 1083857 | 3.38 |

Total size went from 22,945,628 bytes for 67 clips to 6,058,226 bytes for 86 and 6,502,144 bytes for 93.

In separate runs of headless Godot 4.7.2, retaining all six libraries increased static memory by 22,600,720 bytes before and 20,752,412 bytes with all 93 clips. The total key count fell from 441,571 to 366,674. This measures the resources in isolation. Device memory and exported app size were outside the test.

Use `scripts/hero/memory.gd` in a scratch Godot project containing all six libraries at the root. Pass `-- --legacy` for the imported original GLBs.

## Sharing local rotations

Tracks present in all six sizes, compared with Male at each 24 fps key. A shared track must match every size within its angular tolerance after key reduction.

- Fingers match on 0 of 2460 tracks.
- Facial tracks match on 112 of 220 tracks.
- Tails match on 711 of 744 tracks.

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
| drive_auto | 0.349760 | 0.074861 | 0.231087 |
| drive_bike | 0.349760 | 0.074921 | 0.239342 |
| drive_car | 0.349760 | 0.074685 | 0.231085 |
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
| run | 0.000060 | 0.065445 | 0.227851 |
| run_scared | 0.000060 | 0.016831 | 0.212057 |
| run_start | 0.000060 | 0.070313 | 0.235422 |
| run_stop | 0.000060 | 0.073922 | 0.239813 |
| salute | 0.376463 | 0.066233 | 0.234378 |
| scared | 0.000002 | 0.045026 | 0.232366 |
| sell | 0.369226 | 0.074984 | 0.239589 |
| sit_bench | 0.000000 | 0.066381 | 0.231092 |
| sit_passenger | 0.000000 | 0.074088 | 0.231092 |
| slam | 0.288308 | 0.074872 | 0.237923 |
| slide | 0.000000 | 0.072849 | 0.221150 |
| slide_end | 0.000060 | 0.069825 | 0.231486 |
| spin_kick | 0.000067 | 0.073286 | 0.238482 |
| sprint | 0.000060 | 0.028269 | 0.212052 |
| stretch | 0.000000 | 0.073658 | 0.235655 |
| stumble | 0.000119 | 0.074414 | 0.233995 |
| sweep | 0.305497 | 0.074978 | 0.239600 |
| tail_sweep | 0.000075 | 0.073286 | 0.238482 |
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
