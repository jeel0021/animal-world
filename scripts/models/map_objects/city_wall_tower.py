"""Round bastion. Align the passage with WALK_AXIS on the adjoining walls."""
from math import sin, cos, pi, sqrt
from map_objects.city_wall import WALK
from map_objects.masonry import Masonry


def city_wall_tower():
    def courses(crop,front,back,plan):
        # Cross-fade the stone colour at quadrant boundaries while preserving
        # the course heights. The diagonals fall 241 pixels from each axis.
        for a,x,b,u in ((front,392,front,1144),(front,1144,back,392),
                        (back,392,back,1144),(back,1144,front,392)):
            for k in range(-8,9):
                i,j = x+241+k,u-241+k
                a[:,i] = b[:,j] = (a[:,i]*(8-k)+b[:,j]*(8+k))/16
    h = Masonry('city_wall_tower',11,84,937,392,[
        (141,83,644,939),(892,83,1396,939),(141,83,644,939),
        (892,83,1396,939),(323,66,1214,958,.82)],courses)
    walk = 937-WALK/h.s
    floor = walk+.16  # recess the visible paving 2 mm under the joining walls
    radius = 341
    stone = h.swatch(172,529,596,787)
    dark = h.swatch(1085,351,1202,466,'side')
    paving = h.project('top',lambda x,y,z:(768+(x-392)*1.26,512-(z-349)*1.26))
    def point(i,u,y,offset=0):
        v = sqrt(radius**2-u*u)+offset
        x,z = ((u,-v),(v,u),(-u,v),(-v,-u))[i]
        return h.at(392+x,y,349+z)

    def strip(a,b,paint):
        for j in range(len(a)-1):
            h.m.face([a[j],a[j+1],b[j+1],b[j]],paint)

    def arc(w,t,s,b):
        return [(-w,b)]+[(-w*cos(k*pi/10),s-(s-t)*sin(k*pi/10))
                          for k in range(11)]+[(w,b)]
    portals = []
    for i,key in enumerate(('front','side','back','left')):
        paint = h.project(key,lambda x,y,z:((1144 if i%2 else 392)+
                                  (x-392,z-349,392-x,349-z)[i],y))
        def path(q,d=0):
            return [point(i,u,y,d) for u,y in q]
        def opening(t,b,outer=None,inner=None,slot=False):
            edge = radius/sqrt(2)
            w = outer[-1][0] if outer else 0
            for sign in (-1,1):
                xs = sorted(sign*(w+(edge-w)*j/6) for j in range(7))
                strip(path([(u,b) for u in xs]),path([(u,t) for u in xs]),paint)
            if not outer:
                return
            brow = outer[1:-1]
            strip(path(brow),path([(u,t) for u,_ in brow]),paint)
            if slot:
                strip(path([(-w,b),(w,b)]),path([outer[0],outer[-1]]),paint)
                outer = outer+[outer[0]]
                inner = inner+[inner[0]]
            strip(path(outer,7),path(outer),stone)
            strip(path(inner,7),path(outer,7),paint)
            if i%2:
                portals.append(path(inner,7))
            else:
                strip(path(inner,-17),path(inner,7),dark if slot else stone)
                h.m.face(path(inner,-17)[::-1],paint)
                if not slot:
                    sill = [inner[0],inner[-1]]
                    strip(path(sill,7),path(sill,-17),stone)
                    for j in (0,-1):
                        edge = [outer[j],inner[j]][::1 if j==0 else -1]
                        strip(path(edge,7),path(edge,-5),stone)
        if i%2:
            opening(112,floor,arc(111,260,353,floor),arc(69,297,353,floor))
        else:
            opening(112,floor,[(-36,368),(-36,244),(36,244),(36,368)],
                    [(-12,346),(-12,266),(12,266),(12,346)],True)
        if i==2:
            opening(495,937,arc(117,709,800,937),arc(76,745,800,937))
        else:
            opening(495,937)
    # Join the two mouths with one continuous barrel vault.
    strip(portals[1][::-1],portals[0],dark)
    def ring(r,y):
        return [h.at(392+r*cos(j*pi/24),y,349+r*sin(j*pi/24)) for j in range(48)]
    def band(p,n):
        if n.z>.9:
            return paving(p,n)
        if n.z<-.9:
            return stone(p,n)
        return h.project(('side' if n.x>0 else 'left') if abs(n.x)>abs(n.y)
                         else ('front' if n.y<0 else 'back'),lambda x,y,z:(
                         1144+(z-349)*(1 if n.x>0 else -1) if abs(n.x)>abs(n.y)
                         else 392+(x-392)*(1 if n.y<0 else -1),y))(p,n)
    h.m.loft([ring(349,495),ring(349,floor)],band)
    h.m.loft([ring(349,112),ring(349,84),ring(322,84),ring(322,110)],band,caps=False)
    h.m.face(ring(322,110),paving)
    h.m.face(ring(349,112)[::-1],stone)
    h.m.face(ring(341,937)[::-1],stone)
    h.collision([ring(341,937),ring(341,walk)])
    h.collision([ring(341,297),ring(341,110)])
    for sign in (-1,1):
        # The two circular segments leave a clear passage between them.
        outline = [(x,z) for x,z in [(341*cos(j*pi/24),341*sin(j*pi/24))
                                     for j in range(2,23)]]
        outline = [(334,69)]+outline+[(-334,69)]
        h.collision([[h.at(392+x,y,349+sign*z) for x,z in outline] for y in (walk,294)])
    return h
