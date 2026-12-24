"""Round-headed trees: each branch forks from the trunk and carries its own leaf cloud of twigs. Name is the near model, Name_Mid the light one for the middle distance."""
import math
from mathutils import Vector as V
from plant import Plant
from flora import TAU
UP = V((0, 0, 1))

def cloud(p, at, size, twigs, count, length, light, top=None, split=.35, low=-.4, radial=.8, lift=.35, droop=.25, bend=.12):
    """Twigs laid like roof tiles over one flat cloud of leaves, with no solid heart. top: the pictures for its upper side, from the height `split` up."""
    at = V(at); r = p.rnd; turn = r.random()*TAU
    for i in range(count):
        z = 1-(i+.5)/count*(1-low); a = turn+i*2.39996; c = math.sqrt(max(0, 1-z*z)); n = V((math.cos(a)*c, math.sin(a)*c, z))
        where = at+V((n.x*size[0], n.y*size[1], n.z*size[2]))*radial
        out = V((n.x, n.y, 0)); out = out.normalized() if out.length > .05 else V((math.cos(a), math.sin(a), 0))
        face = (n+UP*lift+V((r.uniform(-.3, .3), r.uniform(-.3, .3), 0))).normalized()
        way = out+V((-out.y, out.x, 0))*r.uniform(-.9, .9)-UP*droop; way = (way-face*way.dot(face)).normalized()
        pool = top if top and z >= split else twigs; picture, box, stem = pool[i % len(pool)]; L = length*r.uniform(.85, 1.15)
        p.twig(picture, where-way*L*.5, way, face, L, box, stem, bend=bend, light=light, steps=1)

def far_crown(p, clouds, twigs, length, light, top=None, total=38, tops=1, lean=.9, turned=False):
    """The same clouds with few, large twigs: one lies on top of each, the others stand round its sides, so it is closed from above and full from every side.
    tops: cards lying on each cloud. lean: how far they tip outwards. turned: no card stands edge-on to the front or the side, where it would be a thin blade."""
    r = p.rnd; big = sum(s[0]*s[1] for _, s in clouds); share = [max(2, int(total*s[0]*s[1]/big)) for _, s in clouds]
    i = 0
    while sum(share) < total: share[i % len(share)] += 1; i += 1
    while sum(share) > total: share[share.index(max(share))] -= 1
    for k, ((at, size), count) in enumerate(zip(clouds, share)):
        at = V(at); p.branch(*p.hangs[k])
        out = V((at.x, at.y, 0)); out = out.normalized() if out.length > .3 else V((1, 0, 0)); L = min(length, size[0]*1.9)
        for i in range(count):
            a = math.atan2(out.y, out.x)+(i-1)*TAU/max(count-1, 1)+k*.4; side = V((math.cos(a), math.sin(a), 0))
            if i < tops: face = (UP+out*lean+side*.3).normalized(); where = at+UP*size[2]*.35+(side*size[0]*.35 if tops > 1 else V((0, 0, 0))); way = V((-out.y, out.x, 0)) if (i+k) % 2 else out
            else: face = (side+UP*(.45 if i % 2 else .8)).normalized(); where = at+V((side.x*size[0], side.y*size[1], size[2]*(.2 if i % 2 else -.3)))*.6; way = V((-side.y, side.x, 0))*(1 if i % 2 else -1)-UP*.2
            if turned:
                for j in (0, 1):
                    if abs(face[j]) < .65: face[j] = math.copysign(.65, face[j] if abs(face[j]) > .05 else (at[j] or 1))
                face.normalize()
            way = (way-face*way.dot(face)).normalized()
            pool = top if top and i < 2 else twigs; picture, box, stem = pool[(i+k) % len(pool)]
            p.twig(picture, where-way*L*.5, way, face, L*r.uniform(.92, 1.08), box, stem, bend=.1, light=light, steps=1)

def fork_on(path, z):
    """The point on a trunk at the height z."""
    k = next((j for j in range(len(path)-1) if path[j+1][2] >= z), len(path)-2); a, b = V(path[k][:3]), V(path[k+1][:3])
    return a.lerp(b, min(max((z-a.z)/(b.z-a.z), 0), 1))

def closer(p, like=None):
    """Put the lowest corner on the ground and make the model. like: the near model, whose width, depth and height it takes. Returns them."""
    foot = min(v.z for v in p.v); p.v = [v-V((0, 0, foot)) for v in p.v]
    size = [max(v[i] for v in p.v)-min(v[i] for v in p.v) for i in range(3)]
    if like: p.v = [V([v[i]*like[i]/size[i] for i in range(3)]) for v in p.v]; size = like
    p.build(); return size

def neem():
    bark = (.472, .508, .72, .85); trunk = [(0, 0, 0, .44), (.01, 0, .35, .30), (.05, .02, 1.5, .25), (-.02, .04, 2.8, .23), (.03, 0, 4.0, .17), (.05, 0, 5.2, .10)]
    heads = [(2.5, (2.5, .5, 4.7), (1.75, 1.6, 1.2)), (3.2, (-2.3, 1.2, 5.3), (1.75, 1.65, 1.25)), (3.4, (.5, -2.4, 5.3), (1.7, 1.6, 1.25)), (3.8, (.8, 2.3, 5.9), (1.6, 1.6, 1.2)), (4.1, (-1.4, -1.1, 6.5), (1.7, 1.6, 1.2)), (4.7, (.5, .2, 7.2), (1.75, 1.7, 1.25))]
    size = [9.2, 9.08, 8.7]; light = V((0, 0, 4.2)); leaves = [('bNeem', (.13, 1, 0, 1), .42)]
    p = Plant('Neem', 8.5, 5); p.limb(trunk, 'Neem', bark, 6); p.hangs = []
    for i, (z, at, s) in enumerate(heads):
        f = fork_on(trunk, z); at = V(at); p.hangs.append((i+1, f, (at-f).length+s[0])); p.branch(*p.hangs[i])
        g = at-f; side = V((-g.y, g.x, 0)).normalized()*(-1)**i; m = f+g*.5+side*.18-V((0, 0, .12))
        p.limb([(*f, .15), (*m, .09), (*at, .025)], 'Neem', bark, 4)
        p.limb([(*m, .065), (*(m+side*.95+V((g.x*.12, g.y*.12, .8))), .015)], 'Neem', bark, 3, alt=True)
    total = 180; big = sum(s[0]*s[1] for _, _, s in heads); share = [int(total*s[0]*s[1]/big) for _, _, s in heads]
    for i in range(total-sum(share)): share[i % len(share)] += 1
    for k, ((_, at, s), count) in enumerate(zip(heads, share)):
        p.branch(*p.hangs[k]); cloud(p, (at[0]*.92, at[1]*.92, at[2]), (s[0]*1.22, s[1]*1.22, s[2]*.8), leaves, count, 2.15, light, low=-.4, radial=.78, lift=.45, droop=.7, bend=.3)
    closer(p, size)
    p = Plant('Neem_Mid', 8.5, 5); p.limb([(0, 0, 0, .44), (.02, .01, .7, .27), (0, 0, 5.6, .12)], 'Neem', bark, 6)
    p.hangs = []
    for i, (z, at, s) in enumerate(heads):
        f = fork_on(trunk, z); p.hangs.append((i+1, f, (V(at)-f).length+s[0]))
        if i < 4: p.branch(*p.hangs[i]); p.limb([(*f, .14), (*(f.lerp(V(at), .85)), .06)], 'Neem', bark, 3, alt=True)
    far_crown(p, [(at, s) for _, at, s in heads], leaves, 3.4, light, total=36)
    closer(p, size)

def banyan():
    bark = (.44, .56, .66, .90)   # the twisted roots of the painted trunk
    leaves = [('bBanyan', (0, .68, 0, .40), .72), ('bBanyan', (.69, 1, .16, .64), .5), ('bBanyan', (0, .68, 0, .40), .72), ('bBanyan', (.61, .86, .59, .77), .2)]
    trunk = [(0, 0, 0, .62), (0, 0, 1.6, .55), (.08, -.04, 3.4, .58), (-.04, .05, 6.0, .34), (0, 0, 8.6, .12)]
    heads = [((0, .2, 9.25), (2.9, 2.9, 1.2))]
    heads += [((math.cos(a)*3.3, math.sin(a)*3.3, z), (2.55, 2.55, 1.0)) for a, z in ((TAU*i/5+.35, (8.4, 7.9, 8.6, 8.0, 8.3)[i]) for i in range(5))]
    heads += [((math.cos(a)*4.95, math.sin(a)*4.95, z), (2.15, 2.15, .9)) for a, z in ((TAU*i/6+.05, (6.4, 7.1, 6.1, 6.9, 6.3, 7.2)[i]) for i in range(6))]
    light = V((0, 0, 5.5))
    strands = ((.11, .23, .47, 1), (.27, .38, .50, .98), (.46, .56, .50, .99))   # the painted hanging roots
    for mid in (False, True):
        p = Plant('Banyan_Mid' if mid else 'Banyan', 11.0, 3)
        if mid:
            p.limb([(0, 0, 0, 1.7), (0, 0, 1.3, .85), (0, 0, 4.9, .58)], 'Banyan', bark, 5, alt=True); p.hangs = []
            for i, (at, size) in enumerate(heads):
                f = fork_on(trunk, 3.4+i % 4*.5); p.hangs.append((i+1, f, (V(at)-f).length+size[0]))
            for i in (6, 8, 10): p.branch(*p.hangs[i]); at = V(heads[i][0]); f = V((0, 0, 4.45)); p.limb([(*f, .5), (*(f.lerp(at, .9)), .1)], 'Banyan', bark, 3, alt=True)
            far_crown(p, heads, leaves, 4.5, light, total=37, turned=True)
            for k, (a, top, end) in enumerate(((.5, 5.6, 1.6), (2.2, 6.0, 2.4), (3.6, 5.4, 1.2), (5.2, 5.8, 2.0))):
                p.branch(*p.hangs[6+k]); p.petal('bBanyan', a, [(2.6, end, 1), (2.6, top, 0)], .6, strands[k % 3], light=light)
            closer(p, near); continue
        p.limb(trunk, 'Banyan', bark, 6)
        for i in range(6):   # root limbs that twist round the core, run out over the ground and end in a point
            a = TAU*i/6+.3; k = (1, .86, 1.04, .9, 1, .82)[i]; at = lambda q, r, z: (math.cos(a+q)*r, math.sin(a+q)*r, z)
            p.limb([(*at(-.1, 2.75*k, .03), .025), (*at(0, 1.35*k, .42), .34), (*at(.42, .58, 2.0), .34), (*at(.95, .40, 4.1), .22)], 'Banyan', bark, 4)
        paths = []
        def branch(i, fork_z, to, thick):
            at, size = heads[to]; f = fork_on(trunk, fork_z); e = V(at)-V((0, 0, size[2]*.25)); g = e-f; side = V((-g.y, g.x, 0)).normalized()
            p.branch(i, f, g.length+size[0])
            path = [(*f, thick), (*(f+g*.32+side*.28+V((0, 0, .15))), thick*.66), (*(f+g*.66-side*.22-V((0, 0, .1))), thick*.46), (*e, thick*.14)]
            p.limb(path, 'Banyan', bark, 3, alt=True); paths.append((i, f, g.length+size[0], path)); return path
        for i, (to, z, thick) in enumerate(((6, 3.0, .40), (7, 4.1, .36), (8, 3.3, .40), (9, 4.5, .34), (10, 3.6, .38), (11, 3.9, .36), (2, 5.0, .30), (4, 5.4, .30))): branch(i+1, z, to, thick)
        beside = (1, 7, 3, 8, 5)   # which branch each cloud of the middle ring hangs on
        for k in (1, 3, 5):   # the other clouds of the middle ring fork off the branch beside them
            i, f, reach, path = paths[beside[k-1]-1]; p.branch(i, f, reach); at = V(heads[k][0]); a = V(path[1][:3]).lerp(V(path[2][:3]), .5); p.limb([(*a, .17), (*(a.lerp(at, .92)), .04)], 'Banyan', bark, 3, alt=True)
        p.wood(); p.limb([(0, 0, 8.4, .14), (.1, .2, 9.5, .04)], 'Banyan', bark, 3, alt=True)
        for k, (which, t, end) in enumerate(((0, .92, 1.4), (1, .55, 2.4), (2, .78, 1.1), (3, .38, 2.2), (4, .88, 2.8), (5, .50, 1.3), (0, .50, 2.3), (2, .36, 1.8), (6, .60, 2.6), (1, .80, 1.6), (4, .45, 1.2), (3, .72, 3.0))):
            i, f, reach, path = paths[which]; p.branch(i, f, reach); seg = int(t*3); q = V(path[seg][:3]).lerp(V(path[seg+1][:3]), t*3-seg); r = math.hypot(q.x, q.y); top = q.z+.05
            p.petal('bBanyan', math.atan2(q.y, q.x), [(r, end, 1), (r, top, 0)], .34+.08*(k % 3), strands[k % 3], light=light)
        owner = {1: paths[beside[0]-1][:3], 2: 7, 3: paths[beside[2]-1][:3], 4: 8, 5: paths[beside[4]-1][:3]}
        big = sum(s[0]*s[1] for _, s in heads); total = (750-tris(p))//2; share = [int(total*s[0]*s[1]/big) for _, s in heads]
        for i in range(total-sum(share)): share[i % len(share)] += 1
        for k, ((at, size), count) in enumerate(zip(heads, share)):
            if k >= 6: p.branch(*paths[k-6][:3])
            elif k == 0: p.wood()
            else: p.branch(*(paths[owner[k]-1][:3] if isinstance(owner[k], int) else owner[k]))
            cloud(p, at, size, leaves, count, 2.3, light, low=-.35, radial=.8)
        near = closer(p)

def tris(p): return sum(len(f)-2 for f in p.f)

def gulmohar():
    bark = (.49, .52, .74, .86)
    green = [('bGulmohar', (.27, .77, .668, 1), .1), ('bGulmohar', (.55, 1, .535, .80), .25), ('bGulmohar', (0, .28, .262, .535), .4)]
    red = [('bGulmohar', (.40, .98, 0, .49), .8)]
    whole_green = [('bGulmohar', (.26, .79, .655, 1), .1), ('bGulmohar', (.26, .79, .655, 1), .1), ('bGulmohar', (0, .30, .262, .42), .6)]
    whole_red = [('bGulmohar', (.33, .99, 0, .505), .8)]
    trunk = [(0, 0, 0, .60), (.02, 0, .35, .38), (.14, .03, 1.3, .31), (.10, -.02, 2.3, .28), (.02, 0, 3.4, .17), (0, 0, 5.9, .06)]
    heads = [((0, 0, 6.55), (2.35, 2.35, .8))]
    heads += [((math.cos(a)*3.15, math.sin(a)*3.15, z), (1.95, 1.95, .72)) for a, z in ((TAU*i/6+.2, (5.6, 6.0, 5.45, 5.9, 5.5, 6.1)[i]) for i in range(6))]
    light = V((0, 0, 4.0))
    for mid in (False, True):
        p = Plant('Gulmohar_Mid' if mid else 'Gulmohar', 7.5, 8); p.hangs = []
        for i, (at, size) in enumerate(heads):
            f = fork_on(trunk, 2.1+i % 3*.22); p.hangs.append((i+1, f, (V(at)-f).length+size[0]))
        if mid:
            p.limb([(0, 0, 0, .48), (0, 0, 5.7, .1)], 'Gulmohar', bark, 5, alt=True)
            for i in (1, 3, 5): p.branch(*p.hangs[i]); at = V(heads[i][0]); f = p.hangs[i][1]; p.limb([(*f, .16), (*(f.lerp(at, .85)), .07)], 'Gulmohar', bark, 3, alt=True)
            far_crown(p, heads, whole_green, 3.6, light, top=whole_red, total=46, tops=2, lean=.3, turned=True); closer(p, near); continue
        p.limb(trunk, 'Gulmohar', bark, 6)
        for k, (at, size) in enumerate(heads[1:], 1):
            p.branch(*p.hangs[k]); f = p.hangs[k][1]; e = V(at)-V((0, 0, .2)); g = e-f; side = V((-g.y, g.x, 0)).normalized()*(-1)**k
            a = f+g*.36+side*.25-V((0, 0, .28)); b = f+g*.70-side*.12-V((0, 0, .12))
            p.limb([(*f, .16), (*a, .11), (*b, .075), (*e, .025)], 'Gulmohar', bark, 4)
            p.limb([(*b, .06), (*(b+side*1.0+V((g.x*.08, g.y*.08, .75))), .015)], 'Gulmohar', bark, 3, alt=True)
        total = (640-tris(p))//2; big = sum(s[0]*s[1] for _, s in heads); share = [int(total*s[0]*s[1]/big) for _, s in heads]
        for i in range(total-sum(share)): share[i % len(share)] += 1
        for k, ((at, size), count) in enumerate(zip(heads, share)):
            p.branch(*p.hangs[k]); cloud(p, at, size, green, count, 1.6, light, top=red, split=.5, low=-.3, radial=.82, lift=.6)
        near = closer(p)
