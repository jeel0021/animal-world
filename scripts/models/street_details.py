"""Profiles in metres. Retain the old bounds, including off-centre handles."""
from math import pi, sin, cos
from prop_details import loop, V


def side(q):
    i = max(range(3),key=lambda k:abs(q[k]))
    return ('LR','FB','TT')[i][q[i]>0]


def kettle(d):
    m = d.m
    x = -.041455403
    radius = .134852216
    def copper(pts,q):
        k = side(q)
        if k=='T':
            return [d.uv(k,.447+(p.x-x)*2.52,.50-3.24*p.y) for p in pts]
        if k=='R' and max(p.z for p in pts)<.357:
            return d.strip('R',.13,.46,.32,.67)(pts,q)
        return d.project(k,pts)
    def burner(pts,q):
        k = side(q)
        if k=='T': return d.strip('L',.18,.866,.81,.925)(pts,q)
        if k=='F': return [d.uv(k,.38+(p.x-x)*2.68,min(.934,1-2*p.z)) for p in pts]
        return d.strip(k,.18,.848,.82,.936)(pts,q)
    m.box((x-radius,-radius,.025),(x+radius,radius,.096),burner)
    for sx in (-1,1):
        for sy in (-1,1):
            a,b = x+sx*.111,sy*.111
            m.box((a-.021,b-.021,0),(a+.021,b+.021,.027),d.strip('F',.052,.928,.13,.981))
    m.lathe((x,0,0),(0,0,1),[(.094,.106),(.139,.106),(.147,radius),(.276,radius),
            (.302,.104),(.349,.097),(.366,.069),(.372,.016),(.397,.019)],12,copper,caps=True)
    rim = d.strip('F',.32,.011,.43,.030)
    handle = len(m.v)
    m.tube([(x+u,0,z) for u,z in [(-.108,.298),(-.11,.368),(-.123,.422),
            (-.112,.451),(-.076,.477),(-.036,.492),(.036,.492),(.076,.477),
            (.112,.451),(.123,.422),(.11,.368),(.108,.298)]],.009,4,rim)
    # Align the handle crown to the original overall height.
    rise = .505391896-max(p.z for p in m.v[handle:])
    for p in m.v[handle:]: p.z += rise
    def neck(pts,q):
        k = side(q)
        if min(p.x for p in pts)>.188:
            return [d.uv('R',.5+p.y*2.25,.378-(p.z-.327)*1.47) for p in pts]
        if k=='R': return d.strip('R',.459,.484,.525,.566)(pts,q)
        if k=='T': return d.strip(k,.81,.468,.935,.535)(pts,q)
        if k=='L': return d.strip(k,.22,.46,.78,.61)(pts,q)
        return (d.strip(k,.797,.471,.852,.538) if k=='F' else d.strip(k,.155,.45,.205,.54))(pts,q)
    m.tube([(u,0,z) for u,z in [(.077,.218),(.108,.224),(.128,.24),(.14,.266),
            (.148,.295),(.158,.316),(.172,.327),(.188172519,.327)]],
            [.027,.024,.022,.020,.018,.016,.013,.012],7,neck)
    for sign in (-1,1):
        a=x+sign*.105
        m.box((a-.013,-.014,.293),(a+.013,.014,.325),rim)


def hand_pump(d):
    m = d.m
    x = -.057
    def casing(pts,q):
        k = side(q)
        if k=='T':
            return [d.uv(k,.477+(p.x-x)*1.11,.5-p.y*2.87) for p in pts]
        return d.project(k,pts)
    m.lathe((x,0,0),(0,0,1),[(0,.179151878),(.059,.179151878),(.061,.109),
            (.193,.109),(.195,.127),(.224,.127),(.228,.103),(.99,.103),
            (.994,.132),(1.055,.132)],8,casing,caps=True)
    def spout(pts,q):
        k = side(q)
        if k=='T': return d.strip(k,.047,.455,.245,.57)(pts,q)
        if k in 'FB':
            return (d.strip(k,.09,.339,.29,.404) if k=='F' else d.strip(k,.65,.361,.87,.418))(pts,q)
        return d.strip(k,.28,.43,.65,.47)(pts,q)
    m.tube([(-.137,0,.835),(-.393,0,.835),(-.427,0,.828),(-.454,0,.809),
            (-.473,0,.782),(-.480379951,0,.748),(-.480379951,0,.708)],.05,8,spout)
    def lever(pts,q):
        k = side(q)
        if k=='T': return d.strip(k,.52,.445,.96,.53)(pts,q)
        if k in 'LR': return d.strip(k,.478,.10,.532,.48)(pts,q)
        return (d.strip(k,.61,.065,.645,.13) if k=='F' else d.strip(k,.312,.058,.361,.105))(pts,q)
    handle = len(m.v)
    m.tube([(x,0,1.047),(x,0,1.269),(.034,0,1.289),(.093,0,1.266),
            (.149,0,1.196),(.20,0,1.038),(.261,0,.851),(.34,0,.704),
            (.425,0,.611),(.477,0,.577),(.493,0,.557),(.493,0,.539)],
           [.027]*9+[.029,.023179025,.015],4,lever)
    # Fit the round grip to the measured end of the lever.
    delta = .516179025-max(p.x for p in m.v[handle:])
    for p in m.v[handle:]:
        if p.x>.44: p.x += delta
    m.tube([(x,-.047,1.269207612),(x,.047,1.269207612)],.059,8,casing)


def hand_cart(d):
    m = d.m
    def boards(pts,q):
        k = side(q)
        if k=='T':
            return [d.uv(k,.5+.586*p.x,.99-.92*(.5+p.y/1.7063)) for p in pts]
        if k=='B': return [d.uv(k,.5-p.x/1.314,.351+(.82-p.z)*.65) for p in pts]
        if k in 'RL':
            return [d.uv(k,.74-(p.y+.853)*.562 if k=='L' else .025+(p.y+.853)*.543,
                         (.125 if k=='L' else .115)+(.82-p.z)*.545) for p in pts]
        return d.project(k,pts)
    m.box((-.657025576,-.853137255,.70),(.657025576,.41,.82),boards)
    m.tube([(-.64,-.195,.38),(.64,-.195,.38)],.027,6,d.strip('F',.32,.593,.68,.619))
    for sign in (-1,1):
        x = sign*.479
        m.box((sign*.36-.046,-.57,.37),(sign*.36+.046,.175,.715),d.strip('R',.118,.191,.192,.245))
        centre = V((x,-.195,.38))
        def tyre(pts,q):
            if abs(q.x)>.9:
                k = 'R' if q.x>0 else 'L'
                u,v,r = (.386,.60,.40) if k=='R' else (.626,.60,.39)
                return [d.uv(k,u+(.584 if k=='R' else -.584)*(p.y+.195),v-r*(p.z-.38)/.38) for p in pts]
            # Unroll the running surface along the red iron band. Adjacent
            # tread segments share their edges, including at the quarter turns.
            k = 'F' if q.y<0 else 'B'
            u = .135 if (sign<0)==(k=='F') else .865
            return [d.uv(k,u+(.42 if k=='F' else -.42)*(p.x-x),
                         (.599 if k=='F' else .73)-(.86 if k=='F' else .573)*(p.z-.38)) for p in pts]
        loop(d,centre,.38,[(0,-.036),(0,.036),(-.049,.036),(-.049,-.036)],20,tyre,True)
        for i in range(10):
            angle = i*pi/5
            tip = centre+V((0,sin(angle),cos(angle)))*.347
            m.tube([centre,tip],.021,3,d.strip('R',.379,.29,.393,.474) if sign>0 else d.strip('L',.616,.29,.633,.48))
        def hub(pts,q):
            if abs(q.x)>.9: return tyre(pts,q)
            return d.strip('F',.089,.57,.111,.629)(pts,q)
        m.tube([(x-.096,-.195,.38),(x+.096,-.195,.38)],.069,8,hub)
        wood = d.strip('T',.116 if sign<0 else .85,.046,.15 if sign<0 else .884,.26)
        a = .505*sign
        m.tube([(a,.31,.774),(a,.57,.845),(a,.73,.908),(a,.809,.908),
                (a,.838065326,.908)],[.029,.029,.042,.042,.018],6,wood)
