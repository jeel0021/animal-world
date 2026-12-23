"""Nine diminishing square courses, each with its own row of recessed niches."""
from map_objects.masonry import Masonry


def temple_tower():
    h = Masonry('temple_tower',34,123,949,363,[
        (70,122,656,950),(881,122,1467,950),(70,122,656,950),
        (881,122,1467,950),(277,21,1259,1004,.72)])
    plan = h.project('top',lambda x,y,z:(768+(x-363)*1.675,512-(z-291)*1.675))
    stone = h.swatch(137,747,251,893)
    dark = h.swatch(319,786,406,928)
    views = [h.project('front',lambda x,y,z:(x,y)),
             h.project('side',lambda x,y,z:(883+z,y)),
             h.project('back',lambda x,y,z:(726-x,y)),
             h.project('left',lambda x,y,z:(1465-z,y))]
    def skin(p,n):
        if abs(n.z)>.9:
            return (plan if n.z>0 else stone)(p,n)
        return views[0 if n.y<-.9 else 1 if n.x>.9 else 2 if n.y>.9 else 3](p,n)
    def course(w,t,b):
        h.brick(363-w,363+w,t,b,291-w,291+w,skin)

    # The lintel and sill close every cavity in a row. Run the wall in and
    # back out at each jamb so the masonry between niches needs one quad.
    tiers = [(627,276,137,586),(564,257,164,565),(501,236,182,544),
             (438,215,203,524),(375,191,227,499),(312,168,248,480),
             (250,142,276,451),(186,116,305,424),(123,86,335,394)]
    b = 694
    for j,(t,w,a,c) in enumerate(tiers):
        count = 10-j
        r = w-4
        head,foot = t+34,b-(9 if j==0 else 5)
        if j==8:
            course(w,t+3,t+10)
            for x in (277,444):
                h.brick(x,x+5,t,t+3,205,377,skin)
            for z in (205,372):
                h.brick(282,444,t,t+3,z,z+5,skin)
        else:
            course(w,t,t+10)
        course(r,t+10,head)
        course(r+1,foot,b)
        h.solid(363-r,363+r,t,291-r,291+r,b)
        line = [(-r,0)]
        for k in range(count):
            u = a-363+(c-a)*k/(count-1)
            line.extend([(u-11,0),(u-11,10),(u+11,10),(u+11,0)])
        line.append((r,0))
        for i,paint in enumerate(views):
            def point(q,y):
                x,d = q
                z = d-r
                u,v = ((x,z),(-z,x),(-x,-z),(z,-x))[i]
                return h.at(363+u,y,291+v)
            for l,m in zip(line,line[1:]):
                h.m.face([point(l,foot),point(m,foot),point(m,head),point(l,head)],
                         paint if l[1]==m[1] else dark)
        b = t

    course(291,694,716)
    course(287,716,726)
    h.solid(83,643,694,11,571)
    # The plinth stops at the jambs. Carry its mouldings round the other sides.
    for w,t,b in ((280,726,901),(287,901,913),(283,913,932),(291,932,949)):
        f,d = 291-w,291+w
        h.brick(363-w,291,t,b,f,d,skin)
        h.brick(435,363+w,t,b,f,d,skin)
        h.brick(291,435,t,b,70,d,skin)
    def relief(p,n):
        return (views[0 if n.y<0 else 2] if abs(n.y)>.9 else stone)(p,n)
    def pilaster(l,r,t,b,f,d,axis,sign,paint):
        # Omit the buried back face of each attached shaft and capital.
        if axis==1 and sign==-1 and (l<291<r or l<435<r):
            h.brick(l,r,t,b,f,d,paint)
            return
        corners = [(l,f),(r,f),(r,d),(l,d)]
        low,high = [[h.at(x,y,z) for x,z in corners] for y in (b,t)]
        h.m.face(high,stone)
        h.m.face(low[::-1],stone)
        for i in range(4):
            if ((0,-1),(1,0),(0,1),(-1,0))[i][axis] != -sign:
                k = (i+1)%4
                h.m.face([low[i],low[k],high[k],high[i]],paint)
    for x in (105,276,450,621):
        for half,t,b,f in ((15,735,901,5),(20,727,738,2),
                           (21,870,882,2),(18,882,901,4)):
            for z,d in ((f,11),(571,582-f)):
                pilaster(x-half,x+half,t,b,z,d,1,-1 if z<20 else 1,relief)
    for x in (84,642):
        for z in (33,549):
            for half,t,b,w in ((16,734,901,7),(21,726,738,9),
                               (21,870,882,10),(18,882,901,7)):
                pilaster(x-w if x<363 else 643,83 if x<363 else x+w,t,b,z-half,z+half,0,-1 if x<363 else 1,
                        lambda p,n: skin(p,n) if abs(n.x)>.9 else stone(p,n))

    # Projecting cusped arch, deep shadowed reveal and dark inset leaf.
    inner = [(308,949),(308,795),(311,782),(325,774),(328,762),
             (338,757),(352,756),(363,744)]
    outer = [(291,949),(291,795),(298,773),(314,764),(319,753),
             (332,748),(350,746),(363,731)]
    def full(half):
        return half+[(726-x,y) for x,y in half[-2::-1]]
    def line_at(path,z):
        return [h.at(x,y,z) for x,y in full(path)]
    def join(a,b,paint):
        for i in range(len(a)-1):
            h.m.face([a[i],a[i+1],b[i+1],b[i]],paint)
    join(line_at(outer[1:],11),[h.at(x,726,11) for x,y in full(outer[1:])],views[0])
    join(line_at(outer,2),line_at(outer,11),stone)
    join(line_at(inner,2),line_at(outer,2),views[0])
    join(line_at(inner,45),line_at(inner,2),dark)
    h.m.face(line_at(inner,45)[::-1],views[0])
    h.brick(308,418,948,949,2,45,dark)
    h.m.face([h.at(x,949,z) for x,z in ((291,2),(291,70),(435,70),(435,2),(418,2),(418,45),(308,45),(308,2))],stone)
    return h
