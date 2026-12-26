"""Closed cross sections in drawing pixels. All three styles use HeroRig's Foot and Toes."""
import math
from mathutils import Vector
V3 = lambda x,y,z: Vector((x,y,z))
from pathlib import Path
import bpy
import numpy as np
from outline import figure


def paint_profile(key,atlas,ground,profile,sole,top,grow):
    """Pack the outside of the shoe in the free space beside the trousers."""
    path = Path.cwd()/f'concept/people/npc_{key}_views.webp'
    image = bpy.data.images.load(str(path))
    w,h = image.size
    picture = np.array(image.pixels[:],np.float32).reshape(h,w,4)[::-1,:int(w*.285),:3]
    bpy.data.images.remove(image)
    mask = figure(picture,.03)
    rows = np.flatnonzero(mask.sum(1)>3)
    k = (rows[-1]+1-rows[0])/(sole-top)
    y = rows[-1]+1-np.rint(np.arange(130)*k).astype(int)
    y = np.clip(y,0,h-1)
    x = mask[y].argmax(1)
    mid = np.median(x[15:42]-profile[sole-42:sole-15][::-1,0]*k)
    left,base = 903,500
    scale = .57
    xx = np.clip(np.rint(mid+(np.arange(116)/scale-116)*k).astype(int),0,picture.shape[1]-1)
    yy = np.clip(np.rint(rows[-1]+1-(np.arange(78)[::-1]/scale)*k).astype(int),0,h-1)
    patch = picture[np.ix_(yy,xx)]
    inside = mask[np.ix_(yy,xx)]
    atlas[base-77:base+1,left:left+116] = grow(patch*inside[:,:,None],inside,12)
    ground[base-77:base+1,left:left+116] = ~inside
    def uv(depth,z):
        row = min(74,max(4,round(z*scale)))
        candidates = np.flatnonzero(inside[77-row])
        if key == 'peacock' and len(candidates)<3:
            # Keep every corner of a foot face on its own paint island.
            # Find an adjacent painted row when the profile is too narrow.
            for other in sorted(range(4,75),key=lambda r:abs(r-row)):
                candidates = np.flatnonzero(inside[77-other])
                if len(candidates)>=3:
                    row = other
                    break
        if not len(candidates): return None
        col = min(max((depth+116)*scale,candidates[0]+1),candidates[-1]-1)
        return ((left+col+.5)/1024,1-(base-row+.5)/1024)
    def toe(t,v,behind):
        """A place on a painted toe: t runs from the claw to the ankle, v from the sole to the top."""
        low = np.flatnonzero(inside[78-round(40*scale):].any(0)); shaft = np.flatnonzero(inside[78-round(62*scale)])
        a,b = (low[-1],shaft[-1]-3) if behind else (low[0],shaft[0]+6)
        col = round(a+(b-a)*min(1,max(.02,t))); rows = 77-np.flatnonzero(inside[:,min(115,max(0,col))])
        if not len(rows): return uv(0,20)
        bottom = rows[-1]; top = min(rows[0],bottom+round(24*scale)); row = bottom+(top-bottom)*(.12+.76*v)
        return ((left+col+.5)/1024,1-(base-row+.5)/1024)
    uv.toe = toe
    return uv


TOP = 98            # no shaft rises above this: the trouser leg comes down to it

def footwear(kind, verts, weights, faces, uvs, at, cx, sole, scale, bone, profile_uv, drawing, profile, *, peacock=False, shift=0):
    """Each section gives height, inside and outside, toe and heel in the side view.
    shift moves a foot measured in the drawing out to its own bone, in drawing pixels. The paint stays where it was drawn.
    Returns the open top of each shaft, where the trouser leg is joined on."""
    tops = {}
    for suffix,sign in [('L',1),('R',-1)]:
        foot,toes = 'Foot'+suffix,'Toes'+suffix
        def loft(rows,steps=12,roundness=.68,paint=None,narrow=None):
            rings = []
            if rows[-1][0]>70:       # the shaft ends below the cuff
                rows = [row for row in rows if row[0]<=TOP]; tops[suffix] = rows[-1]
            for z,left,right,front,back in rows:
                ring = []
                for j in range(steps):
                    theta = j*math.tau/steps
                    def curve(x): return math.copysign(abs(x)**roundness,x)
                    x = (left+right+(right-left)*curve(math.cos(theta)))/2
                    y = (front+back+(back-front)*curve(math.sin(theta)))/2
                    if narrow: x = narrow(x,y,z)
                    ring.append((len(verts),x,y,z))
                    verts.append(Vector((sign*(x+shift)*scale,y*scale,z*scale)))
                    t = min(1,max(0,(bone(toes).y+.025-y*scale)/.05))
                    weights.append({foot:1-t,toes:t})
                rings.append(ring)
            def face(points):
                if sign<0: points = points[::-1]
                faces.append([v[0] for v in points])
                a,b,c = (verts[q[0]] for q in points[:3])
                normal = (b-a).cross(c-a).normalized()
                lateral = abs(normal.x)>.52; behind = normal.y>.62          # the back view has the heel
                use_profile = lateral and not (peacock and max(q[3] for q in points)>62)   # his band sits lower in the side view
                uv = []
                for _,x,y,z in points:
                    px,pz = paint(x,y,z) if paint else (x,max(6,z))
                    outside = profile_uv(y,z) if use_profile and not behind else None
                    uv.append(outside or at('body',0 if behind else 1,cx+sign*px,sole-pz))
                uvs.append(uv)
            face(rings[0][::-1])
            for a,b in zip(rings,rings[1:]):
                for j in range(steps): face([a[j-1],a[j],b[j],b[j-1]])
            if rows[-1] is not tops.get(suffix): face(rings[-1])

        if kind=='talon':
            talon(drawing,profile,cx,sole,scale,sign,bone,suffix,loft,verts,weights,faces,uvs,profile_uv,shift)
        elif kind in ('cloven','paw','bare'):
            # Width of the leg, ball and toe fan from the front. Instep,
            # contact patch and heel from the first profile.
            split = kind=='cloven'
            count = 2 if split else 5 if kind=='bare' else 4
            # Align each sole independently when the last few pixels on
            # one hoof stop a row above its partner in the drawing.
            halves = (drawing[:,:cx][:,::-1], drawing[:,cx:])
            ends = [np.flatnonzero(half.sum(1)>2)[-1]+1 for half in halves]
            def measure(h):
                bands = [np.flatnonzero(half[end-max(h,1)]) for half,end in zip(halves,ends)]
                xs = bands[1]
                outside = (xs[-1]+1+bands[0][-1])/2
                inside = min(outside-18,xs[0])
                low,high = profile[sole-max(h,1)]
                return h, inside, outside, low, high
            body = []
            heights = [0,1,2,3,4,5,11,19,27,36,42,50,58,68,81,94]
            for height in heights:
                h,left,right,fore,heel = measure(height)
                # The heel sits behind the toes, merging into the upper shaft.
                depth = max(0,1-h/(39 if split else 30))
                body.append((h,left+(right-left)*.08*depth,right-3*depth,fore+(heel-fore)*.34*depth,heel))
            narrow = None
            if not split:       # the heel sits under the ankle and is as wide as the ankle, only the front fans out to the toes
                _,inner,outer,_,_ = measure(58)
                _,wide_in,wide_out,tip,back = measure(8)
                inner,outer = inner+1,outer-1
                def narrow(x,y,z):
                    t = min(1,max(0,((y-tip)/(back-tip)-.40)/.34)); t = t*t*(3-2*t)*min(1,max(0,(60-z)/22))
                    k = (x-wide_in)/(wide_out-wide_in)
                    return x+(inner+(outer-inner)*k-x)*t
            loft(body,10,.8,narrow=narrow)
            for j in range(count):
                toe = []
                levels = [0,1,2,3,6,15,24,32,40] if split else [0,1,2,4,11,19,25]
                for h in levels:
                    _,left,right,fore,heel = measure(h)
                    step = (right-left)/count
                    centre = left+(j+.5)*step
                    half = step*(.48 if h<20 else .51)
                    outer = min(1,h/4)
                    far = fore
                    if split and h>=2:
                        far = min(fore,max(fore-17, bone(toes).y/scale+5))
                    toe.append((h,centre-half,centre+half,far+outer*abs(j-(count-1)/2)*2,fore+(heel-fore)*.56))
                loft(toe,8 if split else 6,.69,narrow=narrow)
        elif kind=='boot':
            # Rubber outsole, welt, one rounded cap, instep and laced shaft.
            loft([(0,81,140,-53,-22),(1,80,141,-56,-16),(2.25,76,145,-67,-11),
                  (3,74,149,-70,51),(6,73,153,-80,67),(14,72,154,-99,70),
                  (18,71,154,-101,70),(21,73,151,-98,67),(25,70,151,-99,68),
                  (37,70,149,-94,66),(48,70,144,-90,66),(57,68,138,-61,66),
                  (76,66,132,-31,64),(98,64,130,-18,68),(119,65,129,-18,65)])
        elif kind=='hoof':
            # The fetlock runs inside the trouser cuff. Each half has its own flat underside.
            loft([(19,68,108,-29,22),(29,65,110,-29,25),(43,66,103,-20,20),
                  (57,66,97,-11,26),(76,64,91,-6,33),(102,63,92,5,35),(121,62,90,1,33)],
                 10,.9,lambda x,y,z:(min(96,max(74,x)),z))
            for i in range(2):
                middle = 77+24*i
                loft([(0,middle-11,middle+8-14*i,-46,-6),(1,middle-11,middle+9-14*i,-46,0),
                      (3,middle-11,middle+11,-46,15),(10,middle-12,middle+12,-47,21),
                      (19,middle-11,middle+11,-39,23),(28,middle-10,middle+10,-26,19),
                      (32,middle-8,middle+8,-19,12)],8,.74)
        else:
            # Two sandal lasts share a sole, instep, toe fan and two straps.
            large = kind=='sandal'
            centre,half,tip,heel = (111,37,-100,51) if large else (82,29,-73,46)
            def section(z,k,front,back,dx=0):
                return (z,centre+dx-k*half,centre+dx+k*half,front,back)
            sole_z = 14 if large else 10
            start = [(0,92,129,-66,-44),(1,87,128,-64,-40),(2,81,134,-76,-22),
                     (3,79,138,-84,29)] if large else [(0,71,95,-55,-18),(1,69,96,-55,-12),
                     (2,63,101,-63,19),(3,61,105,-69,36)]
            loft(start+[section(6,.97,tip+2,heel-1),section(sole_z,1,tip,heel),section(sole_z+2,.95,tip+2,heel-2)])
            loft([section(sole_z,.93,tip+19,heel-3),section(sole_z+9,.93,tip+20,heel-5),
                  section(sole_z+16,.88,tip+27,heel-6,-3),section(45 if large else 33,.82,tip+(18 if large else 32),heel-5,-6),
                  section(60 if large else 43,.72,-48 if large else -23,heel-7,-10),
                  section(79 if large else 59,.56,-16 if large else -6,39,-15),
                  section(112,.55,-10,39,-18)],10,.85)
            for j in range(4):
                mid = centre+half*(-.67+j*.45)
                r = half*(.28 if not j else .215)
                end = tip+4+j*2
                loft([(sole_z+1,mid-r,mid+r,end+2,tip+28),
                      (sole_z+7,mid-r,mid+r,end,tip+32),
                      (sole_z+14-j,mid-r*.65,mid+r*.65,end+4,tip+28)],6,.85)
            for z,front,dx,width in ([(35,-81,-3,.93),(61,-46,-11,.77)] if large else [(25,-54,-3,.98),(40,-29,-7,.82)]):
                loft([section(z-10,width*.94,front+3,front+28,dx),
                      section(z-3,width,front,front+26,dx),
                      section(z+5,width*.94,front+6,front+23,dx)],8,.50)
    return tops


def talon(drawing,profile,cx,sole,scale,sign,bone,suffix,loft,verts,weights,faces,uvs,profile_uv,shift=0):
    """A bird's foot: a scaled shaft, three toes that fan out in front, one behind, each with a curved claw."""
    halves = (drawing[:,:cx][:,::-1],drawing[:,cx:])
    def across(h):
        bands = [np.flatnonzero(half[sole-max(h,1)]) for half in halves]; bands = [b for b in bands if len(b)]
        return sum(b[0] for b in bands)/len(bands),sum(b[-1]+1 for b in bands)/len(bands)
    low = [across(h) for h in range(8,36,3)]; left,right = min(a for a,_ in low),max(b for _,b in low)
    side = [profile[sole-h] for h in range(5,36,3)]; fore,heel = min(a for a,_ in side),max(b for _,b in side)
    a,b = across(66); f,k = profile[sole-66]; mid,half = (a+b)/2,(b-a)/2; deep,thick = (f+k)/2,(k-f)/2
    rows = []
    for h,wide in [(0,.72),(2,.98),(8,1.18),(18,1.30),(30,1.24),(42,1.08),(54,1)]: rows.append((h,mid-half*wide,mid+half*wide,deep-thick*wide*1.05,deep+thick*wide))
    for h in (66,80,96):
        l,r = across(h); u,v = profile[sole-h]; v = min(v,deep+thick*1.3); rows.append((h,l,r,u,v))
    loft(rows,10,.9,lambda x,y,z:(min(mid+half*.7,max(mid-half*.7,x)) if z<50 else x,max(z,34)))
    size = half*.62
    def toe(end,behind):
        """Rings from inside the foot to the claw's tip."""
        start = V3(mid,deep+(thick*.2 if behind else -thick*.2),21); end = V3(*end,size*.92); way = end-start; claw = size*2.0; flat = V3(way.x,way.y,0).normalized(); aside = V3(-flat.y,flat.x,0)
        path = [(start,1.12,1),(start+way*.35+V3(0,0,4),1.0,.80),(start+way*.68+V3(0,0,1.5),.86,.52),(end-flat*size*.5,.94,.30),(end+flat*size*.45,.72,.20),
                (end+flat*(size*.62)+V3(0,0,size*.22),.44,.13),(end+flat*(size*.62+claw*.45)+V3(0,0,size*.05),.30,.07)]
        tip = end+flat*(size*.62+claw*.85)-V3(0,0,size*.86); rings = []; n = 6
        def put(p):
            verts.append(Vector((sign*(p.x+shift)*scale,p.y*scale,max(0,p.z)*scale))); t = min(1,max(0,(bone('Toes'+suffix).y+.025-p.y*scale)/.05)); weights.append({'Foot'+suffix:1-t,'Toes'+suffix:t}); return len(verts)-1
        for p,k,t in path: rings.append([(put(p+aside*(size*k*math.cos(i*math.tau/n))+V3(0,0,size*k*math.sin(i*math.tau/n))),t,.5+.5*math.sin(i*math.tau/n)) for i in range(n)])
        point = (put(tip),.03,.3); first = len(faces)
        def face(ps): faces.append([p[0] for p in ps]); uvs.append([profile_uv.toe(t,v,behind) for _,t,v in ps])
        for a,b in zip(rings,rings[1:]):
            for i in range(n): face([a[i-1],a[i],b[i],b[i-1]])
        for i in range(n): face([rings[-1][i-1],rings[-1][i],point])
        from hands import outward; outward(verts,faces,uvs,first)
    length = deep-fore; claw = size*2.3
    toe((left+size*1.1,fore+length*.34+claw*.6),False); toe((mid+(right-mid)*.22,fore+claw),False); toe((right-size*1.2,fore+length*.24+claw*.6),False)
    toe((mid-half*.25,heel-claw*.8),True)
