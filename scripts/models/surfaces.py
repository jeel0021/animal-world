"""Cut the tiling pictures for ground and walls out of their two sheets. blender -b --factory-startup --python-exit-code 1 -P scripts/models/surfaces.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import *
start(); out = ROOT/'assets/surfaces'; out.mkdir(parents=True, exist_ok=True); r = bpy.context.scene.render.image_settings; r.file_format = 'WEBP'; r.quality = 90; r.color_mode = 'RGB'; bpy.context.scene.view_settings.view_transform = 'Standard'
for sheet, names in (('ground', (None, 'Paving', 'Dirt', 'Grass')), ('walls', ('PlasterGreen', 'PlasterYellow', 'Brick'))):
    p = picture(f'buildings/{sheet}.webp'); h = p.shape[0]//2
    for i, n in enumerate(names):
        if n is None: continue  # first square was the retired road tile
        q = p[i//2*h:i//2*h+h, i % 2*h:i % 2*h+h]; im = bpy.data.images.new(n, h, h, alpha=False); a = np.ones((h, h, 4), np.float32); a[..., :3] = q[::-1]; im.pixels.foreach_set(a.ravel()); im.save_render(str(out/f'{n}.webp'))
        if not (out/f'{n}.webp.import').exists(): (out/f'{n}.webp.import').write_text(IMPORT)
        (out/f'{n}.tres').write_text(f'[gd_resource type="StandardMaterial3D" load_steps=2 format=3]\n\n[ext_resource type="Texture2D" path="res://assets/surfaces/{n}.webp" id="1"]\n\n[resource]\nresource_name = "{n}"\nalbedo_texture = ExtResource("1")\nmetallic_texture_channel = 1\nroughness = 0.88\nroughness_texture_channel = 0\n'); edge = max(np.abs(q[0]-q[-1]).mean(), np.abs(q[:, 0]-q[:, -1]).mean()); print(f'SURFACE {n} {h} px, difference across the join {edge:.3f}')
