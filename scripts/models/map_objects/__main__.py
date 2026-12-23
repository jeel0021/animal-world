"""blender -b --factory-startup -P scripts/models/map_objects/__main__.py -- fort_wall_broken"""
from importlib import import_module
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
for name in sys.argv[sys.argv.index('--')+1:]:
    getattr(import_module(name), name)().save()
