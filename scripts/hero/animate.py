"""Author the HeroRig clip library for one body size.
blender -b --factory-startup -P scripts/hero/animate.py -- tiger Male
The clips are parameters, so every species of the same size reuses the file and a new size rebakes in seconds.
All rotations below are in character space: +X pitch leans forward, +Z yaw turns left, +Y roll leans left."""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q, Matrix as M
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/hero'))
from specs import SPECS, SLIM
from rig import build, hand_frame, FINGERS, TAIL_REST, tail_curve
key, size = sys.argv[-2:]; S = SPECS[key]; FPS = 24
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
rig = build(S); sc = bpy.context.scene; sc.render.fps = FPS
B = {b.name: b for b in rig.data.bones}; ORDER = [b.name for b in rig.data.bones]; PAR = {n: B[n].parent.name if B[n].parent else None for n in ORDER}
H0 = {n: B[n].head_local.copy() for n in ORDER}; T0 = {n: B[n].tail_local.copy() for n in ORDER}; RQ = {n: B[n].matrix_local.to_quaternion() for n in ORDER}
FEM = size in SLIM; K = H0['Hips'].z/.906; sin, cos, pi = math.sin, math.cos, math.pi
SD = (('L', 1), ('R', -1)); I = Q()
def E(p=0, y=0, r=0): return Q((0, 0, 1), math.radians(y)) @ Q((0, 1, 0), math.radians(r)) @ Q((1, 0, 0), math.radians(p))
def frame(a, h):
    a = a.normalized(); h = (h-a*h.dot(a)).normalized(); c = a.cross(h); return M((a, h, c)).transposed().to_quaternion()
def smooth(t): t = max(0, min(1, t)); return t*t*(3-2*t)
FWD, BACK = V((0, -1, 0)), V((0, 1, 0)); BENT = []

REST = dict(hips=(0, 0, 0), hipsR=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), curl=16, thumb=12, jaw=0, lid=0, brow=0, ear=0, tail=TAIL_REST, taz=(0, 0, 0, 0), tailw=(5, 0), breath=0,
            footL=(0, 0, 0, 0, 5), footR=(0, 0, 0, 0, 5), armL=(4, 9, 16, 0), armR=(4, 9, 16, 0), shrug=0, coat=0)
# tail = height angle in degrees at four points from root to tip, 0 is level, taz = the same points turned sideways, tailw = wave size and phase
# foot = side, forward, lift, pitch, yaw. arm = swing, spread, elbow, twist, or dict(at, dir, thumb, pole) for a hand target
def pose(over):
    p = {**REST, **over}; D, L, P = {}, {}, {}
    def put(n, l=None, d=None):
        q = PAR[n]; dp = D[q] if q else I; L[n] = l if d is None else dp.inverted() @ d; D[n] = dp @ L[n]
        P[n] = H0[n].copy() if not q else P[q]+dp @ (H0[n]-H0[q])
        if n == 'Hips': P[n] += V(p['hips'])*K if not p.get('abs') else V(p['hips'])
    put('Root', I); put('Hips', E(*p['hipsR'])); put('Spine', E(*p['spine'])); put('Chest', E(p['chest'][0]-p['breath'], *p['chest'][1:])); put('Neck', E(*p['neck'])); put('Head', E(*p['head']))
    put('Jaw', E(p['jaw']))
    for sd, sg in SD:
        put('Lid'+sd, E(S.get('lid_open', 80)*p['lid'])); put('Ear'+sd, E(p['ear'], 0, 0)); put('Eye'+sd, I); put('Brow'+sd, E(p['brow']))
        # leg: pivot on the ball or heel, then solve hip and knee
        fx, fy, lift, pit, yaw = p['foot'+sd]; an, ball = H0['Foot'+sd], V((H0['Toes'+sd].x, H0['Toes'+sd].y, 0)); heel = V((an.x, S['foot']['heel'], 0)); piv = ball if pit > 0 else heel
        Df = E(0, sg*yaw) @ E(pit); tgt = piv+Df @ (an-piv)+V((sg*fx, -fy, lift))*K if not p.get('pegs') else V((sg*p['pegs'][0], p['pegs'][1], p['pegs'][2]+an.z))
        solve(put, D, P, 'UpperLeg'+sd, 'LowerLeg'+sd, tgt, V((sg*(.10+p.get('splay', 0)), -1, .15)), BACK, 'Foot'+sd); put('Foot'+sd, d=Df)
        put('Toes'+sd, E(-pit*.92 if pit > 0 and lift < .02 else -pit*.3 if pit > 0 else 0))
        th = D['UpperLeg'+sd] @ (H0['LowerLeg'+sd]-H0['UpperLeg'+sd]); a0 = H0['LowerLeg'+sd]-H0['UpperLeg'+sd]; hp = D['Hips'].inverted() @ th
        an_ = math.degrees(math.atan2(-hp.y, -hp.z)-math.atan2(-a0.y, -a0.z)); out = math.degrees(math.atan2(hp.x*sg, max(.15, -hp.z if an_ < 45 else abs(hp.y)))-math.atan2(a0.x*sg, -a0.z))
        put('CoatF'+sd, E(-max(-6, an_*(.72+.2*min(1, abs(an_)/70)))+p['coat'], 0, -sg*max(-5, min(30, out*.7))))
        put('CoatB'+sd, E(max(0, -an_)*.75+(10 if an_ > 55 else 0)+p['coat']*.8, 0, -sg*2))
        # arm
        put('Shoulder'+sd, E(0, 0, -sg*p['shrug'])); a = p['arm'+sd]; UA, LA, HA = 'UpperArm'+sd, 'LowerArm'+sd, 'Hand'+sd
        hd = (T0[HA]-H0[HA]).normalized(); wd = (H0['Index'+sd]-H0['Pinky'+sd]); wd = (wd-hd*wd.dot(hd)).normalized()
        if isinstance(a, dict):
            solve(put, D, P, UA, LA, V((sg*a['at'][0], a['at'][1], a['at'][2])), V((sg*a['pole'][0], *a['pole'][1:])), FWD, HA)
            Dh = frame(V((sg*a['dir'][0], *a['dir'][1:])), V((sg*a['thumb'][0], *a['thumb'][1:]))) @ frame(hd, wd).inverted()
        else:
            sw, ab, el, tw = (math.radians(q) for q in a); f = lambda s_, b_: V((sg*sin(b_), -sin(s_)*cos(b_), -cos(s_)*cos(b_))); u, l = f(sw, ab), f(sw+el+.03, ab*.45)
            C = D['Chest'] if p.get('armspace', 1) else I; aim(put, D, UA, LA, C @ u, C @ l, FWD, HA); ax = D[LA] @ (H0[HA]-H0[LA]).normalized(); Dh = Q(ax, sg*tw) @ D[LA]
        ax0 = (H0[HA]-H0[LA]).normalized(); q = D[LA].inverted() @ Dh; pr = V((q.x, q.y, q.z)).dot(ax0); ang = 2*math.atan2(pr, q.w); ang = (ang+pi) % (2*pi)-pi
        put('LowerArmTwist'+sd, Q(ax0, ang*.55)); put(HA, d=Dh)
        nm = hd.cross(wd); nm = nm if nm.x*sg > 0 else -nm; cx = hd.cross(-nm); c = p['curl'+sd] if 'curl'+sd in p else p['curl']
        for i, (n, k) in enumerate(FINGERS):
            for j in range(k):
                b = n+(str(j+1) if j else '')+sd
                if n == 'Thumb': put(b, Q(hd, math.radians(sg*(p['thumb']*1.1 if not j else 0))) @ Q(cx, math.radians(c*.35+4)))
                else: put(b, Q(cx, math.radians(c*(1+.05*(i-2))*(.85, 1.1, .75)[j])))
    w, ph = p['tailw']
    for i in range(8):   # each bone lags the one before it, and the tip travels furthest
        k = (i+1.5)/8; put(f'Tail{i}', d=E(tail_curve(p['tail'], i)-tail_curve(TAIL_REST, i)+w*.3*k*sin(2*ph-i*.55), p['hipsR'][1]*.6+tail_curve(p['taz'], i)+w*1.6*k*sin(ph-i*.55)))
    for n in ORDER:
        if n not in L: put(n, I)
    basis = {n: RQ[n].inverted() @ L[n] @ RQ[n] for n in ORDER}
    return basis, RQ['Hips'].inverted() @ (P['Hips']-H0['Hips']), P, D
def aim(put, D, up, lo, u, l, side, end):
    u0, l0 = H0[lo]-H0[up], H0[end]-H0[lo]; h = u.cross(l).normalized()
    put(up, d=frame(u, h) @ frame(u0, u0.cross(side)).inverted()); put(lo, d=frame(l, h) @ frame(l0, l0.cross(side)).inverted())
def solve(put, D, P, up, lo, tgt, pole, side, end):
    put(up, I); s = P[up]; a, b = (H0[lo]-H0[up]).length, (H0[end]-H0[lo]).length; v = tgt-s; d = v.length; lim = (a+b)*.998
    if d > lim: BENT.append((up, round(d-lim, 4))); d = lim
    x = v.normalized(); c = (a*a+d*d-b*b)/(2*a*d); pl = (pole-x*pole.dot(x)).normalized(); e = x*a*c+pl*a*math.sqrt(max(1e-6, 1-c*c)); aim(put, D, up, lo, e, x*d-e, side, end)

# ---------- helpers for clips
def lerp(a, b, t):
    if isinstance(a, tuple): return tuple(lerp(x, y, t) for x, y in zip(a, b))
    if isinstance(a, dict): return {k: lerp(a[k], b[k], t) for k in a}
    return a+(b-a)*t
def keyed(keys):
    """keys: [(frame, params)]. Missing params hold the rest value."""
    names = {k for _, q in keys for k in q}; ks = [(f, {n: q.get(n, REST.get(n, REST['curl'] if n.startswith('curl') else 0)) for n in names}) for f, q in keys]
    def at(f):
        for (a, x), (b, y) in zip(ks, ks[1:]):
            if a <= f <= b: return {n: lerp(x[n], y[n], smooth((f-a)/(b-a))) for n in names}
        return ks[-1][1]
    return at
def blink(f, *at): return max([0]+[max(0, 1-abs(f-a)/2.2) for a in at])**.6
def gait(N, st, A, lift, lean, arm, elbow, bob, drop, sway, kick, width, back, tail):
    def at(f):
        t = f/N; o = {}
        for sd, off in (('L', 0), ('R', .5)):
            q = (t+off) % 1
            if q < st:
                u = q/st; y = A*(1-2*u); pit = -16*kick[1]*(1-smooth(u/.18)) if u < .18 else kick[0]*.75*smooth((u-.62)/.38); z = 0
            else:
                u = (q-st)/(1-st); y = -A+2*A*smooth(u); pit = lerp(kick[0]*.75, kick[0]*1.35, u/.3) if u < .3 else lerp(kick[0]*1.35, -16*kick[1], smooth((u-.3)/.7)); z = lift*sin(pi*u)**1.0*(1.25-.5*u)
            o['foot'+sd] = (-width, y-back, z, pit, 5)
        c = cos(2*pi*(t+.03)); s2 = cos(4*pi*(t-bob[1])); fem = 1.5 if FEM else 1
        o.update(hips=(sway*sin(2*pi*(t+.02))*fem, 0, -drop+bob[0]*s2), hipsR=(lean*.3, -c*arm*.22, sin(2*pi*(t+.02))*2.2*fem), spine=(lean*.35, c*arm*.2, -sin(2*pi*t)*1.4*fem), chest=(lean*.35, c*arm*.28, -sin(2*pi*t)*1.0*fem),
                 neck=(-lean*.35, -c*arm*.12, 0), head=(-lean*.4+1.2*s2, -c*arm*.12, 0), armL=(-c*arm-lean*.2, 8 if not FEM else 10, elbow+max(0, -c)*arm*.35, 0), armR=(c*arm-lean*.2, 8 if not FEM else 10, elbow+max(0, c)*arm*.35, 0),
                 curl=16+max(0, lean)*2.2, tail=tail, tailw=(11, 2*pi*t), coat=lean*.5, breath=0, lid=0)
        return o
    return at
SEAT = V((0, 0, .70)); hipz = H0['Hips'].z
def seated(sock, peg, extra):
    d = V((0, -.86, -.51)); w = V(sock)-d*(.088 if not FEM else .078)+V((0, 0, .030))
    def at(f):
        t = 2*pi*f/48; j = .0035*sin(t*2)-.0025*sin(t*4)
        arm = dict(at=(w.x, w.y, w.z+j*.4), dir=tuple(d), thumb=(-1, .05, 0), pole=(.75, .45, -.75))
        o = dict(abs=1, hips=(0, extra.get('back', 0), SEAT.z-hipz+j), hipsR=(extra['lean'][0], 0, 0), spine=(extra['lean'][1]+.6*sin(t), 0, 0), chest=(extra['lean'][2], 0, .5*sin(t)), neck=(-sum(extra['lean'])*.45, 0, 0), head=(-sum(extra['lean'])*.5, 1.5*sin(t), 0),
                 pegs=peg, armL=arm, armR=arm, curl=74, thumb=26, breath=.8*sin(t), tail=extra['tail'], taz=extra['taz'], tailw=(extra.get('wag', 4), t), lid=blink(f, 30), splay=extra.get('splay', .25), shrug=0)
        return o
    return at
GRIP_BIKE, GRIP_AUTO = (.273, -.654, .933), (.273, -.615, .98)
bike = seated(GRIP_BIKE, (.262, -.19, .217), dict(lean=(14, 12, 10) if not FEM else (17, 15, 12), tail=(14, 4, 10, 48), taz=(0, 0, 8, 16)))
auto = seated(GRIP_AUTO, (.22, -.375, .224), dict(lean=(9, 10, 9) if not FEM else (13, 14, 11), tail=(4, 4, -56, 14), taz=(84, 98, 100, 66), wag=2, splay=.12, back=-.09))
def idle(f):
    t = 2*pi*f/72; fem = 1 if FEM else 0
    return dict(hips=((.012+.012*fem)*sin(t), 0, -.012-.003*sin(2*t)), hipsR=(0, 0, (1.2+1.3*fem)*sin(t)), spine=(1, 0, -(.8+.9*fem)*sin(t)), chest=(0, 1.5*sin(t), -.5*sin(t)), breath=1.6*sin(2*t), head=(1.2*sin(2*t+.6), 5*sin(t+.5), 1.5*sin(t)),
                armL=(3+2*sin(2*t), 8, 17+2*sin(2*t), 0), armR=(3+2*sin(2*t+.4), 8, 17+2*sin(2*t+.4), 0), footL=(0, .0, 0, 0, 7), footR=(0, .0, 0, 0, 7), lid=blink(f, 20, 52, 57), ear=6*max(0, sin(3*t))**6, tail=(-34, -54, -24, 46+10*sin(2*t)), taz=(0, 3*sin(t), 7*sin(t-.6), 12*sin(t-1.2)), tailw=(8, t), curl=20)
def sit(f):
    t = 2*pi*f/48; arm = lambda sg: (24, 6, 62, 0)
    return dict(abs=1, hips=(0, 0, SEAT.z-hipz), hipsR=(-6, 0, 0), spine=(4, 0, 0), chest=(4, 1.5*sin(t), 0), head=(1, 10*sin(t), 0), pegs=(.17, -.40, .16), splay=.05, armL=arm(1), armR=arm(-1), curl=24, breath=1.2*sin(t), lid=blink(f, 12), tail=(4, 4, -56, 14), taz=(70, 94, 96, 66), tailw=(2, t))
def enter(f):
    u = smooth(f/20) if f <= 20 else smooth((40-f)/20); return ('blend', idle(0), auto(0), u)
def blended(a, b, u):
    ba, ha, *_ = pose(a); bb, hb, *_ = pose(b); r = {n: ba[n].slerp(bb[n], u) for n in ORDER}; r['Root'] = RQ['Root'].inverted() @ E(0, 34*sin(pi*min(1, u)*.5)*0+34*u) @ RQ['Root']; return r, ha.lerp(hb, u)+RQ['Hips'].inverted() @ V((0, 0, .06*sin(pi*u)))
cr = dict(hips=(0, .05, -.21), hipsR=(26, 0, 0), spine=(14, 0, 0), chest=(8, 0, 0), neck=(-18, 0, 0), head=(-20, 0, 0), armL=(-48, 14, 22, 0), armR=(-48, 14, 22, 0), curl=30, tail=(4, 6, 10, 34), footL=(0, 0, 0, 0, 5), footR=(0, 0, 0, 0, 5))
fly = dict(hips=(0, 0, .0), hipsR=(6, 0, 0), spine=(4, 0, 0), chest=(0, 0, 0), neck=(-4, 0, 0), head=(-4, 0, 0), armL=(38, 34, 40, 0), armR=(10, 40, 34, 0), curl=12, tail=(-12, 8, 32, 50), footL=(0, .16, .26, 16, 5), footR=(0, -.14, .14, 42, 5), coat=-8)
launch = {**fly, 'hips': (0, -.02, .015), 'armL': (62, 24, 30, 0), 'armR': (62, 24, 30, 0), 'footL': (0, 0, .05, 48, 5), 'footR': (0, -.02, .05, 48, 5), 'coat': 0}
def rb(**k): return k
def world_arms(keys):
    k = keyed(keys); return lambda f: {**k(f), 'armspace': 0}
CLIPS = {
 'idle': (72, idle, 1), 'walk': (24, gait(24, .58, .31, .085+S.get('step_up', 0), 4, 27, 16, (.014, .10), .062, .016, (50, 1), .035, .03, (-24, -40, -14, 38)), 1),
 'run': (16, gait(16, .34, .34, .26, 13, 48, 80, (.026, .02), .085, .010, (64, .4), .055, .08, (-6, -18, -2, 30)), 1), 'sprint': (14, gait(14, .28, .40, .36, 23, 62, 88, (.030, .02), .105, .008, (72, .2), .065, .11, (-4, -16, 8, 42)), 1),
 'jump_start': (10, keyed([(0, {}), (6, cr), (10, launch)]), 0), 'jump_air': (16, keyed([(0, launch), (7, fly), (16, {**fly, 'footL': (0, .10, .10, 8, 5), 'footR': (0, -.04, .08, 14, 5), 'armL': (24, 44, 30, 0), 'armR': (24, 44, 30, 0)})]), 0),
 'jump_land': (10, keyed([(0, {**fly, 'hips': (0, 0, -.02), 'footL': (0, .06, .0, 8, 5), 'footR': (0, -.02, .0, 8, 5), 'armL': (24, 44, 30, 0), 'armR': (24, 44, 30, 0)}), (4, {**cr, 'armL': (12, 30, 34, 0), 'armR': (12, 30, 34, 0)}), (10, {})]), 0),
 'drive_bike': (48, bike, 1), 'drive_auto': (48, auto, 1), 'enter_exit': (40, enter, 0), 'sit_passenger': (48, sit, 1),
 'emote_roar': (48, keyed([(0, {}), (10, rb(hips=(0, .02, -.05), hipsR=(10, 0, 0), spine=(10, 0, 0), chest=(12, 0, 0), head=(12, 0, 0), armL=(20, 20, 70, 0), armR=(20, 20, 70, 0), curl=60, lid=.5, tail=(-20, -44, -20, 40))),
   (17, rb(hips=(0, -.03, -.03), hipsR=(-6, 0, 0), spine=(-9, 0, 0), chest=(-12, 0, 0), neck=(4, 0, 0), head=(-6, 0, 0), jaw=27, armL=(38, 62, 72, 0), armR=(38, 62, 72, 0), curl=38, brow=8, ear=-24, lid=.25, tail=(-8, 14, 48, 70), taz=(0, -10, -18, -26), shrug=8, footL=(.04, 0, 0, 0, 12), footR=(.04, 0, 0, 0, 12))),
   (34, rb(hips=(0, -.03, -.035), hipsR=(-6, 0, 0), spine=(-8, 0, 0), chest=(-11, 0, 0), neck=(4, 6, 0), head=(-4, 8, 0), jaw=24, armL=(40, 66, 76, 0), armR=(40, 66, 76, 0), curl=44, brow=8, ear=-24, lid=.3, tail=(-8, 14, 48, 70), taz=(0, 10, 18, 26), shrug=8, footL=(.04, 0, 0, 0, 12), footR=(.04, 0, 0, 0, 12))), (48, {})]), 0),
 'emote_wave': (48, lambda f: {**idle(f*1.5), 'lid': blink(f, 30), 'jaw': 6*smooth(f/10)*smooth((48-f)/10), 'head': (0, -6*smooth(f/10)*smooth((48-f)/10), -5*smooth(f/10)*smooth((48-f)/10)), 'curlR': lerp(20, 3, smooth(f/10)*smooth((48-f)/10)),
   'armR': lerp((3, 8, 17, 0), (150, 34, 26+20*sin(f*.9), -70), smooth(f/11)*smooth((48-f)/11)), 'shrug': 5*smooth(f/11)*smooth((48-f)/11)}, 0),
 'talk': (72, lambda f: {**idle(f), 'jaw': 9*abs(sin(f*.62))*(.45+.55*sin(f*.21)**2)*smooth(f/5)*smooth((72-f)/5), 'head': (3*sin(f*.35), 7*sin(2*pi*f/72), 2*sin(4*pi*f/72)), 'armR': lerp((3, 8, 17, 0), (26, 16, 74+9*sin(f*.35), -48), smooth(f/12)*smooth((72-f)/12)), 'armL': lerp((3, 8, 17, 0), (16, 12, 58+7*sin(f*.35+1.7), -40), smooth((f-22)/12)*smooth((72-f)/12)), 'curl': 20, 'curlR': 20-10*smooth(f/12)*smooth((72-f)/12)}, 1),
 'punch': (24, world_arms([(0, {}), (6, rb(hips=(0, .03, -.06), hipsR=(4, -22, 0), spine=(4, -12, 0), chest=(4, -14, 0), head=(-4, 40, 0), neck=(0, 6, 0), armR=(-28, 12, 112, 0), armL=(56, 6, 84, 0), curl=88, thumb=34, footL=(.02, .13, 0, 0, 5), footR=(.03, -.13, 0, 14, 20), lid=.2)),
   (10, rb(hips=(0, -.07, -.06), hipsR=(8, 24, 0), spine=(6, 14, 0), chest=(6, 16, 0), head=(-8, -40, 0), neck=(-2, -8, 0), armR=(84, -10, 5, 40), armL=(58, 6, 72, 0), curl=92, thumb=34, footL=(.02, .13, 0, 0, 5), footR=(.03, -.13, 0, 34, 20), jaw=5, lid=.25)),
   (13, rb(hips=(0, -.06, -.06), hipsR=(8, 20, 0), spine=(6, 12, 0), chest=(6, 13, 0), head=(-8, -34, 0), neck=(-2, -6, 0), armR=(80, -9, 13, 34), armL=(56, 6, 70, 0), curl=92, thumb=34, footL=(.02, .13, 0, 0, 5), footR=(.03, -.13, 0, 30, 20), jaw=5, lid=.25)), (24, {})]), 0),
 'pickup': (36, keyed([(0, {}), (15, rb(hips=(0, .10, -.33), hipsR=(34, 0, 0), spine=(22, 0, 0), chest=(16, -8, 0), neck=(-8, 0, 0), head=(-6, 0, 0), armR=(38, 4, 16, 0), armL=(24, 14, 60, 0), curlR=8, footL=(.02, .10, 0, 0, 8), footR=(.02, -.10, 0, 32, 5), tail=(14, -8, -16, 40), curl=20)),
   (19, rb(hips=(0, .10, -.34), hipsR=(34, 0, 0), spine=(22, 0, 0), chest=(17, -8, 0), neck=(-8, 0, 0), head=(-6, 0, 0), armR=(38, 4, 16, 0), armL=(24, 14, 60, 0), curlR=72, footL=(.02, .10, 0, 0, 8), footR=(.02, -.10, 0, 32, 5), tail=(14, -8, -16, 40), curl=20)),
   (29, rb(hipsR=(2, 0, 0), armR=(24, 6, 84, 0), curlR=72, head=(10, -8, 0), curl=20)), (36, {})]), 0)}

def bake():
    ad = rig.animation_data_create()
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    for name, (N, fn, loop) in CLIPS.items():
        BENT.clear(); act = bpy.data.actions.new(name); act.use_fake_user = True; act.use_cyclic = bool(loop); ad.action = act; prev = {}; low = 9
        for f in range(N+1):
            o = fn(f % N if loop else f)
            if isinstance(o, tuple): b, h = blended(*o[1:])
            else: b, h, P, D = pose(o)
            for n in ORDER:
                if n.startswith(('Socket', 'Eye')): continue
                q = b[n]
                if n in prev and q.dot(prev[n]) < 0: q = -q
                prev[n] = q; pb = rig.pose.bones[n]; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f+1, group=n)
            rig.pose.bones['Hips'].location = h; rig.pose.bones['Hips'].keyframe_insert('location', frame=f+1, group='Hips')
        worst = max(BENT, key=lambda q: q[1], default=None); print('CLIP', name, N, 'loop' if loop else 'once', 'overreach', worst)
if __name__ == '__main__':
    bake()
    # one small triangle per bone keeps every joint in the exported skin
    vs, fs = [], []
    for n in ORDER: a = H0[n]; k = len(vs); vs += [a, a+V((.012, 0, 0)), a+V((0, 0, .012))]; fs.append((k, k+1, k+2))
    me = bpy.data.meshes.new('RigProxy'); me.from_pydata(vs, [], fs); ob = bpy.data.objects.new('RigProxy', me); sc.collection.objects.link(ob); ob.parent = rig; ob.modifiers.new('Skin', 'ARMATURE').object = rig
    for i, n in enumerate(ORDER): ob.vertex_groups.new(name=n).add([3*i, 3*i+1, 3*i+2], 1, 'REPLACE')
    rig.animation_data.action = bpy.data.actions['idle']; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=str(root/f'assets/heroes/motion/HeroMotion_{size}.glb'), use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_yup=True, export_def_bones=False, export_force_sampling=True, export_optimize_animation_size=True, export_anim_slide_to_zero=True)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(root/f'blender/heroes/HeroRig_{size}.blend'), compress=True); print('SAVED', size, len(ORDER), 'bones', len(CLIPS), 'clips')
