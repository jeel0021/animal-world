"""Make an isolated shared-paint copy and checks from an existing GLB.
Run under mac_check: python3 scripts/tools/shared_build.py assets/jeep/Jeep.glb
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
source = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else None
if source is None or not source.is_file() or ROOT not in source.parents:
    raise SystemExit('usage: python3 scripts/tools/shared_build.py assets/name/Name.glb')
name = source.stem
if name not in {'CityGate', 'TileHouseA', 'Jeep'}:
    raise SystemExit('trial supports CityGate, TileHouseA and Jeep')
blender = '/Applications/Blender.app/Contents/MacOS/Blender'
subprocess.run(['python3', 'scripts/tools/shared_prepare.py'], check=True)
subprocess.run(['godot', '--headless', '--path', '.', '--editor', '--import', '--quit'], check=True)
subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '1', '-P',
                'scripts/tools/shared_mesh.py', '--', str(source)], check=True)
subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '1', '-P',
                'scripts/tools/shared_preview.py', '--', name], check=True)
print('SHARED BUILD', name, 'tmp/shared_system/trial_assets/' + name + '_Shared.glb',
      'tmp/shared_system/' + name + '/compare_whole_dry.png')
