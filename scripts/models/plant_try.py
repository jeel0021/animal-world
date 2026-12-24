"""Build only the named plants into tmp/try, to look at them without making the whole set.
Called by plant_try.sh. First word: nature or wild, the atlas they take their pictures from."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from flora import *
import importlib
kind, *names = sys.argv[sys.argv.index('--')+1:]; start()
if kind == 'nature':
    take('trees', [('Banyan', 'Neem', 'Palm', 'Gulmohar')], 1, 1.1); take('leaves', [('bBanyan', 'bNeem', 'Frond', 'bGulmohar'), ('bBougain', 'Vine', 'Grass', 'Fern')], 2, .8); take('plants_pots', [('TulsiPot', 'MarigoldPot', 'LeafPot', 'BushPot'), ('TulsiPot_s', 'MarigoldPot_s', 'LeafPot_s', 'BushPot_s')], 2, .75)
else:
    take('trees_wild', [('Coconut', 'JungleTree', 'Pine', 'Mangrove'), ('Coconut_s', 'JungleTree_s', 'Pine_s', 'Mangrove_s')], 2, .85); take('plants_wild', [('Reed', 'Bracken', 'Banana', 'Hibiscus'), ('Reed_s', 'Bracken_s', 'Banana_s', 'Hibiscus_s')], 2, .7); take('leaves', [('bLeaf', 'x1', 'Frond', 'x2'), ('x3', 'x4', 'x5', 'x6')], 2, .8)
sheet_done('Try'); found = [importlib.import_module(m) for m in ('trees_broad', 'trees_tall', 'trees_jungle', 'plants_small') if (Path.cwd()/f'scripts/models/{m}.py').exists()]
for n in names: next(getattr(m, n) for m in found if hasattr(m, n))()
out = Path('tmp/try'); out.mkdir(parents=True, exist_ok=True); r = bpy.context.scene.render.image_settings; r.file_format = 'WEBP'; r.color_mode = 'RGBA'; bpy.context.scene.view_settings.view_transform = 'Standard'; bpy.data.images['Try'].save_render(str(out/'Try.webp'))
bpy.ops.export_scene.gltf(filepath=str((out/'Try.glb').resolve()), export_format='GLB', export_yup=True, export_image_format='NONE', export_animations=False, export_vertex_color='ACTIVE')
