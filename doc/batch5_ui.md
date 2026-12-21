# Batch 5 · Jungle City UI art

[Sheet 09](../concept/images/09_ui_style.png) guides the cream, petrol teal, orange and gold palette. The local review sheet is `build/batch5_ui.png` (2048 × 1640, ignored). It shows both title backgrounds, the square launcher and full adaptive layers, loading mock, checkerboard atlas, 48 px samples and portraits.

## Masters

All paths are relative to Monsoon. All 12 WebPs decoded successfully and have lossless VP8L headers.

| File | Pixels | Use |
|---|---:|---|
| `assets/ui_branding/textures/title.webp` | 1774 × 887 | Transparent Animal World: Jungle City lettering |
| `assets/ui_branding/textures/app_icon.webp` | 1024 × 1024 | Full square launcher artwork |
| `assets/ui_branding/textures/adaptive_foreground.webp` | 1024 × 1024 | Transparent Bengal Tiger with extra margin |
| `assets/ui_branding/textures/adaptive_background.webp` | 1024 × 1024 | Opaque teal palm sunburst |
| `assets/ui_branding/textures/splash.webp` | 1664 × 936 | 16:9 background, logo and loading bar separate |
| `assets/ui_icons/textures/atlas.webp` | 1024 × 1024 | 32 transparent icons |

Six transparent 256 × 256 Cycles portraits under `assets/ui_icons/textures/` use the polished character GLBs. Filenames are `Tiger.webp`, `Tigress.webp`, `Bear.webp`, `SheBear.webp`, `Stag.webp` and `Doe.webp`. Stag has a wider crop for the antlers. The coloured tiles appear only on the review sheet.

## Integration notes

- Read `assets/ui_icons/atlas.json` in top-left pixel coordinates. Each sprite uses a 168 × 168 rectangle. Checked all 32 for bounds, overlap, visible content and at least 12 transparent pixels per side. No visible pixels fell outside the mapped regions. The last four grid positions are empty.
- Keep touch areas at least 48 dp. The sheet samples at 48 pixels are a visual check only. Enter and exit, close and back, and both steering directions have separate sprites. The wheel and map are additional options.
- Place the title over the upper-left sky at about 39% of the splash width. Keep the loading bar near the lower left. Both overlays are mockups only.
- Stack adaptive layers at equal scale. Visible foreground pixels fit within a 305 px radius of centre. The separate square icon uses a larger head. Android launcher masks and motion remain unverified.

Godot UI layout, input targets, runtime scaling, font licensing, Android and Realme C21Y remain unverified. The logo is raster lettering. No font file ships in this batch. Await author review.
