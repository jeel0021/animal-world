"""Verify exports and lossless masters after build_hero.py. Run from Monsoon with python3."""
import json, struct, subprocess as sp, sys
from pathlib import Path
out = Path('assets/vice_hero_proto'); rest = json.loads(Path('assets/char_rig/rest.json').read_text())['joints']
def read(p):
    b = Path(p).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20+n]), b[28+n:]
def raw(d, b, i, size):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); return b[o:o+size*a['count']]
def rig(d, b):
    sk, = d['skins']; par = {j: n['name'] for n in d['nodes'] for j in n.get('children', [])}; assert len(sk['joints']) == 49
    for i, r in zip(sk['joints'], rest):
        n = d['nodes'][i]; assert (n['name'], par[i]) == (r['name'], r['parent'])
        for k, rk, df in (('translation', 'translation', [0]*3), ('rotation', 'rotation_xyzw', [0, 0, 0, 1])): assert max(abs(x-y) for x, y in zip(n.get(k, df), r[rk])) < 1e-6, n
    return raw(d, b, sk['inverseBindMatrices'], 64)
ref = rig(*read('assets/char_rig/JungleRig.glb')); mo, _ = read('assets/char_anims/JungleMotion.glb'); names = {r['name'] for r in rest}
assert len(mo['animations']) == 12 and all(mo['nodes'][c['target']['node']]['name'] in names for a in mo['animations'] for c in a['channels'])
heroes = {}
for p in ['assets/species_tiger/Tiger.glb', 'assets/species_tiger/Tigress.glb']+sorted(map(str, out.glob('*.glb'))):
    d, b = read(p); same = rig(d, b) == ref; pr = [q for m in d['meshes'] for q in m['primitives']]; n = Path(p).stem
    tris = sum(d['accessors'][q['indices']]['count']//3 for q in pr)
    print(n, 'tris', tris, 'primitives', len(pr), 'materials', len(d['materials']), 'bytes', Path(p).stat().st_size, 'bind match', same, 'clips', len(d.get('animations', [])))
    if 'Lite' not in n: continue
    q, = pr; w = list(struct.iter_unpack('<4f', raw(d, b, q['attributes']['WEIGHTS_0'], 16))); assert max(abs(sum(x)-1) for x in w) < 1e-4
    uv = list(struct.iter_unpack('<2f', raw(d, b, q['attributes']['TEXCOORD_0'], 8))); assert min(map(min, uv)) >= .004 and max(map(max, uv)) <= .996
    for s, t in ((n, n), (n+'ORM', n+'RMA')):
        w_ = out/f'textures/{t}.webp'
        assert w_.read_bytes()[12:16] == b'VP8L'
        x, y = (sp.check_output(['ffmpeg', '-loglevel', 'error', '-i', z, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']) for z in (f'build/{s}.png', str(w_)))
        assert all(x[c::3] == y[(c if s == n else (c+2) % 3)::3] for c in range(3)), t
    heroes[n] = dict(material=n, albedo=f'textures/{n}.webp', linear_RMA=f'textures/{n}RMA.webp', triangles=tris)
(out/'materials.json').write_text(json.dumps(dict(heroes=heroes, master_layout='R roughness, G metallic, B ambient occlusion', embedded='PNG sRGB base color 1024 and PNG linear glTF ORM 512', roughness=dict(fur=.91, cloth=.86, gold=.34, claw=.55, nose=.42, eye=.10), metallic=dict(gold=.80, other=0), ambient_occlusion='constant 1.0, not baked'), indent=2)+'\n')
print('ALL CHECKS PASSED')
