"""Tall trees built from solid wood, curved limbs and painted foliage."""
import math
from mathutils import Vector as V
from plant import Plant
from flora import px, TAU

BARK = (.47, .53, .54, .92)


def _frond(p, origin, a, length, rise, fall, half, mid, shade):
    """One arched leaf, folded along its rib like a roof. It rises from the crown heart and then falls.
    shade: the window of the frond picture it takes, so old leaves can use the yellow side."""
    d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); n = 2 if mid else 3; rows = []
    for k in range(n+1):
        t = k/n; c = origin+d*length*t*(1-.12*t)+V((0, 0, length*(rise*t-fall*t*t)))
        w = half*(.48, 1.0, .88, .12)[k] if n == 3 else half*(.42, 1.0, .12)[k]
        rows.append((c, c-s*w*.86+V((0, 0, -w*.55)), c+s*w*.86+V((0, 0, -w*.55))))
    u0, um, u1 = shade
    for k in range(n):
        v0, v1 = .91*(1-k/n), .91*(1-(k+1)/n)   # the stem is at the foot of the picture, its bare end is left out
        for side, u in ((1, u0), (2, u1)):
            q = [rows[k][0], rows[k][side], rows[k+1][side], rows[k+1][0]]; uv = ((um, v0), (u, v0), (u, v1), (um, v1))
            if side == 2: q.reverse(); uv = uv[::-1]
            up = lambda i: (V((0, 0, .9))+s*(-.45 if side == 1 else .45)+d*.3).normalized()
            p.face(q, [px('Frond', *t) for t in uv], [0 if abs(t[0]-um) < .01 else 1 for t in uv], [up(i) for i in range(4)])


def _palm(name, height, seed, lean, spread):
    """spread: how long a full frond is, in metres."""
    for mid in (False, True):
        p = Plant(name + ('_Mid' if mid else ''), height, seed); r = p.rnd
        crown = height-spread*(.47 if name == 'Palm' else .455)
        bend = lambda f: lean*f**1.7
        g = 1.3 if name == 'Palm' else 1   # the date palm has the thicker, rougher stem
        path = [(0, 0, 0, .40*g), (bend(.04), 0, .45, .25*g), (bend(.3), .02, crown*.3, .20*g),
                (bend(.55), .03, crown*.55, .17*g), (bend(.8), .02, crown*.8, .15*g), (lean, 0, crown, .15*g)]
        if name == 'Palm' and not mid:   # old leaf feet make the date palm's stem rough, ring by ring
            f = [0, .07, .18, .32, .46, .60, .74, .87, 1]; knobs = [(bend(q), .02, crown*q, (.205 if i % 2 else .178)*(1.1-.2*q)*(1.3 if i else 2.2)) for i, q in enumerate(f)]
            p.limb(knobs, name, BARK, 5)
        else: p.limb(path if not mid else [(0, 0, 0, .27*g), path[3], path[5]], name, BARK, 4 if mid else 6)
        heart = V((lean, 0, crown))
        # young: up and out. full: out and arching down. old: hanging beside the trunk.
        tiers = (((3, 1.25, .80, .74, .19), (4, .55, .95, 1.0, .25), (3, -.20, .95, .92, .23)) if mid else
                 ((7, 1.25, .80, .74, .19), (10, .60, .95, 1.0, .23), (7, -.05, .88, .92, .22)))
        n = 0
        for tier, (count, rise, fall, size, width) in enumerate(tiers):
            for j in range(count):
                n += 1; a = n*2.39996 if mid else TAU*j/count+(.0, .31, .52)[tier]+r.uniform(-.1, .1); L = spread*size*r.uniform(.9, 1.08)*(1.11 if mid and name == 'Coconut' else 1)
                start = heart+V((math.cos(a)*.08, math.sin(a)*.08, (.16, .04, -.08)[tier])); p.branch(n, start, L)
                _frond(p, start, a, L, rise*r.uniform(.88, 1.12), fall, L*width*(1.9 if mid else 1), mid,
                       (.06, .5, .94) if tier < 2 else (.16, .5, .84))
        p.wood()
        if not mid:
            p.mass(heart+V((0, 0, .02)), (.24, .24, .40), name, (.52, .54, .27, .30) if name == 'Palm' else (.49, .51, .33, .36), heart-V((0, 0, 1)), 5)   # the crown heart
            u0, u1, v0, v1 = (.42, .50, .315, .42) if name == 'Palm' else (.34, .48, .345, .54)   # the dry leaf painted under the crown
            for j in range(3):
                a = TAU*j/3+.9; d = V((math.cos(a), math.sin(a), 0)); side = V((-d.y, d.x, 0)); L = spread*(.50, .44, .56)[j]; low = heart+V((0, 0, -.45)); p.branch(30+j, low, L)
                rows = [(low+d*far+V((0, 0, -drop*L)), w*spread) for far, drop, w in ((.06, -.12, .04), (.36, .45, .12), (.42, 1.05, .05))]
                for k in range(2):
                    (c0, w0), (c1, w1) = rows[k], rows[k+1]; t0, t1 = v0+(v1-v0)*k/2, v0+(v1-v0)*(k+1)/2
                    for sgn, ue in ((-1, u0), (1, u1)):
                        um = (u0+u1)/2; q = [c0, c0+side*sgn*w0-d*w0*.5, c1+side*sgn*w1-d*w1*.5, c1]; uv = [(um, t0), (ue, t0), (ue, t1), (um, t1)]
                        if sgn > 0: q.reverse(); uv.reverse()
                        p.face(q, [px(name, *t) for t in uv], [.2]*4, [d+V((0, 0, .5))]*4)
            nut = (.517, .307) if name == 'Palm' else (.551, .318)   # the lit face of a painted nut
            p.wood()
            for j in range(5):   # each lit round its own middle, so it reads as a ball
                a = TAU*j/5+.2; far = .44 if j % 2 else .34; g = .88 if name == 'Palm' else 1
                low = (1.15 if name == 'Coconut' else .92)+.2*(j % 3); axis = V((bend(1-low/crown)-lean, 0, -low))   # below the lowest leaves, round the leaning stem
                at = heart+axis+V((far*math.cos(a), far*math.sin(a), 0))
                p.mass(at, (.25*g, .25*g, .30*g), name, (nut[0]-.014, nut[0]+.014, nut[1]-.010, nut[1]+.010), at+V((0, 0, -.1)), 5)
        p.build()


def palm():
    _palm('Palm', 9.5, 4, .25, 2.9)


def coconut():
    _palm('Coconut', 12.5, 12, 1.0, 4.1)


SPRAYS = [((.54, 1, .372, .485), .60), ((.475, .06, .445, .578), .50), ((.53, .97, .25, .355), .92)]   # free branches in the picture and how high their stem starts


def pine():
    bark = (.475, .525, .66, .93)
    for mid in (False, True):
        p = Plant('Pine_Mid' if mid else 'Pine', 13, 22); r = p.rnd
        p.limb([(0, 0, 0, .40), (0, 0, .5, .29), (.03, 0, 4.5, .23), (-.02, .02, 8.5, .15), (0, 0, 12.2, .05)] if not mid else [(0, 0, 0, .36), (0, 0, 12.2, .05)], 'Pine', bark, 4 if mid else 6)
        storeys = 6 if mid else 7; n = 0
        for i in range(storeys):
            f = i/(storeys-1); z = 4.6+f*6.6; reach = (3.1-1.9*f**1.2)*(1, .84, 1.06, .92)[i % 4]; count = (5 if i < 2 else 4) if mid else 5 if f < .7 else 4
            for j in range(count):
                n += 1; a = TAU*j/count+i*1.1+r.uniform(-.2, .2); d = V((math.cos(a), math.sin(a), 0)); side = V((-d.y, d.x, 0)); L = reach*r.uniform(.82, 1.12); at = V((0, 0, z+r.uniform(-.35, .35))); rise = r.uniform(.02, .22)+.25*f; along = d+V((0, 0, rise)); p.branch(n, at, L)
                (box, stem) = SPRAYS[n % 3]; light = (0, 0, at.z-2.2); roll = r.uniform(.25, .5)*(1 if n % 2 else -1)
                if not mid: p.limb([(*at, .07), (*(at+along*L*.6), .02)], 'Pine', bark, 3)
                p.twig('Pine', at+d*.05, along, V((0, 0, 1))+side*roll, L, box, stem, .10, light, 1 if mid else 2)
                box, stem = SPRAYS[(n+1) % 3]; p.twig('Pine', at+d*.05, along+V((0, 0, .06)), V((0, 0, .55))-side*(1.5 if roll > 0 else -1.5), L*(1.0 if mid else .86), box, stem, .05, light, 1)
        p.branch(99, (0, 0, 11), 2.2)
        foot = ((.2, .135), (.34, .19), (.42, .15), (.55, .19), (.66, .145), (.8, .17)) if not mid else ((.2, .14), (.5, .19), (.8, .15))   # ragged, so no straight cut shows
        for j in range(2 if mid else 3):   # the painted top, upright, so the tree ends in needles
            a = TAU*j/(4 if mid else 6)+.2; d = V((math.cos(a), math.sin(a), 0)); w = 2.5; h = w*468*.19/(243*.60); lo = 13.05-h; q = list(foot)+[(.8, 0), (.2, 0)]; side = [(u-.5)/.6 for u, v in q]
            p.face([d*w*x+V((0, 0, lo+h*(1-v/.19))) for x, (u, v) in zip(side, q)], [px('Pine', u, v) for u, v in q], [.4 if v else 1 for u, v in q], [d*(1 if x > 0 else -1)+V((0, 0, .8)) for x in side])
        p.build()


def _bow(a, start, reach, drift, angles, upper):
    """The points of a stilt root on a true bow. It leaves the trunk at the height `start`, goes out, and comes down `reach` away.
    angles: how steeply each piece climbs, in degrees, so no joint bends sharply. upper: how many pieces run outwards; the rest run down."""
    c = [math.cos(math.radians(q)) for q in angles]; s = [math.sin(math.radians(q)) for q in angles]; C, S, D, T = sum(c[:upper]), sum(s[:upper]), sum(c[upper:]), sum(s[upper:])
    one = (reach*T+start*D)/(C*T-S*D); two = (-start-one*S)/T; far, z = .1, start; out = [V((math.cos(a)*far, math.sin(a)*far, z))]
    for k in range(len(angles)):
        l = one if k < upper else two; far += l*c[k]; z += l*s[k]; b = a+drift*((k+1)/len(angles))**2; out.append(V((math.cos(b)*far, math.sin(b)*far, z-.04*(k == len(angles)-1))))
    return out

def _cloud(p, at, size, count, length, light):
    """Small twigs laid like roof tiles over one flat cloud of leaves, with no solid heart."""
    at = V(at); r = p.rnd; turn = r.random()*TAU; up = V((0, 0, 1))
    for i in range(count):
        z = 1-(i+.5)/count*1.45; a = turn+i*2.39996; c = math.sqrt(max(0, 1-z*z)); n = V((math.cos(a)*c, math.sin(a)*c, z))
        where = at+V((n.x*size[0], n.y*size[1], n.z*size[2]))*.8; out = V((math.cos(a), math.sin(a), 0))
        face = (n+up*.55+V((r.uniform(-.3, .3), r.uniform(-.3, .3), 0))).normalized()
        way = out+V((-out.y, out.x, 0))*r.uniform(-.9, .9)-up*.4; way = (way-face*way.dot(face)).normalized(); L = length*r.uniform(.85, 1.15)
        p.twig('bLeaf', where-way*L*.5, way, face, L, (.2, 1, 0, .62), .5, bend=.2, light=light, steps=1)

def mangrove():
    bark = (.47, .53, .62, .70); light = V((0, 0, 4.6))
    # one broad dome that starts low: a cap, a ring round it and a lower ring between. Turn, distance, height, width, depth, share of the twigs
    heads = [(0, 0, 5.3, 1.8, .7, 24)]+[(TAU*i/5+.3, 1.7, (4.25, 4.0, 4.5, 4.1, 4.3)[i], 1.4, .8, 15) for i in range(5)]+[(TAU*i/5+.93, 1.95, (2.95, 3.2, 2.8, 3.1, 2.9)[i], 1.2, .6, 8) for i in range(5)]
    for mid in (False, True):
        p = Plant('Mangrove_Mid' if mid else 'Mangrove', 6.2, 31); r = p.rnd; p.wood()
        if not mid:   # start height, reach: no two alike
            for i, (start, reach) in enumerate(((1.0, 1.6), (1.9, 2.75), (1.4, 2.15), (2.0, 2.4), (.7, 1.2), (1.7, 2.85), (1.95, 1.85), (1.15, 2.0), (1.55, 2.6))):
                a = TAU*i/9+r.uniform(-.22, .22); drift = r.uniform(.3, .65)*(1 if i % 2 else -1); path = _bow(a, start, reach, drift, (14, -9, -33, -57, -80), 3)
                p.limb([(*q, .125*(1-.62*k/5)) for k, q in enumerate(path)], 'Mangrove', bark, 3, alt=True)
                if i in (1, 3, 5, 6, 8):   # a side fork that bows down on its own, across its neighbour
                    e = path[2]; b = math.atan2(e.y, e.x)-drift*2.0; out = V((math.cos(b), math.sin(b), 0)); step = (e.z+.04)/1.932   # three equal pieces, 15, 45 and 75 degrees down
                    fork = [e]
                    for q in (15, 45, 75): fork.append(fork[-1]+(out*math.cos(math.radians(q))-V((0, 0, math.sin(math.radians(q)))))*step)
                    p.limb([(*q, w) for q, w in zip(fork, (.065, .055, .045, .032))], 'Mangrove', bark, 3, alt=True)
        else:   # flat bowed strips
            for i in range(5):
                a = TAU*i/5+.3+r.uniform(-.2, .2); path = _bow(a, (1.9, 1.35, 2.05, 1.55, 1.7)[i], (2.8, 2.3, 2.6, 2.85, 2.45)[i], .4*(1 if i % 2 else -1), (12, -20, -50, -78), 2); W = (.34, .29, .24, .19, .14)
                d = V((math.cos(a), math.sin(a), 0)); across = []
                for k in range(5):   # one width line for each joint, shared by both pieces, so they meet
                    n = (path[min(k+1, 4)]-path[max(k-1, 0)]).normalized(); across.append((d*-n.z+V((0, 0, n.dot(d)))).normalized()*W[k]/2)
                for k in range(4):
                    p.face([path[k]-across[k], path[k+1]-across[k+1], path[k+1]+across[k+1], path[k]+across[k]], [px('Mangrove', u, v) for u, v in ((.47, .70), (.47, .62), (.53, .62), (.53, .70))], None, [V((-d.y, d.x, .6))]*4)
        for i in range(4 if mid else 5):   # the painted tangle of finer roots, bowed outwards round the middle
            a = TAU*i/(4 if mid else 5)+.75; box = ((.10, .72), (.34, .96), (.16, .78), (.24, .88), (.20, .80))[i]; R = 1.5 if i % 2 else 1.8
            path = [(.12, 2.05, 0), (R*.55, 1.85, .2), (R*.85, 1.38, .45), (R, .75, .7), (R*1.06, -.03, 1)]
            p.petal('Mangrove', a, [path[0], path[2], path[3], path[4]] if mid else path, [R*f for f in ((.5, 1.45, 1.7, 1.8) if mid else (.45, 1.0, 1.4, 1.6, 1.7))], (*box, .66, .998), (0, 0, 1.0), i % 2 == 1)
        p.limb([(0, 0, 0, .06), (.07, .03, 1.6, .24), (-.09, -.05, 2.6, .22), (.04, .02, 3.6, .14)] if not mid else [(0, 0, 0, .09), (0, 0, 3.4, .2)], 'Mangrove', bark, 4 if mid else 5)
        for i, (a, far, z, width, deep, count) in enumerate(heads):
            at = V((math.cos(a)*far, math.sin(a)*far, z)); f = V((0, 0, 2.05+.2*(i % 4))); p.branch(i+1, f, (at-f).length+width)
            if not mid:
                if i < 6: e = at-V((0, 0, .15)); m = f+(e-f)*.5+V((-math.sin(a)*(.2 if i % 2 else -.2), math.cos(a)*(.2 if i % 2 else -.2), .12)); p.limb([(*f, .11), (*m, .07), (*e, .025)], 'Mangrove', bark, 3, alt=True)
                _cloud(p, at, (width, width, deep), count, 1.2, light)
        if mid: p.branch(1, (0, 0, 2.6), 3.6); _cloud(p, (0, 0, 4.05), (3.17, 3.3, 1.9), 39, 2.3, light)
        p.build()
