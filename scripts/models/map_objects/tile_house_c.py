"""Corner house. A dogleg terrace connects the two wings above the stair."""
from types import SimpleNamespace
from map_objects.masonry import Masonry
from map_objects.tiled import Tiled


def tile_house_c():
    def clear(crop,front,back,plan):
        crop('rail',front,410,575,679,644,1.5)
        # Continue the shutters and plaster behind the freestanding rail.
        crop('posts',front,1150,574,1450,644,1.4)
        front[573:641,1148:1236] = front[505:573,1148:1236]
        front[578:597,474:715] = front[559:578,474:715]
        front[597:617,474:715] = front[597:617,127:232].take(
            [(i-474)%136 if (i-474)%136<105 else 102 for i in range(474,715)],axis=1)
        for l,r in ((438,474),(715,760)):
            front[574:641,l:r] = front[507:574,l:r]
        front[617:641,474:715] = front[617:641,111:352]
        front[574:640,410:436] = front[508:574,410:436]
        front[575:640,1248:1434] = front[509:574,1248:1434]
        front[597:616,1295:1388] = front[597:616,915:1008]
        front[617:640,1248:1434] = front[617:640,921:1107]

    h = Masonry('tile_house_c',12,70,954,412,[
        (44,70,781,955),(827,70,1493,955),(44,70,785,955),
        (829,70,1487,955,.85),(397,178,1139,845,1.1)],clear)
    stone = h.swatch(88,688,125,782)
    tile = h.swatch(433,275,574,291,'top')
    # Each wall has its own local elevation axis, including both gable ends.
    def wall(view,l,r,t,b,origin,end,rows=()):
        x,z = origin
        dx,dz = [(a-c)/(r-l) for a,c in zip(end,origin)]
        def at(u,y,f):
            return h.at(x+(u-l)*dx-dz*f,y,z+(u-l)*dz+dx*f)
        paint = h.project(view,lambda a,y,d:(l+((a-x)*dx+(d-z)*dz)/(dx*dx+dz*dz),y))
        def ledge(a,c,top,bot,f,d,unused):
            h.m.loft([[at(u,y,v) for u,y in ((a,bot),(c,bot),(c,top),(a,top))]
                      for v in (f,d)],lambda p,n: paint(p,n) if abs(n.x*dz-n.y*dx)>.8 else stone(p,n))
        bay = SimpleNamespace(l=l,r=r,eave=t,folder=h.folder,at=at,stone=stone,
                              m=h.m,elevation=paint,brick=ledge)
        Tiled.facade(bay,False,rows,b)
        return paint

    def windows(y,*xs):
        b = {258:405,462:611,700:858}[y]
        return [(x-51,x+51,y,b,x-39,x+39,y+13,b-14,36,True) for x in xs]
    door = (276,434,682,920,298,411,709,918,0,False)
    front = wall('front',68,436,210,954,(68,0),(436,0),
                 [(420,windows(258,180,344)),(640,windows(462,180,344)),
                  (954,windows(700,182)+[door])])
    back = wall('back',395,752,210,954,(436,610),(68,610),
                [(420,windows(258,582)),(640,windows(462,582)),(954,windows(700,582))])
    left = wall('left',845,1466,210,954,(68,610),(68,0))
    side = wall('side',864,1236,210,644,(436,0),(436,385),
                [(420,windows(258,961)),(644,windows(462,961))])
    wall('side',1236,1473,210,420,(436,385),(436,610))
    wing = wall('front',436,761,418,644,(436,385),(761,385),[(644,windows(462,525,662))])
    rear = wall('back',64,395,418,954,(761,610),(436,610),
                [(640,windows(462,237)),(954,windows(700,237))])
    right = wall('side',1248,1434,420,644,(761,385),(761,610),[(644,windows(462,1341))])
    wall('side',1151,1473,644,954,(761,278),(761,610),[(954,windows(700,1322))])
    wall('front',436,668,644,954,(436,0),(668,0),[(954,windows(700,544))])
    h.m.face([h.at(668,y,z) for y,z in ((954,0),(954,278),(644,278),(644,0))],
             h.project('side',lambda x,y,z:(1040+.68*z,458+(y-644)*.57)))
    h.solid(68,436,210,0,610)
    h.solid(436,761,418,385,610)
    for l,r,f,d,u,v in ((436,668,0,278,811,1030),(436,761,278,385,811,1123)):
        h.solid(l,r,644,f,d)
        deck = h.project('top',lambda x,y,z:(u+(v-u)*(x-l)/(r-l),
                                782-259*z/278 if f==0 else 519-80*(z-f)/(d-f)))
        h.m.face([h.at(x,644,z) for x,z in ((l,f),(r,f),(r,d),(l,d))],deck)
    for l,r,f,d in ((68,668,0,278),(68,761,278,610)):
        h.m.face([h.at(x,954,z) for x,z in ((l,f),(l,d),(r,d),(r,f))],stone)

    def cornice(l,r,f,d,t,b,paints,over):
        def paint(p,n):
            if abs(n.z)>.7:
                return stone(p,n)
            return paints[0 if n.y<-.7 else 1 if n.x>.7 else 2 if n.y>.7 else 3](p,n)
        h.brick(l-over,r+over,t,b,f-over,d+over,paint)
    for t,b,w in ((211,223,10),(243,250,5),(421,433,7),(445,453,5),(642,653,7),(668,676,5),(898,954,6)):
        if t==898:
            # Keep the recessed door clear down to its threshold.
            h.brick(62,276,t,b,-6,0,lambda p,n: (front if abs(n.y)>.9 else stone)(p,n))
            h.brick(434,442,t,b,-6,0,lambda p,n: (front if abs(n.y)>.9 else stone)(p,n))
            h.brick(62,68,t,b,0,610,lambda p,n: (left if abs(n.x)>.9 else stone)(p,n))
            h.brick(62,436,t,b,610,616,lambda p,n: (back if abs(n.y)>.9 else stone)(p,n))
        else:
            cornice(68,436,0,610,t,b,(front,side,back,left),w)
        if t>=421:
            cornice(437,761,385,610,t,b,(wing,right,rear,stone),w-.5)
        if t>=642:
            cornice(437,666,0,277,max(645,t+.3),b,(front,stone,stone,stone),w-.7)
    for l,r,t,b,z in ((270,441,936,954,-45),(274,437,919,936,-24)):
        h.brick(l,r,t,b,z,2,lambda p,n: front(p,n) if n.y<-.9 else stone(p,n))
        h.solid(l,r,t,z,2,b)

    # Closed attics, paired sloping slabs and rounded ridge tiles.
    def roof(point,ends,overhang,edges,c,peak,eave,cap,uv,paints):
        a,b = edges
        def line(u):
            return peak+(eave-peak)*abs(u-c)/abs((a if u<c else b)-c)
        def prism(span,path,paint):
            h.m.loft([[point(u,y,d) for u,y in path] for d in span],paint)
        def gable(p,n):
            axis = n.y if c==260 else n.x
            return (paints[axis>0] if abs(axis)>.9 else stone)(p,n)
        l,r = (68,436) if c==260 else (385,610)
        prism(ends,[(l,eave+1),(r,eave+1),(r,line(r)),(c,peak),(l,line(l))],gable)
        for u in edges:
            prism(overhang,[(c,peak-12),(u,eave-12),(u,eave+1),(c,peak+1)],
                  lambda p,n: (uv if n.z>.4 else stone if n.z<-.4 else tile)(p,n))
        prism(overhang,[(c+j,cap+k) for j,k in
                        ((-14,30),(-14,11),(-9,3),(0,0),(9,3),(14,11),(14,30))],
              lambda p,n: (uv if n.z>.1 else tile)(p,n))
    roof(h.at,(0,610),(-16,626),(45,465),260,99,211,70,
         h.project('top',lambda x,y,z:(607+(x-260)*(.93 if x<260 else .92),815-.98*z)),(front,back))
    roof(lambda z,y,x:h.at(x,y,z),(436,761),(436,779),(366,627),497,308,420,280,
         h.project('top',lambda x,y,z:(802+.96*(x-436),329-.78*(z-497))),(stone,right))

    def rail(p,n):
        return (h.project('rail',lambda x,y,z:(x,y)) if n.y<-.9 else stone)(p,n)
    h.brick(430,658,585,597,-1,14,rail)
    h.solid(422,668,578,0,18,644)
    for x in (430,658):
        h.brick(x-12,x+12,585,644,-6,18,rail)
        h.brick(x-16,x+16,576,589,-10,22,rail)
    for i in range(8):
        h.m.lathe(h.at(459+24*i,954,7),(0,0,1),
                  [((954-y)*h.s,r*h.s) for y,r in ((644,8),(625,10),(607,5),(596,8))],4,rail)
    h.brick(652,668,604,644,18,277,stone)
    h.brick(650,668,599,608,18,277,h.swatch(72,422,395,430))
    h.solid(652,668,604,18,277,644)
    posts = h.project('posts',lambda x,y,z:(1150+z-277,y))
    h.brick(760,781,644,675,277,385,
            lambda p,n: h.project('side',lambda x,y,z:(875+z,y))(p,n) if n.x>.9 else stone(p,n))
    h.brick(761,779,585,597,277,385,posts)
    for z in (289,375):
        h.brick(761,781,586,644,z-9,z+9,stone)
        h.brick(758,784,576,589,z-12,z+12,stone)
    for z in (306,328,350):
        h.m.lathe(h.at(770,954,z),(0,0,1),
                  [((954-y)*h.s,r*h.s) for y,r in ((644,8),(625,10),(607,5),(596,8))],4,posts)
    h.solid(761,779,578,277,385,645)
    # The last tread continues into the landing. The convex ramp meets it at
    # exactly the same height and starts on grade ahead of the first riser.
    n = 13
    def step(i):
        return -50+i*328/n,954-i*310/n
    for i in range(n):
        z,b = step(i)
        d,t = step(i+1)
        tread = h.project('top',lambda x,y,v:(1049+(x-668)*.72,829-i*23.5-(v-z)*.84))
        h.brick(668,761,t,954,z,d,lambda p,k:(tread if k.z>.9 else front if k.y<-.9 else stone)(p,k))
    h.collision([[h.at(x,y,z) for z,y in [step(0),(278,954),step(n)]] for x in (668,761)])
    h.m.loft([[h.at(x,y,z) for z,y in ((-50,954),(278,954),(278,600),(-50,910))]
              for x in (761,779)],lambda p,n: (h.project('side',lambda x,y,z:(877+z,y))
                                                if n.x>.9 else stone)(p,n))
    h.collision([[h.at(x,y,z) for z,y in ((-50,954),(278,954),(278,600),(-50,910))]
                 for x in (761,779)])
    return h
