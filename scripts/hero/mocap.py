"""Turn recorded human walking and running into one clean looping step for HeroRig, saved in gait.json.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/mocap.py -- <folder with .bvh files>
Recordings: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, BVH conversion by B. Hahne
(github.com/meshula/cmu-mocap, data/<subject>/<file>.bvh). CMU allows use in sold products but not reselling the recordings.
Everything is measured in leg lengths, so any hero can use it. x is left, y is back, z is up. Angles as in animate.py."""
import json, sys
from pathlib import Path
import numpy as np
CLIPS = dict(walk='08_01', run='16_45')
N = 48; HARMONICS = 9; UNIT = .056444   # samples in a cycle, detail kept, BVH units to metres

def load(path):
    """Return joints [(name, parent, offset, channels)], seconds per frame, channel values."""
    t = path.read_text().split(); i = 0; J = []; stack = []; cur = -1
    while t[i] != 'MOTION':
        if t[i] in ('ROOT', 'JOINT', 'End'): J.append([t[i+1], stack[-1] if stack else -1, None, []]); cur = len(J)-1; i += 2
        elif t[i] == '{': stack.append(cur); i += 1
        elif t[i] == '}': stack.pop(); i += 1
        elif t[i] == 'OFFSET': J[cur][2] = np.array(t[i+1:i+4], float); i += 4
        elif t[i] == 'HIERARCHY': i += 1
        else: k = int(t[i+1]); J[cur][3] = t[i+2:i+2+k]; i += 2+k
    n = int(t[i+2]); return J, float(t[i+5]), np.array(t[i+6:], float).reshape(n, -1)[1:]   # the first frame is a T-pose
def turn(axis, a):
    a = np.radians(a); c, s, o, l = np.cos(a), np.sin(a), 0*a, 0*a+1
    return np.moveaxis(np.array(dict(X=[[l, o, o], [o, c, -s], [o, s, c]], Y=[[c, o, s], [o, l, o], [-s, o, c]], Z=[[c, -s, o], [s, c, o], [o, o, l]])[axis]), 2, 0)
def places(J, d):
    P, R, k = {}, {}, 0
    for name, parent, off, ch in J:
        r = np.tile(np.eye(3), (len(d), 1, 1)); p = np.tile(off, (len(d), 1))
        for c in ch:
            if 'position' in c: p[:, 'XYZ'.index(c[0])] = d[:, k]
            else: r = r @ turn(c[0], d[:, k])
            k += 1
        if parent >= 0: q = J[parent][0]; p = P[q]+np.einsum('nij,nj->ni', R[q], p); r = R[q] @ r
        if name != 'Site': P[name], R[name] = p, r
    return {n: p*UNIT for n, p in P.items()}, R
unit = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True)
def angles(R):
    """Lean forward, turn left, lean left, in degrees."""
    up, fw = R[:, :, 2], -R[:, :, 1]; return np.degrees(np.stack([np.arctan2(-up[:, 1], up[:, 2]), np.arctan2(fw[:, 0], -fw[:, 1]), np.arctan2(up[:, 0], up[:, 2])], 1))

def step(path):
    J, dt, d = load(path); P, R = places(J, d); hips = (P['LeftUpLeg']+P['RightUpLeg'])/2
    go = hips[-1]-hips[0]; go[1] = 0; go = unit(go); up = np.array([0., 1, 0]); B = np.stack([np.cross(up, go), -go, up])
    P = {n: p @ B.T for n, p in P.items()}; R = {n: B @ r @ B.T for n, r in R.items()}; hips = hips @ B.T
    leg = np.mean([np.linalg.norm(P[s+a]-P[s+b], axis=1).mean() for s in ('Left', 'Right') for a, b in (('UpLeg', 'Leg'), ('Leg', 'Foot'))])*2
    x = P['RightFoot'][:, 1]-P['LeftFoot'][:, 1]; cross = [i for i in range(1, len(x)) if x[i-1] < 0 <= x[i]]   # the left foot passes the right
    a, b = max(zip(cross, cross[1:]), key=lambda q: -abs(q[0]+q[1]-len(x))); time = (b-a)*dt; speed = -(hips[b, 1]-hips[a, 1])/time
    def loop(v):
        """One cycle: no drift from start to end, no jitter."""
        v = v[a:b+1]-np.linspace(0, 1, b-a+1)[:, None]*(v[b]-v[a]); q = np.stack([np.interp(np.arange(N)/N*(b-a), np.arange(b-a+1), v[:, i]) for i in range(v.shape[1])], 1)
        f = np.fft.rfft(q, axis=0); f[HARMONICS+1:] = 0; return np.fft.irfft(f, N, axis=0)
    half = lambda v: np.roll(v, -N//2, axis=0)
    def both(left, right, mirror): return (loop(left)+half(loop(right))*mirror)/2   # one average leg or arm, used for both sides
    run = np.arange(len(hips))[:, None]*dt*speed*np.array([[0, -1, 0]]); base = np.array([hips[a:b, 0].mean(), (hips-run)[a:b, 1].mean(), 0]); rel = lambda v: v-run-base
    side = np.array([[-1, 1, 1]]); out = {}
    foot = []; flat = []
    for s in ('Left', 'Right'):
        v = P[s+'ToeBase']-P[s+'Foot']; tilt = np.degrees(np.arctan2(-v[:, 2], np.hypot(v[:, 0], v[:, 1]))); z = P[s+'ToeBase'][:, 2]; still = P[s+'Foot'][:, 2] < np.percentile(P[s+'Foot'][:, 2], 25)
        flat.append((np.median(P[s+'Foot'][still, 2]), np.percentile(z, 8))); foot.append((tilt-np.median(tilt[still]))[:, None])
    ankle = np.mean([q[0] for q in flat]); ball = np.mean([q[1] for q in flat])
    out['ball'] = both(rel(P['LeftToeBase']), rel(P['RightToeBase']), side)-[[0, 0, ball]]; out['tilt'] = both(*foot, 1)
    out['knee'] = unit(both(*(unit(P[s+'Leg']-(P[s+'UpLeg']+P[s+'Foot'])/2) for s in ('Left', 'Right')), side))
    h = loop(rel(hips)); out['hips'] = np.stack([(h[:, 0]-half(h)[:, 0])/2, (h[:, 1]+half(h)[:, 1])/2, (h[:, 2]+half(h)[:, 2])/2-ankle], 1)
    flip = np.array([[1, -1, -1]])
    for n, j in (('pelvis', 'Hips'), ('chest', 'Spine1')): q = loop(np.unwrap(angles(R[j]), axis=0, period=360)); q -= q.mean(0); out[n] = (q+half(q)*flip)/2
    t = (P['Neck']-hips)[a:b]; lean = float(np.degrees(np.arctan2(-t[:, 1], t[:, 2])).mean())
    for n, i, o in (('upper', 'Arm', 'ForeArm'), ('lower', 'ForeArm', 'Hand')): out[n] = unit(both(*(unit(P[s+o]-P[s+i]) for s in ('Left', 'Right')), side))
    for n in ('ball', 'hips'): out[n] = out[n]/leg
    print(f'GAIT {path.stem} leg {leg:.3f} m, cycle {time:.2f} s, {speed:.2f} m/s, lean {lean:.1f}, hip height {out["hips"][:, 2].min():.3f}..{out["hips"][:, 2].max():.3f} legs')
    return dict(source=path.stem, time=round(time, 4), speed=round(speed/leg, 4), lean=round(lean, 2), **{n: np.round(v, 4).tolist() for n, v in out.items()})
if __name__ == '__main__':
    src = Path(sys.argv[-1]); Path('scripts/hero/gait.json').write_text(json.dumps({c: step(src/f'{f}.bvh') for c, f in CLIPS.items()}, separators=(',', ':'))+'\n')
