"""Twelve metre wall module. Join at x = +/-6, walkway on z = 6."""
from map_objects.masonry import Masonry

WALK = 6
WALK_AXIS = 154*8/678


def city_wall():
    def clean(crop,front,back,plan):
        # The back drawing includes the flight. Save the nosing separately
        # and continue each exposed course behind it, at its original scale.
        crop('nose',back,940,362,1053,379,1.5)
        for y in range(358,852):
            x = round(950-(y-364)*1.96)
            l,r = max(37,x-80),min(1054,x+107)
            if r>l:
                j = l-206 if l>244 else l+206
                back[y,l:r] = back[y,j:j+r-l]
    h = Masonry('city_wall',8,174,852,545.5,[
        (36,173,1055,853),(1138,173,1500,853),(35,173,1055,853),
        (1138,173,1501,853),(46,257,1490,768,.86)],clean)
    l,r = 37,1054
    y = h.g-WALK/h.s
    front = h.project('front',lambda x,t,z:(x,t))
    back = h.project('back',lambda x,t,z:(1090-x,t))
    right = h.project('side',lambda x,t,z:(1141+z,t))
    left = h.project('left',lambda x,t,z:(1499-z,t))
    plan = h.project('top',lambda x,t,z:(51+(x-l)*1434/1017,764-1.4*z))
    stone = h.swatch(136,481,368,686)
    def skin(p,n):
        return (plan if n.z>.9 else stone if n.z<-.9 else right if n.x>.9 else
                left if n.x<-.9 else front if n.y<0 else back)(p,n)
    h.brick(l,r,y,852,0,240,skin)
    h.solid(l,r,y,0,240)
    h.brick(l,r,328,y,0,68,skin)
    h.solid(l,r,328,0,68,y)
    for i in range(6):
        a = l+183*i
        h.brick(a,a+102,174,328,0,68,skin)
        h.solid(a,a+102,174,0,68,328)
    for f,d in ((-4,1),(239,244)):
        h.brick(l,r,353,371,f,d,skin)

    # Inset both ends of the flight, leaving identical square joining faces.
    count = 22
    landing,first,last = 71,190,1020
    run,rise = (last-first)/count,(852-y)/count
    h.brick(landing,first,y,852,240,357,lambda p,n: left(p,n) if n.x<-.9 else skin(p,n))
    h.solid(landing,first,y,240,357)
    h.collision([[h.at(x,t,z) for x,t in ((first,852),(last,852),(first,y))]
                 for z in (240,357)])
    for i in range(count):
        a = first+i*run
        b = a+run
        t = y+i*rise
        def stair(p,n):
            if n.z>.9:
                return h.A.face('top',[(271+49*i+45*(x-a)/run,423-1.35*(z-240))
                                        for x,_,z in map(h.pixel,p)])
            if n.x>.9:
                return h.A.face('side',[(1385+(z-240)*.94,346+23*i+.55*(v-t))
                                        for _,v,z in map(h.pixel,p)])
            return (back if n.y>.9 else stone)(p,n)
        h.brick(a,b,t,852,240,357,stair)
        def nose(p,n):
            if n.y>.9:
                return h.A.face('nose',[(948+(b-x)*1.2,365+(v-t)*.78)
                                         for x,v,_ in map(h.pixel,p)])
            return stair(p,n)
        h.brick(a,b+3,t+.1,t+14,241,360,nose)
    return h
