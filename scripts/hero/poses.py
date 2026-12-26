"""The poses of the hero picker. Every character has its own, solved on its own body, so a hand on the hip lies on the hip.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/poses.py -- Eagle [pictures] tiger Male
sh scripts/hero/poses.sh makes all of them and packs assets/heroes/HeroPoses.res."""
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/hero'))
import animate as A
from animate import ORDER, PAR, REST, blink, smooth, sin, pi
who = sys.argv[sys.argv.index('--')+1]; N = 96

# ---- the character takes the place of the shared body
folder = next(f for f in ('heroes', 'outfits', 'people') if (root/f'blender/{f}/{who}.blend').exists())
with bpy.data.libraries.load(str(root/f'blender/{folder}/{who}.blend')) as (_, d): d.objects = [who]
body, = d.objects; bpy.context.scene.collection.objects.link(body); rig = body.find_armature()
if rig is None or folder == 'heroes':
    rig = A.rig; body.parent = rig; next(m for m in body.modifiers if m.type == 'ARMATURE').object = rig
elif rig.name not in bpy.context.scene.objects: bpy.context.scene.collection.objects.link(rig)
rig.data.pose_position = 'POSE'; B = {b.name: b for b in rig.data.bones}
A.H0.update({n: B[n].head_local.copy() for n in ORDER}); A.T0.update({n: B[n].tail_local.copy() for n in ORDER}); A.RQ.update({n: B[n].matrix_local.to_quaternion() for n in ORDER})
H = A.H0; FEM = A.FEM
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
if body.data.shape_keys:
    for k in body.data.shape_keys.key_blocks[1:]: k.value = 0
gn = {g.index: g.name for g in body.vertex_groups}; own = [gn[max(v.groups, key=lambda g: g.weight).group] for v in body.data.vertices]
part = lambda *names: {i for i, n in enumerate(own) if n.startswith(names)}
HAND = ('Hand', 'Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
hand = {s: {i for i in part(*HAND) if own[i].endswith(s)} for s in 'LR'}
fore = {s: {i for i in part('LowerArm') if own[i].endswith(s)} for s in 'LR'}; upper = {s: {i for i in part('UpperArm') if own[i].endswith(s)} for s in 'LR'}
torso = part('Hips', 'Spine', 'Chest', 'Coat', 'UpperLeg'); face = part('Head', 'Jaw'); sole = part('Foot', 'Toes')
polys = [tuple(p.vertices) for p in body.data.polygons]
def faces(ids): return [p for p in polys if all(i in ids for i in p)]
FACES = dict(torso=faces(torso), face=faces(face), armL=faces(fore['L'] | upper['L']), armR=faces(fore['R'] | upper['R']), handL=faces(hand['L']), handR=faces(hand['R']))

def put(o):
    b, h, _, _ = A.pose(o)
    for n in ORDER: rig.pose.bones[n].rotation_quaternion = b[n]
    rig.pose.bones['Hips'].location = h; bpy.context.view_layer.update()
    m = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return b, h, [body.matrix_world @ v.co for v in m.vertices]
def tree(p, name): return BVHTree.FromPolygons(p, FACES[name])
def gap(p, ids, t):
    """The least distance of these points to a surface, negative inside it."""
    low = 9
    for i in ids:
        q, n, _, d = t.find_nearest(p[i], .3)
        if q is None: continue
        k = (p[i]-q).dot(n)   # beside the open edge of a part the normal says nothing about in and out
        low = min(low, -d if k < -.8*d and d < .12 and (d < .006 or inside(p[i], t)) else d)
    return low
def inside(o, t):
    """A folded crease at an elbow or hem faces inwards. A point is really inside when most ways out meet the back of a face."""
    hits = [(t.ray_cast(o, V(w), 1), V(w)) for w in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    return sum(h[1] is not None and h[1].dot(w) > 0 for h, w in hits) > 3

# ---- the body in numbers, in metres. x is measured to the side of the arm it is used for.
rest = put(dict(REST))[2]; torso_tree = tree(rest, 'torso')
W, Z, top = H['UpperArmL'].x, H['Hips'].z, H['UpperArmL'].z; ARM = (H['LowerArmL']-H['UpperArmL']).length+(H['HandL']-H['LowerArmL']).length
def cast(o, d):
    q = torso_tree.ray_cast(V(o), V(d))[0]; assert q is not None, (o, d); return q
waist = Z+.10
side = cast((1, 0, waist), (-1, 0, 0)).x                      # half the width at the belt
chest = top-.13; front = -cast((0, -1, chest), (0, 1, 0)).y    # how far the chest stands out
belly = -cast((0, -1, waist+.08), (0, 1, 0)).y
snout = min(rest[i].y for i in part('Head', 'Jaw')); chin = min((rest[i] for i in part('Head', 'Jaw') if rest[i].y < snout+.10), key=lambda v: v.z)

# ---- one arm each
def hip(back=0): return ('on', 'Hips', (side+.075, .03+back, waist+.015), (-.42, -.78, -.42), (-.35, -.25, .9), (1, .75, -.1))
def loose(out=.02, fwd=.03): return ('on', 'Hips', (side+.10+out, -fwd, top-ARM*.86), (.05, -.16, -1), (-.15, -1, 0), (.7, 1, 0))
# ---- whole poses: the parameters of animate.py. The hand of side R does the talking, flip swaps the sides.
def stand(wide=.03, turn=0, sway=0, lean=0): return dict(footL=(wide, .02, 0, 0, 12), footR=(wide, -.02, 0, 0, 16), hips=(sway, 0, -.024-wide*.14), hipsR=(0, turn, sway*60), spine=(lean, -turn*.3, -sway*70), chest=(lean, -turn*.3, -sway*40), head=(0, -turn*.4, sway*70), curl=20)
def crossed():
    f = front+.045
    return dict(stand(.05, 8, 0, -2), armR=('on', 'Chest', (-.075, -f, chest-.045), (-.90, .40, .12), (.1, -.1, 1), (1, -.15, -.9)),
                armL=('on', 'Chest', (-.075, -f-.06, chest-.01), (-.90, .28, .30), (.25, -.1, 1), (1, -.25, -.75)), curlL=14, curlR=30, head=(-4, -5, 0), lid=.22, brow=5)
def hips(): return dict(stand(.07, 0, 0, -3), armL=hip(), armR=hip(), curl=26, head=(-5, 0, 0), lid=.12)
def one_hip(): return dict(stand(.02, -18, .05 if FEM else .03, -2), armR=hip(), armL=loose(), curl=22, footL=(.03, .07, 0, 0, 20), lid=.15, head=(-3, 6, 6))
def fist(at, way, thumb, pole): return ('on', 'Chest', at, way, thumb, pole)
def flexed(k=1): return fist((W+ARM*.40*k, -.10, top+.20), None, (.5, .75, .2), (1, .1, -.45))
def flex(): return dict(stand(.07, -10, .015, -4), armR=flexed(), armL=hip(), curlR=88, curlL=24, thumbR=34, thumb=30, head=(-3, -20, 0), lid=.2, jaw=4)
def strong(): return dict(stand(.09, 0, 0, -5), armR=flexed(), armL=flexed(), curl=88, thumb=34, head=(-4, 0, 0), lid=.25, brow=6, jaw=5)
def think():
    return dict(stand(.03, 12, .02, 1), armL=('on', 'Chest', (.012, -belly-.06, chest-.15), (-.97, .02, .12), (0, -.2, 1), (1, -.1, -.8)),
                armR=('on', 'Head', (.075, chin.y+.03, chin.z-.125), (-.18, -.10, 1), (-.75, .6, 0), (.6, -.3, -1)), curlR=62, curlL=16, head=(9, -10, -5), neck=(5, 0, 0), lid=.18)
def namaste():
    return dict(stand(.0, 0, 0, 2), armL=('on', 'Chest', (.034, -front-.085, chest+.0), (.03, -.25, .97), (0, .97, .25), (1, .05, -.45)), armR=('on', 'Chest', (.034, -front-.085, chest+.0), (.03, -.25, .97), (0, .97, .25), (1, .05, -.45)), curl=3, thumb=2, head=(8, 0, 0), lid=.35)
def salute(): return dict(stand(.0, 0, 0, -3), armR=('on', 'Head', (.24, chin.y+.03, chin.z+.055), (-.74, .05, .66), (.35, -.85, .38), (1, .15, -.12)), armL=loose(-.03), curlR=2, thumbR=0, curlL=40, head=(-3, 0, 0))
def guard():
    k = front+.12
    return dict(stand(.04, -24, 0, 5), footL=(.05, .13, 0, 0, 10), footR=(.05, -.14, 0, 10, 34), hips=(0, 0, -.05), armL=fist((.10, -k-.09, top-.03), (-.18, -.35, .92), (-.25, .95, .30), (.7, .1, -1)),
                armR=fist((.09, -k+.02, top-.06), (-.25, -.25, .92), (-.25, .95, .20), (.8, .2, -1)), curl=88, thumb=34, head=(3, 0, 0), lid=.25, brow=8)
def cheer(): return dict(stand(.05, -12, .025, -5), armR=fist((W+.10, -.06, top+ARM*.86), None, (-1, .25, 0), (1, .2, 0)), armL=hip(), curlR=88, thumbR=34, curlL=24, head=(-8, 0, 3), jaw=11, lid=.05)
def cool():
    """One hand behind the head."""
    return dict(stand(.05, 14, -.025, -3), armR=('on', 'Head', (.155, .10, chin.z+.12), (-.72, .45, .5), (.3, .3, .9), (1, .25, .35)), armL=hip(), curlR=18, curlL=24, head=(-4, 0, -7), lid=.22, jaw=3)
POSES = dict(Tiger=crossed, Tigress=one_hip, Bear=hips, SheBear=hips, Stag=think, Doe=namaste, TigerKurta=one_hip, TigressJacket=crossed, Rhino=strong, Peahen=namaste, Macaque=cool,
             Nilgai=salute, Buffalo=flex, Fox=one_hip, Goat=crossed, Langur=cool, Lion=hips, Lioness=salute, Wolf=crossed, BuffaloCow=flex, SheGoat=cheer, LangurNurse=one_hip, SheWolf=guard,
             Eagle=crossed, Parrot=one_hip, Peacock=hips)
FLIP = ('Fox', 'Langur', 'BuffaloCow', 'Parrot')

name = POSES[who].__name__; base = {**REST, **POSES[who]()}
if who in FLIP:
    m = dict(base)
    for k in ('foot', 'arm', 'curl', 'thumb'):
        for a, b in ('LR', 'RL'): m.pop(k+a, None); m.update({k+a: base[k+b]} if k+b in base else {})
    for k in ('hipsR', 'spine', 'chest', 'neck', 'head'): p, y, r = base[k]; m[k] = (p, -y, -r)
    m['hips'] = (-base['hips'][0], *base['hips'][1:]); base = m
if 'thumbL' in base or 'thumbR' in base: base['thumb'] = max(base.get('thumbL', 0), base.get('thumbR', 0), base['thumb'])

# ---- bring every resting hand onto the body: move it along one line until it just touches
def slide(s, way, against, points=None):
    arm = base['arm'+s]; at = V(arm[2]); way = V(way).normalized(); lo, hi = -.10, .16
    def test(k):
        base['arm'+s] = (*arm[:2], tuple(at+way*k), *arm[3:]); p = put(base)[2]; return gap(p, points or hand[s], tree(p, against))
    for _ in range(9):   # hi is clear of the body, lo is not
        k = (lo+hi)/2
        if test(k) > -.004: hi = k
        else: lo = k
    base['arm'+s] = (*arm[:2], tuple(at+way*hi), *arm[3:]); print('FIT', who, s, against, round(hi, 3), 'gap', round(test(hi)*1000, 1), 'mm')
for s in 'LR':
    o = 'R' if s == 'L' else 'L'; a = base['arm'+s]; reach = V(a[2])
    if name == 'crossed' and s == 'L': continue
    if a[1] == 'Hips': slide(s, (1, 0, 0) if a[3][1] < -.5 else (1, -.1, 0), 'torso')
    elif name == 'crossed': slide(s, (0, -1, 0), 'torso')
    elif name == 'think' and a[1] == 'Chest': slide(s, (0, -1, 0), 'torso', hand[s] | fore[s])
    elif name == 'think': slide(s, (0, -.35, -1), 'face')
    elif name == 'salute': slide(s, (1, -.1, 0), 'face')
    elif name == 'cool': slide(s, (.35, 1, 0), 'face')
if name == 'crossed': slide('L', (0, -1, .15), 'armR')
if name == 'namaste':
    for s in 'LR': base['arm'+s] = (*base['arm'+s][:2], (.034, *base['arm'+s][2][1:]), *base['arm'+s][3:])
    lo, hi = .0, .12; arm = base['armL']
    for _ in range(9):   # the palms meet in the middle
        k = (lo+hi)/2
        for s in 'LR': base['arm'+s] = (*arm[:2], (k, *arm[2][1:]), *arm[3:])
        p = put(base)[2]
        if min(p[i].x for i in hand['L'] | fore['L'] if not own[i].startswith('Thumb')) > -.001: hi = k
        else: lo = k

def at(f):
    """Breathing, a slow change of weight, a look around and a blink. Everything returns to its start."""
    t = 2*pi*f/N; add = lambda k, *d: tuple(a+b for a, b in zip(base[k], d)); beat = abs(sin(t*2)) if name in ('flex', 'strong') else 0
    o = dict(base, hips=add('hips', .008*sin(t), 0, -.003*sin(2*t)), hipsR=add('hipsR', 0, 0, .9*sin(t)), spine=add('spine', .5*sin(2*t), 0, -.7*sin(t)), chest=add('chest', 0, 1.2*sin(t), -.3*sin(t)), breath=1.7*sin(2*t),
             head=add('head', 1.3*sin(2*t+.6)-1.3*sin(.6), 5*sin(t), 1.5*sin(t)), lid=max(base['lid'], blink(f, 26, 70, 75)), ear=6*max(0, sin(3*t))**6, tail=(-34, -54, -24, 46+10*sin(2*t)), taz=(0, 3*sin(t), 7*sin(t-.6), 12*sin(t-1.2)), tailw=(8, t))
    if beat: o['chest'] = add('chest', -3*beat, 1.2*sin(t), 0)
    if name == 'guard': o['hips'] = add('hips', .012*sin(t), 0, -.012*abs(sin(2*t))**2)
    return o

# The lower hand of crossed arms is tucked under the other arm. Praying hands were measured on the middle plane.
SKIP = {('crossed', 'R', 'armL'), ('crossed', 'R', 'handL'), *(('namaste', s, k+o) for s, o in ('LR', 'RL') for k in ('hand', 'arm'))}
rows = {n: [] for n in ORDER if not n.startswith(('Socket', 'Eye', 'Root'))}; place = []; worst = {}; bad = []; first = last = None; step = 0
local = {n: (B[PAR[n]].matrix_local.inverted() @ B[n].matrix_local) if PAR[n] else B[n].matrix_local for n in ORDER}
for f in range(N+1):
    A.BENT.clear(); b, h, p = put(at(f % N))
    if A.BENT: worst['reach'] = max(worst.get('reach', 0), max(q[1] for q in A.BENT))
    for n, r in rows.items(): q = local[n].to_quaternion() @ b[n]; q = -q if r and q.dot(Q((r[-1][3], *r[-1][:3]))) < 0 else q; r.append([q.x, q.y, q.z, q.w])
    place.append(list(local['Hips'].translation+local['Hips'].to_quaternion() @ h))
    if f % 8 == 0:
        t = {k: tree(p, k) for k in FACES}; low = min(p[i].z for i in sole); worst['floor'] = min(worst.get('floor', 9), low)
        for s in 'LR':
            o = 'R' if s == 'L' else 'L'
            for k in ('torso', 'face', 'arm'+o, 'hand'+o):
                if (name, s, k) in SKIP: continue
                worst[s+' '+k] = min(worst.get(s+' '+k, 9), gap(p, hand[s], t[k]))
    if last: step = max(step, max((a-b).length for a, b in zip(p, last)))
    first, last = first or p, p
end = max((a-b).length for a, b in zip(first, last))
print('POSE', who, name, {k: round(v*1000, 1) for k, v in worst.items() if v < .05}, 'step', round(step, 4), 'end', round(end, 5))
if end > .001: bad.append('does not loop')
if worst.get('reach', 0) > .02: bad.append('an arm does not reach')
if not -.021 < worst['floor'] < .012: bad.append('feet off the floor')
for k, v in worst.items():
    if k[:2] in ('L ', 'R ') and v < -.012: bad.append(f'{k} goes {v*1000:.0f} mm deep')
(root/'tmp/poses').mkdir(parents=True, exist_ok=True)
(root/f'tmp/poses/{who}.json').write_text(json.dumps(dict(name=who, bones=rows, hips=place, bad=bad)))
if 'pictures' in sys.argv:
    sc = bpy.context.scene
    r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 8; r.resolution_x, r.resolution_y = 420, 700; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('S'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.38, .38, .41, 1)
    look = lambda o, t: setattr(o, 'rotation_euler', (V(t)-o.location).to_track_quat('-Z', 'Y').to_euler())
    bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.2
    for q, e in (((-2, -3, 4), 260), ((3, -2, 3), 160), ((3, 3, 3), 200)): bpy.ops.object.light_add(type='AREA', location=q); l = bpy.context.object; l.data.size = 2; l.data.energy = e; look(l, (0, 0, 1.1))
    put(at(0))
    for i, q in enumerate(((0, -5, 1.3), (-3.6, -3.6, 1.3), (3.6, -3.6, 1.3))): cam.location = q; look(cam, (0, 0, 1.0)); r.filepath = str(root/f'tmp/poses/{who}_{i}.png'); bpy.ops.render.render(write_still=True)
print('POSE', who, 'ISSUES' if bad else 'PASSED', bad)
