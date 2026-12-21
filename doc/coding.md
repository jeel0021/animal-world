# Coding

- Match the surrounding GDScript indentation and naming. Use snake_case for functions and variables, PascalCase for classes and typed parameters, returns and fields.
- Keep reusable behavior in small scenes with clear ownership. Use signals for changes other scenes need to observe.
- Make the smallest change that solves the task. Remove dead code. Check scene references and dynamic resource paths before deleting files.
- Prefer native Godot features. Get approval before adding dependencies.

## 3D asset workflow

Follow this order for 3D assets and environments.

**Concept image → Blender → Materials → Optimization → Godot → Android testing**
