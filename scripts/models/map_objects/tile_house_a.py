"""Narrow six-metre Old City house with six cusped shutter openings."""
from map_objects.tiled import Tiled


def tile_house_a():
    h = Tiled('tile_house_a',6,8,(41,41,747,983),(59,729,646),(818,818),
              (418,158,1118,866,512),254,(317,647,482,669),(350,725,388,840))
    def window(x,y):
        return (x-77,x+77,y,y+228,x-60,x+60,y+23,y+210,51,True)
    front = [(580,[window(234,310),window(559,310)]),
             (983,[window(208,621),(312,486,635,978,339,462,675,963,0,False),window(590,621)])]
    rear = [(580,[window(232,310),window(558,310)]),
            (983,[(307,479,646,978,332,454,679,963,0,False)])]
    h.structure(front,rear,(-29,677),324,76,983)
    for t,b,w in ((254,268,14),(294,303,5),(558,570,7),(570,592,3),(592,602,6)):
        h.band(t,b,w)
    h.dentils((72,133,191,249,306,363,424,481,536,592,652,715),
              (11,71,135,199,260,322,383,445,507,571,635),268,293,10,8)
    for a,b in ((-8,2),(644,654)):
        for l,r in ((52,310),(488,736)):
            h.brick(l,r,896,983,a,b)
    for l,r in ((52,61),(727,736)):
        h.brick(l,r,896,983,0,646)
    h.brick(310,489,963,983,-16,2)
    h.brick(309,481,963,983,644,662)
    for centers,y,f,d in (((234,559),538,-9,2), ((208,590),849,-9,2),
                          ((556,230),538,644,655)):
        for center in centers:
            for x in (center-66,center+66):
                h.brick(x-8,x+8,y-1,y+13,f,d,
                        lambda p,n: h.elevation(p,n) if abs(n.y)>.9 else h.stone(p,n))
    return h
