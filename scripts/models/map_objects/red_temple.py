"""Four sandstone arcades, measured in the front elevation. Depth zero is the dome axis."""
from math import cos, sin, tau
from kit import picture
from map_objects.masonry import Masonry


def lions(crop, *unused):
    for suffix, keys in [('', ('face','flank')), ('_back', ('tail','mane'))]:
        sheet = picture('props/temple_props'+suffix+'.webp')
        for j,key in enumerate(keys):
            crop(key,sheet,56,25+j*512,328,486+j*512,.52)
    crop('crown',picture('props/temple_props_top.webp'),80,124,304,388,.5)


def red_temple():
    h = Masonry('red_temple',32,60,965,384,[
        (12,56,756,967),(823,56,1481,967),(12,56,756,967),
        (823,56,1481,967),(395,180,1141,842)],lions,2048)
    face = h.m.face
    w = 13/h.s
    stair = 2.5/h.s
    views = [h.project('front',lambda x,y,z:(x,y)),
             h.project('side',lambda x,y,z:(1191+z,y)),
             h.project('back',lambda x,y,z:(768-x,y)),
             h.project('left',lambda x,y,z:(1116-z,y))]
    plan = h.project('top',lambda x,y,z:(384+x,449-z))
    stone = h.swatch(417,326,473,617,'top')
    shade = h.swatch(354,819,414,884)
    def direction(n):
        if abs(n.x)>abs(n.y):
            return 1 if n.x>0 else 3
        return 0 if n.y<0 else 2

    def skin(p,n):
        if abs(n.z)>.94:
            return (plan if n.z>0 else stone)(p,n)
        return views[direction(n)](p,n)

    def trim(p,n):
        if abs(n.z)>.8:
            return stone(p,n)
        return views[direction(n)](p,n)

    def moulding(p,n):
        # Sloping edges are too shallow to take a straight elevation.
        if abs(n.z)>.35:
            return stone(p,n)
        return views[direction(n)](p,n)

    def course(profile,paint=skin):
        h.m.loft([[h.at(384+x,y,z) for x,z in [(-a,-b),(a,-b),(a,b),(-a,b)]]
                  for y,a,b in profile],paint)

    # Slab, projecting footing, coping and carved parapet around the landing.
    def footing(p,n):
        if abs(n.z)>.35 or abs(n.x)>.5:
            return stone(p,n)
        return h.project('back',lambda x,y,z:(384+(384-x)*.96,922+(y-916)*.77))(p,n)
    course([(965,w,217),(955,w,217),(950,361,211),(930,361,211),
            (925,w,217),(916,w,217)],
           footing)
    h.solid(384-w,384+w,916,-217,217)
    def lattice(p,n):
        if abs(n.z)>.8:
            return stone(p,n)
        if abs(n.x)>.8:
            return views[1](p,n)
        return views[2](p,n)
    def rail(l,r,f,d):
        h.brick(l,r,891,916,f,d,lattice)
        h.brick(l-1,r+1,887,891,f-1,d+1,stone)
        h.solid(l,r,887,f,d,916)
    rail(23,381-stair,-213,-201)
    rail(387+stair,745,-213,-201)
    rail(23,745,201,213)
    for x in (23,733):
        rail(x,x+12,-201,201)
    for z in (-207,207):
        for x in (29,80,127,173,221,270,498,547,595,641,688,739):
            h.brick(x-6,x+6,886,916,z-8,z+8,stone)

    step = h.swatch(711,721,827,728,'top')
    riser = h.swatch(318,930,449,935)
    def paving(p,n):
        return (step if n.z>.8 else riser if n.y<-.8 else stone)(p,n)
    # Cut each riser and tread from a continuous profile, with a ramp for feet.
    path = [(-361,965)]
    for j in range(10):
        y = 965-4.9*(j+1)
        path += [(-361+j*14.4,y),(-361+(j+1)*14.4,y)]
    path += [(-210,916),(-210,965)]
    h.m.loft([[h.at(x,y,z) for z,y in path] for x in (384-stair,384+stair)],paving)
    h.collision([[h.at(x,y,z) for z,y in [(-361,965),(-217,965),(-217,916)]]
                 for x in (384-stair,384+stair)])

    def wall(i,l,r,t,b,depth,arches):
        # Local horizontal coordinate increases to the viewer's right.
        def point(u,y,inset=0):
            d = depth-inset
            x,z = [(u,-d),(d,u),(-u,d),(-d,-u)][i]
            return h.at(384+x,y,z)
        scale = .83 if i==3 and t<700 else 1
        def facade(p,n):
            # The rail and statues in the elevation are separate foreground pieces.
            u1 = [384,1191,384,1116][i]
            def uv(x,y,z):
                u = [x-384,z,384-x,-z][i]
                return u1+scale*u, min(y,886) if b==916 else y
            return h.project(['front','side','back','left'][i],uv)(p,n)
        def pier(a,c):
            face([point(a,b),point(c,b),point(c,t),point(a,t)],facade)
        for u,radius,tip in arches:
            u,radius = u/scale,radius/scale
            pier(l,u-radius)
            rise = .75*radius
            outline = [(u-radius,b),(u-radius,tip+rise),
                       (u-.81*radius,tip+.5*rise),(u,tip),
                       (u+.81*radius,tip+.5*rise),(u+radius,tip+rise),(u+radius,b)]
            outer = [point(x,y) for x,y in outline]
            inner = [point(x,y,24 if i==0 and u==0 else 15) for x,y in outline]
            face(outer[1:-1]+[point(u+radius,t),point(u-radius,t)],facade)
            for j in range(len(outer)-1):
                face([inner[j],inner[j+1],outer[j+1],outer[j]],shade)
            face(inner[::-1],facade)
            l = u+radius
        pier(l,r)

    # Eaves over the wing roofs and three progressively narrower halls.
    # Each tuple gives the wall limits, the projecting bay and measured arch heads.
    rows = [
        (774,916,331,171,64,[(95,18,813),(152,19,813),(269,29,797),(384,32,781),
                             (503,30,797),(622,19,813),(679,19,813)],
         [(151,21,811),(227,23,806),(305,24,805),(383,25,804),(464,24,805),(542,22,806),(616,20,811)],
         [(1078,28,801),(1192,29,798),(1307,28,801)],[(1003,32,804),(1105,34,804),(1212,34,804)]),
        (646,731,206,190,59,[(272,23,668),(384,29,647),(500,24,668)],
         [(279,28,670),(382,29,663),(484,28,670)],
         [(1084,23,669),(1193,26,667),(1301,24,669)],[(1032,23,670),(1118,24,668),(1205,23,670)]),
        (503,581,183,173,55,[(282,22,527),(384,27,499),(493,22,527)],
         [(285,26,525),(382,27,521),(478,25,525)],
         [(1095,23,525),(1193,24,524),(1292,23,525)],[(1039,20,525),(1117,23,524),(1200,22,525)]),
        (360,436,156,149,52,[(293,19,385),(384,26,355),(480,19,385)],
         [(293,23,385),(382,25,381),(470,24,385)],
         [(1107,22,385),(1190,22,383),(1272,22,385)],[(1045,18,386),(1116,21,383),(1191,19,386)])]
    for j,(t,b,a,d,bay,front,back,right,left) in enumerate(rows):
        mid = len(front)//2
        def offset(row,c):
            return [(x-c,r,y) for x,r,y in row]
        wall(0,-a,-bay,t,b,d,offset(front[:mid],384))
        wall(0,bay,a,t,b,d,offset(front[mid+1:],384))
        reach = 12 if j==0 else 26
        wall(0,-bay,bay,t-10,b,d+reach,offset(front[mid:mid+1],384))
        for s in (-1,1):
            line = [h.at(384+s*bay,y,z) for y,z in [(b,-d-reach),(b,-d),(t-10,-d),(t-10,-d-reach)]]
            face(line[::s],stone)
        wall(2,-a,a,t,b,d,offset(back,384))
        wall(1,-d,d,t,b,a,offset(right,1191))
        wall(3,-d,d,t,b,a,offset(left,1116))
        h.solid(384-a,384+a,t,-d,d,b)
        h.solid(384-bay,384+bay,t-10,-d-reach,-d,b)
        top = [731,581,436,294][j]
        # Pilasters and stepped capitals stand forward of the central bay.
        def relief(p,n):
            if abs(n.y)<.9:
                return stone(p,n)
            return h.project("front",lambda x,y,z:(x,min(y,886)))(p,n)
        for sign in (-1,1):
            x = 384+sign*(bay-12)
            z = -d-reach
            for radius,head,foot,extension in [(12,t-10,t+2,9),(9,t+2,b-13,6),(12,b-13,b,9)]:
                h.brick(x-radius,x+radius,head,foot,z-extension,z,relief)
        if j==0:
            for x in (65,191,212,555,577,706):
                for radius,head,foot in [(10,774,791),(7,791,899),(10,899,916)]:
                    h.brick(x-radius,x+radius,head,foot,-180,-171,relief)
        course([(t,a,d),(t-6,a+8,d+7),(t-13,a+19,d+20),
                (t-19,a+24,d+24),(t-24,a+24,d+24),
                (t-24,a-8,d-6),(top+10,a-8,d-6),
                (top+9,a-3,d-1),(top+(3 if j==0 else 0),a-3,d-1)],moulding if j==0 else skin)
        h.brick(384-bay-13,384+bay+13,t-33,t-23,-d-44,-d+2,relief)
        h.brick(384-bay-4,384+bay+4,t-23,t-10,-d-32,-d+2,relief)
        # A raised centre landing bridges the setback of the storey above.
        if j==0:
            h.brick(161,607,top,top+42,-196,196,trim)
            for x in (63,608):
                h.brick(x,x+97,top-2,top+5,-166,166,stone)
        if j<3:
            h.brick(384-bay-8,384+bay+8,top,top+16,-max(d+15,223-j*16),-max(d-1,196 if not j else d-1),relief)

    # A fluted bell. Every flute has its own crest and two recessed shoulders.
    def turn(profile,count,paint,rib=0):
        rings = []
        for y,r in profile:
            ring = []
            for k in range(count):
                a = tau*k/count
                radius = r*(1-rib if k%3==0 else 1)
                ring.append(h.at(384+radius*cos(a),y,radius*sin(a)))
            rings.append(ring)
        h.m.loft(rings,paint)
    turn([(294,114),(279,114),(270,106),(256,105),(251,110),(244,110)],24,skin)
    def bell(p,n):
        # Project a circular plan onto each whole ring at once. Tighten the
        # spacing of the outer rings to keep the stone courses continuous.
        def uv(x,y,z):
            r = (96-(244-y)*.7)
            k = r/((x-384)**2+z*z)**.5
            return 768+(x-384)*k,449-z*k
        return h.project('top',uv)(p,n)
    turn([(244,98),(223,96),(198,86),(178,71),(160,51),(146,30)],48,
         bell,.045)
    turn([(146,34),(139,34),(134,24),(124,24),(119,15),(109,19),
          (100,10),(92,14),(84,7),(78,10),(60,1)],10,skin)
    h.solid(302,466,177,-82,82,294)

    for center in (296,472):
        guardian(h,center)
    return h


def guardian(h,c):
    # The 1.6 m carving stands on a separate extension of the stair cheek.
    k = 1.6/h.s/446
    z0 = -344
    def point(x,y,z):
        return h.at(c+x*k,890+(y-33)*k,z0+z*k)
    def paint(p,n):
        uv = []
        for v in p:
            x,y,z = h.pixel(v)
            x,y,z = (x-c)/k,33+(y-890)/k,(z-z0)/k
            if n.z>.8:
                key,u,v = 'crown',192+x,256-z
            elif abs(n.y)>abs(n.x):
                key,u,v = ('face',192+x,y) if n.y<0 else ('tail',192-x,y)
            else:
                key,u,v = ('flank',192+z,y+512) if n.x>0 else ('mane',192-z,y+512)
            uv.append((u,v))
        return h.A.face(key,uv)
    base = h.swatch(102,379,279,413,'face')
    h.brick(c-17,c+17,890+446*k,965,-361,-327,base)
    h.solid(c-17,c+17,890,-361,-327)
    h.m.loft([[point(a*x,y,b*z) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
              for y,a,b in [(479,108,127),(454,108,127),(437,92,109),
                            (366,92,109),(359,102,122),(336,102,122)]],paint)
    def round_part(x,profile,n=8):
        h.m.loft([[point(x+a*cos(i*tau/n),y,z+b*sin(i*tau/n))
                   for i in range(n)] for y,z,a,b in profile],paint)
    round_part(0,[(336,44,61,63),(259,37,84,81),(180,0,65,84),(124,-37,50,51)])
    round_part(0,[(228,-53,32,35),(158,-52,76,47),(93,-58,69,52),(50,-48,48,43),(33,-42,19,18)])
    round_part(0,[(129,-98,19,14),(112,-107,27,19),(96,-102,21,16)],6)
    for x in (-43,43):
        round_part(x,[(81,-61,14,11),(59,-58,16,14),(48,-56,8,7)],6)
    for x in (-26,26):
        round_part(x,[(337,-83,23,29),(318,-83,23,27),(305,-74,15,17),(184,-53,20,21)],6)
