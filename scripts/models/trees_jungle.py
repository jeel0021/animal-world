"""Dense jungle canopy and soft banana clumps, each with a cheaper middle step."""
import math
from mathutils import Vector as V
from plant import Plant
from flora import px, TAU


def _jungle_mid(p, bark, heads):
    """The same dome from far: trunk ending inside it, four roots, and long twigs laid over each other."""
    p.limb([(0, 0, 0, 1.95), (.07, .05, 2.7, 1.04), (.02, .08, 6.0, .72), (.04, 0, 10.4, .30)],
           'JungleTree', bark, 5, alt=True)
    for i in range(4):
        a = TAU*(i+.13)/4; d = V((math.cos(a), math.sin(a), 0))
        side = V((-d.y, d.x, 0))
        # A low ridge running out from the foot, closed down to the ground.
        high, bend, end = d*1.05+V((0, 0, 2.1)), d*2.15+V((0, 0, .55)), d*3.4
        for sign in (1, -1):
            low_in = d*1.6+side*.55*sign
            for tri in ((low_in, bend, high), (low_in, end, bend)):
                if (tri[1]-tri[0]).cross(tri[2]-tri[0]).dot(side*sign) < 0:
                    tri = (tri[0], tri[2], tri[1])
                p.face(tri, [px('JungleTree', bark[0]+(bark[1]-bark[0])*(q-low_in).dot(d)/1.8,
                                bark[3]-(bark[3]-bark[2])*q.z/2.1) for q in tri])
    at = V((0, 0, 11.25)); size = V((4.65, 4.55, 3.55)); count = 37; low = -.93
    for i in range(count):
        z = 1-(i+.5)/count*(1-low); a = i*2.39996; c = math.sqrt(1-z*z)
        n = V((math.cos(a)*c, math.sin(a)*c, z)); q = at+V((n.x*size.x, n.y*size.y, n.z*size.z))*.74
        near = min(range(len(heads)), key=lambda k: (V(heads[k][:3])-q).length)
        fork = V((.04, .04, 7.0+near*.22)); p.branch(near+1, fork, (q-fork).length+2.2)
        side = n.cross(V((0, 0, 1))).normalized(); down = side.cross(n)
        if down.z > 0:
            down = -down
        turn = (-.9, .1, 1.0, -.3, .6)[i % 5]; t = down*math.cos(turn)+side*math.sin(turn)
        length = 4.4
        p.twig('bLeaf', q-t*length*.42, t*.86+n*.5, n, length, (.1, 1, 0, .62), .50,
               light=(0, 0, 7.1), steps=1)


def jungle_tree():
    heads = [
        (3.4, .2, 9.4, 2.0), (-3.2, .5, 10.1, 2.1), (.3, 3.2, 10.0, 2.0),
        (.2, -3.2, 10.7, 2.0), (2.8, 2.6, 11.5, 2.0), (-2.5, -2.5, 11.7, 2.0),
        (0, 0, 12.0, 2.6), (1.0, 1.0, 13.2, 1.7), (-1.2, -.4, 13.5, 1.55),
    ]
    bark = (.37, .62, .52, .92)
    leaf = (.20, .56, .03, .17)
    for mid in (False, True):
        p = Plant('JungleTree_Mid' if mid else 'JungleTree', 15, 39)
        p.wood()
        trunk = [(0, 0, 0, 1.52), (.04, 0, 1.2, 1.20), (.08, .05, 3, 1.00),
                 (.02, .12, 5.3, .79), (0, .04, 7.5, .57), (.04, 0, 9.9, .24)]
        if mid:
            _jungle_mid(p, bark, heads)
        else:
            p.limb(trunk, 'JungleTree', bark, 6)
            for i in range(7):
                a = TAU*(i+.13)/7; d = V((math.cos(a), math.sin(a), 0))
                root = [(d.x*3.45, d.y*3.45, .055, .055),
                        (d.x*2.3, d.y*2.3, .38, .28),
                        (d.x*.95, d.y*.95, 2.4, .49),
                        (d.x*.5, d.y*.5, 4.1, .33)]
                p.limb(root, 'JungleTree', bark, 3, alt=True)
            for i, (x, y, z, r) in enumerate(heads):
                at = V((x, y, z)); fork = V((.04, .04, 7.0+i*.22))
                p.branch(i+1, fork, (at-fork).length+r)
                p.limb([(*fork, .34), (*(fork+(at-fork)*.55), .24),
                        (*(at-V((0, 0, r*.25))), .09)], 'JungleTree', bark, 3, alt=True)
                p.mass(at, (r*.67, r*.60, r*.55), 'JungleTree', leaf,
                       (0, 0, 7.1), 3)
                p.leafy(at, (r*.91, r*.87, r*.79), [('bLeaf', (.1, 1, 0, .62), .50)],
                        13, 2.2, (0, 0, 7.1), low=-.85, steps=1)
        if not mid:
            # A vine hugs the trunk; narrow foliage rises on one side only.
            for i in range(8):
                z = 1.8+i*.61; p.branch(40+i, (.70, -.45, z), .8)
                p.twig('bLeaf', (.70, -.45, z), (.35, -.08, .8),
                       (0, -1, .2), .65, (.08, .95, 0, .62), .5, steps=1)
            for i in range(4):
                x, y, z, _ = heads[i]; p.branch(60+i, (x, y, z-.5), 2.5)
                p.limb([(x, y, z-.5, .025), (x+.12, y+.08, z-1.6, .022),
                        (x+.19, y+.02, z-2.4, .01)], 'JungleTree', bark, 3, alt=True)
        if not mid:
            # Short boughs fill the two quarters no cloud reaches, seen from above.
            for i, (at, count) in enumerate(((V((-2.4, 2.4, 11.3)), 16), (V((2.5, -2.3, 10.9)), 12))):
                fork = V((.04, .04, 8.6)); p.branch(70+i, fork, (at-fork).length+1.8)
                p.limb([(*fork, .22), (*at, .07)], 'JungleTree', bark, 3, alt=True)
                p.leafy(at, (1.9, 1.9, 1.4), [('bLeaf', (.1, 1, 0, .62), .50)],
                        count, 2.2, (0, 0, 7.1), low=-.6, steps=1)
        p.build()


def _banana_leaf(p, root, direction, length, width, mid=False, roll=0):
    """A curved, shallow V leaf, with a single leaf window across its full width."""
    d = V(direction).normalized(); side = V((-d.y, d.x, 0)).normalized()*math.cos(roll)+V((0, 0, math.sin(roll))); base = V(root)
    # The tip drops below the shoulder while the stem rises out of the crown.
    rows = []
    segments = 2 if mid else 3
    for j in range(segments+1):
        t = j/segments; q = base+d*length*t+V((0, 0, .70*math.sin(math.pi*t)-.62*t*t))
        w = width*((.30 if mid else .10) if j == 0 else (.45 if mid else .035) if j == segments else .90)
        rows.append((q, q+side*w/2+V((0, 0, -.25*w)),
                     q-side*w/2+V((0, 0, -.25*w))))
    # Map each panel to the upper banana leaf window, avoiding the stem and flower.
    for j in range(segments):
        a, l, r = rows[j]; b, ll, rr = rows[j+1]
        u0, u1 = .08+.87*j/segments, .08+.87*(j+1)/segments
        if mid:
            p.face([l, ll, rr, r], [px('Banana', u0, .10), px('Banana', u1, .10),
                                     px('Banana', u1, .40), px('Banana', u0, .40)],
                   [.8, 1, 1, .8])
        else:
            p.face([a, b, ll, l], [px('Banana', u0, .27), px('Banana', u1, .27),
                                   px('Banana', u1, .10), px('Banana', u0, .10)],
                   [0, .2, 1, .8])
            p.face([r, rr, b, a], [px('Banana', u0, .40), px('Banana', u1, .40),
                                   px('Banana', u1, .27), px('Banana', u0, .27)],
                   [.8, 1, .2, 0])


def banana():
    bark = (.46, .58, .47, .92)
    # Each stem: foot, top, radius at the foot. The side stems lean away from the main one.
    stems = [((0, 0), (.02, .10, 2.65), .125), ((.27, -.20), (.66, -.46, 1.78), .095),
             ((-.22, .24), (-.54, .60, 1.40), .085)]
    for mid in (False, True):
        p = Plant('Banana_Mid' if mid else 'Banana', 3.6, 23)
        p.wood()
        for i, ((x, y), top, r) in enumerate(stems):
            foot = V((x, y, 0)); top = V(top); half = foot.lerp(top, .5)+V(((x-top.x)*.12, (y-top.y)*.12, 0))
            path = [(*foot, r), (*half, r*.66), (*top, .018)]
            p.limb([path[0], path[-1]] if mid else path, 'Banana', bark, 3 if mid else 5, alt=True)
            if not mid:
                # Old leaf sheaths peel off the stem, pointed ends up.
                for k, (at, turn) in enumerate(((.16, 0), (.32, 2.4), (.48, 4.4)) if i == 0 else
                                               (((.22, 1.0), (.44, 3.9)) if i == 1 else ((.30, 2.0),))):
                    o = V((math.cos(turn), math.sin(turn), 0)); s = V((-o.y, o.x, 0))
                    c = foot.lerp(top, at); w = r*(1-at*.6)
                    p.face([c+o*w*.7+s*w, c+o*w*.7-s*w, c+o*(w+.11)+V((0, 0, .36))],
                           [px('Banana', .47, .80), px('Banana', .57, .80), px('Banana', .52, .62)])
        if mid:
            leaves = [(0, 20, 1.66), (0, 108, 1.55), (0, 200, 1.66), (0, 288, 1.50),
                      (1, -95, 1.15), (1, -35, 1.05), (1, 35, 1.15), (2, 150, 1.10), (2, 240, 1.05)]
            for i, (k, turn, length) in enumerate(leaves):
                top = V(stems[k][1]); a = math.radians(turn)
                p.branch(k*10+i+1, top-V((0, 0, .12)), 1.65)
                _banana_leaf(p, top-V((0, 0, .14-.09*(i % 3))), (math.cos(a), math.sin(a), .23), length,
                             .98 if k == 0 else .74, True, (.65, -.55, .50)[i % 3])
            # The young leaf that stands up in the middle of the main head.
            top = V(stems[0][1]); p.branch(9, top-V((0, 0, .12)), 1.2)
            _banana_leaf(p, top-V((0, 0, .25)), (.45, -.3, .62), .95, .66, True, .7)
        else:
            for stem_i, count in enumerate((7, 4, 3)):
                top = V(stems[stem_i][1])
                for i in range(count):
                    a = TAU*(i+.17*stem_i)/count+.11; d = V((math.cos(a), math.sin(a), .23))
                    p.branch(stem_i*10+i+1, top-V((0, 0, .12)), 1.65)
                    _banana_leaf(p, top-V((0, 0, .12-.09*(i % 3))), d,
                                 (1.50 if i % 3 else 1.66) if stem_i == 0 else .95,
                                 .68 if stem_i == 0 else .43)
            # A drooping flower is anchored below the main leaf whorl.
            p.branch(30, (.02, .1, 2.5), .85)
            p.limb([(.02, .1, 2.5, .025), (.14, .08, 2.03, .025),
                    (.17, .07, 1.72, .045)], 'Banana', bark, 3, alt=True)
            p.mass((.17, .07, 1.71), (.13, .13, .21), 'Banana',
                   (.37, .63, .10, .31), (0, 0, 1.5), 3)
        p.build()
