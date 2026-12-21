# Coding

- Match the surrounding GDScript indentation and naming. Use snake_case for functions and variables, PascalCase for classes and typed parameters, returns and fields.
- Keep reusable behavior in small scenes with clear ownership. Use signals for changes other scenes need to observe.
- Make the smallest change that solves the task. Remove dead code. Check scene references and dynamic resource paths before deleting files.
- Prefer native Godot features. Get approval before adding dependencies.

## 3D asset workflow

Follow this order for 3D assets and environments.

**Concept image → Blender → Materials → Optimization → Godot → Android testing**

| Owner | Stages |
|---|---|
| Astra | concept image → Blender → materials |
| Gemini Helium | optimization → Godot → Android testing |

### Astra image and texture rules

Author instruction for Astra:

- Use the image generation tool for both **concept sheets** and **textures**, matching the material design.
- Keep artwork and textures **high quality**.
- Always save generated concept images and textures as **lossless WebP** (`.webp`).
- Give **male and female characters distinct materials and colour palettes** so players can tell them apart quickly, while keeping equal gameplay abilities and customization freedom. Astra is responsible for checking this distinction in both concept sheets and textures/materials.

### Astra graphic and material polish standards

Apply on every new Blender batch (characters, vehicles, environment and UI art) before exporting:

- **Material response (avoid one flat roughness):** Never leave every surface at one constant value (e.g. `0.84`). Match roughness and metallic by material: matte plaster/dirt/fur `0.85–0.95` (metal `0`), cotton/twill/plaid `0.82–0.92`, rubber/tyres `0.85–0.92`, varnished wood/plastic `0.45–0.65`, painted vehicle body/metal `0.30–0.45` (subtle metallic where fitting), bare steel/chrome/kettle `0.25–0.40` (metal `0.75–0.90`), eyes/glass `0.05–0.12`.
- **Stylized depth with zero extra tris:** Paint soft top-to-bottom value gradients, subtle warm/cool colour shifts and gentle cavity/edge darkening (under eaves, wheel arches, collars, pockets, folds) into the lossless WebP atlases. Avoid noisy photoreal grit.
- **Clean shading & bevels:** Use smooth shading with intentional sharp edges on hard creases (`≥ 45°`), weighted normals on boxy parts and small bevels on hero edges (signs, crates, bumpers, ramp trim, frames) so highlights catch cleanly. Avoid flat floating sticker patches (tuck seams into the mesh).
- **Seamless tiling & texel density:** Roads, terrain and repeating walls must tile cleanly with no harsh `20 m` seam bands or obvious grid patterns. Keep consistent pixel density between adjacent pieces.
- **Silhouette & contrast check:** Check silhouettes and light/dark values at both close-up and zoomed-out mobile gameplay distance (including Sunny, Monsoon and Night preview lighting). Ensure male/female variants remain readable from silhouette, value and material contrast alone.
- **Optional external reference:** [Blender Skills](https://blender-skills.vercel.app/) ([`arjun988/blender-skills`](https://github.com/arjun988/blender-skills), stylized/low-poly/NPR modules such as `blender-director`, `stylized-style`, `blender-stylized-npr`). Reference only — do not install external repos, add-ons or MCP servers without author approval.

## Planned modular layout

Each asset under `assets/<name>/` holds its own model, material, textures and scene so it can be changed or deleted without touching other assets:

```text
Monsoon/
  concept/
  blender/
  assets/<name>/   model, material, textures, scene
  world/
  scripts/
  tests/
  doc/
```
