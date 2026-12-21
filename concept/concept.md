# Animal World: Jungle City

**Tagline:** Apna Character. Apni Gaadi. Apna Jugaad.

Offline Indian open-world life, driving and stunt sandbox in Godot 4.7 (Compatibility renderer) targeting Android and Mac M2. Players choose their own animal character (male or female), explore a living town populated by anthropomorphic animals, build modified *Jugaad* vehicles and switch between sunny, monsoon and night conditions.

The **Bengal Tiger** is the marketing face of the game. Inside the game, players pick any species and gender freely and can switch later without losing vehicles, money, property or progress.

> Status: Concept locked. No concept images, Blender files, models, Godot scenes or agent prompts have been created yet. All budgets and targets below are **proposed targets, currently unverified**.

## 1. Visual and tone direction

- **Character style:** **Style B — Anthropomorphic animals** (animal face, fur-covered body, expressive eyes, animal hands/feet/tail, human posture) with **clean stylized materials** and shared packed texture atlases.
- **World mix:** **70% Indian everyday life · 20% exaggerated comedy · 10% fantasy**.
- **Everyday details:** Chai stalls, electric poles, roadside garages, water tanks, speed bumps, painted shop fronts, railway crossings and local traffic.
- **Weather hook:** Monsoon rain changes visuals (wet roads, puddles, mist, streetlights at night) and road grip/drifting.
- **Hardware reality:** Prefer clean stylized shapes and shared atlases over dense realistic foliage. Real-device performance on **Realme C21Y** remains **unverified** until tested on hardware.

## 2. Ownership and workflow

**Concept image → Blender → Materials → Optimization → Godot → Android testing**

| Owner | Stages |
|---|---|
| Astra | concept image → Blender → materials |
| Gemini Helium | optimization → Godot → Android testing |

## 3. Project folder structure

Each asset under `assets/<name>/` is self-contained (`model`, `material`, `textures`, `scene`) so it can be edited, swapped or deleted without breaking other assets.

```text
Monsoon/
  concept/            design docs and reference images
    concept.md
    assets.md
    images/           concept sheets (not generated yet)
  blender/            source .blend files (mirrors assets/<name>/)
  assets/
    <name>/
      <name>.glb      or .res exported model
      <name>.tscn     self-contained Godot scene (with LODs/sockets/collision)
      textures/       packed atlas textures (512-1024 px typical)
      materials/      shared or local material/shader files
  world/              playable zones, terrain tiles, lighting/weather presets
  scripts/            player, vehicle, jugaad socket, phone UI, save, weather
  tests/              automated Mac/headless and emulator benchmark scenes
  doc/                status, coding, optimization, testing, writing rules
```

*(Only `concept/concept.md` and `concept/assets.md` exist right now alongside the kept config/docs.)*

## 4. Playable species roster

Phase 1 starts with **identical gameplay abilities** across all playable characters; driving speed and handling depend on the vehicle and its *Jugaad* attachments. Species abilities are optional Phase 2+ additions.

| Phase | Species | Male | Female | Rig | Signature expression | Potential future ability |
|---|---|---|---|---|---|---|
| P1 | Bengal Tiger *(marketing face)* | Tiger | Tigress | Humanoid | Powerful roar | Sprint burst |
| P1 | Bear | Bear | She-bear | Humanoid | Chest beat | Heavy object lifting |
| P1 | Deer | Stag | Doe | Humanoid | Elegant leap | Higher jump |
| P2 | Lion | Lion | Lioness | Humanoid | Royal pose | Roar knockback |
| P2 | Langur | Male langur | Female langur | Humanoid | Acrobatics | Wall climbing |
| P2 | Wolf | Male wolf | Female wolf | Humanoid | Howl | — |
| P2 | Fox | Fox | Vixen | Humanoid | Mischievous laugh | — |
| P2+ | Cobra | Male cobra | Female cobra | Custom | Hood flare | Stealth movement |
| P2+ | Peafowl | Peacock | Peahen | Custom | Feather dance | Short glide |
| P2+ | Elephant | Bull elephant | Cow elephant | Custom | Trumpet | Moving obstacles |

### Character customization categories
Species, gender (M/F, equal abilities and clothing freedom), body preset (`slim`, `athletic`, `heavy`), fur colour/markings/patterns, eye colour/expression, clothing (shirts, jeans, kurta, saree, jackets), accessories (gamcha, sunglasses, jewellery, hats), footwear (sneakers, boots, chappals), Hindi/Hinglish voice personality and emotes (dance, signature pose, funny reaction).

## 5. Living animal town NPCs (Phase 2+)

| Role | Species |
|---|---|
| Garage mechanic | Bear |
| Police inspector | Lioness |
| Chai shop owner | Langur |
| Racing champion | Tigress |
| Jewellery merchant | Peacock |
| Auto driver | Goat |
| Farmer | Buffalo |
| Fashion shop owner | Fox |
| Truck driver | Elephant |
| School teacher | Deer |

## 6. World regions (expanded Jungle City / Suryanagar)

```text
                MOUNTAINS
           Fort · Waterfalls
                    │
    Jungle ─── Hill Station ─── Dam
       │            │            │
    Village ─── Farmland ─── Highway
       │            │            │
    Garage ───── Old City ─── Airport
       │            │            │
    River ───── Modern City ── Industrial Area
                    │
              Beach · Port · Mela
```

Phase 1 implements only the starting `300 × 300 m` block: **Garage + Village + Market + Stunt Road**.

## 7. Core loop and Phase 1 vertical slice

| Feature | Phase 1 scope (proposed) |
|---|---|
| Playable characters | Tiger, Bear, Deer (M + F = 6 variants) |
| Map | `300 × 300 m` (Garage, village, market, stunt road) |
| Vehicles | Motorcycle, Auto-rickshaw |
| Jugaad attachments | Rocket booster, Monster tyres |
| Weather / time | Sunny, Monsoon, Night |
| Animations | Walk, run, jump, drive, emote |
| Missions | Free roam + 1 optional stunt/test loop before expanding |
| UI | Basic phone UI (spawn vehicle/part, switch weather, teleport garage) |

## 8. Proposed technical budgets (unverified)

| Metric | Phase 1 target | Expanded target |
|---|---|---|
| Renderer | Godot 4.7 Compatibility (`gl_compatibility`) | Same |
| Architectures | Android `arm64-v8a` + `armeabi-v7a` (keep ARMv7) | Same |
| APK size | `80–100 MiB` | Under `200 MiB` |
| Typical texture size | `512–1024 px` packed atlases (VRAM/ETC2 compressed) | Same |
| Low preset FPS | Aim 60 FPS emulator / 30 FPS minimum low-end Android | Same |
| Mid-range FPS | Aim 60 FPS | Same |
| World loading | Single `300 × 300 m` block first | Spatial chunks (`2 × 2 km` max) |
| Low scene budget | `< 150k` visible tris, `< 150` draw calls (reference goal) | Re-verify per zone |

Real-device numbers must be measured later and logged in `doc/status.md`.

## 9. Immediate next step

Generate and approve the concept sheets listed in [assets.md](assets.md#1-concept-images-conceptimages) before starting Blender work. Full asset breakdown lives in [assets.md](assets.md).
