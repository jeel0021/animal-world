"""Map building dispatcher: loads scripts/models/map_objects/<name>.py and builds it.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/map_houses.py -- <name> [...]"""
import importlib.util, sys
from pathlib import Path

MODELS_DIR = Path.cwd() / 'scripts' / 'models'
sys.path.insert(0, str(MODELS_DIR))
import bpy

def build(n):
    path = MODELS_DIR / 'map_objects' / f'{n}.py'
    if not path.exists():
        raise FileNotFoundError(f'Missing map object script: {path}')
    spec = importlib.util.spec_from_file_location(f'map_objects.{n}', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    h = getattr(mod, n)()
    h.save()
    o = bpy.data.objects['Body']
    print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 2) for v in o.dimensions),
          'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))

if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]:
        build(n)
