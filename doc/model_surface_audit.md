# Model surface audit · 2026-12-30

The two reported auto-rickshaw faults had different causes. Its rear post and sill
shared a coplanar strip, which can flicker as the depth buffer alternates between
them. Its front drawing also contained a lamp beneath the separate modeled lamp.
The builder now trims the post at the sill and paints over the drawn lamp with
neighbouring flower-band paint.

`scripts/models/flicker.py` measures nearly coplanar, same-facing triangle
overlap in GLBs. It checks six exterior rays to distinguish likely exposed
patches from buried faces and now compares triangles across mesh nodes too.
This is a **candidate scan**: overlap area counts pairs and can exceed actual
surface area; six rays cannot prove a patch is visible from a game camera. It
does not detect a feature painted twice in one texture or flashing caused by
moving meshes, transparency, or texture mipmaps.

The first pass, comparing triangles within each node, found overlap candidates
in **109 of 165 GLBs**. Examples with large exposed candidate area were
`FarHouses` (424 m²), `DomeHall` (375 m²), `Dam` (32 m²), and `TowerFins`
(26 m²). These require camera and builder inspection before any geometry is
removed. Many are joined boxes or far copies; deleting every pair would open
walls or remove needed trim. A cross-node sample raised `DomeHall` to 2,425 m²
of counted pair area, illustrating why raw area alone is not a defect count.

After the auto post fix, its scan shows **0 exposed / 4 buried pairs**. The
model quality inspection passes (background 0%, stretched paint 0%, inward
faces 0.9%). The check image still marks a broad rear-side inward-facing
triangle; the existing quality gate accepts it, so that visual warning remains
for review. A later ride test passed on a fresh APK install with exclusive
emulator use.

A proposed bulk repair moved coplanar faces apart in 97 models and passed its
within-node scan, but is not integrated. A cross-node scan of its `DomeHall`
still found 462 exposed candidate pairs. Its sampled world triangle peak was
152,521, above the 120,000 budget (current main: 120,731 in a different
sample). A targeted repair needs to preserve the silhouette and triangle budget
while checking faces across mesh nodes.

The 2026-12-30 clean-install freeze route completed all locations, but four
segments exceeded its 250 ms pause threshold. The worst pause was 636 ms at
Pahadi Hills on the Budget_Phone emulator. Most of that frame was measured
after drawing finished; the reason for the wait is not yet established.

On 2026-12-31 all 25 touch parts passed on a clean install of one build on the
Budget_Phone emulator. The map travel part failed its first run (three arrivals
over 250 ms, worst 471 ms) and passed on the rerun, so the pauses are not
consistent and their cause is still unknown. One screenshot, `shop_garage`,
shows the camera behind a wall that covers about a third of the screen.
