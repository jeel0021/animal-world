"""Small mechanical parts measured in metres, from the ground and centre."""
from math import cos, sin, pi
from prop_views import V


def loop(d, centre, radius, thickness, count, paint, wheel=False):
    """Closed ring in the plane of a valve wheel or a cart wheel."""
    rings = []
    for i in range(count):
        a = 2*pi*i/count
        radial = V((0,sin(a),cos(a))) if wheel else V((sin(a),0,cos(a)))
        axis = V((1,0,0)) if wheel else V((0,-1,0))
        rings.append([centre+radial*(radius+r)+axis*t for r,t in thickness])
    d.m.loft(rings+[rings[0]],paint,caps=False)


def pipe_rack(d):
    m = d.m
    patina = d.strip('F',.037,.36,.073,.91)
    beam = d.strip('F',.16,.026,.45,.071)
    for x in (-2.22,2.22):
        for y in (-.49,.49):
            m.box((x-.28,y-.1486494,0),(x+.28,y+.1486494,.145),d.strip('F',.012,.954,.106,.982))
            m.box((x-.105,y-.1,.14),(x+.105,y+.1,2.96),patina)
            m.tube([(x,y,2.40),(x*.774,y,2.95)],.078,4,patina)
        m.box((x-.1,-.59,2.945),(x+.1,.59,3.1333332),d.strip('R',.14,.031,.86,.072))
    for y in (-.49,.49):
        m.box((-2.40,y-.105,2.94),(2.40,y+.105,3.1333332),beam)
    # Two saddles run up to the beams and support the three pipes.
    for x in (-1.70,1.17):
        m.box((x-.062,-.42,0),(x+.062,-.138,2.96),patina)
    # The return elbows disappear behind the right posts on the upper
    # courses and behind the left post at the bottom.
    for z,v,x,sign in [(2.25,.295,.44,1),(1.48,.53,-.76,1),(.73,.77,.49,-1)]:
        metal = d.strip('F',.162,v-.036,.314,v+.036)
        collar = d.strip('B',.42,v-.042,.56,v+.042)
        m.tube([(-2.26*sign,0,z),(1.78*sign,0,z),(1.94*sign,0,z-.045),
                (2.055*sign,0,z-.16),(2.10*sign,0,z-.33),(2.10*sign,0,z-.53)],.174,8,metal)
        m.tube([(1.61*sign,0,z),(1.74*sign,0,z)],.219,8,collar)
        m.tube([(2.10*sign,0,z-.51),(2.10*sign,0,z-.42)],.211,8,collar)
        m.tube([(x,0,z),(x,-.603,z+.44)],.063,5,metal)
        c = V((x,-.59,z+.44))
        loop(d,c,.207,[(.04,-.033),(.04,.033),(-.04,0)],8,metal)
        for axis in (V((.20,0,0)),V((0,0,.20))):
            m.tube([c-axis,c+axis],.027,3,metal)


def traffic_light(d):
    m = d.m
    steel = d.strip('B',.18,.02,.82,.31)
    def case(pts,q):
        if abs(q.y)>.7:
            return d.project('F' if q.y<0 else 'B',pts)
        if abs(q.z)>.7:
            return d.strip('T' if q.z>0 else 'U',.08,.065,.92,.27)(pts,q)
        return d.strip('R',.60,.036,.89,.302)(pts,q) if q.x>0 else d.strip('L',.1,.03,.36,.30)(pts,q)
    m.box((-.29110628,.043,3.31),(.29110628,.39533621,5),case)
    m.lathe((0,.115,0),(0,0,1),[(0,.269),(.078,.269),(.092,.178),
            (.23,.149),(.31,.093),(3.33,.093)],8,
            lambda pts,q: d.strip('F',.22,.959,.78,.983)(pts,q) if abs(q.z)>.6 else
            d.project('F' if q.y<0 else 'B',pts),caps=True)
    for z,v in [(4.70,.062),(4.17,.169),(3.64,.275)]:
        def lens(pts,q):
            if q.y<-.9:
                return [d.uv('F',.5+p.x/.646,v-(p.z-z)/5) for p in pts]
            return steel(pts,q)
        m.tube([(0,.047,z),(0,.002,z)],.195,12,lens)
        # The brow reaches farther out at the crown than at its corners.
        arcs = []
        for i in range(9):
            a = pi*i/8
            arcs.append([(r*cos(a),y,z+r*sin(a)) for r,y in
                         ((.22,.05),(.22,-.106-.08727548*sin(a)),
                          (.194,-.106-.08727548*sin(a)),(.194,.05))])
        m.loft(arcs,steel)
