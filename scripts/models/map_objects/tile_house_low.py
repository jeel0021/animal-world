"""Low row house. The room starts behind the four free porch posts."""
from map_objects.tiled import Tiled


def tile_house_low():
    posts = (60,279,487,709)

    def extra(crop, front, rear, plan):
        crop('post',front,(42,460,78,698),1.65)
        crop('beam',front,(77,462,111,474),1.6)
        crop('stone',front,(81,699,257,736),1.3)

    def clean(front,rear):
        # Remove the four columns from the plaster behind them using neighbouring
        # undisturbed strips at the same height and scale.
        for x,u in zip(posts,(78,82,654,654)):
            front[473:697,x-17:x+17] = front[473:697,u:u+34]
        front[473:484,50:718] = front[484:495,50:718]

    h = Tiled('tile_house_low',8,5,(22,286,748,738),(53,717,346),(1041,919),
              (411,241,1125,783,475),451,(128,517,238,526),(352,558,375,661),
              clean,extra,projection=138)
    beam = h.swatch(79,464,109,472,'beam')
    h.wood = beam
    front = [(699,[(126,240,515,636,137,230,529,625,0,True),
                   (327,441,523,698,341,427,537,696,0,False),
                   (534,649,515,636,546,637,529,625,0,True)])]
    rear = [(699,[(191,259,500,550,198,252,506,539,0,True),
                  (509,577,500,550,517,570,506,539,0,True)])]
    h.structure(front,rear,(-160,382),147,316,699,porch=-119)
    # Continuous stone floor, with each side projected from its own elevation.
    paving = h.swatch(84,705,254,733,'stone')
    def base(pts,n):
        if abs(n.x)>.9:
            key = 'side' if n.x>0 else 'left'
            def uv(p):
                z = (p.y/h.s+137)/489
                return (909+480*z if n.x>0 else 1394-477*z, 734-33*p.z/(41*h.sz))
            return h.A.face(key,[uv(p) for p in pts])
        return h.elevation(pts,n)
    corners = [(40,-137),(730,-137),(730,352),(40,352)]
    for i,(x,z) in enumerate(corners):
        u,v = corners[i-1]
        h.m.face([h.at(u,738,v),h.at(x,738,z),h.at(x,697,z),h.at(u,697,v)],base)
    h.m.face([h.at(x,738,z) for x,z in corners[::-1]],paving)
    # Match the stone courses on the visible floor at the scale of the base.
    for row in range(5):
        f = -137+row*28
        for col in range(4):
            l = 40+172.5*col
            h.m.face([h.at(x,697,z) for x,z in
                      ((l,f),(l+172.5,f),(l+172.5,f+28),(l,f+28))],
                     lambda pts,n: h.A.face('stone',[(83,734),(255,734),(255,701),(83,701)]))
    h.m.face([h.at(x,697,z) for x,z in ((40,3),(730,3),(730,352),(40,352))],paving)
    h.solid(40,730,697,-137,352)
    h.brick(28,742,449,461,-142,364,
            lambda p,n: beam(p,n) if abs(n.z)>.8 else h.elevation(p,n))
    h.brick(42,728,460,474,-133,-105,beam)
    h.solid(42,728,451,-133,0,474)
    for x in (53,717):
        h.brick(x-10,x+10,459,473,-119,3,beam)
    # Vary the square section at the base, collars, shaft and capital.
    for x in posts:
        def post_paint(pts,n):
            if abs(n.z)>.9:
                return beam(pts,n)
            return h.A.face('post',[(60+(p.x/h.s+385-x if abs(n.y)>.7 else p.y/h.s+118),
                                    738-p.z/h.sz) for p in pts])
        rings = []
        for y,r in ((699,15),(688,15),(678,11),(674,14),(663,14),(661,10),
                    (505,10),(502,14),(495,14),(493,11),(483,13),(481,16),(461,16)):
            rings.append([h.at(x+i*r,y,-118+j*r) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
        h.m.loft(rings,post_paint)
        h.solid(x-12,x+12,462,-130,-106,697)

    for centers,f,d in (((124,188,245,335,387,445,536,594,655),-141,-112),
                        ((58,119,180,244,323,384,442,497,531,586,660,712),344,358)):
        for x in centers:
            h.brick(x-9,x+9,460,481,f,d,
                    lambda p,n: h.elevation(p,n) if abs(n.y)>.9 else beam(p,n))
    for z in (8,55,111,166,222,281,338):
        for l,r in ((42,55),(715,728)):
            h.brick(l,r,460,479,z-9,z+9,
                    lambda p,n: h.elevation(p,n) if abs(n.x)>.9 else beam(p,n))
    for x in (139,227,549,634):
        h.brick(x-6,x+6,635,645,-9,2,h.stone)
    return h
