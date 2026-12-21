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
