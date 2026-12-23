"""Dark stone hemisphere and two circular ashlar steps, 22 by 16 metres."""
from math import atan2, cos, hypot, pi, remainder, sin, tau
from map_objects.masonry import Masonry


def round_dome():
    h = Masonry('round_dome',16,231,755,384,[
        (20,228,748,758),(788,228,1516,758),
        (20,228,748,758),(788,228,1516,758),(290,34,1246,990)],size=2048)
    h.m.edge = .035
    base = 11/h.s
    top = h.project('top',lambda x,y,d:(768+(x-384)*471/base,512-d*471/base))
    underside = h.swatch(148,703,624,735)
    views = ('front','side','back','left')

    def elevation(p,n):
        a = atan2(n.x,-n.y)
        quarter = round(a/(pi/2))
        key = views[quarter%4]
        def uv(x,y,d):
            dx = (x-384,d,384-x,-d)[quarter%4]
            return (1152 if quarter%2 else 384)+dx,y
        return h.project(key,uv)(p,n)

    def masonry(p,n):
        if n.z>.89:
            return top(p,n)
        if n.z<-.89:
            return underside(p,n)
        return elevation(p,n)

    # Each ring follows one horizontal joint in the elevation. The plan has
    # thirty radial joints. Fit the lower quarter views to their longitudes,
    # then continue from the same joint across the crown in the roof drawing.
    def shell(p,n):
        if min(h.pixel(q)[1] for q in p)<413.9:
            def crown(x,y,d):
                r = hypot(x-384,d)
                scale = (36+252*(atan2(r,590-y)-.093)/.845)/r
                return 770+(x-384)*scale,511-d*scale
            return h.project('top',crown)(p,n)
        a = atan2(n.x,-n.y)
        quarter = round(a/(pi/2))
        def lower(x,y,d):
            angle = remainder(atan2(x-384,-d)-quarter*pi/2,tau)
            # On the front axis the plan has a joint, on the flank a panel.
            r = min(292, hypot(x-384,d)) if y<511 else 292
            dx = r*sin(angle*1.22+(0 if quarter%2 else pi/24))
            return (1151 if quarter%2 else 388)+dx,y
        return h.project(views[quarter%4],lower)(p,n)

    def turn(profile,count,paint,base_cap=True,top_cap=True):
        rings = [[h.at(384+r*cos(a*tau/count),y,r*sin(a*tau/count))
                  for a in range(count)] for y,r in profile]
        h.m.loft(rings,paint,caps=False)
        if base_cap:
            h.m.face(rings[0][::-1],underside)
        if top_cap:
            h.m.face(rings[-1],top)

    turn([(755,357),(740,357),(736,356),(701,356),(697,358),
          (693,358),(689,base),(682,base),(674,356),
          (674,322),(658,322),(653,320),(617,320),(613,323),
          (600,323),(591,319),(591,296)],52,masonry,top_cap=False)
    turn([(591,296),(550,292),(512,285),(479,274),(445,259),
          (414,240),(385,217),(358,191),(335,162),(316,131),
          (302,98),(293,64),(289,28)],52,shell,base_cap=False)
    turn([(289,28),(272,28),(270,29),(265,28),(264,14),
          (258,18),(252,19),(245,18),(238,15),(233,9),(231,3)],16,masonry)
    # Separate convex shapes keep the two walkable annular treads level.
    for profile in [[(755,base),(674,base)],[(674,322),(591,322)],
                    [(591,296),(479,274),(385,217),(316,131),(289,28)],[(289,28),(231,17)]]:
        h.collision([[h.at(384+r*cos(i*tau/24),y,r*sin(i*tau/24))
                      for i in range(24)] for y,r in profile])
    return h
