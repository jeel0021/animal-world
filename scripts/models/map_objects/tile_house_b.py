"""Wide Old City house with a three-step entrance and stone balcony."""
from map_objects.tiled import Tiled


def tile_house_b():
    def details(crop, front, rear, plan):
        crop('boards',plan,(687,767,848,809),1.8)
        crop('rail',front,(310,465,519,592),1.6)
        crop('steps',front,(305,813,526,884),1.5)
        crop('return',front,(830,813,930,884),1.5)

    def clean(front, rear):
        # Continue the exposed shutter slats behind the freestanding balustrade.
        front[464:536,306:522] = front[392:464,306:522]
        front[536:595,306:522] = front[536:595,82:298]
        front[814:884,305:526] = front[814:884,75:296]

    h = Tiled('tile_house_b',9,9,(42,139,786,884),(59,769,541),(927,853),
              (400,182,1135,765,474),293,(342,601,487,615),(372,666,396,775),clean,details)
    def window(x,y):
        return (x-62,x+62,y,y+170,x-49,x+49,y+16,y+154,43,True)
    def rows(back):
        door = (347,481,634,881,367,461,655,868,0,False) if back else (
                338,491,598,820,360,469,620,814,0,False)
        middle = window(414,344) if back else (347,481,339,536,361,467,354,532,42,False)
        return [(555,[window(189,344),middle,window(639,344)]),
                (884,[window(189,599),door,window(639,599)])]
    h.structure(rows(False),rows(True),(-19,565),280,170,884)
    for t,b,w in ((293,303,14),(322,330,5),(538,548,7),(565,574,6)):
        h.band(t,b,w)
    h.dentils((71,130,188,244,283,323,380,441,492,541,592,627,665,708,760),
              (26,79,131,185,239,288,343,390,438,486,532),303,321,9,7)
    for f,d,l,r in ((-7,2,328,501),(539,548,346,482)):
        h.brick(52,l,815,884,f,d)
        h.brick(r,776,815,884,f,d)
    for l,r in ((52,61),(767,776)):
        h.brick(l,r,818,884,0,541)
    h.brick(346,482,868,884,539,554)

    def steps(p,n):
        if abs(n.x)>.9:
            return h.A.face('return',[(927+q.y/h.s,884-q.z/h.sz) for q in p])
        if n.y<-.9:
            return h.A.face('steps',[(414+q.x/h.s,884-q.z/h.sz) for q in p])
        return h.stone(p,n)
    for l,r,t,b,z in ((306,525,859,884,-96),(316,514,836,860,-74),(327,503,814,837,-49)):
        h.brick(l,r,t,b,z,2,steps)
        h.solid(l,r,t,z,2,b)

    def rail(p,n):
        if n.y<-.9:
            return h.A.face('rail',[(414+q.x/h.s,884-q.z/h.sz) for q in p])
        return h.stone(p,n)

    boards = h.swatch(689,769,846,807,'boards')
    h.brick(311,518,537,552,-75,2,lambda p,n: boards(p,n) if n.z>.9 else rail(p,n))
    h.solid(311,518,537,-75,2,552)
    h.brick(311,518,466,478,-74,-59,rail)
    for x in (324,505):
        h.brick(x-8,x+8,476,539,-73,-58,rail)
        h.brick(x-8,x+8,466,478,-60,2,h.stone)
        section = [(-62,550),(-62,570),(-40,577),(-25,591),(2,591),(2,550)]
        h.m.loft([[h.at(u,y,z) for z,y in section] for u in (x-11,x+11)],rail)
    # Six turned balusters across the front and two on each return.
    def spindle(pts,n):
        if abs(n.z)>.9:
            return h.stone(pts,n)
        return h.A.face('rail',[(376+.44*((p.x/h.s+414-x) if abs(n.y)>.6 else (p.y/h.s-z)),
                                 min(533,max(481,884-p.z/h.sz))) for p in pts])
    for x,z in ([(x,-66) for x in (350,376,402,428,454,480)]+
                [(x,z) for x in (324,505) for z in (-42,-18)]):
        h.m.lathe(h.at(x,884,z),(0,0,1),[((884-y)*h.sz,r*h.s) for y,r in
                  ((539,7),(514,9),(493,4),(476,8))],4,spindle,caps=True)
    for l,r in ((56,60),(768,772)):
        h.brick(l,r,330,819,0,18,lambda p,n: h.elevation(p,n) if abs(n.x)>.9 else h.stone(p,n))
    return h
