"""How cloth and fur follow the shoulder and the elbow, the same for every body. Called at the end of each hero and person build.
The shoulder blade takes the top of the coat along, the arm takes over gradually, and the elbow bends in a short stretch."""
from mathutils import Vector as V
ARM = ('UpperArm', 'LowerArm', 'LowerArmTwist')

def smooth(t): t = max(0, min(1, t)); return t*t*(3-2*t)

def settle(ob, bones):
    """ob: mesh object with vertex groups. bones: name -> bone with head_local and tail_local."""
    me = ob.data; names = {g.index: g.name for g in ob.vertex_groups}
    W = [{names[g.group]: g.weight for g in v.groups if g.weight > 1e-5} for v in me.vertices]
    # Seams split the paint but not the body: vertices at one place share their weights.
    spot = {}; own = []
    for v in me.vertices: own.append(spot.setdefault(tuple(round(c, 4) for c in v.co), len(spot)))
    first = {}; near = {}
    for i, k in enumerate(own): first.setdefault(k, i)
    for e in me.edges:
        a, b = (own[i] for i in e.vertices)
        if a != b: near.setdefault(a, set()).add(b); near.setdefault(b, set()).add(a)
    P = {k: me.vertices[i].co for k, i in first.items()}; w = {k: dict(W[i]) for k, i in first.items()}; touched = set()
    for side, sg in (('L', 1), ('R', -1)):
        sh, up, low, twist = 'Shoulder'+side, *(n+side for n in ARM)
        A, E, H = bones[up].head_local, bones[low].head_local, bones['Hand'+side].head_local
        along = (E-A).normalized(); on = (H-E).normalized(); across = (along+on).normalized(); area = set()
        # The flank of a coat hangs beside the arm and stays on the chest. How wide the sleeve is, each body tells itself.
        inward = along.cross(V((0, 1, 0)))*sg; length = (E-A).length
        def lane(p): return (p-A).dot(along)/length, -(p-A).dot(inward)
        def armed(q): return sum(q.get(n, 0) for n in (up, low, twist))
        inner = sorted(lane(p)[1] for k, p in P.items() if p.x*sg > 0 and .6 < lane(p)[0] < 1 and armed(w[k]) > .97)
        edge = inner[int(len(inner)*.9)] if inner else 1
        for k, p in P.items():
            q = w[k]; arm = armed(q); t, off = lane(p)
            if p.x*sg <= 0 or not .02 < arm < .97 or not -.2 < t < 1.1: continue
            cut = smooth((off-edge)/(.3*edge))*(1-smooth((arm-.42)/.18))   # what mostly follows the arm is sleeve
            if cut < .01: continue
            for n in (up, low, twist): q[n] = q.get(n, 0)*(1-cut)
            rest = q.get('Chest', 0)+q.get('Spine', 0); touched.add(k)
            if rest > .05:
                for n in ('Chest', 'Spine'): q[n] = q.get(n, 0)*(1+arm*cut/rest)
            else: q['Chest'] = q.get('Chest', 0)+arm*cut
        for k, p in P.items():
            q = w[k]
            if p.x*sg <= 0: continue
            arm = sum(q.get(n, 0) for n in (up, low, twist))
            # Elbow: the bend lies in 7 cm of sleeve instead of the whole middle of the arm.
            if arm > .5 and abs((p-E).dot(across)) < .16:
                s = smooth(((p-E).dot(across)+.035)/.07); lower = q.get(low, 0)+q.get(twist, 0); share = q.get(twist, 0)/lower if lower > .02 else 0
                q[up] = arm*(1-s); q[low] = arm*s*(1-share); q[twist] = arm*s*share; touched.add(k)
            body = sum(q.get(n, 0) for n in ('Chest', 'Spine', sh))
            far = (p-A).length
            if far < .26 and arm+body > .6:
                area.add(k)
                if arm < .05:
                    # The top of the coat between the neck and the arm goes with the shoulder blade.
                    high = smooth((p.z-(A.z-.13))/.14); wide = smooth((p.x*sg-.055)/(abs(A.x)-.055)); s = .72*high*wide*body
                    rest = {n: q.get(n, 0) for n in ('Chest', 'Spine')}; total = sum(rest.values())
                    if total > 1e-4 and s > q.get(sh, 0):
                        for n in rest: q[n] = rest[n]/total*(body-s)
                        q[sh] = s
                elif (p-E).dot(along) < -.10:
                    s = smooth(((p-A).dot(along)+.03)/.17); q[up] = (arm+q.get(sh, 0))*s; q[sh] = (arm+q.get(sh, 0))*(1-s); q[low] = q[twist] = 0
        # Even out the steps between coat and sleeve.
        for _ in range(4):
            new = {}
            for k in area:
                ring = [w[n] for n in near.get(k, ())]
                if not ring: continue
                mean = {}
                for r in ring:
                    for n, x in r.items(): mean[n] = mean.get(n, 0)+x/len(ring)
                new[k] = {n: .5*w[k].get(n, 0)+.5*mean.get(n, 0) for n in {*w[k], *mean}}
            w.update(new)
        touched |= area
    groups = {g.name: g for g in ob.vertex_groups}
    for i, k in enumerate(own):
        if k not in touched: continue
        best = sorted(w[k].items(), key=lambda q: -q[1])[:4]; total = sum(x for _, x in best)
        for n in W[i]: groups[n].remove([i])
        for n, x in best:
            if x/total > .004: groups[n].add([i], x/total, 'REPLACE')
    return len(touched)

def raised(ob, rig, size, root):
    """Shapes ArmUpL and ArmUpR: the shoulder of a raised arm, made in the real pose of the clip hands_up.
    Plain skinning squeezes the joint thin there. The cloth is relaxed first, then every point gets back the distance to the
    relaxed surface it has at rest, and the root of the arm its full width. scripts/shoulder_shape.gd blends the shapes in."""
    import bpy
    from mathutils import Matrix as M
    me = ob.data
    act = bpy.data.actions.get('hands_up'); lent = act is None
    if lent:
        with bpy.data.libraries.load(str(root/f'blender/heroes/HeroRig_{size}.blend')) as (_, dst): dst.actions = ['hands_up']
        act, = dst.actions
    rig.animation_data_create(); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
    was = rig.data.pose_position; rig.data.pose_position = 'POSE'; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    B = {b.name: rig.pose.bones[b.name].matrix @ b.matrix_local.inverted() for b in rig.data.bones}; joint = {b.name: b.head_local.copy() for b in rig.data.bones}
    rig.animation_data.action = None
    if lent: bpy.data.actions.remove(act)
    for b in rig.pose.bones: b.matrix_basis.identity()
    rig.data.pose_position = was
    if me.shape_keys is None: ob.shape_key_add(name='Basis', from_mix=False)
    basis = me.shape_keys.reference_key; names = {g.index: g.name for g in ob.vertex_groups}
    spot = {}; own = [spot.setdefault(tuple(round(c, 4) for c in q.co), len(spot)) for q in basis.data]; first = {}
    for i, k in enumerate(own): first.setdefault(k, i)
    P = {k: basis.data[i].co.copy() for k, i in first.items()}; W = {k: {names[g.group]: g.weight for g in me.vertices[i].groups} for k, i in first.items()}
    near = {k: set() for k in P}; rings = {k: [] for k in P}
    for f in me.polygons:
        q = [own[i] for i in f.vertices]; q = [a for j, a in enumerate(q) if a != q[j-1]]
        if len(q) < 3: continue
        for j, a in enumerate(q): near[a] |= {q[j-1], q[(j+1) % len(q)]}; rings[a].append((q[j-1], q[(j+1) % len(q)]))
    def relax(X, area, n):
        X = dict(X)
        for _ in range(n): X.update({k: X[k].lerp(sum((X[j] for j in near[k]), V())/len(near[k]), .5) for k in area if near[k]})
        return X
    def frame(X, k):   # how the relaxed surface lies at this point
        n = V()
        for a, b in rings[k]: n += (X[b]-X[k]).cross(X[a]-X[k])
        if n.length < 1e-12: return None
        n.normalize(); t = V()
        for j, (a, b) in enumerate(rings[k][:1]): t = X[b]-X[k]
        t = t-n*t.dot(n)
        if t.length < 1e-7: return None
        t.normalize(); c = n.cross(t); return M(((t.x, c.x, n.x), (t.y, c.y, n.y), (t.z, c.z, n.z)))
    for side, sg in (('L', 1), ('R', -1)):
        old = me.shape_keys.key_blocks.get('ArmUp'+side)
        if old: ob.shape_key_remove(old)
        key = ob.shape_key_add(name='ArmUp'+side, from_mix=False); key.slider_max = 1; key.value = 0   # new shapes start switched on, and a hanging arm must not have it
        A, E, H = joint['UpperArm'+side], joint['LowerArm'+side], joint['Hand'+side]; u = (E-A).normalized(); arm = B['UpperArm'+side]
        def part(k): return sum(W[k].get(n+side, 0) for n in ARM), W[k].get('Shoulder'+side, 0)
        area = [k for k, p in P.items() if p.x*sg > .02 and (p-A).length < .36 and sum(part(k))+W[k].get('Chest', 0)+W[k].get('Spine', 0) > .9 and (p-A).dot(u) < .72*(E-A).length]
        L = {}; X = {}
        for k in {*area, *(j for k in area for j in near[k])}:
            m = sum((B[n]*w for n, w in W[k].items() if n in B), M.Diagonal((0, 0, 0, 0))); L[k] = m; X[k] = m @ P[k]
        rest = relax(P, area, 8); up = relax(X, area, 8); goal = {}
        A2, u2 = arm @ A, (arm.to_3x3() @ u).normalized()
        for k in area:
            f, g = frame(rest, k), frame(up, k)
            if f is None or g is None: continue
            goal[k] = up[k]+g @ (f.transposed() @ (P[k]-rest[k]))
        # The arm keeps its true thickness right up to its root. The cloth around the root then follows it in a soft curve.
        length = (E-A).length; firm = {}
        for k in goal:
            a, _ = part(k)
            if a < .05: firm[k] = 0; continue
            bent = sum((B[n+side]*(W[k].get(n+side, 0)/a) for n in ARM), M.Diagonal((0, 0, 0, 0)))   # with the elbow
            firm[k] = smooth(((P[k]-A).dot(u)/length+.04)/.20)*smooth((a-.25)/.40); goal[k] = goal[k].lerp(bent @ P[k], firm[k])
        for _ in range(5): goal.update({k: goal[k].lerp(sum((goal.get(j, X[j]) for j in near[k]), V())/len(near[k]), .45*(1-firm[k])*smooth((.24-(P[k]-A).length)/.10)) for k in list(goal)})
        move = {k: goal[k]-X[k] for k in goal}
        for i, k in enumerate(own):
            if k not in move: continue
            fade = (1-smooth(((P[k]-A).length-.26)/.10))*smooth((P[k].x*sg-.02)/.05)
            d = L[k].to_3x3().inverted_safe() @ move[k]*fade
            if d.length > .14: d = d*(.14/d.length)
            key.data[i].co = basis.data[i].co+d
    return True
