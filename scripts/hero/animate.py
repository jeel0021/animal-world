"""Author the HeroRig clip library for one body size.
blender -b --factory-startup -P scripts/hero/animate.py -- tiger Male
The clips are parameters, so every species of the same size reuses the file and a new size rebakes in seconds.
All rotations below are in character space: +X pitch leans forward, +Z yaw turns left, +Y roll leans left."""
import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q, Matrix as M
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/hero'))
from specs import SPECS, SLIM, RIDES, BAR, places, DRIVER, driver_targets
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
# knee = pitch of the way the knees point: 0 forward, -88 up when lying on the back, 88 down when lying on the front
# foot = side, forward, lift, pitch, yaw. arm = swing, spread, elbow, twist, or dict(at, dir, thumb, pole) for a hand target
def pose(over):
    p = {**REST, **over}; D, L, P = {}, {}, {}
    def put(n, l=None, d=None):
        q = PAR[n]; dp = D[q] if q else I; L[n] = l if d is None else dp.inverted() @ d; D[n] = dp @ L[n]
        P[n] = H0[n].copy() if not q else P[q]+dp @ (H0[n]-H0[q])
        if n == 'Hips': P[n] += V(p['hips'])*K if not p.get('abs') else V(p['hips'])
    put('Root', I); put('Hips', E(*p['hipsR'])); put('Spine', E(*p['spine'])); put('Chest', E(p['chest'][0]-p['breath'], *p['chest'][1:])); put('Neck', E(*p['neck'])); put('Head', E(*p['head']))
    if 'gaze' in p: put('Head',d=E(*p['gaze']))
    put('Jaw', E(p['jaw']))
    for sd, sg in SD:
        put('Lid'+sd, E(S.get('lid_open', 80)*p['lid'])); put('Ear'+sd, E(p['ear'], 0, 0)); put('Eye'+sd, I); put('Brow'+sd, E(p['brow']))
        # leg: pivot on the ball or heel, then solve hip and knee
        fx, fy, lift, pit, yaw = p['foot'+sd]; an, ball = H0['Foot'+sd], V((H0['Toes'+sd].x, H0['Toes'+sd].y, 0)); heel = V((an.x, S['foot']['heel'], 0)); piv = ball if pit > 0 else heel
        Df = E(0, sg*yaw) @ E(pit); tgt = piv+Df @ (an-piv)+V((sg*fx, -fy, lift))*K if not p.get('pegs') else V((sg*p['pegs'][0], *p['pegs'][1:]))+Df @ (an-ball)
        if 'step'+sd in p:   # recorded step: where the ball of the foot is, how high the foot is off the ground, which way the knee points
            (bx, by, up_), pit, way = p['step'+sd]; lift = up_; Df = E(0, sg*5) @ E(pit); tgt = V((sg*bx, by, up_-min(0, (Df @ (heel-ball)).z)))+Df @ (an-ball)
        solve(put, D, P, 'UpperLeg'+sd, 'LowerLeg'+sd, tgt, E(p.get('knee', 0)) @ V((sg*(.10+p.get('splay', 0)), -1, .15)) if 'step'+sd not in p else V((sg*way[0], *way[1:])), BACK, 'Foot'+sd); put('Foot'+sd, d=Df)
        put('Toes'+sd, E(0 if pit <= 0 else -pit*lerp(.92, .3, smooth((lift-.02)/.08)) if 'step'+sd in p else -pit*.92 if lift < .02 else -pit*.3))
        if 'trail' in p:
            leg = p['trail']+sg*1.5
            thigh, shin, out, turn = p.get('kick'+sd, (0, 0, 0, 0))   # extra pitch of both parts, and how far they open sideways
            put('UpperLeg'+sd,d=E(leg-5+thigh,sg*(3-out)))
            put('LowerLeg'+sd,d=E(leg+6+shin,-sg*(5+turn)))
            put('Foot'+sd,d=E(leg+64+shin,-sg*(5+turn)))
            put('Toes'+sd,E(18))
        th = D['UpperLeg'+sd] @ (H0['LowerLeg'+sd]-H0['UpperLeg'+sd]); a0 = H0['LowerLeg'+sd]-H0['UpperLeg'+sd]; hp = D['Hips'].inverted() @ th
        an_ = math.degrees(math.atan2(-hp.y, -hp.z)-math.atan2(-a0.y, -a0.z)); out = math.degrees(math.atan2(hp.x*sg, max(.15, -hp.z if an_ < 45 else abs(hp.y)))-math.atan2(a0.x*sg, -a0.z))
        put('CoatF'+sd, E(-max(-6, an_*(.72+.2*min(1, abs(an_)/70)))+p['coat'], 0, -sg*max(-5, min(30, out*.7))))
        put('CoatB'+sd, E(max(0, -an_)*.75+(10 if an_ > 55 else 0)+p['coat']*.8, 0, -sg*2))
        # arm
        # The shoulder blade goes along with the arm: it lifts once the arm is well up, and slides forward or back with the reach.
        lifted = reached = turned = 0
        for again in (False, True):
            if again:
                if isinstance(a, tuple) and a[0] == 'wing': break
                along = D['Chest'].inverted() @ D[UA] @ (H0[LA]-H0[UA]).normalized()
                up_ = smooth((math.degrees(math.acos(max(-1, min(1, -along.z))))-25)/130)
                lifted, turned = 21*up_, -34*up_*max(0, 1-abs(along.x)*.8); reached = (14 if along.y < 0 else 10)*-along.y
            put('Shoulder'+sd, E(turned, -sg*reached, -sg*(p['shrug']+lifted)))
            a = p['arm'+sd]; UA, LA, HA = 'UpperArm'+sd, 'LowerArm'+sd, 'Hand'+sd
            hd = (T0[HA]-H0[HA]).normalized(); wd = (H0['Index'+sd]-H0['Pinky'+sd]); wd = (wd-hd*wd.dot(hd)).normalized()
            if isinstance(a, dict):
                Dh = frame(V((sg*a['dir'][0], *a['dir'][1:])), V((sg*a['thumb'][0], *a['thumb'][1:]))) @ frame(hd, wd).inverted(); hold, wrap = fist(sd, a['bar'])
                solve(put, D, P, UA, LA, V((sg*a['at'][0], *a['at'][1:]))-Dh @ hold, V((sg*a['pole'][0], *a['pole'][1:])), FWD, HA)
            elif a[0] == 'on':   # wrist, fingers, thumb side and elbow held to one bone of the body, all given in the rest pose
                _, bone, at, way, thumb, pole = a; side = lambda v: V((sg*v[0], *v[1:]))
                solve(put, D, P, UA, LA, P[bone]+D[bone] @ (side(at)-H0[bone]), D[bone] @ side(pole), FWD, HA)
                Dh = (D[bone] @ frame(side(way), side(thumb)) if way else frame(D[LA] @ (H0[HA]-H0[LA]), D[bone] @ side(thumb))) @ frame(hd, wd).inverted()      # no way: the wrist stays straight
            elif a[0] == 'wing':
                _, rise, sweep, bend, wrist, tip, elbow_rise = a
                upper_plane = E(0,0,-sg*rise)
                lower_plane = E(0,0,-sg*(rise+elbow_rise))
                lateral = V((sg,0,0))
                u = upper_plane @ E(0,sg*(sweep+bend*.54)) @ lateral
                l = lower_plane @ E(0,sg*(sweep-bend*.46)) @ lateral
                aim(put,D,UA,LA,u,l,FWD,HA)
                # Match the feather chord to each section's own stroke plane.
                put(UA,d=Q(u,sg*pi/2) @ D[UA])
                put(LA,d=Q(l,sg*pi/2) @ D[LA])
                fold = lower_plane @ E(0,sg*wrist) @ lower_plane.inverted()
                Dh = fold @ Q(l,sg*math.radians(64 if size=='Male' else 54)) @ D[LA]
                hinge = (fold @ l).cross(lower_plane @ V((0,0,1))).normalized()
                Dh = Q(hinge,math.radians(tip)) @ Dh
            elif len(a) == 7:
                x, y, z, out, back, down, _ = a
                solve(put, D, P, UA, LA, V((sg*x, y, z)), V((sg*out, back, -down)), FWD, HA)
                Dh = frame(V((0, -1, -.055)), V((-sg, 0, 0))) @ frame(hd, wd).inverted()
            elif len(a) == 6:
                x, y, z, out, back, down = a
                scale = 2*((H0[LA]-H0[UA]).length+(H0[HA]-H0[LA]).length)
                solve(put, D, P, UA, LA, P['Neck']+V((sg*x, -y, z))*scale, V((sg*out, back, -down)), FWD, HA)
                Dh = D[LA]
                if p.get('palms'):
                    Dh = frame(V((0, -.68, .74)), V((0, .74, .68))) @ frame(hd, wd).inverted()
            elif a[0] == 'way':   # recorded arm: direction of the upper and the lower arm
                u, l = (V((sg*q[0], q[1], q[2])).normalized() for q in a[1:]); aim(put, D, UA, LA, u, l, FWD, HA); Dh = D[LA]
            else:
                sw, ab, el, tw = (math.radians(q) for q in a); f = lambda s_, b_: V((sg*sin(b_), -sin(s_)*cos(b_), -cos(s_)*cos(b_))); u, l = f(sw, ab), f(sw+el+.03, ab*.45)
                C = D['Chest'] if p.get('armspace', 1) else I; aim(put, D, UA, LA, C @ u, C @ l, FWD, HA); ax = D[LA] @ (H0[HA]-H0[LA]).normalized(); Dh = Q(ax, sg*tw) @ D[LA]
        ax0 = (H0[HA]-H0[LA]).normalized(); q = D[LA].inverted() @ Dh; pr = V((q.x, q.y, q.z)).dot(ax0); ang = 2*math.atan2(pr, q.w); ang = (ang+pi) % (2*pi)-pi
        put('LowerArmTwist'+sd, Q(ax0, ang*.55)); put(HA, d=Dh)
        nm = hd.cross(wd); nm = nm if nm.x*sg > 0 else -nm; cx = hd.cross(-nm); c = p['curl'+sd] if 'curl'+sd in p else p['curl']
        shut = 0 if isinstance(a, dict) else smooth((c-48)/36)      # how far the hand is closed to a fist
        for i, (n, k) in enumerate(FINGERS):
            for j in range(k):
                b = n+(str(j+1) if j else '')+sd
                if n == 'Thumb':
                    q = Q(hd, math.radians(sg*(p['thumb']*1.1 if not j else 0))) @ Q(cx, math.radians(c*.35+4)); put(b, q.slerp(thumb_over(sd, c, hd, wd, nm, cx)[j], shut) if shut else q)
                else: put(b, Q(cx, wrap[n][j] if isinstance(a, dict) else folded(c, i, j)))
    w, ph = p['tailw']
    for i in range(8):   # each bone lags the one before it, and the tip travels furthest
        k = (i+1.5)/8; put(f'Tail{i}', d=E(tail_curve(p['tail'], i)-tail_curve(TAIL_REST, i)+w*.3*k*sin(2*ph-i*.55), p['hipsR'][1]*.6+tail_curve(p['taz'], i)+w*1.6*k*sin(ph-i*.55)))
    for n in ORDER:
        if n not in L: put(n, I)
    basis = {n: RQ[n].inverted() @ L[n] @ RQ[n] for n in ORDER}
    return basis, RQ['Hips'].inverted() @ (P['Hips']-H0['Hips']), P, D
def folded(c, i, j):
    """The turn of joint j of finger i. The knuckles of a fist turn a full right angle."""
    return math.radians(c*(1+.05*(i-2))*((.85, 1.1, .75)[j]+(.13*smooth((c-48)/36) if not j else 0)))
OVER = {}
def thumb_over(sd, c, hd, wd, nm, cx):
    """Both thumb joints of a fist: the thumb lies across the folded index and middle finger."""
    if (sd, round(c)) in OVER: return OVER[sd, round(c)]
    half = {f[0]: f[5]*S['hand']['scale'] for f in S['hand']['fingers']}; at = V()
    for i, n, share in ((1, 'Index', .45), (2, 'Middle', .55)):
        p1, p2, p3 = (H0[n+q+sd] for q in ('', '2', '3')); a, b = folded(c, i, 0), folded(c, i, 1); k2 = p1+Q(cx, a) @ (p2-p1); k3 = k2+Q(cx, a+b) @ (p3-p2)
        out = (Q(cx, a+b) @ -nm); out = out if out.dot(nm) < 0 else -out; at += (k2.lerp(k3, .55)+out*(half[n]+half['Thumb'])*.92)*share
    root, joint, tip = H0['Thumb'+sd], H0['Thumb2'+sd], T0['Thumb2'+sd]; one, two = (joint-root).length, (tip-joint).length; d = at-root; far = min(d.length, (one+two)*.995); d.normalize(); at = root+d*far
    x = (one*one-two*two+far*far)/(2*far); pole = (wd-nm); pole = (pole-d*pole.dot(d)).normalized(); knee = root+d*x+pole*math.sqrt(max(0, one*one-x*x))
    q1 = (joint-root).rotation_difference(knee-root); q2 = (tip-joint).rotation_difference(at-knee); OVER[sd, round(c)] = q1, q1.inverted() @ q2; return OVER[sd, round(c)]
FISTS = {}
def fist(sd, bar):
    """The four fingers closed round a bar of this radius: the middle of the bar seen from the wrist, and the turn of every finger joint."""
    if (sd, bar) in FISTS: return FISTS[sd, bar]
    HA = 'Hand'+sd; hd = (T0[HA]-H0[HA]).normalized(); wd = H0['Index'+sd]-H0['Pinky'+sd]; wd = (wd-hd*wd.dot(hd)).normalized(); palm = hd.cross(wd)
    if palm.x*(1 if sd == 'L' else -1) > 0: palm = -palm
    flat = lambda v: V((v.dot(hd), v.dot(palm))); way = lambda t: V((cos(t), sin(t))); half = {f[0]: f[5]*S['hand']['scale'] for f in S['hand']['fingers']}; F = {}
    for n, _ in FINGERS[1:]:
        q = [H0[n+sd], H0[n+'2'+sd], H0[n+'3'+sd], T0[n+'3'+sd]]; seg = [flat(b-a) for a, b in zip(q, q[1:])]; F[n] = (flat(q[0]-H0[HA]), [v.length for v in seg], [math.atan2(v.y, v.x) for v in seg], bar+half[n]*.65)
    mid = lambda n, t: F[n][0]+way(t)*F[n][1][0]*.5+way(t+pi/2)*F[n][3]   # the bar touches the first joint in its middle
    c = sum((mid(n, math.radians(CLOSE)) for n in F), V((0, 0)))/4; wrap = {}
    for n, (k, l, rest, r) in F.items():
        t = min((math.radians(i) for i in range(0, 91)), key=lambda t: (mid(n, t)-c).length); want = [t]
        for i in (1, 2): want.append(want[-1]+math.atan(l[i-1]/2/r)+math.atan(l[i]/2/r))
        off = [w-q for w, q in zip(want, rest)]; wrap[n] = [off[0], off[1]-off[0], off[2]-off[1]]
    side = sum((H0[n+sd]-H0[HA] for n in F), V())/4; FISTS[sd, bar] = hd*c.x+palm*c.y+wd*side.dot(wd), wrap; return FISTS[sd, bar]
CLOSE = 40   # degrees the first finger joint bends over the bar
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
GAIT = json.loads((root/'scripts/hero/gait.json').read_text()); LEG = (H0['LowerLegL']-H0['UpperLegL']).length+(H0['FootL']-H0['LowerLegL']).length
def gait(name, N, tail, reach=1, lift=1, lean=0, swing=1, wide=.62, out=.14, crouch=0):
    """A step from mocap.py on this body. reach stretches the stride, lift the foot height, swing the arms. wide is the
    gap between the feet as part of standing, out keeps the arms off the coat, crouch lowers the hips in leg lengths."""
    g = GAIT[name]; n = len(g['tilt']); lean += g['lean']; fem = 1.45 if FEM else 1; back = sum(q[1] for q in g['ball'])/n
    def take(k, t): t = t % 1*n; i = int(t); return [a+(b-a)*(t-i) for a, b in zip(g[k][i % n], g[k][(i+1) % n])]
    def at(f):
        t = f/N; o = {}; h = take('hips', t); pel = take('pelvis', t); ch = take('chest', t)
        for sd, off in (('L', 0), ('R', .5)):
            b = take('ball', t+off); z = max(0, b[2]*LEG-.012)*lift; z += (S.get('step_up', 0)+.004)*smooth(z/.03); mean = H0['Toes'+sd].x*(1 if sd == 'L' else -1)*wide
            o['step'+sd] = ((mean+(b[0]-sum(q[0] for q in g['ball'])/n)*LEG*.5, (back+(b[1]-back)*reach)*LEG, z), take('tilt', t+off)[0], take('knee', t+off))
            u, l = take('upper', t+off), take('lower', t+off); mid = [sum(q[i] for q in g['upper'])/n for i in range(3)]; u = [mid[i]+(u[i]-mid[i])*swing for i in range(3)]
            o['arm'+sd] = ('way', (u[0]+out, u[1], u[2]), (l[0]+out*.4, l[1], l[2]))
        z = (h[2]-crouch)*LEG-(H0['UpperLegL'].z-H0['FootL'].z)
        o.update(abs=1, hips=(h[0]*LEG*fem, h[1]*LEG, z), hipsR=(lean*.35+pel[0], pel[1], pel[2]*fem), spine=(lean*.35+(ch[0]-pel[0])*.5, (ch[1]-pel[1])*.5, (ch[2]-pel[2]*fem)*.5), chest=(lean*.3+(ch[0]-pel[0])*.5, (ch[1]-pel[1])*.5, (ch[2]-pel[2]*fem)*.5),
                 neck=(-lean*.35-ch[0]*.4, -ch[1]*.4, -ch[2]*.4), head=(-lean*.4-ch[0]*.4, -ch[1]*.5, -ch[2]*.5), curl=18+lean*1.8, tail=tail, tailw=(11, 2*pi*t), coat=lean*.4)
        return o
    return at
SEAT = V((0, 0, .70)); hipz = H0['Hips'].z
def seated(clip, hand, thumb, extra):
    """hand: the way the fingers point. thumb: along the bar to the thumb side. All for the left hand."""
    at = driver_targets(clip) if clip in DRIVER else places(RIDES[clip]); c = at['Socket_Grip_L']; peg = tuple(at['Socket_Peg_L'])
    def at_(f):
        t = 2*pi*f/48; j = .0035*sin(t*2)-.0025*sin(t*4)
        arm = dict(at=tuple(c), dir=hand, thumb=thumb, bar=DRIVER[clip][2] if clip in DRIVER else BAR[clip], pole=extra.get('pole', (.75, .45, -.75)))
        o = dict(abs=1, hips=(0, extra.get('back', 0), SEAT.z-hipz+j), hipsR=(extra['lean'][0], 0, 0), spine=(extra['lean'][1]+.6*sin(t), 0, 0), chest=(extra['lean'][2], 0, .5*sin(t)), neck=(-sum(extra['lean'])*.45, 0, 0), head=(-sum(extra['lean'])*.5, 1.5*sin(t), 0),
                 pegs=peg, armL=arm, armR=arm, curl=74, thumb=extra.get('thumb', 26), breath=.8*sin(t), tail=extra['tail'], taz=extra['taz'], tailw=(extra.get('wag', 4), t), lid=blink(f, 30), splay=extra.get('splay', .25), shrug=0)
        return o
    return at_
bike = seated('drive_bike', (.30, -.83, -.47), (-.825, -.565, 0), dict(lean=(14, 12, 10) if not FEM else (17, 15, 12), tail=(14, 4, 10, 48), taz=(0, 0, 8, 16)))
auto = seated('drive_auto', (.22, -.85, -.47), (-.94, -.34, 0), dict(lean=(9, 10, 9) if not FEM else (13, 14, 11), tail=(4, 4, -56, 14), taz=(84, 98, 100, 66), wag=2, splay=.12, back=-.045 if size == 'Bear' else 0))
car = seated('drive_car', (0, -.8, -.6), (0, -.6, .8), dict(lean=(0, 5, 6) if FEM else (2, 1, 4) if size == 'Male' else (-2, 3, 5), tail=(20, 17, 8, 12), taz=(-84, -98, -100, -66), wag=2, splay=.10, back={'Bear': -.035, 'Male': -.02}.get(size, 0)))   # the tail lies over the next seat, not through the door
def idle(f):
    t = 2*pi*f/72; fem = 1 if FEM else 0
    return dict(hips=((.012+.012*fem)*sin(t), 0, -.012-.003*sin(2*t)), hipsR=(0, 0, (1.2+1.3*fem)*sin(t)), spine=(1, 0, -(.8+.9*fem)*sin(t)), chest=(0, 1.5*sin(t), -.5*sin(t)), breath=1.6*sin(2*t), head=(1.2*sin(2*t+.6), 5*sin(t+.5), 1.5*sin(t)),
                armL=(3+2*sin(2*t), 8, 17+2*sin(2*t), 0), armR=(3+2*sin(2*t+.4), 8, 17+2*sin(2*t+.4), 0), footL=(0, .0, 0, 0, 7), footR=(0, .0, 0, 0, 7), lid=blink(f, 20, 52, 57), ear=6*max(0, sin(3*t))**6, tail=(-34, -54, -24, 46+10*sin(2*t)), taz=(0, 3*sin(t), 7*sin(t-.6), 12*sin(t-1.2)), tailw=(8, t), curl=20)
def sit(f):
    t = 2*pi*f/48; arm = lambda sg: (24, 6, 62, 0)
    return dict(abs=1, hips=(0, 0, SEAT.z-hipz), hipsR=(-6, 0, 0), spine=(4, 0, 0), chest=(4, 1.5*sin(t), 0), head=(1, 10*sin(t), 0), pegs=(.17, -.50, .16), splay=.05, armL=arm(1), armR=arm(-1), curl=24, breath=1.2*sin(t), lid=blink(f, 12), tail=(4, 4, -56, 14), taz=(70, 94, 96, 66), tailw=(2, t))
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
PUNCH = [(0, {}), (6, rb(hips=(0, .03, -.06), hipsR=(4, -22, 0), spine=(4, -12, 0), chest=(4, -14, 0), head=(-4, 40, 0), neck=(0, 6, 0), armR=(-28, 12, 112, 0), armL=(56, 6, 84, 0), curl=88, thumb=34, footL=(.02, .13, 0, 0, 5), footR=(.03, -.13, 0, 14, 20), lid=.2)),
   (10, rb(hips=(0, -.07, -.06), hipsR=(8, 24, 0), spine=(6, 14, 0), chest=(6, 16, 0), head=(-8, -40, 0), neck=(-2, -8, 0), armR=(84, -10, 5, 40), armL=(58, 6, 72, 0), curl=92, thumb=34, footL=(.02, .13, 0, 0, 5), footR=(.03, -.13, 0, 34, 20), jaw=5, lid=.25)),
   (13, rb(hips=(0, -.06, -.06), hipsR=(8, 20, 0), spine=(6, 12, 0), chest=(6, 13, 0), head=(-8, -34, 0), neck=(-2, -6, 0), armR=(80, -9, 13, 34), armL=(56, 6, 70, 0), curl=92, thumb=34, footL=(.02, .13, 0, 0, 5), footR=(.03, -.13, 0, 30, 20), jaw=5, lid=.25)), (24, {})]
def mirror(q):
    """The same pose for the other side of the body."""
    turn = lambda k, v: (-v[0], *v[1:]) if k == 'hips' else (v[0], -v[1], -v[2]) if k in ('hipsR', 'spine', 'chest', 'neck', 'head') else tuple(-x for x in v) if k == 'taz' else v
    side = lambda k: k[:-1]+'RL'['LR'.index(k[-1])] if k[:-1] in ('foot', 'arm', 'curl') else k
    return {side(k): turn(k, v) for k, v in q.items()}
FIST = dict(curl=90, thumb=34)
# Lying poses. LOCK clips are moved up or down on every frame until the body touches the ground.
ON_BACK = dict(knee=-88, hips=(0, .45, -.78), hipsR=(-88, 0, 0), neck=(6, 0, 0), head=(4, 14, 0), armL=(8, 58, 24, 0), armR=(14, 40, 40, 0), footL=(.05, .52, 0, -72, 18), footR=(.08, .36, 0, -40, 16), curl=26, lid=.9, tail=(0, 12, 6, 0), taz=(70, 95, 105, 95), tailw=(0, 0))
ON_FRONT = dict(knee=88, hips=(0, -.22, -.78), hipsR=(88, 0, 0), neck=(-8, 10, 0), head=(-6, 34, 0), armL=(168, 66, 10, 0), armR=(172, 52, 14, 0), footL=(.05, -.74, 0, 78, 12), footR=(.07, -.67, 0, 78, 14), curl=26, lid=.9, tail=(-8, -14, -6, 0), taz=(0, 14, 26, 34), tailw=(0, 0))
def cower(f):
    t = 2*pi*f/24; j = sin(6*t)
    return dict(hips=(.004*j, .03, -.13), hipsR=(12, 0, .6*j), spine=(14, 0, 0), chest=(12, 1.2*j, 0), neck=(-8, 0, 0), head=(-10, 6*sin(t), .8*j), armL=(48+j, 4, 96, 20), armR=(56-j, 2, 88, 20), curl=52, shrug=12, ear=-26, jaw=5, brow=-6, lid=blink(f, 7), footL=(-.02, .04, 0, 0, -4), footR=(-.02, -.05, 0, 0, -4), tail=(-62, -74, -40, 20), tailw=(3, t), breath=2.5*sin(2*t))
def flee(f):
    t = 2*pi*f/14; o = gait('run', 14, (-2, -10, 4, 34), lean=8)(f)
    return {**o, 'armL': (104+14*sin(t), 28, 48+12*sin(t), 0), 'armR': (104-14*sin(t), 28, 48-12*sin(t), 0), 'curl': 8, 'jaw': 16, 'ear': -26, 'brow': 6, 'shrug': 8, 'head': (-12, 16*sin(t), 0)}
def surrender(f):
    t = 2*pi*f/48; return {**idle(f*1.5), 'armL': (158+1.5*sin(t), 34, 14, 0), 'armR': (158+1.5*sin(t+1), 34, 14, 0), 'shrug': 12, 'curl': 5, 'ear': -20, 'brow': 6, 'head': (4, 4*sin(t), 0), 'tail': (-60, -72, -36, 20)}
def guard(f):
    t = 2*pi*f/24; return dict(hips=(0, 0, -.075-.004*sin(t)), hipsR=(6, 14, 0), spine=(8, 0, 0), chest=(8, -6, 0), neck=(2, -4, 0), head=(4, -4, 0), armL=(56+sin(t), -4, 84, 25), armR=(48+sin(t), -6, 92, 25), **FIST, shrug=10, lid=.2, ear=-14, footL=(.03, .14, 0, 0, 5), footR=(.03, -.14, 0, 12, 22), breath=1.5*sin(t))
def flinch(**k):
    """Struck at once, held for a moment, then back to standing."""
    k = {**dict(lid=.8, ear=-22, jaw=9, curl=40, footL=(.03, .05, 0, 0, 8), footR=(.03, -.09, 0, 6, 12)), **k}; half = {n: lerp(REST.get(n, 0), v, .55) for n, v in k.items()}
    return keyed([(0, {}), (3, k), (6, {**k, 'lid': .5}), (10, half), (16, {})])
CLIPS = {
 'punch_2': (24, world_arms([(f, {**mirror(q), **({'armL': (100, -14, 34, 40)} if f in (10, 13) else {})}) for f, q in PUNCH]), 0),
 'kick': (28, world_arms([(0, {}), (6, rb(hips=(.06, .02, -.05), hipsR=(-2, -10, 0), spine=(8, -4, 0), chest=(8, 0, 0), head=(-6, 10, 0), armL=(50, 14, 80, 0), armR=(34, 22, 84, 0), **FIST, footL=(0, 0, 0, 0, 24), footR=(-.03, .20, .46, 14, 5))),
   (10, rb(hips=(.07, -.05, -.02), hipsR=(-20, -16, 0), spine=(4, -4, 0), chest=(10, 4, 0), head=(4, 14, 0), armL=(56, 20, 74, 0), armR=(-20, 30, 50, 0), **FIST, footL=(0, 0, 0, 0, 34), footR=(-.06, .74, .74, -28, 5), jaw=5, lid=.2, tail=(-10, -30, -10, 44))),
   (13, rb(hips=(.07, -.05, -.02), hipsR=(-19, -15, 0), spine=(4, -4, 0), chest=(10, 4, 0), head=(4, 14, 0), armL=(56, 20, 74, 0), armR=(-18, 30, 50, 0), **FIST, footL=(0, 0, 0, 0, 34), footR=(-.06, .72, .72, -28, 5), jaw=5, lid=.2, tail=(-10, -30, -10, 44))),
   (19, rb(hips=(.05, .0, -.04), hipsR=(0, -8, 0), spine=(6, 0, 0), chest=(6, 0, 0), armL=(46, 14, 70, 0), armR=(24, 18, 70, 0), curl=70, thumb=30, footL=(0, 0, 0, 0, 18), footR=(-.01, .18, .30, 10, 5))), (28, {})]), 0),
 'block': (24, guard, 1),
 'dodge': (14, keyed([(0, {}), (4, rb(hips=(0, .06, -.20), hipsR=(16, 10, 0), spine=(14, 6, 0), chest=(10, 4, 0), neck=(-12, -6, 0), head=(-14, -10, 0), armL=(46, 16, 84, 0), armR=(38, 18, 84, 0), curl=70, footL=(.05, .08, .03, 10, 8), footR=(.07, -.10, .05, 24, 14), lid=.2)),
   (9, rb(hips=(0, .02, -.17), hipsR=(12, 6, 0), spine=(11, 4, 0), chest=(8, 2, 0), neck=(-9, -4, 0), head=(-10, -6, 0), armL=(42, 14, 76, 0), armR=(34, 16, 76, 0), curl=70, footL=(.05, .10, 0, 0, 8), footR=(.07, -.12, 0, 14, 14))), (14, {})]), 0),
 'hit_front': (16, flinch(hips=(0, .06, -.05), hipsR=(-7, 6, 0), spine=(-11, 5, 0), chest=(-13, 7, 0), neck=(-8, 8, 0), head=(-15, 16, 6), armL=(34, 24, 44, 0), armR=(18, 30, 40, 0)), 0),
 'hit_back': (16, flinch(hips=(0, -.07, -.05), hipsR=(11, 0, 0), spine=(13, 0, 0), chest=(9, 0, 0), neck=(-12, 0, 0), head=(-22, 0, 0), armL=(-26, 26, 34, 0), armR=(-32, 26, 34, 0), footL=(.02, .16, 0, 0, 6), footR=(.03, -.05, 0, 22, 8)), 0),
 'hit_left': (16, flinch(hips=(-.06, .02, -.05), hipsR=(2, -8, -8), spine=(3, -8, -12), chest=(3, -9, -12), neck=(0, -10, -8), head=(4, -22, -14), armL=(20, 32, 50, 0), armR=(4, 40, 26, 0), footR=(.12, .0, 0, 0, 14)), 0),
 'hit_right': (16, flinch(**mirror(dict(hips=(-.06, .02, -.05), hipsR=(2, -8, -8), spine=(3, -8, -12), chest=(3, -9, -12), neck=(0, -10, -8), head=(4, -22, -14), armL=(20, 32, 50, 0), armR=(4, 40, 26, 0), footR=(.12, .0, 0, 0, 14)))), 0),
 'stumble': (24, keyed([(0, {}), (4, rb(hips=(0, -.08, -.08), hipsR=(18, 6, 0), spine=(14, 6, 4), chest=(10, 4, 4), neck=(-12, 0, 0), head=(-16, 0, 0), armL=(70, 40, 20, 0), armR=(-40, 46, 24, 0), curl=8, jaw=9, ear=-18, footL=(.03, .26, .0, -8, 8), footR=(.03, -.18, .0, 40, 8))),
   (9, rb(hips=(0, -.10, -.15), hipsR=(24, -8, 0), spine=(16, -8, -5), chest=(10, -6, -5), neck=(-14, 0, 0), head=(-18, 0, 0), armL=(-30, 54, 24, 0), armR=(78, 44, 22, 0), curl=8, jaw=9, ear=-18, footL=(.04, -.06, .0, 26, 8), footR=(.04, .22, .06, -6, 10))),
   (14, rb(hips=(0, -.04, -.13), hipsR=(16, 0, 0), spine=(12, 0, 2), chest=(8, 0, 2), neck=(-10, 0, 0), head=(-12, 0, 0), armL=(24, 40, 30, 0), armR=(10, 40, 30, 0), curl=14, ear=-10, footL=(.05, -.02, 0, 10, 10), footR=(.05, .12, 0, 0, 12))), (24, {})]), 0),
 'fall_back': (24, keyed([(0, {}), (4, rb(hips=(0, .10, -.05), hipsR=(-14, 4, 0), spine=(-10, 0, 0), chest=(-10, 0, 0), neck=(6, 0, 0), head=(-8, 0, 0), armL=(56, 34, 34, 0), armR=(44, 38, 30, 0), curl=10, jaw=14, ear=-22, lid=.4, footL=(.03, .06, 0, -14, 8), footR=(.04, -.14, 0, 16, 12))),
   (11, rb(knee=-46, hips=(0, .34, -.46), hipsR=(-48, 0, 0), spine=(6, 0, 0), chest=(8, 0, 0), neck=(12, 0, 0), head=(14, 0, 0), armL=(64, 40, 24, 0), armR=(54, 44, 24, 0), curl=10, jaw=14, ear=-22, lid=.5, footL=(.05, .40, .05, -34, 14), footR=(.07, .20, .02, -20, 14), tail=(0, 0, 0, 0), taz=(40, 70, 80, 70), tailw=(0, 0))),
   (16, {**ON_BACK, 'neck': (12, 0, 0), 'head': (12, 4, 0), 'footL': (.05, .54, .10, -66, 18), 'footR': (.08, .44, .16, -50, 16), 'jaw': 10}), (20, {**ON_BACK, 'jaw': 6}), (24, ON_BACK)]), 0),
 'get_up': (36, keyed([(0, ON_BACK), (10, rb(knee=-50, hips=(0, .42, -.76), hipsR=(-40, 0, 0), spine=(20, 0, 0), chest=(18, 0, 0), neck=(4, 0, 0), head=(2, 0, 0), armL=(-28, 26, 10, 0), armR=(10, 24, 50, 0), curl=12, lid=.3, footL=(.05, .26, 0, -12, 14), footR=(.07, .10, 0, 0, 14), tail=(0, 0, 0, 0), taz=(60, 85, 95, 85), tailw=(0, 0))),
   (19, rb(knee=-8, hips=(0, .16, -.52), hipsR=(26, 0, 0), spine=(18, 0, 0), chest=(12, 0, 0), neck=(-14, 0, 0), head=(-16, 0, 0), armL=(34, 14, 24, 0), armR=(44, 12, 34, 0), curl=20, footL=(.05, .12, 0, 0, 12), footR=(.06, -.04, 0, 16, 14), tail=(4, 0, 6, 30), taz=(20, 26, 28, 24))),
   (27, rb(hips=(0, .05, -.20), hipsR=(20, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), neck=(-12, 0, 0), head=(-12, 0, 0), armL=(20, 10, 34, 0), armR=(24, 10, 40, 0), footL=(.02, .07, 0, 0, 8), footR=(.03, -.05, 0, 8, 10))), (36, {})]), 0),
 'fall_front': (24, keyed([(0, {}), (4, rb(hips=(0, -.10, -.06), hipsR=(16, 0, 0), spine=(12, 0, 0), chest=(6, 0, 0), neck=(-14, 0, 0), head=(-18, 0, 0), armL=(50, 30, 30, 0), armR=(58, 30, 30, 0), curl=8, jaw=14, ear=-22, footL=(.03, .14, 0, 0, 8), footR=(.03, -.16, 0, 40, 8))),
   (11, rb(knee=40, hips=(0, -.20, -.44), hipsR=(52, 0, 0), spine=(8, 0, 0), chest=(2, 0, 0), neck=(-20, 0, 0), head=(-20, 0, 0), armL=(118, 38, 22, 0), armR=(122, 34, 22, 0), curl=6, jaw=14, ear=-22, lid=.4, footL=(.05, -.32, 0, 60, 10), footR=(.06, -.36, .04, 66, 10), tail=(8, 4, 14, 30))),
   (16, {**ON_FRONT, 'neck': (-16, 4, 0), 'head': (-14, 10, 0), 'footL': (.05, -.72, .06, 78, 12), 'footR': (.07, -.62, .11, 86, 14), 'jaw': 10}), (20, {**ON_FRONT, 'jaw': 5}), (24, ON_FRONT)]), 0),
 'get_up_front': (36, keyed([(0, ON_FRONT), (11, rb(knee=50, hips=(0, .06, -.47), hipsR=(62, 0, 0), spine=(4, 0, 0), chest=(4, 0, 0), neck=(-18, 0, 0), head=(-18, 0, 0), armL=(98, 14, 12, 0), armR=(98, 14, 12, 0), curl=6, lid=.3, footL=(.02, -.46, 0, 76, 5), footR=(.02, -.46, 0, 76, 5), tail=(-10, -20, -10, 20))),
   (20, rb(knee=14, hips=(0, .02, -.36), hipsR=(26, 0, 0), spine=(14, 0, 0), chest=(8, 0, 0), neck=(-14, 0, 0), head=(-14, 0, 0), armL=(44, 10, 30, 0), armR=(20, 14, 24, 0), curl=24, footL=(.03, .24, 0, 0, 6), footR=(.02, -.34, 0, 60, 5))),
   (28, rb(hips=(0, .0, -.13), hipsR=(16, 0, 0), spine=(10, 0, 0), chest=(6, 0, 0), neck=(-10, 0, 0), head=(-10, 0, 0), armL=(18, 10, 32, 0), armR=(10, 10, 26, 0), footL=(.02, .12, 0, 0, 6), footR=(.02, -.10, 0, 24, 6))), (36, {})]), 0),
 'scared': (24, cower, 1), 'run_scared': (14, flee, 1), 'hands_up': (48, surrender, 1),
 'idle': (72, idle, 1), 'walk': (24, gait('walk', 24, (-24, -40, -14, 38), crouch=-.018), 1),
 'run': (17, gait('run', 17, (-6, -18, -2, 30), lift=1.05, lean=4, swing=1.35), 1), 'sprint': (14, gait('run', 14, (-4, -16, 8, 42), reach=1.14, lift=1.3, lean=13, swing=1.6), 1),
 'jump_start': (10, keyed([(0, {}), (6, cr), (10, launch)]), 0), 'jump_air': (16, keyed([(0, launch), (7, fly), (16, {**fly, 'footL': (0, .10, .10, 8, 5), 'footR': (0, -.04, .08, 14, 5), 'armL': (24, 44, 30, 0), 'armR': (24, 44, 30, 0)})]), 0),
 'jump_land': (10, keyed([(0, {**fly, 'hips': (0, 0, -.02), 'footL': (0, .06, .0, 8, 5), 'footR': (0, -.02, .0, 8, 5), 'armL': (24, 44, 30, 0), 'armR': (24, 44, 30, 0)}), (4, {**cr, 'armL': (12, 30, 34, 0), 'armR': (12, 30, 34, 0)}), (10, {})]), 0),
 'drive_bike': (48, bike, 1), 'drive_auto': (48, auto, 1), 'drive_car': (48, car, 1), 'enter_exit': (40, enter, 0), 'sit_passenger': (48, sit, 1),
 'emote_roar': (48, keyed([(0, {}), (10, rb(hips=(0, .02, -.05), hipsR=(10, 0, 0), spine=(10, 0, 0), chest=(12, 0, 0), head=(12, 0, 0), armL=(20, 20, 70, 0), armR=(20, 20, 70, 0), curl=60, lid=.5, tail=(-20, -44, -20, 40))),
   (17, rb(hips=(0, -.03, -.03), hipsR=(-6, 0, 0), spine=(-9, 0, 0), chest=(-12, 0, 0), neck=(4, 0, 0), head=(-6, 0, 0), jaw=27, armL=(38, 62, 72, 0), armR=(38, 62, 72, 0), curl=38, brow=8, ear=-24, lid=.25, tail=(-8, 14, 48, 70), taz=(0, -10, -18, -26), shrug=8, footL=(.04, 0, 0, 0, 12), footR=(.04, 0, 0, 0, 12))),
   (34, rb(hips=(0, -.03, -.035), hipsR=(-6, 0, 0), spine=(-8, 0, 0), chest=(-11, 0, 0), neck=(4, 6, 0), head=(-4, 8, 0), jaw=24, armL=(40, 66, 76, 0), armR=(40, 66, 76, 0), curl=44, brow=8, ear=-24, lid=.3, tail=(-8, 14, 48, 70), taz=(0, 10, 18, 26), shrug=8, footL=(.04, 0, 0, 0, 12), footR=(.04, 0, 0, 0, 12))), (48, {})]), 0),
 'emote_wave': (48, lambda f: {**idle(f*1.5), 'lid': blink(f, 30), 'jaw': 6*smooth(f/10)*smooth((48-f)/10), 'head': (0, -6*smooth(f/10)*smooth((48-f)/10), -5*smooth(f/10)*smooth((48-f)/10)), 'curlR': lerp(20, 3, smooth(f/10)*smooth((48-f)/10)),
   'armR': lerp((3, 8, 17, 0), (150, 34, 26+20*sin(f*.9), -70), smooth(f/11)*smooth((48-f)/11)), 'shrug': 5*smooth(f/11)*smooth((48-f)/11)}, 0),
 'talk': (72, lambda f: {**idle(f), 'jaw': 9*abs(sin(f*.62))*(.45+.55*sin(f*.21)**2)*smooth(f/5)*smooth((72-f)/5), 'head': (3*sin(f*.35), 7*sin(2*pi*f/72), 2*sin(4*pi*f/72)), 'armR': lerp((3, 8, 17, 0), (26, 16, 74+9*sin(f*.35), -48), smooth(f/12)*smooth((72-f)/12)), 'armL': lerp((3, 8, 17, 0), (16, 12, 58+7*sin(f*.35+1.7), -40), smooth((f-22)/12)*smooth((72-f)/12)), 'curl': 20, 'curlR': 20-10*smooth(f/12)*smooth((72-f)/12)}, 1),
 'punch': (24, world_arms(PUNCH), 0),
 'pickup': (36, keyed([(0, {}), (15, rb(hips=(0, .10, -.33), hipsR=(34, 0, 0), spine=(22, 0, 0), chest=(16, -8, 0), neck=(-8, 0, 0), head=(-6, 0, 0), armR=(38, 4, 16, 0), armL=(24, 14, 60, 0), curlR=8, footL=(.02, .10, 0, 0, 8), footR=(.02, -.10, 0, 32, 5), tail=(14, -8, -16, 40), curl=20)),
   (19, rb(hips=(0, .10, -.34), hipsR=(34, 0, 0), spine=(22, 0, 0), chest=(17, -8, 0), neck=(-8, 0, 0), head=(-6, 0, 0), armR=(38, 4, 16, 0), armL=(24, 14, 60, 0), curlR=72, footL=(.02, .10, 0, 0, 8), footR=(.02, -.10, 0, 32, 5), tail=(14, -8, -16, 40), curl=20)),
   (29, rb(hipsR=(2, 0, 0), armR=(24, 6, 84, 0), curlR=72, head=(10, -8, 0), curl=20)), (36, {})]), 0)}

# Wrist targets relative to the base of the neck, in half-metre arm lengths.
# Last three numbers pull the elbow out, back and down.
LEFT = (.155, .31, .012, .6, .1, 1)
RIGHT = (.16, .25, .03, .7, .1, 1)
def stance(x=0, y=0, z=-.09, hip=-10, turn=-14, lean=10, roll=0, left=LEFT, right=RIGHT, heel=9, pivot=20, **extra):
    # Bring the off hand in towards the cheek as its shoulder rotates back.
    if left == LEFT: left = (.155, .31-.135*smooth((turn+14)/55), .012, .6, .1, 1)
    if right == RIGHT: right = (.16, .25-.076*smooth((-turn-14)/42), .03, .7, .1, 1)
    p = dict(hips=(x, y, z), hipsR=(4, hip, 0), spine=((lean-4)*.4, (turn-hip)*.4, roll*.4),
             chest=((lean-4)*.6, (turn-hip)*.6, roll*.6), neck=(2, -turn*.45, 0), head=(13-lean, -turn*.55, -roll*.6),
             footL=(0, .14, 0, 0, 5), footR=(0, -.14, 0, heel, pivot), armL=left, armR=right, shrug=6, ear=-10, **FIST)
    return {**p, **extra}

def shuffle(dx=0, dy=0):
    def at(f):
        t = 2*pi*f/(10 if dx or dy else 32); w = sin(t)
        p = stance(-.034*w*(dx+dy or -1), .024*w*(dx+dy or -1), (-.132 if dx or dy else -.089)+.015*sin(2*t-.6), -10+3*w, -14-3*w, 10+2*sin(2*t-1), 2*w,
                   ear=-10+3*sin(2*t-1.5), tailw=(6, t-.7))
        if not (dx or dy):
            p.update(footL=(0, .14, 0, 4+4*w, 5), footR=(0, -.14, 0, 11-5*w, 20), lid=blink(f, 22))
            return p
        # During support the foot travels exactly opposite the root velocity.
        # The foot nearest the destination swings first. Widen the base along that axis.
        for sd, sg in SD:
            u = (f/5 + (0 if sg == dx+dy else 1)) % 2
            d = .338*(2*smooth(u)-.5-u); lift = .065*sin(pi*min(1, u))**2
            p['foot'+sd] = ((.225-H0["FootL"].x/K)*abs(dx)+sg*dx*d, sg*(.14+.076*abs(dy))+dy*d, lift, 0 if sg == 1 else 10, 5 if sg == 1 else 20)
        return p
    return at

def bout(n, *beats):
    keys = [(0, stance()), *beats, (n, stance())]; sample = keyed(keys)
    def at(f):
        p = sample(f); lag = sample(max(0, f-2))
        p.update(ear=p['ear']+.5*(lag['head'][0]-p['head'][0]), tailw=(5, 2*pi*f/n))
        return p
    return n, at, 0

def recoil(f):
    k = smooth(f/2)*(1-smooth((f-2)/10)); p = guard(0)
    return {**p, 'hips': (0, .045*k, -.075-.035*k), 'spine': (8-9*k, 5*k, 0),
            'head': (4-8*k, -4, 0), 'shrug': 10+5*k, 'lid': .2+.8*k, 'ear': -14-8*k}

def street(n, *beats):
    action = keyed([(0, {}), *beats, (n, {})])
    def at(f):
        t = 2*pi*f/n; p = action(f); x, y, z = p.get('hips', (0, 0, 0))
        return dict(p, hips=(x, y, z-.035), breath=1.2*sin(2*t), tailw=(7, t), ear=5*sin(2*t-.8),
                    lid=max(p.get('lid', 0), blink(f, 6, n-8)))
    return n, at, 0

def bench(f, height=.525):
    p = sit(f); t = 2*pi*f/48
    return dict(p, hips=(0, 0, height-hipz), pegs=(.18, -.53*K, 0), head=(3+3*sin(2*t), 21*sin(t), 3*cos(t)),
                armL=(34, 4, 24, 0), armR=(31, 9, 34, 0))

def broom(f):
    t = 2*pi*f/36; w = sin(t); x = .064*w; y = (-.37 if FEM else -.41)+.045*cos(t)
    p = dict(hips=(x, 0, -.067+.017*cos(t)), spine=(12, 7*w, 3*w), chest=(6, 8*w, 0), head=(9, 9*cos(t), 0),
             footL=(0, .12, 0, 0, 8), footR=(0, -.1, 0, 0, 14), tailw=(7, t-.6), ear=4*cos(t-.8), lid=blink(f, 23))
    # Two grips on a common shaft, tilted towards the ground ahead of the lead foot.
    axis = V((-.49-.18*w, .46, 1)).normalized()
    for sd, sg in SD:
        at = V((x+.095*w, y, hipz+.22)) + axis*(-sg*.14)
        p['arm'+sd] = dict(at=(sg*at.x, at.y, at.z), dir=(0, -1, .25), thumb=(sg*axis.x, axis.y, axis.z), bar=.014, pole=(1, .35, -.8))
    return p

def hawk(f):
    t = 2*pi*f/60; w = sin(t); offer = (1-cos(t))*.5
    return dict(hips=(.065*w, 0, -.045), spine=(4*offer, -9*w, 0), chest=(2, -12*w, -4*w), head=(-8+10*offer, 34*w, 4*w),
                armL=(27+51*offer, 15+26*offer, 58-36*offer, 76), armR=(41-13*offer, 9, 114-63*offer, 20),
                jaw=4+18*max(0, sin(3*t)), curl=9, lid=blink(f, 41), ear=6*sin(2*t-.6), tailw=(8, t))

def applause(f):
    t = 2*pi*f/48; a = max(0, cos(4*t))**2; gap = .023+.15*(1-a)
    palm = (gap, .35, -.09+.024*sin(t), 1, .25, 1)
    return dict(hips=(.04*sin(t), 0, -.036), chest=(3*a, 0, 2*sin(t)), armL=palm, armR=palm, palms=True,
                head=(-5+3*sin(4*t-.8), 9*sin(t), 0), curl=3, jaw=9, tailw=(6,t), lid=blink(f, 17))

CLIPS.update({
 'fight_idle': (32, shuffle(), 1),
 'fight_forward': (10, shuffle(dy=1), 1), 'fight_back': (10, shuffle(dy=-1), 1),
 'fight_left': (10, shuffle(dx=1), 1), 'fight_right': (10, shuffle(dx=-1), 1),
 'hook': bout(24, (4, stance(.055, -.04, -.13, 7, 12, 14, 5, (.32,.24,-.04,1,.4,.6))),
    (7, stance(.02, -.05, -.105, -22, -12, 12, 3, (.37,.41,.01,1,0,.18), heel=17, pivot=31)),
    (9, stance(-.02, -.04, -.082, -31, -48, 9, -4, (.055,.48,.045,1,-.2,.09), heel=22, pivot=39)),
    (12, stance(-.048, 0, -.099, -29, -57, 12, -6, (-.115,.397,.018,1,-.5,.25), heel=18, pivot=37)),
    (17, stance(-.03, .015, -.11, -16, -24, left=(.105,.29,-.045,1,.1,1)))),
 'uppercut': bout(28, (5, stance(-.07,.04,-.205,-23,-32,21,-8,right=(.24,.21,-.24,1,.6,1))),
    (8, stance(-.015,0,-.14,14,1,13,-6,right=(.18,.35,-.17,.65,.5,1),heel=24,pivot=7)),
    (10, stance(.048,-.045,-.064,22,36,5,4,right=(.075,.39,.09,.3,.35,1),heel=30,pivot=3)),
    (13, stance(.05,-.035,-.069,20,40,2,6,right=(.09,.32,.195,.48,.3,1),heel=28,pivot=4)),
    (19, stance(.025,0,-.095,0,8,right=(.2,.25,.008,1,.1,1)))),
 'heavy': bout(34, (6, stance(-.042,.038,-.14,-20,-32,16,-7,right=(.33,.1,-.13,1,.6,1))),
    (11, stance(-.08,.064,-.165,-29,-51,9,-12,right=(.43,-.055,.14,1,.7,.35))),
    (14, stance(.012,-.012,-.093,16,-3,13,-6,right=(.32,.24,.255,1,.45,.12),heel=25,pivot=6)),
    (16, stance(.065,-.07,-.1,28,43,24,9,right=(.06,.593,.02,1,.4,-.33),heel=34,pivot=1)),
    (20, stance(.085,-.075,-.16,26,54,34,14,right=(-.135,.394,-.245,1,.4,.25),heel=31,pivot=3)),
    (26, stance(.045,-.035,-.135,8,12,19,5,right=(.18,.22,-.145,1,.8,1),heel=18))),
 'hit_heavy': bout(26, (2, stance(0,.025,-.094,-7,9,-6,5,head=(-27,21,-8),lid=1)),
    (5, stance(.025,.11,-.12,5,24,-22,12,(.47,.15,.09,1,.45,.6),(.42,.28,-.12,1,.4,1),footR=(0,-.26,.091,15,20),curl=24,head=(-16,14,-7))),
    (9, stance(-.045,.18,-.185,8,18,-9,7,(.44,.23,-.19,1,.2,1),(.48,.09,-.24,1,.2,1),footR=(0,-.36,0,0,20),curl=15)),
    (15, stance(-.05,.13,-.175,-4,-7,24,-7,footR=(0,-.36,0,0,20),head=(8,-8,4))),
    (21, stance(.045,.018,-.103,footR=(0,-.228,.067,15,20)))),
 'block_hit': (12, recoil, 0),
 'parry': bout(14, (3, stance(left=(.052,.32,.02,.6,.25,1))), (6, stance(-.03,.005,-.115,-1,16,12,-4,(.374,.37,.09,.7,.4,1))),
    (8, stance(-.025,0,-.11,3,21,left=(.44,.26,.045,1,.15,1)))),
 'look_around': street(72, (10, rb(head=(1,42,4))), (22, rb(chest=(2,21,0),head=(-7,45,3),hips=(.054,0,0))),
    (37, rb(head=(6,-24,0))), (49, rb(chest=(1,-19,0),head=(-6,-49,-5),hips=(-.06,0,0))), (59, rb(head=(3,-39,0)))),
 'laugh': street(48, *[(f, rb(hips=(.04,0,-.03*a),spine=(17*a-6,6,3),head=(12*a-14,-8,4),jaw=28-17*a,lid=.5+.4*a,
    armL=(24,-9,88,30),armR=(13,9,31+16*a,0),shrug=8*a)) for f,a in [(8,0),(12,1),(17,.1),(21,1),(26,.2),(31,.9),(37,.25)]]),
 'angry': street(48, *[(f, rb(hips=(.045,-.025,-.025),chest=(9,15,0),head=(3,-15,-5),jaw=9+15*a,
    armR=(42+32*a,11,115-38*a,15),armL=(-12,19,38,0),curl=82,thumb=32)) for f,a in [(8,0),(13,1),(18,0),(23,1),(28,0),(34,1),(39,.3)]]),
 'phone': (72, lambda f: dict(idle(f), armR=(.174,.064,.068,1,-.23,1),curlR=22,head=(3+4*sin(pi*f/12),3,-7),jaw=5+5*sin(pi*f/4)), 1),
 'wait': street(96, (17, rb(hips=(.094,0,-.02),head=(-6,-25,0))), (35, rb(hips=(-.081,0,-.02),head=(1,9,0))),
    (47, rb(hips=(-.083,0,-.022),armL=(52,-18,79,85),head=(29,16,5),neck=(12,0,0))),
    (64, rb(hips=(-.065,0,-.016),armL=(54,-18,80,85),head=(31,14,2),neck=(12,0,0))), (80, rb(hips=(.06,0,-.012),head=(-8,24,0)))),
 'stretch': street(72, (12, rb(spine=(15,0,0),armL=(21,22,53,0),armR=(17,17,55,0))),
    (25, rb(armL=(134,42,36,0),armR=(122,48,38,0),shrug=14,head=(-14,0,0))),
    (37, rb(spine=(-7,3,13),armL=(163,14,16,0),armR=(159,9,14,0),shrug=18,head=(-18,12,0))),
    (50, rb(spine=(-6,0,-12),armL=(158,12,15,0),armR=(167,16,16,0),shrug=16,head=(-10,-8,0))),
    (61, rb(armL=(105,65,31,0),armR=(96,62,36,0),shrug=7))),
 'clap': (48, applause, 1), 'sit_bench': (48, bench, 1), 'sweep': (36, broom, 1), 'sell': (60, hawk, 1)})

# Parkour coordinates are metres. Feet specify the ball, with positive y behind.
def move(hip, tilt, left, right, **kw):
    p = dict(curl=0, thumb=0, abs=1, hips=(hip[0], hip[1], hip[2]-hipz), hipsR=tilt, tail=(-5, 3, 18, 43))
    for sd, foot in zip('LR', (left, right)):
        x, y, z, angle = foot
        p['step'+sd] = ((x, y, z), angle, (.22, -1, .32))
    return dict(p, **kw)

def palm(x, y, z, back=.8):
    return (x, y, z+(.054 if size == 'Bear' else .048), .72, back, -1, 0)

def transition(a, b, t):
    return ('mix', a, b, smooth(t))

run_pose = CLIPS['run'][1]
def vault(f):
    # At 3 m/s the ledge passes the root by 125 mm per frame.
    y = (f-8)*.125
    k = keyed([
        (2, rb(body=(0,0,.77), rot=(23,0,6), l=(.16,-.24,0,0), r=(.18,.26,.11,45))),
        (5, rb(body=(0,0,1.03), rot=(27,5,40), l=(.11,.34,.38,53), r=(.55,-.04,1.04,25))),
        (7, rb(body=(0,0,1.35), rot=(18,9,65), l=(-.34,.32,1.095,46), r=(.67,-.28,1.19,12))),
        (9, rb(body=(0,0,1.33), rot=(4,-9,70), l=(-.42,.09,1.13,28), r=(.61,-.45,1.12,5))),
        (11, rb(body=(0,0,1.04), rot=(7,-12,38), l=(-.19,-.12,.84,40), r=(.35,-.45,.44,8))),
        (14, rb(body=(0,0,.76), rot=(23,-9,4), l=(.15,.28,.19,49), r=(.14,-.22,0,0)))])(max(2,min(14,f)))
    m = move(k['body'], k['rot'], k['l'], k['r'], neck=(-6,0,-16), head=(-9,0,-20),
             armR=(56+4*f,42,23,0), armL=(44,30,38,0), tailw=(8,.35*f))
    # A narrow rail supports the palm before the fingertips of larger hands.
    support = 1 - {'Bear': .010, 'Stag': .007}.get(size, 0)
    brace = dict(m, armL=palm(.56, max(-.25, min(.17, y))+.055, support+.18*max(0, 6-f, f-9)))
    if f<2: return transition(run_pose(f), m, f/2)
    if f>14: return transition(m, run_pose(f-16), (f-14)/2)
    if f<=3 or f>=12: return m
    if f<6: return transition(m, brace, (f-3)/3)
    if f>9: return transition(brace, m, (f-9)/3)
    return brace

def climb(high):
    n = 30 if high else 18
    # The lip is 46 cm behind the final stance. Both wrists stay over the top.
    def at(f):
        t = f if high else f+12
        keys = [(0, (.61,-.71*K,1), (.64,-1.41), (.64,-1.48)), (5,(.66,-.63*K,8),(.65,-1.21),(.65,-1.36)),
                (10,(.74,-.46,20),(.65,-.94),(.65,-1.18)), (12,(.74,-.31,27),(.65,-.82),(.65,-1.18)),
                (15,(.79,-.06,41),(.65,-.42),(.62,-.86)), (18,(.73,.18,62),(.61,.085),(.65,-.55)),
                (21,(.46,.32,74),(.20,.09),(.65,-.30)), (23,(.28,.43,79),(.08,0),(.61,.095)),
                (26,(.10,.61,48),(.08,0),(-.09,.13)), (30,(0,hipz-.052,0),(.08,0),(-.09,0))]
        k = keyed([(a, rb(body=b, l=l, r=r)) for a,b,l,r in keys])(t)
        y,z,pitch = k['body']; reach = smooth((t-14)/6)*(1-smooth((t-21)/5))
        m = move((.075*reach,y,z), (pitch,-8*reach,0), (.16+.18*reach,*k['l'], 42*(1-smooth((t-18)/5))),
                 (.16,*k['r'], 48*(1-smooth((t-23)/4))), head=(-pitch*.32,6*reach,0), neck=(-pitch*.24,0,0),
                 armL=(12,13,23,0), armR=(-8,14,18,0), tailw=(6,t*.21), ear=-10*reach)
        hands = dict(m, armL=palm(.255,.39,.08*smooth((t-18)/2)), armR=palm(.255,.39,.08*smooth((t-18)/2)))
        return hands if t<=18 else m if t>=23 else transition(hands, m, (t-18)/5)
    return n, at, 0

def leap(f):
    t = pi*f/10
    return dict(fly, hips=(0,0,-.05+.012*sin(t)), hipsR=(15,8,3), chest=(4,-18,2),
                footL=(.02,.41,.49+.04*sin(t),18,6), footR=(.04,-.41,.31-.04*sin(t),56,11),
                armL=(-34+6*sin(t),48,26,0), armR=(82,33+6*cos(t),45,0), head=(-14,12,0), tailw=(8,t))
def jump_run(f):
    take = dict(cr, footL=(0,.28,.23,22,6), footR=(0,-.22,0,14,10), armR=(62,16,54,0))
    return transition(run_pose(f),take,f/4) if f<4 else transition(take,leap(0),(f-4)/6)

def hard(f):
    load = smooth(f/5)*(1-smooth((f-7)/11))
    m = move((-.04*load,0,hipz-.04-load*(hipz-.44)), (76*load,8*load,-16*load),
             (.20,-.34,0,0),(.21,-.27,0,0),spine=(17*load,0,0),head=(-23*load,0,0),
             armL=(-46*load,14+24*load,16,0),armR=(48*load,13,32,0),ear=-20*load,tailw=(8,f*.31))
    if f<=1 or f>=12: return m
    return transition(m,dict(m,armR=palm(.26,-.54,.36*(1-load)**.5)),smooth((f-1)/4)*(1-smooth((f-7)/5)))

def roll(f):
    # Rotate the tucked body about the pelvis, then ground its lowest vertex.
    tuck = dict(hips=(0,0,-.46), spine=(36,12,8), chest=(31,12,7), neck=(24,0,0), head=(26,-17,0),
                footL=(.01,.36,.17,48,8),footR=(.03,.19,.1,55,12),armL=(64,-8,99,0),armR=(52,9,80,0),
                tail=(12,16,23,43),taz=(84,93,97,99),ear=-26)
    if f<4: return transition(cr,tuck,f/4)
    if f>17: return transition(tuck,run_pose(f-22),(f-17)/5)
    u = (f-4)/13
    return dict(tuck,spin=(360*smooth(u),0,31*sin(2*pi*u)),tailw=(3,2*pi*u))

def slide(f):
    t = pi*f/10
    return move((.04,0,.26),(-47,8,-36) if size == 'Bear' else (-53,8,-47),(.18,-.79,.015,-24),(.24,-.48,.04,0),
                spine=(12+3*sin(t),0,0),head=(17,-12,9),armR=palm(.42,.38,0,-.3),
                armL=(64+5*sin(t),31,32,0),tail=(8,14,6,37),taz=(70,84,90,97),tailw=(3,t))
def rise(f):
    return transition(slide(0),cr,f/5) if f<5 else transition(cr,run_pose(f-10),(f-5)/5)

walk_beam = gait('walk',32,(-16,-26,7,36),reach=.69,wide=.16,crouch=.03)
def balance(f):
    t = pi*f/16; p = walk_beam(f)
    return dict(p, armL=(12,73+10*sin(t),16,0), armR=(-4,76-9*sin(t),17,0),
                head=(14,4*sin(t),-6*sin(t)),tailw=(9,t-.7))

def stunt(kind):
    def at(f):
        t = pi*f/10; w = sin(t); p = bike(0)
        if kind == 'cheer':
            return dict(p, armL=(146+10*w,23,22+9*w,0), head=(-32,12,4), jaw=17, tailw=(4,t))
        del p['pegs']
        side = kind == 'side'
        p.update(hips=(.15 if side else 0,.045 if side else .18,.94+.024*w-hipz),
                 hipsR=(47 if side else 64,0,-12 if side else 0),spine=(13,0,0),chest=(5,0,0),
                 neck=(-24,0,0),head=(-24,0,0),tail=(19,32,18,34),tailw=(5,t))
        for sd,sg in SD:
            foot=(sg*(.74+.06*sg),.27+.21*sg,.74+.055*w,38,22) if side else (.21,.82,.94+.09*sg+.06*w,71,8)
            p['step'+sd]=(foot[:3],foot[3],(.23,-.25,-1))
        return p
    return at

CLIPS.update(vault=(16,vault,0), climb_up=climb(True), climb_low=climb(False), jump_run=(10,jump_run,0),
             leap_air=(20,leap,1), land_roll=(22,roll,0), land_hard=(18,hard,0), slide=(20,slide,1),
             slide_end=(10,rise,0), balance=(32,balance,1), bike_trick_up=(20,stunt('up'),1),
             bike_trick_side=(20,stunt('side'),1), bike_cheer=(20,stunt('cheer'),1))

# Short transitions use the same run phase as the in-place running loop.
def start_run(f):
    push = dict(cr, hips=(.04, .05, -.18), footR=(0,-.18,0,22,8), armR=(53,12,56,0))
    return transition(idle(0), push, f/4) if f < 4 else transition(push, run_pose(f-12), (f-4)/8)

def skid(f):
    brace = rb(hips=(-.04,.02,-.19), hipsR=(-19,14,0), spine=(8,-9,0), head=(13,-5,0),
               armL=(38,41,36,0), armR=(-24,34,29,0), footL=(0,.38,0,-14,9), footR=(0,-.14,0,21,17))
    return transition(run_pose(f), brace, f/5) if f<5 else transition(brace,idle(0),(f-5)/9)

def reverse(f):
    pivot = rb(hips=(.09,0,-.23),hipsR=(19,18,9),spine=(14,22,4),head=(-15,35,-6),
               footL=(0,.13,0,17,39),footR=(0,-.17,.13,35,28),armL=(-27,31,41,0),armR=(62,22,58,0))
    return transition(run_pose(f), pivot, f/6) if f<6 else transition(pivot,run_pose(f-12),(f-6)/6)

def carry(f):
    t = pi*f/24
    return dict(hips=(.012*sin(t),0,-.045),spine=(-4,0,0),chest=(2,0,0),head=(7+3*sin(t),11*sin(t),0),
                armL=(.219,.34,-.253,.9,.3,1),armR=(.219,.34,-.253,.9,.3,1),curl=29,tailw=(6,t),lid=blink(f,26))

def lift_box(f):
    low = move((0,.06,.45),(56,0,0),(.21,-.19,0,0),(.21,-.12,0,0),spine=(12,0,0),head=(-16,0,0),
               armL=palm(.219,-.51,.19),armR=palm(.219,-.51,.19))
    return transition(idle(0),low,f/13) if f<=13 else transition(low,carry(0),(f-15)/17)

def repair(f):
    t = pi*f/18; w = sin(t)
    return move((.05,0,.46),(19,6,0),(.19,-.49,0,0),(.21,.39,0,54),spine=(8+4*w,4*w,0),head=(13,-8,4),
                armL=(.15,.36,-.16,1,.3,1),armR=(.13+.046*cos(t),.36,-.16+.09*w,1,.3,1),curl=54,tailw=(5,t),lid=blink(f,24))

def work(kind):
    def at(f):
        t = pi*f/24; a = (1-cos(t))*.5; w = sin(t)
        if kind == 'dig':
            p = broom(f*.75)
            p.update(hips=(.05*w,0,-.06-.18*a),hipsR=(20*a,-8*w,0),spine=(8+13*a,0,0),head=(9,-7*w,0))
            for sd in 'LR':
                arm = p['arm'+sd]; x,y,z = arm['at']; arm['at'] = (x,y+.06-.10*a,z+.04-.12*a+.035*w)
            return p
        if kind == 'cast':
            return dict(hips=(.06*w,-.05*w,-.065-.045*a),hipsR=(8*w,16*w,0),chest=(7*w,19*w,4*w),
                        head=(-9*w,-29*w,0),armR=(68+76*a,16,26+50*a,12),armL=(29+32*w,20,45,0),
                        footL=(0,.15,0,0,6),footR=(0,-.14,0,14*a,19),curlR=72,tailw=(8,t))
        # Alternating bhangra shoulder pulses, heel lifts and raised hands.
        p = dict(hips=(.105*w,0,-.08+.047*cos(4*t)), hipsR=(0,10*w,5*w),chest=(-5,-20*w,-14*w),
                 head=(-7,14*w,8*w),jaw=13,shrug=9+8*sin(4*t),tailw=(11,t),ear=7*cos(4*t),curl=9)
        for sd, sg in SD:
            up = max(0,-sg*w)
            p['foot'+sd] = (.025,.125*up,.235*up**2,24*up,15)
            p['arm'+sd] = (108+sg*38*w,43+sg*16*cos(t),42+15*sin(4*t),sg*28*w)
        return p
    return 48, at, 1

camera = rb(hips=(.06,0,-.04),chest=(5,8,0),head=(2,-7,6),armL=(.094,.23,.07,1,.2,.7),armR=(.088,.23,.07,1,.2,1),curl=36)
CLIPS.update(run_start=(12,start_run,0),run_stop=(14,skid,0),turn_180=(12,reverse,0),
             carry_box=(48,carry,1),pick_up=(32,lift_box,0),put_down=(32,lambda f: lift_box(32-f),0),
             repair=(36,repair,1),dig=work('dig'),throw_fish=work('cast'),dance=work('dance'),
             take_photo=(48,lambda f: transition(idle(0),dict(camera,lid=blink(f,26)),min(f/15,(48-f)/13)),0),
             teach=street(60,(12,rb(chest=(2,34,0),head=(0,24,0),armL=(104,39,11,0),jaw=12)),
                          (31,rb(chest=(3,39,0),head=(4,-45,0),armL=(79,42,13,0),armR=(41,22,36,0),jaw=19)),
                          (46,rb(chest=(1,21,0),head=(0,28,0),armL=(97,37,16,0)))),
             salute=(36,lambda f: transition(idle(0),rb(armR=(.18,.135,.12,1,0,.24),head=(-4,7,0),curlR=1),min(f/8,(36-f)/9)),0))

# Flight runs in a separate AnimationLibrary for the two bird rigs.
# Length, torso pitch, stroke amplitude, sweep, pitch of the trailing legs.
STROKES = dict(flap=(9,77,31,4,77), climb=(8,63,34,3,64), hover=(6,39,24,2,41),
               glide=(32,77,0,4,77), dive=(24,102,0,49,95),
               bank_l=(24,77,0,8,77), bank_r=(24,77,0,8,77))

def air(f, mode):
    length,pitch,amp,sweep,trail = STROKES[mode]
    t = 2*pi*f/length
    bank = (mode=='bank_l')-(mode=='bank_r')
    roll = bank*(26+2*sin(t))
    if amp:
        # The power stroke is longer. Each section reverses a little after
        # the section inside it, then extends before the next power stroke.
        phase = t-.27*(1-cos(t))
        elbow_phase = phase-.44
        wrist_phase = phase-.76
        recovery = (.5-.5*sin(elbow_phase))**2
        wrist_recovery = (.5-.5*sin(wrist_phase))**2
        power = (.5+.5*sin(wrist_phase))**2
        depth = amp*(.86 if size=='Female' else 1)
        elevation = 6+depth*cos(phase)
        elbow_rise = -7+depth*.78*cos(elbow_phase)-depth*cos(phase)-13*recovery
        sweep -= 8*sin(phase)
        bend = 10+29*recovery
        wrist = 4+23*wrist_recovery
        tip = 9+10*power-30*wrist_recovery
        heave = -.024*cos(phase-.34)
        pitch += 1.8*cos(phase-.44)
    else:
        elevation = (5 if mode=='dive' else 17)+1.8*sin(t)
        elbow_rise = -10+1.4*sin(t-.45)
        bend = 12 if mode!='dive' else 16
        sweep += 2*sin(t-.4)
        wrist = 3
        tip = 10+2*sin(t-.78)
        heave = .006*sin(t)
        pitch += .45*cos(t)
    p = dict(hips=(0,0,heave),hipsR=(pitch,0,roll),neck=(-pitch*.54,0,0),
             gaze=(16 if mode=='dive' else 0,bank*23,bank*4),tail=(7,5,3,2) if mode!='dive' else (16,14,12,10),
             tailw=(1,t-.6),ear=-17,trail=trail,curl=2,thumb=0)
    for sd,sg in SD:
        inner = max(0,sg*bank)
        p['arm'+sd] = ('wing',elevation-sg*roll,sweep+5*inner,bend+10*inner,
                       wrist+8*inner,tip-6*inner,elbow_rise-5*inner)
    return p

def bird_stand():
    p = idle(0)
    p.update(tail=(-48,-51,-46,-25),tailw=(1,0),armL=(4,15,17,0),armR=(4,15,17,0))
    return p

def launch(f):
    # The controller starts vertical travel at toe-off on frame six.
    u = smooth(f/4)
    load = u-smooth((f-4)/2)
    tail_pitch = -34+27*load
    p = dict(hips=(0,-.05*load,-.03-.205*load),hipsR=(12*load,0,0),
             spine=(15*load,0,0),head=(-19*load,0,0),tail=tuple(tail_pitch+i for i in (0,-3,-2,19)),ear=-14)
    p['armL'] = p['armR'] = ('wing',-47+88*u,18-13*u,25-12*u,8*(1-u),8-23*sin(pi*u),-10-9*sin(pi*u))
    if f<4: return transition(bird_stand(),p,u)
    if f<=6: return p
    # Keep the first stroke long while the feet peel back.
    q = air((f-6)*.72,'climb')
    return transition(p,q,(f-6)/8)

def settle(f):
    reach = dict(hips=(0,0,.06),hipsR=(14,0,0),neck=(-8,0,0),head=(3,0,0),
                 footL=(.04,.26,.20,-16,8),footR=(.04,.18,.24,-12,9),tail=(-36,-39,-43,-46),
                 armL=('wing',32,-14,14,3,12,-9),armR=('wing',32,-14,14,3,12,-9))
    if f<7: return transition(air(0,'glide'),reach,f/7)
    load = smooth((f-11)/4)*(1-smooth((f-15)/7))
    tail_drop = 14-17*load+31*smooth((f-16)/5)
    p = dict(hips=(0,-.08*load,-.065-.18*load),hipsR=(20*load,0,0),spine=(12*load,0,0),
             head=(-20*load,0,0),tail=tuple(-tail_drop-i for i in (0,4,1,-17)),footL=(.04,.18,0,0,7),footR=(.04,.06,0,0,8))
    p['armL'] = p['armR'] = ('wing',16-26*load,-6+20*load,12+18*load,8,10-10*load,-9)
    if f<11: return transition(reach,p,(f-7)/4)
    return transition(p,bird_stand(),(f-16)/8) if f>16 else p

def fan(f):
    open_ = smooth(f/18)*(1-smooth((f-53)/19))
    turn = 23*sin(2*pi*f/72)*open_
    shake = 3*sin(2*pi*f/5)*open_
    p = dict(hips=(.035*sin(f*pi/18),0,-.065),hipsR=(3,turn,0),chest=(-7,turn*.42,0),
             head=(5,-turn*.7,3),armL=(8,39,21,0),armR=(4,37,24,0),
             tail=(-17+shake,-20+shake,-18,-18) if size=='Female' else (60+shake,75+shake,82,86),taz=(turn*.4,turn*.4,0,0),tailw=(1,f),lid=blink(f,22,48))
    return transition(bird_stand(),p,open_)

AIR = {'fly_'+mode:(row[0],lambda f,m=mode:air(f,m),1) for mode,row in STROKES.items()}
AIR.update(fly_takeoff=(14,launch,0),fly_land=(24,settle,0))
AIR['fan_show'] = (72,fan,0)

def ground_strike(closed):
    p = move((0,0,.44),(76,0,0),(.21,-.27,0,0),(.21,-.27,0,0),spine=(31 if size in ('SheBear','Doe','Stag') else 16,0,0),
             neck=(-18,0,0),head=(-22,0,0),tail=(15,24,18,40),ear=-21)
    if closed: p.update(FIST)
    elif size == 'Bear': p['curl'] = 11
    for sd,_ in SD:
        p['arm'+sd] = palm(.26,-.52 if size in ('SheBear','Doe','Stag') else -.62, pads[closed][sd])
    return p

def slam(f):
    high = rb(hips=(0,.04,-.08),hipsR=(-12,4,0),armL=(149,19,38,0),armR=(157,15,31,0),head=(9,-4,0),**FIST)
    if f<10: return transition(idle(0),high,f/10)
    if f<=16: return transition(high,ground_strike(True),(f-10)/6)
    return transition(ground_strike(True),idle(0),(f-18)/16)

def pounce(f):
    dive = move((0,0,.88),(68,0,0),(.17,.56,.51,56),(.19,.58,.45,63),
                armL=(161,19,13,0),armR=(158,16,14,0),neck=(-25,0,0),head=(-26,0,0),tailw=(8,.25*f))
    if f<4: return transition(idle(0),cr,f/4)
    if f<10: return transition(cr,dive,(f-4)/6)
    if f<=16: return transition(dive,ground_strike(False),(f-10)/6)
    return transition(ground_strike(False),idle(0),(f-18)/8)

def high_jump(f):
    tuck = dict(leap(0),footR=(.02,.28,.49,24,12),armL=(137,29,24,0),armR=(148,22,27,0))
    if f<5: return transition(idle(0),cr,f/5)
    if f<11: return transition(cr,tuck,(f-5)/6)
    if f<27: return transition(tuck,leap(16),(f-11)/16)
    return transition(leap(16),cr,(f-27)/7)

rush = gait('run',16,(-6,2,14,39),lean=23,swing=1.25,crouch=.08)
def charge(f):
    p = dict(rush(f), head=(13,0,0))
    # Keep the recorded swing, plant the ball at a constant world speed in stance.
    for sd,sg in SD:
        phase = (f + (8 if sg < 0 else 0)) % 16
        (x,y,z), angle, pole = p['step'+sd]
        if 5 <= phase <= 9:
            p['step'+sd] = ((.13*K, (.148*(phase-7)-.128)*K, 0), 0, pole)
        else:
            p['step'+sd] = ((x,y,max(z,.05)), angle, pole)
    return p

CLIPS.update(
             pounce=(26,pounce,0),slam=(34,slam,0),charge=(16,charge,1),
             leap_high=(34,high_jump,0))

# Keep the lead ball planted. The rear foot chambers before the turn starts.
def wheel(kind):
    sweep, back = kind == 'tail_sweep', kind == 'back_kick'
    contact = 10 if back else 12
    load = stance(.05,.01,-.18,5,14,19,6,heel=17)
    rise = stance(.108,-.1,-.16,0,-16,20,7,footR=(.02,-.09,.23,36,6))
    ready = stance(.12,-.12,-.24 if sweep else -.14,0,-25,24,8,footR=(.16,-.12,.29,40,14))
    strike = stance(.15,-.14,-.30 if sweep else -.115,0,-22,37 if back else 29,16,
                    left=(.37,.27,-.22,1,.4,1),right=(.23,.32,-.09,1,.2,1),
                    neck=(0,-25,0),head=(-18,-31,-6),footR=(.28,-.18,.11,25,14) if sweep else
                    (.06,-.96,.88,67,4) if back else (.72,-.12,1.01,12,65),
                    tail=(-22,-26,-19,-2) if sweep else (9,25,26,10), taz=(10,22,27,31))
    recover = stance(.11,-.1,-.17,-8,-28,19,6,footR=(.11,-.05,.32,35,16))
    n = contact+11
    sample = keyed([(0,stance()),(3,load),(5,rise),(contact-3,ready),(contact,strike),
                    (contact+3,recover),(contact+7,rise),(n,stance())])
    yaw = keyed([(0,dict(yaw=0)),(4,dict(yaw=0)),(contact,dict(yaw=-201 if sweep else -179 if back else -270)),
                 (contact+6,dict(yaw=-360)),(n,dict(yaw=-360))])
    def at(f):
        p = sample(f); p['wheel'] = yaw(f)['yaw']; p['tailw'] = (4,2*pi*f/n)
        return p
    return n, at, 0

def swipe(right=False, wing=False):
    hit = 9 if wing else 8
    def reach(x,y,z,hip,turn,roll):
        q = stance(.04*turn/50,-.036,-.118,hip,turn,14,roll,(x,y,z,1,-.14,.24),
                   right=(.61,.02,-.06,1,.2,.4) if wing else (.315,.24,-.13,1,.2,.8),
                   heel=17,pivot=28,curl=9 if wing else 21,thumb=13,jaw=8)
        if right:
            q = mirror(q)
            q.update(footL=stance()['footL'],footR=(0,-.14,0,22,33))
        return q
    n, sample, loop = bout(hit+10,(hit-5,reach(.46,.09,.18,11,24,7)),
                (hit-2,reach(.54,.38,.13,-19,-10,3)),
                (hit,reach(.06,.65,-.09 if wing else .025,-30,-49,-5)),
                (hit+2,reach(-.19,.47,-.12,-32,-61,-9)),
                (hit+6,reach(.16,.32,-.13,-12,-22,-3)))

    if wing: return n, sample, loop
    guard = "curlL" if right else "curlR"
    return n, lambda f: {**sample(f), guard: 90}, loop

def ram(y,z,lean,tuck):
    return stance(.02,y,z,-7,-5,lean,3,(.33,.17,-.23,1,.6,.8),(.35,.13,-.25,1,.6,.8),
                  heel=14 if size == "Stag" else 27,neck=(tuck,3,0),head=(tuck,2,-3),ear=-28)

FINISH = dict(headbutt=bout(20,(5,ram(.08,-.185,16,8)),(8,ram(-.06,-.17,42,21)),
              (10,ram(-.18,-.125,59,13)),(12,ram(-.17,-.15,61,7)),(16,ram(-.035,-.14,24,1))),
              claw_left=swipe(),claw_right=swipe(True),wing_slap=swipe(wing=True),
              **{name:wheel(name) for name in ('back_kick','spin_kick','tail_sweep')})
CLIPS.update(FINISH)

# Shop gestures. The grip is the centre of a prop, not the wrist.
def hold(at, radius=.017, axis=(0,0,1), direction=(0,-1,0)):
    return dict(at=at, dir=direction, thumb=axis, bar=radius, pole=(1,.4,-1))

def snack(f, tea):
    t = pi*f/24; u = smooth((f-5)/12)*(1-smooth((f-26)/13))
    tilt = smooth((f-16)/7)*(1-smooth((f-25)/6)) if tea else 0
    p = dict(hips=(.024*sin(t),0,-.046),spine=(3+4*u,-4,1),chest=(2,3,0),
             head=(9-10*u-12*tilt if tea else 8+5*u,-7,3),lid=blink(f,22,40),
             jaw=5*u if tea else 14*blink(f,17)+6*blink(f,26,32,38),
             armL=(19,10,51,0) if tea else (28,12,59,0),tailw=(5,t),thumb=25)
    _,_,P,D = pose(p)
    lip = P['Head']+D['Head'] @ (mouth-H0['Head'])
    axis = E(-35*tilt) @ V((0,0,1))
    rim = V((0,-axis.z,axis.y))
    target = lip+rim*(.026 if tea else .04)-axis*(.061 if tea else .052)
    grip = V((-.20,-.36,hipz+.18)).lerp(target,u)
    grip.y -= .08*sin(pi*u)
    p['armR'] = hold((-grip.x,grip.y,grip.z),.026 if tea else .016,tuple(axis),tuple(rim))
    return p

def exchange(f, take):
    # Opposite sides of the same package. At contact the actors face each other 1.04 m apart.
    u = smooth((f-(4 if take else 1))/10)*(1-smooth((f-(18 if take else 21))/10))
    p = dict(hips=(.025*u,-.05*u,-.058),spine=(3+6*u,8*u,0),chest=(3,7*u,0),
             head=(7+8*u,-11*u,3*u),armL=(9+22*u,12,36,0),thumb=24,tailw=(5,pi*f/16))
    p['armR'] = hold((.22-.10*u,-.25-.27*u,lerp(hipz+.12,1.12,u)),.016,(1,0,0),(0,-.8,-.6))
    # Release the package on one side as the other hand takes the weight.
    grip = smooth((f-12)/4) if take else 1-smooth((f-17)/4)
    loose = dict(p,armR=(.21,.17+.22*u,-.38+.20*u,1,.4,1),curl=7)
    return transition(loose,p,grip) if 0 < grip < 1 else p if grip else loose

def engine(f):
    t = pi*f/18; w = sin(t)
    return dict(hips=(.024*w,.075,-.12),hipsR=(26,0,0),spine=(14,6*w,0),chest=(11,3*w,0),
                neck=(6,1,0),head=(9,-10,4),footL=(0,.10,0,0,8),footR=(0,-.14,0,0,14),
                armL=palm(.26,-.48,bonnet),armR=hold((.16+.075*w,-.58+.04*cos(t),.97),.015,(1,0,0),(0,-.3,-1)),
                curl=5,tail=(0,8,16,38),tailw=(5,t),lid=blink(f,20))

def salon(f, height):
    p = bench(f,height); t = pi*f/24
    return dict(p,head=(-13+2*sin(t),4*sin(t),2*cos(t)),neck=(-4,0,0),lid=.82+.18*sin(t),
                armL=(23,12,46,0),armR=(20,14,49,0),ear=-16+3*sin(2*t))

def chair(f, height):
    u = smooth((f-3)/17); lean = smooth(f/10)*(1-smooth((f-13)/11))
    p = bench(0,height)
    p.update(hips=(0,(-.38*(1-u)-.085*lean)*K,lerp(hipz-.058*K,height,u)-hipz),
             hipsR=(-6*u+20*lean,0,0),spine=(4*u+14*lean,0,0),chest=(4*u+6*lean,0,0),
             head=(3*u-18*lean,0,3*u),tailw=(2,0))
    for sd in 'LR':
        p['arm'+sd] = lerp((5,10,19,0),p['arm'+sd],u)
        sw,ab,el,tw = p['arm'+sd]; p['arm'+sd]=(sw+53*lean,ab+13*lean,el,tw)
    return p

def cab(f):
    # A half-flight facing the door. Feet clear each riser before swinging in.
    def step(a,b,start,end):
        u = smooth((f-start)/(end-start))
        return (lerp(a[0],b[0],smooth((u-.48)/.52)),lerp(a[1],b[1],smooth(u/.56))+.055*sin(pi*u))
    l = step((-.13,0),(-.42,.30),2,11) if f<22 else step((-.42,.30),(-.78,.60),22,31)
    r = step((-.10,0),(-.82,.60),12,23)
    a = smooth((f-9)/10); b = smooth((f-20)/11)
    u = smooth(f/8)*(1-smooth((f-23)/11))
    p = move((.067*sin(pi*f/17),-.28*a-.37*b,hipz-.068+.30*(a+b)-.084*u),(15*u,0,0),
             (.15,*l,0),(.15,*r,0),spine=(9*u,0,0),head=(-12*u,5,0),
             armR=(12+26*u,17,35+35*u,0),tailw=(4,pi*f/17))
    p['armL'] = hold((.32,lerp(-.26-.28*a-.37*b,-.50,u),hipz+.22+.32*a+.28*b),.017)
    return p

SHOP = dict(eat=(48,lambda f:snack(f,False),1), drink_tea=(48,lambda f:snack(f,True),1),
            hand_over=(32,lambda f:exchange(f,False),0),take_item=(32,lambda f:exchange(f,True),0),
            repair_engine=(36,engine,1),cab_up=(34,cab,0),cab_down=(34,lambda f:cab(34-f),0))
CLIPS.update(SHOP)

# ---------- swimming. The water surface is this far above the floor of the clip. scripts/swim.gd keeps it there.
SURFACE = hipz+.34
# Where the upper and the lower arm point, seen on the left: out, back, up. One arm of the front crawl, and both of the breaststroke.
CRAWL = [(0,(.20,-1,.14),(-.06,-1,-.02)), (.14,(.28,-.92,-.22),(-.12,-.88,-.46)), (.30,(.50,-.42,-.72),(-.42,-.22,-.88)),
         (.46,(.46,.42,-.70),(-.40,.36,-.84)), (.58,(.30,.92,-.06),(-.05,.96,-.22)), (.69,(.56,.52,.72),(.40,.34,-.40)),
         (.81,(.60,-.20,.86),(.34,-.80,-.20)), (.92,(.40,-.80,.56),(.06,-1,.02))]
BREAST = [(0,(.12,-1,.02),(-.10,-1,-.02)), (.12,(.14,-1,.02),(-.06,-1,-.03)), (.30,(.62,-.78,-.10),(.45,-.85,-.28)), (.46,(.80,-.35,-.42),(-.05,-.55,-.83)),
          (.62,(.62,.25,-.70),(-.62,-.62,-.42)), (.76,(.25,-.45,-.78),(-.22,-.95,.08)), (.89,(.15,-.90,-.22),(-.12,-1,.03))]
def stroke(keys, t):
    """The same motion through every key without a stop, joined end to start."""
    t %= 1; n = len(keys); i = max(k for k in range(n) if keys[k][0] <= t)
    at = lambda k: (keys[k % n][0]+k//n, keys[k % n][1]+keys[k % n][2])
    (t0,a),(t1,b),(t2,c),(t3,d) = (at(k) for k in range(i-1,i+3)); u = (t-t1)/(t2-t1); h = t2-t1
    out = []
    for p0,p1,p2,p3 in zip(a,b,c,d):
        m1 = (p2-p0)/(t2-t0)*h; m2 = (p3-p1)/(t3-t1)*h
        out.append((2*u**3-3*u*u+1)*p1+(u**3-2*u*u+u)*m1+(3*u*u-2*u**3)*p2+(u**3-u*u)*m2)
    return ('way',tuple(out[:3]),tuple(out[3:]))

# The hips stay well under, so that only head, shoulders, arms and heels break the surface.
def crawl(f):
    t = f/28; w = 2*pi*t
    roll = 24*sin(w+.35)   # the shoulder of the pulling arm goes down
    p = dict(abs=1,hips=(0,0,SURFACE-hipz-.23+.012*sin(2*w)),hipsR=(77,0,roll*.55),spine=(-4,0,0),chest=(-10,0,roll*.45),neck=(-20,0,0),
             gaze=(16,-8*sin(w+.2),roll*.4),trail=91,curl=7,thumb=4,ear=-20,tail=(-2,-2,0,4),tailw=(9,w),coat=0,lid=.15,shrug=7)
    p['armL'],p['armR'] = stroke(CRAWL,t),stroke(CRAWL,t+.5)
    for sd,sg in SD:
        q = 3*w+(0 if sg>0 else pi)
        p['kick'+sd] = (13*sin(q),17*sin(q-.9)+6,0,0)
    return p

FROG = keyed([(0,dict(k=(0,0,3,2))),(22,dict(k=(0,2,3,2))),(33,dict(k=(-50,34,30,-8))),(37,dict(k=(-34,16,40,34))),(44,dict(k=(0,0,3,2)))])
RISE = keyed([(0,dict(k=(74,-.30))),(14,dict(k=(72,-.29))),(27,dict(k=(57,-.24))),(36,dict(k=(68,-.27))),(44,dict(k=(74,-.30)))])
def breast(f):
    t = f/44; w = 2*pi*t; pitch,low = RISE(f)['k']
    p = dict(abs=1,hips=(0,0,SURFACE-hipz+low),hipsR=(pitch,0,0),spine=(-6,0,0),chest=(-10,0,0),neck=(-16,0,0),
             gaze=(8+(pitch-57)*.35,4*sin(w),0),trail=88,curl=6,thumb=4,ear=-10,tail=(-2,-2,0,5),tailw=(8,w),coat=0,lid=blink(f,9),shrug=4)
    p['armL'] = p['armR'] = stroke(BREAST,t)
    p['kickL'] = p['kickR'] = FROG(f)['k']
    return p

stroll = gait('walk',24,(-14,-10,0,14),lift=1.5,lean=7,crouch=.02)
def wade(f):
    """Walking against the water. Arms up and out for balance, the shoulders push from side to side."""
    w = 2*pi*f/24; p = stroll(f)
    p['chest'] = (p['chest'][0],p['chest'][1]*2.2,3*sin(w))
    for sd,sg in SD:
        p['arm'+sd] = (50+9*sg*sin(w),46+5*cos(2*w),44-7*sg*sin(w),0)
    return dict(p,curl=12,shrug=6)

def tread(f):
    t = 2*pi*f/48
    p = dict(hips=(.012*sin(t),0,.012*sin(2*t)),hipsR=(13,0,1.5*sin(t)),spine=(3,0,0),chest=(1,3*sin(t),0),neck=(-6,0,0),
             head=(-9,5*sin(t),0),curl=6,thumb=5,shrug=4,ear=-6,tail=(-14,-8,0,6),tailw=(10,t),lid=blink(f,17,40),breath=1.4*sin(t))
    for sd,sg in SD:
        q = 2*t+(0 if sg>0 else pi)
        p['foot'+sd] = (.07+.03*cos(q),.13+.15*sin(q),.24+.10*cos(q),30-16*sin(q),12)
        a = 2*t+.4*sg
        p['arm'+sd] = (46+6*cos(a),50+17*sin(a),38-9*sin(a),sg*24*cos(a))
    return p
CLIPS.update(swim=(44,breast,1),swim_fast=(28,crawl,1),swim_idle=(48,tread,1),wade=(24,wade,1))

# A closed hand has a different support height from a flat palm.
pads = [{sd:0 for sd,_ in SD} for _ in range(2)]
def fit_strikes():
    for closed in (False, True):
        for _ in range(3):
            b,h,*_ = pose(ground_strike(closed))
            for n in ORDER: rig.pose.bones[n].rotation_quaternion = b[n]
            rig.pose.bones['Hips'].location = h; bpy.context.view_layer.update()
            mesh = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            for sd,_ in SD:
                pads[closed][sd] -= min(mesh.vertices[i].co.z for i in SOLID if owner[i].endswith(sd) and owner[i].startswith(('Hand','Index','Middle','Ring','Pinky','Thumb')))

LOCK = ('eat','drink_tea','repair_engine','hand_over','take_item') + tuple(FINISH) + ('slam', 'run_start', 'run_stop', 'turn_180', 'repair', 'pick_up', 'put_down', 'dance', 'throw_fish', 'dig', 'jump_run', 'land_hard', 'land_roll', 'slide', 'slide_end', 'balance', 'fall_back', 'fall_front', 'get_up', 'get_up_front')
def lowest(whole=False):
    """Include the tail and coat when the body rolls or slides over them."""
    m = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; return min(v.co.z for v in m.vertices) if whole else min(m.vertices[i].co.z for i in SOLID)
def bake():
    ad = rig.animation_data_create()
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    fit_strikes()
    # Fit the underside of the thighs to the seat once, solving the legs
    # again at each height so the soles stay on the floor.
    seat = [i for i in SOLID if gn[max(BODY.data.vertices[i].groups, key=lambda g: g.weight).group].startswith(('Hips', 'UpperLeg'))]
    height = .525
    for _ in range(6):
        b, h, _, _ = pose(bench(0, height))
        for n in ORDER: rig.pose.bones[n].rotation_quaternion = b[n]
        rig.pose.bones['Hips'].location = h; bpy.context.view_layer.update()
        m = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        bottom = min(m.vertices[i].co.z for i in seat if abs(m.vertices[i].co.x) < .205 and -.065 < m.vertices[i].co.y < .11)
        if abs(bottom-.45) < .001: break
        height += .45-bottom
    print('SEAT', size, bottom, 'hips', height)
    global mouth, bonnet
    mouth = min((BODY.data.vertices[i].co.copy() for i in SOLID if owner[i]=='Jaw'),key=lambda v:v.y)
    bonnet = .94
    for _ in range(3):
        b,h,*_ = pose(engine(0))
        for n in ORDER: rig.pose.bones[n].rotation_quaternion = b[n]
        rig.pose.bones['Hips'].location = h; bpy.context.view_layer.update()
        m = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        bonnet += .94-min(m.vertices[i].co.z for i in SOLID if owner[i].endswith('L') and owner[i].startswith(('Hand','Thumb','Index','Middle','Ring','Pinky')))
    CLIPS.update(sit_down=(24,lambda f:chair(f,height),0),stand_up=(24,lambda f:chair(24-f,height),0),
                 sit_salon=(48,lambda f:salon(f,height),1))
    for clip in DRIVER:
        truck = clip == 'drive_truck'
        ride = seated(clip,(0,-.45,-.89) if truck else (.3,-.83,-.47),(0,-.89,.45) if truck else (-.825,-.565,0),
                      dict(lean=(6,6,4) if truck else (18,16,13) if FEM else (15,13,11),splay=.10 if truck else .035,
                           tail=(14,10,18,30),taz=(75,94,100,80),wag=2))
        z = .71
        for _ in range(5):
            b,h,*_ = pose(dict(ride(0),hips=(0,0,z-hipz)))
            for n in ORDER: rig.pose.bones[n].rotation_quaternion = b[n]
            rig.pose.bones['Hips'].location = h; bpy.context.view_layer.update()
            m = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            z += .625-min(m.vertices[i].co.z for i in seat if abs(m.vertices[i].co.x)<.205 and -.065<m.vertices[i].co.y<.11)
        CLIPS[clip] = (48,lambda f,ride=ride,z=z:dict(ride(f),hips=(0,0,z-hipz)),1)
    if flying:
        CLIPS.clear(); CLIPS.update(AIR)
    for name, (N, fn, loop) in CLIPS.items():
        if name == 'sit_bench': fn = lambda f: bench(f, height)
        BENT.clear(); act = bpy.data.actions.new(name); act.use_fake_user = True; act.use_cyclic = bool(loop); ad.action = act; prev = {}; low = 9
        for f in range(N+1):
            o = fn(f % N if loop else f)
            if isinstance(o, tuple) and o[0] == 'mix':
                _, a, c, u = o; ba, ha, *_ = pose(a); bc, hc, *_ = pose(c)
                b = {n: ba[n].slerp(bc[n], u) for n in ORDER}; h = ha.lerp(hc, u)
            elif isinstance(o, tuple): b, h = blended(*o[1:])
            else: b, h, P, D = pose(o)
            if isinstance(o, dict) and 'wheel' in o:
                turn = E(0,o['wheel'])
                axis = P['FootL'] + D['FootL'] @ (H0['ToesL']-H0['FootL'])
                v = P['Hips']-axis
                h += RQ['Hips'].inverted() @ (turn @ v-v)
                b['Hips'] = RQ['Hips'].inverted() @ turn @ RQ['Hips'] @ b['Hips']
            if isinstance(o, dict) and 'spin' in o:
                # The tail trails across the floor while the pelvis turns.
                q = D['Hips'].inverted() @ E(*o['spin']).inverted() @ D['Hips']
                b['Tail0'] = RQ['Tail0'].inverted() @ q @ RQ['Tail0'] @ b['Tail0']
                b['Hips'] = RQ['Hips'].inverted() @ E(*o['spin']) @ RQ['Hips'] @ b['Hips']
            for n in ORDER:
                if n.startswith(('Socket', 'Eye')): continue
                q = b[n]
                if n in prev and q.dot(prev[n]) < 0: q = -q
                prev[n] = q; pb = rig.pose.bones[n]; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f+1, group=n)
            rig.pose.bones['Hips'].location = h; rig.pose.bones['Hips'].keyframe_insert('location', frame=f+1, group='Hips')
            if (name == 'pounce' and 5 < f < 15) or (name == 'fly_takeoff' and f>6):
                sc.frame_set(f+1)
                clearance = min(0, lowest())
                rig.pose.bones['Hips'].location = h-RQ['Hips'].inverted() @ V((0,0,clearance))
                rig.pose.bones['Hips'].keyframe_insert('location', frame=f+1, group='Hips')
            elif (name == 'fly_takeoff' and f<=6) or (name == 'fly_land' and f>=11) or name == 'fan_show' or name in LOCK or (name == 'charge' and f%8 in (0,1,5,6,7)) or (name == 'pounce' and (f<=5 or f>=15)) or (name == 'leap_high' and (f<=5 or f==34)) or (name == 'vault' and f in (0, 2, 14, 15, 16)) or name.startswith('fight_') or name in ('hook', 'heavy', 'uppercut', 'hit_heavy', 'parry'):
                sc.frame_set(f+1); rig.pose.bones['Hips'].location = h-RQ['Hips'].inverted() @ V((0, 0, lowest(name in ('land_roll', 'slide', 'slide_end', 'land_hard')))); rig.pose.bones['Hips'].keyframe_insert('location', frame=f+1, group='Hips')
        worst = max(BENT, key=lambda q: q[1], default=None); print('CLIP', name, N, 'loop' if loop else 'once', 'overreach', worst)
if __name__ == '__main__':
    with bpy.data.libraries.load(str(root/f'blender/heroes/{S["name"]}.blend')) as (s, d): d.objects = [S['name']]
    BODY, = d.objects; sc.collection.objects.link(BODY); BODY.parent = rig; next(m for m in BODY.modifiers if m.type == 'ARMATURE').object = rig
    gn = {g.index: g.name for g in BODY.vertex_groups}; SOLID = [v.index for v in BODY.data.vertices if not gn[max(v.groups, key=lambda g: g.weight).group].startswith(('Tail', 'Coat'))]
    owner = [gn[max(v.groups, key=lambda g: g.weight).group] for v in BODY.data.vertices]
    flying = '--flight' in sys.argv
    bake()
    bpy.data.batch_remove([BODY, *(o for o in bpy.data.objects if o != rig and o != BODY), *bpy.data.meshes, *bpy.data.materials, *bpy.data.images, *(a for a in bpy.data.armatures if a != rig.data), *(a for a in bpy.data.actions if a.name not in CLIPS)])
    # one small triangle per bone keeps every joint in the exported skin
    vs, fs = [], []
    for n in ORDER: a = H0[n]; k = len(vs); vs += [a, a+V((.012, 0, 0)), a+V((0, 0, .012))]; fs.append((k, k+1, k+2))
    me = bpy.data.meshes.new('RigProxy'); me.from_pydata(vs, [], fs); ob = bpy.data.objects.new('RigProxy', me); sc.collection.objects.link(ob); ob.parent = rig; ob.modifiers.new('Skin', 'ARMATURE').object = rig
    for i, n in enumerate(ORDER): ob.vertex_groups.new(name=n).add([3*i, 3*i+1, 3*i+2], 1, 'REPLACE')
    rig.animation_data.action = bpy.data.actions['fly_glide' if flying else 'idle']; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    prefix = 'Bird' if flying else 'Hero'
    bpy.ops.export_scene.gltf(filepath=str(root/'tmp'/f'{prefix}Motion_{size}.glb'), use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_yup=True, export_def_bones=False, export_force_sampling=True, export_optimize_animation_size=True, export_anim_slide_to_zero=True)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(root/f'tmp/BirdRig_{size}.blend' if flying else root/f'blender/heroes/HeroRig_{size}.blend'), compress=True); print('SAVED', size, len(ORDER), 'bones', len(CLIPS), 'clips')
