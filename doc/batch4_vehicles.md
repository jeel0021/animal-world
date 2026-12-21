# Batch 4 · Vehicles and Jugaad

Ready for author review against [Sheet 04](../concept/images/04_vehicles_jugaad.png). Blender 5.3.1 on macOS reopened the packed sources and reimported all four GLBs. Each kit has `blender/<kit>/<kit>.blend`, `assets/<kit>/<kit>.glb` and `assets/<kit>/materials.json`.

| Kit | Measured size | Stock LOD0 tris | Stock LOD1 tris | GLB bytes |
|---|---|---:|---:|---:|
| veh_motorcycle | 2.050 m long | 3,556 | 1,556 | 616,180 |
| veh_auto_rickshaw | 2.650 m long | 4,476 | 1,832 | 703,264 |
| jugaad_rocket_booster | 0.900 m wide | 1,524 | — | 353,992 |
| jugaad_monster_tyres | 0.800 m tread diameter | 1,196 each | — | 337,488 |

Both vehicle tiers share sockets and pivots in one GLB. **Select one suffix, _LOD0 or _LOD1, and hide both DragSpacer meshes for stock use.** GLB import can display all alternatives together. The two optional spacers add 56 triangles. The bike exceeds the approximate budgets by 56 triangles per tier. LOD1 drops its mirrors, spokes and suspension detail are reduced, and the auto loses mirror and cab trim detail. No automatic switching or collision is included.

## Axes and pivots

Blender uses metres, +Z up and −Y forward. glTF uses +Y up and +Z forward. The conversion is (X, Z, −Y). The roots sit on the ground at the longitudinal midpoint. The following glTF coordinates are relative to the vehicle root at neutral steer. Positive X is the rider's left. Paired rows list left first. Reimported node origins matched the Blender sources within 0.01 mm.

| Node | Motorcycle XYZ | Auto XYZ |
|---|---|---|
| Socket_Seat_Driver | 0, .797, −.135 | 0, .690, .270 |
| Socket_Seat_Passenger | — | 0, .735, −.690 |
| Socket_Hand_L / Socket_Hand_R | ±.273, 1.105, .519 | ±.273, 1.045, .885 |
| Steering and Socket_Wheel_F | 0, .325, .700 | 0, .255, 1.070 |
| Socket_Wheel_R | 0, .325, −.700 | — |
| Socket_Wheel_RL / Socket_Wheel_RR | — | ±.530, .255, −.870 |
| Socket_Rear | 0, .726, −1.025 | 0, .879, −1.325 |
| KickstandPivot | −.100, .330, −.100 | — |

Rotate Steering around local Y. It carries the fork, handlebars, grips, front guard and front axle. Spin the stock Spin_F, Spin_R, Spin_RL or Spin_RR around local X. The front and rear wheel radii are .325 m on the bike and .255 m on the auto. Fold the kickstand around local X. The visible stock stand is extended.

## Attachment fit

- **Rocket auto.** Parent Booster to Socket_Rear with zero local offset. The two orange cylinders point aft to leave both exhausts clear. Anchor_Flame_L and Anchor_Flame_R are at (±.235, 0, −.772) in booster coordinates with local +Z aimed aft. The lowest booster point sits .677 m above flat ground. From the rear contact point the limiting booster angle is 30.10°. On the 3-in-12 ramp line the minimum vertical gap is .399 m. The booster stays behind the vehicle and adds no front overhang. These are static checks. The bike rear socket is reserved for later fit work.
- **Monster bike.** Replace both Wheel and Spindle meshes with one Monster per wheel socket at (0, −.166, .028). Raise the root .241 m. Only Spin rotates, leaving the axle and yellow brackets stationary. The stock fork, shocks and guards stay in place.
- **Monster auto.** Keep the front wheel stock. Replace both rear wheels, show DragSpacer_RL and DragSpacer_RR, then place Monster at (±.370, −.166, .028) relative to each rear socket. Pitch the vehicle +9.295° around X and lift it .17617 m. Counter-rotate the three spin nodes by 9.295° for the preview contact phase. All three tyre bottoms measured within 0.001 mm of ground in this pose. The wider track and forward rake are specific to this rear-only setup.
- **Sweeps.** Blender mesh intersection checks found no stock wheel overlap with the chassis or front wheel overlap with its fork and guard at both LODs, using 13 steering angles from −30° to +30°. Monster treads were also sampled every 10° of spin, including 468 front poses per bike LOD. No tested tread intersection was found. The minimum sampled front tread vertex distance to fork or guard at straight steer was 14.85 mm at LOD0 and 15.02 mm at LOD1. This excludes suspension travel and continuous motion.

## Driver fit

Position the unmodified character root .625 m below Socket_Seat_Driver. All six characters were sampled on frames 1–49 of drive_bike and drive_auto. The shared rig has a right grip socket only. The left estimate mirrors it after checking wrist symmetry. Maximum distance to grip centre was 32.72 mm on the bike and 31.27 mm on the auto. Runtime hand alignment still needs testing, particularly when turning.

The auto canopy height is 2.174 m. Its central underside is 2.030 m. The highest measured driver point was Stag’s antler at 1.94289 m, leaving 87.11 mm to the central roof panel. The other five reached at most 1.73908 m. This check excludes entering, passenger fit, roof edge trim and body motion under acceleration. Tiger's tail passes through seat geometry in the previews. The driver clips need tail adjustment before release.

## Material review

Checked [coding standards](coding.md) at 014dc09. One original 512 × 512 [Workshop master](../assets/veh_motorcycle/textures/Workshop.webp) serves all four kits. The WebP header is VP8L, lossless. Each source packs the image. Each GLB embeds one identical PNG for independent use. No separate attachment copies of the WebP are needed.

The enamel, brushed steel, rubber and leather regions have painted warm highlights, cooler lows and edge darkening. Height and radial UVs place the gradients on the panels and wheels. The tank and side flash use mesh faces. Area-weighted split normals preserve hard changes of 45° and above. Small chamfers catch light on the seat, bumper, canopy and booster mount. Road and terrain tiling do not apply to this batch.

| Material | Roughness | Metallic |
|---|---:|---:|
| Paint_Tank / Paint_Fender | .34 / .30 | .19 / .19 |
| Paint_Body / Paint_Canopy | .33 / .41 | .13 / .06 |
| Paint_Booster / Paint_Bracket | .32 / .37 | .22 / .27 |
| Pinstripe | .40 | 0 |
| Rubber / Saddle | .89 / .62 | 0 |
| Alloy / Gunmetal | .31 / .39 | .83 / .77 |
| Tint | .085 | 0 |
| Headlight / Brake / HornAmber | .095 / .11 / .11 | 0 |

All 31 Blender material entries matched exported roughness and metallic factors. Paint slots use base colour multipliers. Blender's initial exporter omitted those multipliers, so the GLB factors were restored from the source colours. When re-exporting, compare with materials.json before replacing the GLB. The windscreen uses alpha .24 without refraction. Emission is visual only.

Earlier approved GLBs were checked read-only. Batch 1 uses .72 roughness on clothing, fur and eyes. Batch 2 uses .84 across Town and Grove including lamp glass and metals. Batch 3 coats use .79 and eyes .72. These predate the new ranges. They remain unchanged pending a separate polish pass.

## Review limits

Local Cycles previews in ignored `build/` use the reimported GLBs. See `v4_bike_*`, `v4_auto_*`, `v4_rocket_*` and `v4_exploded.png`. The latter separates the tyre, rim, axle and bracket pair along an axle guide. Tiger uses frame 12. The Sunny, Monsoon and Night pairs use 1280 × 720 near and distant framing with both attachments. The silhouettes stay distinct, though fine tread and engine details recede at night. Monsoon is a lighting study without rain simulation.

Godot import, physics, steering and LOD behaviour, vehicle controls, lights at runtime, VFX, audio, Android, Realme C21Y and performance remain unverified. Stop for author review.
