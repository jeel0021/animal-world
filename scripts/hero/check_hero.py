"""Verify exports and lossless masters after build_hero.py. Run from Monsoon with python3."""
import json, struct, subprocess as sp, sys
from pathlib import Path
out = Path('assets/heroes'); SIZE = dict(Tiger='Male', Tigress='Female', Bear='Bear', SheBear='SheBear', Stag='Stag', Doe='Doe')   # hero -> body size, same as scripts/heroes.gd
def read(p):
    b = Path(p).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20+n]), b[28+n:]
def raw(d, b, i, size):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); return b[o:o+size*a['count']]
def rig(d, b):
    """joint name -> parent, local transform, inverse bind"""
    sk, = d['skins']; N = d['nodes']; par = {j: n['name'] for n in N for j in n.get('children', [])}; m = list(struct.iter_unpack('<16f', raw(d, b, sk['inverseBindMatrices'], 64)))
    return {N[i]['name']: (par[i], N[i].get('translation', [0]*3)+N[i].get('rotation', [0, 0, 0, 1]), m[k]) for k, i in enumerate(sk['joints'])}
def same(a, b): return a.keys() == b.keys() and all(a[k][0] == b[k][0] and max(abs(x-y) for x, y in zip(a[k][2], b[k][2])) < 2e-4 for k in a)
motion = {}
for z in dict.fromkeys(SIZE.values()):
    d, b = read(f'tmp/HeroMotion_{z}.glb'); r = motion[z] = rig(d, b); assert len(r) == 77
    clips = {a['name']: {d['nodes'][c['target']['node']]['name'] for c in a['channels']} for a in d['animations']}; assert len(clips) == 107 and all(v <= r.keys() for v in clips.values())
    print('HeroMotion', z, 'joints', len(r), 'clips', len(clips)); motion[z+'c'] = clips.keys()
for z in dict.fromkeys(SIZE.values()): assert motion[z+'c'] == motion['Malec'] and {k: v[0] for k, v in motion[z].items()} == {k: v[0] for k, v in motion['Male'].items()}, z
for p in [q for d in ('heroes', 'outfits', 'people') for q in sorted(Path('assets', d).glob('*.glb'))]:   # a shape that starts switched on bends the body in every pose
    for m in read(p)[0]['meshes']: assert not any(m.get('weights', [])), f'{p.stem}: a shape is switched on in the file'
heroes = {}
for p in map(str, sorted(out.glob('*.glb'))):
    d, b = read(p); n = Path(p).stem; pr = [q for m in d['meshes'] for q in m['primitives']]; tris = sum(d['accessors'][q['indices']]['count']//3 for q in pr)
    assert same(rig(d, b), motion[SIZE[n]]), n+' bind differs from its motion library'
    print(n, 'tris', tris, 'primitives', len(pr), 'materials', len(d['materials']), 'bytes', Path(p).stat().st_size, 'bind matches HeroMotion', SIZE[n])
    q, = pr; w = list(struct.iter_unpack('<4f', raw(d, b, q['attributes']['WEIGHTS_0'], 16))); assert max(abs(sum(x)-1) for x in w) < 1e-4
    uv = list(struct.iter_unpack('<2f', raw(d, b, q['attributes']['TEXCOORD_0'], 8))); assert min(map(min, uv)) >= .004 and max(map(max, uv)) <= .996
    for s, t in ((n, n), (n+'ORM', n+'_RMA')):
        w_ = out/f'textures/{t}.webp'
        assert w_.read_bytes()[12:16] == b'VP8L'
        x, y = (sp.check_output(['ffmpeg', '-loglevel', 'error', '-i', z, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']) for z in (f'tmp/{s}.png', str(w_)))
        assert all(x[c::3] == y[(c if s == n else (c+2) % 3)::3] for c in range(3)), t
    heroes[n] = dict(material=n, motion=f'motion/HeroMotion_{SIZE[n]}.res', albedo=f'textures/{n}.webp', linear_RMA=f'textures/{n}_RMA.webp', triangles=tris)
(out/'materials.json').write_text(json.dumps(dict(heroes=heroes, master_layout='R roughness, G metallic, B ambient occlusion', embedded='PNG sRGB base color 1024 and PNG linear glTF ORM 512', roughness=dict(fur=.91, cloth=.86, gold=.34, claw=.55, nose=.42, eye=.10), metallic=dict(gold=.80, other=0), ambient_occlusion='constant 1.0, not baked'), indent=2)+'\n')
print('ALL CHECKS PASSED')
