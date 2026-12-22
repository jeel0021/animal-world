"""HeroRig: one bone layout for every hero. Joint positions come from each spec, names and parents never change."""
import bpy, math
from mathutils import Vector as V
FINGERS = (('Thumb', 2), ('Index', 3), ('Middle', 3), ('Ring', 3), ('Pinky', 3))
# Tail: eight equal bones on the centre line. The rest angles are the same for every species, only tail_k (length) changes,
# so one clip library drives a long tiger tail and a short bear or deer tail alike.
TAIL_REST = (-32, -52, -28, 42); TAIL_BONE = .118
def tail_curve(c, i): t = i*3/7; k = min(2, int(t)); return c[k]+(c[k+1]-c[k])*(t-k)

def joints(S):
    """Return ordered {name: (parent, head, tail)} in Blender metres, Z up, facing -Y."""
    s, cf, r, D = S['s'], S['front_cx'], S['rig'], S['head']; Z = lambda y: (S['sole']-y)*s
    hs, eye_z, oy = D['scale'], D['eye_z'], D['off_y']; H = lambda dx, dep, y: V((dx*hs, -(dep-D['axis'])*hs+oy, eye_z-(y-D['eye_y'])*hs))
    B = {}; add = lambda n, p, h, t: B.__setitem__(n, (p, V(h), V(t)))
    hip, sp, ch, nk, hd = [V((0, y, Z(z))) for z, y in r['spine']]
    add('Root', None, (0, 0, 0), (0, 0, .14)); add('Hips', 'Root', hip, sp); add('Spine', 'Hips', sp, ch); add('Chest', 'Spine', ch, nk); add('Neck', 'Chest', nk, hd)
    top = V((0, hd.y, eye_z+(D['eye_y']-60)*hs)); add('Head', 'Neck', hd, top)
    j = H(0, *r['jaw']); add('Jaw', 'Head', j, H(0, D['axis']+360, r['jaw'][1]+90))
    for sd, sg in (('L', 1), ('R', -1)):
        m = lambda v: V((v[0]*sg, v[1], v[2])); e = D['ear']; a = m(H(e['x']-20, e['dep'], e['y']+70)); add('Ear'+sd, 'Head', a, a+V((sg*.03, 0, .09)))
        c = m(H(D['eye'][0], r['eye_dep'], D['eye'][1])); add('Eye'+sd, 'Head', c, c+V((0, -.03, 0))); add('Lid'+sd, 'Head', c, c+V((0, -.02, 0)))
        b = m(H(D['eye'][0], r['eye_dep']+20, D['eye'][1]-44)); add('Brow'+sd, 'Head', b, b+V((0, -.02, 0)))
        P, Q = (V(q[:2]) for q in (S['armF'][0], S['armF'][1])); d = Q-P; A = V((sg*(P.x-cf)*s, r['arm_y'], Z(P.y))); u = V((sg*d.x, 0, -d.y)).normalized(); L = d.length*s*r['arm_len']
        E = A+u*L*.535+V((0, .010, 0)); W = A+u*L+V((0, -.012, 0))
        add('Shoulder'+sd, 'Chest', (sg*.05, A.y, A.z+.01), A); add('UpperArm'+sd, 'Shoulder'+sd, A, E); add('LowerArm'+sd, 'UpperArm'+sd, E, W)
        t = E.lerp(W, .5); add('LowerArmTwist'+sd, 'LowerArm'+sd, t, W)
        hf = hand_frame(S, W, (W-E).normalized(), sg); add('Hand'+sd, 'LowerArm'+sd, W, hf(S['hand']['cx'], S['hand']['palm'][-1][1]-70, 0))
        for nm, x0, y0, x1, y1, hw, cl in S['hand']['fingers']:
            n = dict(FINGERS)[nm]; q = [0, .38, .75, 1.05] if n == 3 else [0, .52, 1.05]; pr = 'Hand'+sd
            for i in range(n):
                f = lambda k: hf(x0+(x1-x0)*k, y0+(y1-y0)*k, -.030*k*k); b = nm+(str(i+1) if i else '')+sd; add(b, pr, f(q[i]), f(q[i+1])); pr = b
        leg = [V((sg*x*s, y, Z(z))) for x, z, y in r['leg']]; F = S['foot']; ty = F['heel']-(1045-F['y0'])*F['scale']
        add('UpperLeg'+sd, 'Hips', leg[0], leg[1]); add('LowerLeg'+sd, 'UpperLeg'+sd, leg[1], leg[2]); toe = V((leg[2].x, ty, .035)); add('Foot'+sd, 'LowerLeg'+sd, leg[2], toe); add('Toes'+sd, 'Foot'+sd, toe, toe+V((0, -.09, -.015)))
        for k, y in (('F', -.075), ('B', .085)): add('Coat'+k+sd, 'Hips', (sg*.09, y, Z(S['skirt'][1][0])), (sg*.10, y*1.2, Z(S['skirt'][-1][0])))
    t0 = hip+V((0, .085, -.020))
    if r.get('tail_root'): y, _, _, b, _, _ = S['skirt'][3]; t0 = V((0, -(b-S['side_cx'])*S['side_k']*s-.045, Z(y)-.01))   # a short tail starts at the coat vent
    pr = 'Hips'; h = t0
    for i in range(8): e = math.radians(tail_curve(TAIL_REST, i)); t = h+V((0, math.cos(e), math.sin(e)))*TAIL_BONE*r['tail_k']; add(f'Tail{i}', pr, h, t); pr = f'Tail{i}'; h = t
    up = V((0, 0, .05)); wr = B['HandR'][1].lerp(B['HandR'][2], .75)
    for n, p, h in (('Socket_HandR', 'HandR', wr), ('Socket_Head', 'Head', top), ('Socket_Back', 'Chest', V((0, r['back_y'], (ch.z+nk.z)/2))), ('Socket_Hip', 'Hips', V((r['hip_w'], 0, hip.z+.045)))): add(n, p, h, h+up)
    return B

def hand_frame(S, M, d, sg):
    H = S['hand']; hs = H['scale']; w = V((0, -1, 0)); w = (w-d*w.dot(d)).normalized(); n = d.cross(w)
    if n.x*sg < 0: n = -n
    return lambda x, y, o: M+d*((y-H['wrist'])*hs-.012)+w*((x-H['cx'])*hs)+n*o

def build(S, name='HeroRig'):
    arm = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, arm); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); J = joints(S)
    for n, (p, h, t) in J.items():
        b = arm.edit_bones.new(n); b.head, b.tail = h, t
        if p: b.parent = arm.edit_bones[p]
        d = (t-h).normalized(); b.align_roll(V((0, -1, 0)) if abs(d.y) < .8 else V((0, 0, 1)))
        b.use_deform = not n.startswith('Socket')
    bpy.ops.object.mode_set(mode='OBJECT'); arm.display_type = 'STICK'
    return ob
