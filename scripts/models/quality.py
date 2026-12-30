#!/usr/bin/env python3
"""The quality gate of the whole game. Every model must hold a stamp from its last passed inspection.
python3 scripts/models/quality.py          list models that are new, changed or failed since their inspection
python3 scripts/models/quality.py --fix    inspect those, then list what still fails
build_app.py calls open_models() and refuses to build while anything is listed."""
import hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; BOOK = ROOT/'scripts/models/quality.json'
SKIP = ('assets/heroes/motion/',)   # clips only, no surface; check_motion.py inspects them
RIDDEN = ('motorcycle/Motorcycle', 'auto_rickshaw/AutoRickshaw', 'jeep/Jeep', 'hatchback/Hatchback', 'police_car/PoliceCar')   # what those clips must touch
def models(): return [p for p in sorted((ROOT/'assets').rglob('*.glb')) if not str(p.relative_to(ROOT)).startswith(SKIP)]
def paint_name(name):
    # A second body of the same thing uses the same material and UV atlas.
    return 'Hatchback' if name == 'TrafficHatchback' else name.removesuffix('_Row')
def mark(p):
    """Fingerprint of the model and of the paint it wears."""
    h = hashlib.sha256(p.read_bytes())
    for t in sorted([*p.parent.glob(paint_name(p.stem)+'*.webp'), *p.parent.glob(f'textures/{paint_name(p.stem)}*.webp')]): h.update(t.read_bytes())
    return h.hexdigest()[:16]
def motions(): return sorted((ROOT/SKIP[0]).glob('*.res'))
def touch_mark(p):
    """Fingerprint of a clip library together with every vehicle its hands and feet hold."""
    h = hashlib.sha256(p.read_bytes()); [h.update((ROOT/f'assets/{v}.glb').read_bytes()) for v in RIDDEN]; return h.hexdigest()[:16]
def book(): return json.loads(BOOK.read_text()) if BOOK.exists() else {}
def stamp(name, passed, note):
    p, = [q for q in models()+motions() if q.stem == name]; import fcntl
    with open(ROOT/'tmp/quality.lock', 'w') as lock:   # several inspections finish at once
        fcntl.flock(lock, fcntl.LOCK_EX); b = {n: v for n, v in book().items() if n in {q.stem for q in models()+motions()}}; b[name] = dict(mark=(touch_mark if p in motions() else mark)(p), passed=passed, note=note); BOOK.write_text(json.dumps(dict(sorted(b.items())), indent=1)+'\n')
def open_models():
    b = book(); return [(p, 'clips and vehicles not checked together, run scripts/hero/check_motion.py') for p in motions() if not (b.get(p.stem, {}).get('passed') and b[p.stem]['mark'] == touch_mark(p))]+[(p, 'never inspected' if p.stem not in b else 'changed after its inspection' if b[p.stem]['mark'] != mark(p) else 'failed: '+b[p.stem]['note']) for p in models() if not (p.stem in b and b[p.stem]['passed'] and b[p.stem]['mark'] == mark(p))]
if __name__ == '__main__':
    if '--fix' in sys.argv and open_models(): subprocess.run(['sh', str(ROOT/'scripts/models/inspect.sh'), *[f'{p.parent.name}/{p.stem}' for p, _ in open_models() if p not in motions()]])
    if '--fix' in sys.argv:
        for p, _ in open_models():
            if p in motions():
                rig = p.stem.replace('Motion', 'Rig')
                source = ROOT / ('tmp' if rig.startswith('BirdRig_') else 'blender/heroes') / f'{rig}.blend'
                if not source.exists():
                    print('MISSING RIG', source, '- regenerate it with scripts/hero/animate.py', flush=True)
                    continue
                result = subprocess.run(['blender', '-b', str(source), '--python-exit-code', '1', '-P', str(ROOT/'scripts/hero/check_motion.py')], cwd=ROOT, capture_output=True, text=True)
                if result.returncode:
                    print('MOTION FAILED', p.stem, '\n', result.stdout[-2000:], result.stderr[-1000:], flush=True)
    todo = open_models(); [print('NOT PASSED', p.relative_to(ROOT), '-', why) for p, why in todo]; print('QUALITY', 'OPEN' if todo else 'ALL PASSED', len(models()), 'models'); sys.exit(bool(todo))
