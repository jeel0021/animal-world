# Android asset audit

The fixed arm64 APK from `c1e20d2` was 182.41 MB. The same content with the
texture exporter and three unused sheets omitted projects to **117.03 MB**.
The download proxy falls by 1.85 MB. The GPU receives identical pixels and
mips. This change saves storage. It does not establish that the game fits
a 1 GB phone.

## Measurements and estimates

| Decimal MB | Original | With changes | Basis |
|---|---:|---:|---|
| Godot pack | 146.070 | 80.689 | Original APK entry and isolated Android pack export |
| Texture entries | 125.598 | 60.325 | Pack directory, excluding metadata and raw launcher icon |
| APK | 182.414 | 117.033 | Original measured, projection holds all other entries constant |
| Download proxy | 116.687 | 114.840 | Gzip level 6 over each pack, plus the unchanged rest of the APK |
| Low texture buffers at spawn | 79.43–80.83 | 79.43–80.83 | Estimated for the default Tiger on a low-memory phone |
| Low texture buffers in Suryanagar | 85.37–86.77 | 85.37–86.77 | Estimated immediately after direct travel from spawn |
| Imported mesh buffers at spawn | 11.52 | 11.52 | Includes imported shadow meshes and LOD buffers |
| Imported mesh buffers in Suryanagar | 12.08 | 12.08 | Same direct travel |
| Sound buffers | 0.119 | 0.119 | All 23 QOA streams loaded at startup |

The APK stores jungle.pck without ZIP compression. Play can compress data in
transit, so subtracting the pack savings from a download estimate would be
misleading. The proxy is reproducible, not a Play measurement. For a real
bundle use [bundletool get-size total](https://developer.android.com/tools/bundletool).
The APK projection excludes signing or alignment differences and later
content changes. No app build, emulator run or phone measurement was made.

[Full inventory](asset_memory.csv) gives the original 267 textures, 125 GLB
scenes, 23 sounds and six animation libraries. Sizes come from the pack
directories. A scene can contain multiple named meshes. Source vertex and
triangle counts can include collision geometry. Buffer bytes come from the
imported rendering surfaces, including submeshes, and WAV stream data in
headless Godot 4.7.2. Motion resource object overhead was not measured.
Texture bytes count the stored ETC2 blocks including each mip, or the
decoded RGBA buffer for the one lossless WebP texture. Levels include the
base. Zero in the after column means intentionally omitted.

For the residency estimates, the spawn and city columns mark the settled
3×3 tile requests centred on (0, 6) and (498.69, −38.12) respectively.
They include common resources, street cast, five parked vehicles, shared
scenery, fixed Old City and the starting park. The tile indices (4, 6) and
(5, 5) differ by only one in each direction. The extra retention ring keeps
the old tiles on direct travel, so use the union for the city row. Four to
six distinct random clothing sheets account for the range. Routes through
other areas can retain different tiles. Unique resources count once.
These are estimates of asset buffers, excluding driver overhead, generated
terrain and roads, rendering targets, physics, skeletons, scripts and app
memory. The reference map differs from later versions.

## Verification

Godot loaded the remapped textures from an isolated Android export on the Mac.
SHA-256 over each complete image buffer matched every original ETC2 payload
after its 52-byte header. Dimensions, format and mip count also matched.
All 266 matched before exclusions. On the final pass, all 263 retained ETC2
textures matched and the remaining WebP resource was byte-identical.
The omitted files are the green and yellow plaster materials and sheets,
and the FarHouses material and RMA. The skyline shader reads only albedo.
Loading the albedo directly also avoids a temporary 43,704-byte RMA buffer.
No shop, mission, traffic, vehicle or district models were excluded.

The Android editor plugin stores ordinary ImageTexture resources in native
64 KiB Zstandard blocks. Level 15 is for export only. The runtime requires
no plugin or extracted cache. The default 4 KiB trial raised the download
proxy to 123.30 MB. At 64 KiB and level 3 it was 120.07 MB. At level 15 it
was 115.17 MB before exclusions. The build wrapper checks that the plugin
is enabled, checks the final pack for texture remaps, and rejects raw ETC2
entries. A disabled configuration and the old APK both failed those checks.

Background load tests used a Mac worker thread, identical locally staged
files, a fresh headless process for each test and ResourceLoader cache bypass.
Times below are the median of 29 calls after one initial call, in ms.

| Texture | Original | Packed | Packed 95th percentile |
|---|---:|---:|---:|
| Ground 2048 | 0.314 | 4.073 | 4.536 |
| FarHouses 2048 | 0.333 | 3.727 | 4.456 |
| VillageHouse 1024 | 0.122 | 0.773 | 0.857 |
| VillageHouse RMA 512 | 0.075 | 0.279 | 0.559 |
| ShopHouse 1024 | 0.136 | 1.137 | 1.985 |
| TowerGlass 1024 | 0.150 | 0.928 | 1.356 |
| IslandRoad 1024 RGBA | 0.208 | 1.427 | 1.861 |

Ground peaked at 2,927,910 engine-tracked bytes above the idle baseline,
up from 2,800,104, an extra 127,806 bytes for that read. The idle process
high-water mark obscured the smaller peaks. Concurrent reads, GPU upload
and Android storage costs are unmeasured. District buildings use threaded
loads. Some small prop materials still load synchronously. Check frame
times during travel on a phone before claiming hitch-free streaming.

## Remaining opportunities

- The generic prop reader instantiates every shared set when first used.
  Fifteen sets in this build stay cached. District prop material references
  now release with their last tile, including window shaders. The board
  builder also releases variants after copying vertices. The short test
  route does not force a tile drop. A headless weak-reference check kept a
  shared material through the first drop and freed it on the last.
- No duplicate ETC2 payloads were found. Android launcher resources include
  all three branding images. The raw 260,016-byte app icon is also in the
  Godot pack. Leave launcher configuration to the app build. The 23 sounds
  together cost little. Loading them on the first action risks latency for
  a saving of less than 120 KB. The two unused hero motion libraries on the
  default route remain available for selection.
- Atlas figures are conservative screening estimates. Density is the square
  root of summed UV pixel area divided by summed physical triangle area.
  Empty area is outside the union of triangle UV rectangles on a 128-square
  grid. Shader sampling, special UVs and repeated tiles can invalidate that
  estimate. Check the source before cropping. Large gaps include FloodlightMast
  (89%), Airliner (86%) and TugBoat (86%). Sparse layout alone does not prove
  that their visible pixels can be reduced.
- Wicket measures about 1,027 px/m. A 512 sheet would reduce its uncompressed
  GPU block budget by 524,288 bytes. Its close-up loses grain. Nilgai's RMA
  has channel standard deviations of 6.29 and 0 on a 0–255 scale. Replacing
  it with constants would save 43,704 resident bytes but only 611 packed bytes.
  Both trials were kept out of the game. Portraits, close vehicle surfaces,
  transparent foliage, signs and all mip chains retain their original quality.
