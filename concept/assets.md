# Asset List — Animal World: Jungle City

Complete inventory of assets needed, mapped to the modular `assets/<name>/` folder layout defined in [concept.md](concept.md). Every item under `assets/<name>/` owns its own model, material, textures and Godot scene so it can be replaced or deleted independently.

**Legend**
- **P1** = First playable vertical slice (`300 × 300 m`, 6 characters, 2 vehicles, 2 attachments, 3 moods)
- **P2** = First expansion (remaining humanoid animals, core vehicles/Jugaad, town & missions)
- **P3** = Full open world (custom-rig animals, aircraft/boats, extended city/jungle regions)
- **Owner:** `A` = Astra (concept → Blender → materials) · `G` = Gemini Helium (optimization → Godot → Android testing) · `A+G` = Both
- **Budgets:** All triangle counts and texture sizes are **proposed starting budgets, unverified**.

---

## 1. Concept images (`concept/images/`)

The author approved sheets 01–06 and 09 with the engineering notes below. OpenAI image generation produced seven 1536 × 1024 PNGs. Sheets 07 and 08 remain deferred.

The Phase 1 block is 300 × 300 m. Batch 1 uses a 1.80 m crown height. Other dimensions are proposals. Use the written values for review. The illustrations exaggerate landmarks and the scale bar is approximate. Do not measure distances from pixels.

| Sheet | Proposed reference dimensions and checks |
|---|---|
| 01 | 1.80 m to crown, excluding ears and antlers. Check shared joints, grips, seated reach and tail clearance in Blender. |
| 02 | 18 × 16 m lot, 6 × 3.6 m clear bay opening, 4 m gate, 4 × 6 m pad. Keep at least 3.2 m clear between lift posts within the 6 m bay. Check the turn from the pad to the loop. |
| 03 | 2.4 × 1.8 × 2.5 m kiosk. The 6 m street and two 1.5 m footpaths occupy 9 m. |
| 04 | Motorcycle 2.05 m, auto 2.65 m, booster 0.90 m, tyre diameter 0.80 m. Before Batch 3 the author will choose rear-only or all three monster tyres for the auto. Validate steering and suspension clearance. |
| 05 | Two 3.5 m lanes and two 1 m shoulders occupy 9 m. Use low-poly palms and banyans. Simulate wet reflections in the Compatibility shader and skip planar reflections. |
| 06 | Lay out six 50 m cells per axis. Use the map only for zones. Place geometry by the written metres on sheets 02, 03 and 05. |
| 09 | 48 dp minimum touch target. Check the controls on a device later. Sheet 01 governs character proportions. |

| File | Phase | Subject | Owner |
|---|---|---|---|
| [01_characters_hero.png](images/01_characters_hero.png) | P1 | Style B turnaround: Tiger + Tigress (marketing face), plus Bear & Deer proportion sheet | A |
| [02_garage_home.png](images/02_garage_home.png) | P1 | Jugaad Garage, workshop bay, starting house, yard layout | A |
| [03_village_market.png](images/03_village_market.png) | P1 | Indian village street, chai stall, shops, electric poles, signage mood | A |
| [04_vehicles_jugaad.png](images/04_vehicles_jugaad.png) | P1 | Motorcycle & Auto-rickshaw with rocket booster & monster tyres | A |
| [05_monsoon_jungle_road.png](images/05_monsoon_jungle_road.png) | P1 | Highway edge, monsoon wet-road mood, stylized trees, mountain backdrop | A |
| [06_world_layout_aerial.png](images/06_world_layout_aerial.png) | P1 | Top-down `300 × 300 m` P1 block placed inside full Jungle City / Suryanagar map | A |
| `07_species_batch2.png` | P2 | Lion, Langur, Wolf, Fox M/F silhouettes on shared rig | A |
| `08_species_custom.png` | P3 | Cobra, Peafowl, Elephant anatomy & clothing fit sheets | A |
| [09_ui_style.png](images/09_ui_style.png) | P1 | In-game phone, HUD buttons, character creator & garage panel look | A |

---

## 2. Shared character system (`assets/char_*`)

Every humanoid species shares one skeleton, bone naming and animation library so clothing, vehicles and emotes stay compatible.

| Folder | Phase | Contents & notes | Proposed budget | Owner |
|---|---|---|---|---|
| `assets/char_rig/` | P1 | Master humanoid skeleton (`Skeleton3D`), facial blendshape/bone spec, M/F bone-scale profiles, seat/hand/prop attach points (`Socket_HandR`, `Socket_Head`, `Socket_Back`, `Socket_Hip`) | 45–60 bones | A+G |
| `assets/char_bodies/` | P1 | Modular base bodies: `slim`, `athletic`, `heavy` (male & female proportions, fur-ready UV layout, neck/wrist/ankle seams matching heads & footwear) | 2.5–4k tris each, 1024 px atlas | A |
| `assets/char_anims/` | P1 | Shared library: `idle`, `walk`, `run`, `sprint`, `jump_start`, `jump_air`, `jump_land`, `drive_bike`, `drive_auto`, `enter_exit`, `emote_dance`, `emote_laugh`, `emote_wave`, `emote_pose`, plus species signature emotes | Baked skeletal clips | A+G |
| `assets/char_anims/` *(add)* | P2 | `drive_car`, `drive_tractor`, `swim`, `climb_ladder`, `talk`, `sit_chair`, `carry_box`, `selfie_pose`, `stunt_cheer` | Baked skeletal clips | A+G |
| `assets/char_clothing/` | P1 | Fitted variants for body types: `shirt_basic`, `jeans`, `kurta`, `jacket_mechanic` + colour/pattern mask texture | 0.8–2k tris each, shared 1024 px atlas | A |
| `assets/char_clothing/` *(add)* | P2 | `saree` (simplified leg-safe drape), `shorts`, `hoodie`, `sherwani`, `salwar`, `police_uniform`, `racing_suit`, `dhoti`, `apron_chai` | 0.8–2.5k tris each | A |
| `assets/char_accessories/` | P1 | `gamcha`, `sunglasses_aviator`, `cap`, `mechanic_gloves` | 100–600 tris each, shared 512 px atlas | A |
| `assets/char_accessories/` *(add)* | P2 | `turban`, `crown`, `round_shades`, `gold_chain`, `bangles`, `earrings`, `helmet_bike`, `helmet_stunt`, `bandana`, `backpack`, `wrench_prop` | 100–800 tris each | A |
| `assets/char_footwear/` | P1 | `sneakers`, `boots`, `chappals` | 200–500 tris/pair, shared 512 px atlas | A |
| `assets/char_fur_patterns/` | P1 | Swap-ready albedo/mask textures: tiger stripes, bear coat, deer spots/solid, tintable RGB masks for player colour picker | 512 px packed masks | A |
| `assets/char_eyes/` | P1 | Expressive stylized eye mesh/shader + colour tint + blink/angry/happy/surprised expression frames | 1 shared 512 px sheet | A+G |

---

## 3. Playable animals (`assets/species_<name>/`)

Each folder holds **head mesh (M/F variant or blend), ears/horns/crest, tail, hands/paws, feet, species fur texture, signature emote clip** — plugged into `assets/char_rig/`.

| Folder | Phase | Variants | Unique parts & notes | Proposed tris (head+tail+limbs) | Owner |
|---|---|---|---|---|---|
| `assets/species_tiger/` | P1 | Tiger, Tigress | Striped head, muzzle, ears, fangs, long tail, paw hands/feet; **marketing face**; signature roar | 2–3.5k | A+G |
| `assets/species_bear/` | P1 | Bear, She-bear | Broad snout, round ears, short stub tail, heavy claws/paws; chest beat | 2–3.5k | A+G |
| `assets/species_deer/` | P1 | Stag, Doe | Long neck fit, antlers (Stag) / smooth ears (Doe), short tail, hooves; elegant leap | 2–3.8k | A+G |
| `assets/species_lion/` | P2 | Lion, Lioness | Mane mesh (Lion), tufted tail, royal pose | 2.2–4k | A+G |
| `assets/species_langur/` | P2 | Male, Female | Silver-grey fur, black face mask, long curling tail, slim agile limbs; acrobatics | 2–3.2k | A+G |
| `assets/species_wolf/` | P2 | Male, Female | Pointed ears, snout, bushy tail; howl | 2–3.2k | A+G |
| `assets/species_fox/` | P2 | Fox, Vixen | Big ears, sharp snout, white-tipped fluffy tail; mischievous laugh | 2–3.2k | A+G |
| `assets/species_cobra/` | P3 | Male, Female | **Custom rig**: hood flare bones, tapered lower body/coiled driving adapter; hood flare emote | 2.5–4.5k | A+G |
| `assets/species_peafowl/` | P3 | Peacock, Peahen | **Custom rig**: articulated tail fan (Peacock), head crest, beak, feathered neck; feather dance | 3–6k | A+G |
| `assets/species_elephant/` | P3 | Bull, Cow | **Custom rig**: trunk bone chain, large ears, tusks (Bull), wide-frame body fit; trumpet | 3.5–5.5k | A+G |

*(Optional NPC-only species in `assets/species_goat/` and `assets/species_buffalo/` — see Section 4.)*

---

## 4. NPCs & traffic drivers (`assets/npc_*`)

Named story/town roles reuse playable species + clothing first to save APK size and rigging time.

| Folder | Phase | NPC Role | Species | Extra assets needed | Owner |
|---|---|---|---|---|---|
| `assets/npc_mechanic/` | P2 | Garage mechanic | Bear | Greasy apron preset, wrench prop, idle loop | A |
| `assets/npc_police/` | P2 | Police inspector | Lioness | Khaki uniform, cap, whistle/badge, baton | A |
| `assets/npc_chai/` | P2 | Chai shop owner | Langur | Towel on shoulder, kettle & glass props | A |
| `assets/npc_racer/` | P2 | Racing champion | Tigress | Racing jacket, checkered scarf, helmet | A |
| `assets/npc_jeweller/` | P2 | Jewellery merchant | Peacock | Festive kurta, glasses, shop tray prop | A |
| `assets/species_goat/` | P2 | Auto driver | Goat | Head, beard, horns, tail (shared humanoid rig) | A+G |
| `assets/species_buffalo/` | P2 | Farmer | Buffalo | Head, curved horns, tail, dhoti/gamcha preset | A+G |
| `assets/npc_fashion/` | P2 | Fashion shop owner | Fox | Stylish jacket, shades, measuring tape | A |
| `assets/npc_trucker/` | P3 | Truck driver | Elephant | Vest, cap, truck-seat anim offset | A |
| `assets/npc_teacher/` | P2 | School teacher | Deer | Saree/kurta, glasses, book prop | A |
| `assets/npc_crowd_presets/` | P2 | Pedestrian/driver templates | Mixed | Lightweight LOD/merged clothing configs, no face blendshapes | A+G |

---

## 5. Vehicles (`assets/veh_*`)

Every vehicle exports a consistent socket set so *Jugaad* attachments snap cleanly:
`Socket_Rear`, `Socket_Roof`, `Socket_Wheels_FL/FR/RL/RR`, `Socket_Side_L/R`, `Socket_Hitch`, `Socket_Seat_Driver`, `Socket_Seat_Passenger`.

| Folder | Phase | Vehicle | Details & LOD plan | Proposed tris (LOD0 / LOD1) | Owner |
|---|---|---|---|---|---|
| `assets/veh_motorcycle/` | P1 | Old modified motorcycle | Steering fork, spinning wheels, kickstand, headlight/tail-light emissive, seat socket, paint tint | 3.5k / 1.5k | A+G |
| `assets/veh_auto_rickshaw/` | P1 | Desi auto-rickshaw | Yellow-green canopy, front wheel + 2 rear wheels, handlebar, open cabin interior, horn/lights, paint tint | 5k / 2k | A+G |
| `assets/veh_tractor/` | P2 | Village tractor | Big rear axles, exhaust stack, headlights, hitch socket for trailers, mud-ready shader | 6k / 2.5k | A+G |
| `assets/veh_jeep/` | P2 | Open utility jeep | Roll cage, removable canopy, headlights, spare wheel | 6.5k / 2.5k | A+G |
| `assets/veh_car_compact/` | P2 | Hatchback / sedan | Everyday traffic + player base car, paintable body, openable doors optional | 5.5k / 2k | A+G |
| `assets/veh_car_luxury/` | P2 | Sports / muscle car | Showroom reward car, spoiler socket, brake glow | 7k / 3k | A+G |
| `assets/veh_truck/` | P2 | Painted Indian highway truck | Boxy cab, decorated bumper/painted panels, flatbed socket for ramp | 8k / 3.5k | A+G |
| `assets/veh_bicycle/` | P2 | Local commuter bicycle | Pedal crank, basket option, small-motor socket | 2.5k / 1k | A+G |
| `assets/veh_police/` | P2 | Police jeep/van | Flashing roof lightbar, siren audio hook | 6.5k / 2.5k | A+G |
| `assets/veh_boat/` | P3 | River motorboat | Buoyancy hull points, wake VFX anchor | 3.5k / 1.5k | A+G |
| `assets/veh_jet_ski/` | P3 | Beach jet ski | Fast water craft, spray anchor | 2.5k / 1k | A+G |
| `assets/veh_prop_plane/` | P3 | Small propeller plane | Spinning prop, control surfaces, airstrip landing gear | 6k / 2.5k | A+G |
| `assets/veh_helicopter/` | P3 | Compact helicopter | Main + tail rotor blades, skid collision | 6.5k / 2.5k | A+G |

---

## 6. Jugaad modular attachments (`assets/jugaad_*`)

Self-contained parts attached via vehicle sockets in Godot (`scripts/`).

| Folder | Phase | Attachment | Compatible base(s) | Gameplay & VFX hooks | Proposed tris | Owner |
|---|---|---|---|---|---|---|
| `assets/jugaad_rocket_booster/` | P1 | Dual/single thruster tube + metal straps + pressure gauge | Auto-rickshaw *(universal `Socket_Rear`)* | Impulse boost, flame/smoke anchor, overheat meter | 1–1.8k | A+G |
| `assets/jugaad_monster_tyres/` | P1 | Oversized treaded tyre + wide hub + lift bracket | Auto-rickshaw, motorcycle *(universal wheel override)* | Raises suspension/collider radius, boosts off-road clearance | 0.6–1.2k / wheel | A+G |
| `assets/jugaad_glider_wings/` | P2 | Folding bamboo/metal cloth wings + struts | Motorcycle, bicycle (`Socket_Roof`/`Side`) | Low-gravity air glide after ramps | 1.2–2k | A+G |
| `assets/jugaad_amphibious/` | P2 | Side pontoons + rear mini-propeller | Jeep, car | Floats and drives across rivers/dam | 1.5–2.5k | A+G |
| `assets/jugaad_stunt_ramp/` | P2 | Steel frame foldable ramp deck | Truck (`Socket_Rear` flatbed) | Deploys playable mobile jump ramp anywhere | 1.5–2.5k | A+G |
| `assets/jugaad_bike_motor/` | P2 | Bolt-on mini engine + exhaust + fuel can | Bicycle | Converts cycle to motorized pocket bike | 0.8–1.2k | A+G |
| `assets/jugaad_hydraulic_jump/` | P2 | Reinforced coil/piston struts | Car, jeep, auto | Timed vertical hop / dance bounce button | 0.8–1.5k | A+G |
| `assets/jugaad_baraat_trailer/` | P2 | Decorated wedding trailer (marigolds, canopy, speakers, lights) | Tractor (`Socket_Hitch`) | *Baraat Express* mission payload, hinge joint | 3–5k | A+G |
| `assets/jugaad_paint_decals/` | P2 | Shared decal/sticker atlas (flames, desi slogans, lotus, stripes) | All vehicles | Cheap customization via shader/overlay | 1× 1024 px sheet | A |

---

## 7. Architecture, roads & world kits (`assets/env_*`)

Build with modular walls, roofs and trim sheets (512–1024 px shared atlases) to keep draw calls and APK size low.

| Folder | Phase | Contents | Notes & collision | Owner |
|---|---|---|---|---|
| `assets/env_garage_jugaad/` | P1 | Player's tin-roof workshop garage, lift/service bay, workbench, tool rack, signboard, attached small house, courtyard gate, spawn pad | Enterable bay, simple box colliders, interior night bulbs | A+G |
| `assets/env_village_kit/` | P1 | Modular concrete/brick/mud house shells, sloped/flat roofs, balconies, wooden doors, painted shutters, parapet walls, stairs, overhead water tanks | 1–2 shared atlases, static collision | A+G |
| `assets/env_market_kit/` | P1 | Roadside shop fronts, corrugated awnings, colourful tarps, hanging signboards, cloth stalls, fruit/vegetable crates, speed bumps | Supports narrow market lane in P1 | A+G |
| `assets/env_chai_tapri/` | P1 | Iconic chai stall kiosk, stove, kettle, plastic stools, bench, umbrella, hanging biscuit strips | Social hub prop pack | A+G |
| `assets/env_road_kit/` | P1 | Straight, gentle curve, T-junction, cross-junction, speed bump, culvert, dirt village track, footpath/curb, wet-road shader roughness switch | Seamless tiling meshes matching `300 × 300 m` grid | A+G |
| `assets/env_stunt_kit/` | P1 | Metal/wooden mega ramp, small dirt jump, guard rails, checkered start/finish banner, breakable crates/barrels | Clean angled wedge colliders | A+G |
| `assets/env_stunt_kit/` *(add)* | P2 | Loop-de-loop, wall-of-death bowl, gap jump, rooftop plank bridges | Tuned smooth curve colliders | A+G |
| `assets/env_street_props/` | P1 | Electric poles + sagged cables (simple ribbons), streetlights (night emissive), dustbins, tyres, parked handcart, bollards, hand pump, bus stop shelter, temple/shrine corner | `MultiMesh` friendly for repeated props | A+G |
| `assets/env_old_city_kit/` | P2 | Multi-storey haveli facades, arches, hanging lanterns, rooftop parkour units, balcony lines | Packed trim sheet | A+G |
| `assets/env_modern_city_kit/` | P2 | Apartment blocks, vehicle showroom, mall facade, flyover segments, traffic signals, petrol pump | Distant LOD shells | A+G |
| `assets/env_farmland_kit/` | P2 | Crop rows (billboard/cards), haystack, fence posts, barn shed, well/waterwheel | Lightweight `MultiMesh` | A+G |
| `assets/env_fort_mountains/` | P3 | Western Ghats hill fort gate/bastions, cliff ledges, winding mountain guardrails, viewpoint deck | Low-poly distance LODs | A+G |
| `assets/env_dam_bridge/` | P3 | Dam wall, spillway gate, steel/concrete river bridge | Simple box/mesh colliders | A+G |
| `assets/env_airport_kit/` | P3 | Short runway strips, control tower, hangar, windsock, runway lights | Flat collision deck | A+G |
| `assets/env_mela_kit/` | P3 | Animated Ferris wheel, carnival arch, tent stalls, fairy lights, stage | Animated wheel node | A+G |
| `assets/env_beach_industrial/` | P3 | Pier planks, resort huts, factory sheds, shipping containers, static crane | Shared industrial atlas | A+G |
| `assets/env_railway/` | P3 | Rail track segments, crossing gate, warning bell, station platform | Optional moving train later | A+G |

---

## 8. Nature, terrain & atmosphere (`assets/nat_*`)

Keep vegetation **clean stylized and low-poly** (cards/blobs with LODs + alpha scissor where needed) — never repeat heavy photoreal canopies on Low preset.

| Folder | Phase | Contents | Notes & target | Owner |
|---|---|---|---|---|
| `assets/nat_terrain/` | P1 | `300 × 300 m` heightmap + splat/vertex blend (dirt, grass, asphalt border, rock) + `HeightMapShape3D` | Expandable to chunked tiles in P2+ | A+G |
| `assets/nat_trees_palm/` | P1 | 2–3 stylized coconut/date palm variants + LOD1/LOD2 | 300–900 tris LOD0, < 150 tris far | A+G |
| `assets/nat_trees_banyan/` | P1 | 1–2 stylized banyan/neem shade trees + LOD1/LOD2 | 600–1.5k tris LOD0, < 250 tris far | A+G |
| `assets/nat_jungle_trees/` | P2 | Stylized teak/bamboo/mango cluster kit for jungle edge & highway | Shared atlas, strict `MultiMesh` batching | A+G |
| `assets/nat_foliage_ground/` | P1 | Low grass clumps, roadside shrubs, potted plants (marigold/tulsi) | Alpha-scissor cards, culled short on Low | A+G |
| `assets/nat_rocks/` | P1 | 2–3 stylized boulders/cliff chunks with LOD | 150–600 tris LOD0 | A+G |
| `assets/nat_water/` | P2 | River/dam/ocean stylized shader (scrolling normals/foam, cheap Compatibility path, no heavy planar reflection on Low) | P1 uses road puddles only | A+G |
| `assets/nat_waterfall/` | P3 | Scroll-UV waterfall ribbon + base mist cards | Off-screen culled | A+G |
| `assets/nat_sky_weather/` | P1 | 3 mood presets: **Sunny**, **Monsoon** (overcast sky, fog, wet-road wetness uniform), **Night** (stars, warm streetlights, headlight glow) | Fast shader/env swap, zero rebuild stutter | A+G |

---

## 9. VFX (`assets/vfx_*`)

Pool particles and cap counts for low-end Android.

| Folder | Phase | Effect | Notes | Owner |
|---|---|---|---|---|
| `assets/vfx_monsoon_rain/` | P1 | Lightweight camera-local rain streaks, road puddle splash rings, ground mist cards | No heavy CPU mesh rebuilds | G |
| `assets/vfx_vehicle/` | P1 | Rocket booster flame & smoke plume, tyre dust/mud splash, brake/headlight additive glow, crate splinter debris | Pooled `GPUParticles3D` / `CPUParticles3D` tested on Compatibility | G |
| `assets/vfx_stunts/` | P2 | Speed lines, confetti burst (mission/stunt clear), sparkle pickups, water wake/spray | Reused simple soft sprites | G |

---

## 10. Audio (`assets/audio_*`)

Prefer short mono OGG loops for SFX to keep APK small. Source original or CC0/licensed files and record every credit in `CREDITS.md`.

| Folder | Phase | Clips | Owner |
|---|---|---|---|
| `assets/audio_vehicles/` | P1 | Motorcycle engine loop + rev, auto-rickshaw engine/putter loop, horn (`auto` + `bike`), rocket booster ignite/roar loop, tyre skid/wet drift, crash thud | G |
| `assets/audio_vehicles/` *(add)* | P2–P3 | Tractor, car, truck, siren, boat, plane prop, helicopter blades | G |
| `assets/audio_ambience/` | P1 | Sunny village birds/distant buzz, monsoon heavy rain loop, thunder crack, night crickets | G |
| `assets/audio_ui_sfx/` | P1 | Footsteps (dry/puddle), jump/land, phone tap/open, wrench attach/upgrade clank, stunt/ramp ding, crate break | G |
| `assets/audio_voices/` | P2 | Short Hindi/Hinglish reaction lines & animal signature calls (roar, chest beat, leap grunt, trumpet, laugh, howl) | A+G |
| `assets/audio_music/` | P2 | Optional light desi/street background loop (menu + mela/radio toggle) | G |

---

## 11. UI, phone & branding (`assets/ui_*`)

| Folder | Phase | Contents | Notes | Owner |
|---|---|---|---|---|
| `assets/ui_branding/` | P1 | Game logo (**Animal World: Jungle City**), Android app icon (`monsoon`/tiger face), adaptive icon layers, splash background | Clean vector/PNG, small size | A+G |
| `assets/ui_hud/` | P1 | Virtual joystick, gas/brake/steer, jump, enter/exit vehicle, boost/rocket button, horn/emote, camera reset, mini speedometer | High-contrast touch targets for mobile | A+G |
| `assets/ui_phone/` | P1 | In-game smartphone overlay: **Spawn Vehicle**, **Toggle Jugaad Parts**, **Weather (Sunny/Monsoon/Night)**, **Teleport Garage**, **Switch Character** | Expand tabs for missions/map/selfie in P2 | A+G |
| `assets/ui_char_creator/` | P1 | Character select/customize panel (species, M/F, body, fur colour/pattern, clothing, accessories, footwear, preview turntable) | Live 3D preview | A+G |
| `assets/ui_garage/` | P2 | Jugaad Garage upgrade panel (socket preview, stat bars, paint/decals, money/reputation) | Reuses phone styling | A+G |
| `assets/ui_icons/` | P1 | Crisp atlas of icons for vehicles, attachments, weather, species, clothing categories | Single packed sprite sheet | A |
| `assets/ui_fonts/` | P1 | Readable bold Latin + Devanagari-capable font (if Hinglish/Hindi labels added later); verify license in `CREDITS.md` | Subset glyphs if large | G |

---

## 12. Phase 1 folder snapshot

Minimum folders to populate for the **first playable build** (`300 × 300 m`):

```text
assets/
  char_rig/
  char_bodies/
  char_anims/
  char_clothing/
  char_accessories/
  char_footwear/
  char_fur_patterns/
  char_eyes/
  species_tiger/
  species_bear/
  species_deer/
  veh_motorcycle/
  veh_auto_rickshaw/
  jugaad_rocket_booster/
  jugaad_monster_tyres/
  env_garage_jugaad/
  env_village_kit/
  env_market_kit/
  env_chai_tapri/
  env_road_kit/
  env_stunt_kit/
  env_street_props/
  nat_terrain/
  nat_trees_palm/
  nat_trees_banyan/
  nat_foliage_ground/
  nat_rocks/
  nat_sky_weather/
  vfx_monsoon_rain/
  vfx_vehicle/
  audio_vehicles/
  audio_ambience/
  audio_ui_sfx/
  ui_branding/
  ui_hud/
  ui_phone/
  ui_char_creator/
  ui_icons/
  ui_fonts/
```

That gives **39 self-contained Phase 1 folders** (11 character/species, 2 vehicles, 2 Jugaad parts, 7 environment kits, 6 nature/weather, 2 VFX, 3 audio, 6 UI) — easy to build, swap, profile and delete one by one.
