"""Closed cross sections in drawing pixels. All three styles use HeroRig's Foot and Toes."""
import math
from mathutils import Vector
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
    mask = figure(picture)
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
    runs = []
    if key in ('eagle','parrot','peacock'):
        # The toes fan apart. Sample the continuous scaled skin of the
        # instep for their side walls, away from gaps between claws.
        patch = inside[55:72]
        for a in range(11):
            xs = np.flatnonzero(patch[a:a+7].all(0))
            for run in np.split(xs,np.flatnonzero(np.diff(xs)>1)+1):
                if len(run)>4: runs.append((len(run),a,run))
    def uv(depth,z):
        row = min(74,max(4,round(z*scale)))
        if key == 'nilgai' and z>30:
            # The pale fur on the muzzle side of the ankle blends into the studio.
            # Map the shaft onto a continuous strip of darker fur above the hoof.
            row = round(19+min(1,(z-30)/80)*13)
            candidates = np.flatnonzero(inside[44:60].all(0))
            if len(candidates)>2:
                x = min(1,max(0,(depth+23)/58))
                col = candidates[1]+x*(candidates[-2]-candidates[1])
                return ((left+col+.5)/1024,1-(base-row+.5)/1024)
        if runs and z<46:
            _,a,run = max(runs,key=lambda entry:entry[0])
            x = min(1,max(0,(depth+82)/143))
            return ((left+run[1]+x*(run[-2]-run[1])+.5)/1024,1-(base-77+56+a+4*z/46+.5)/1024)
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
    return uv


def footwear(kind, verts, weights, faces, uvs, at, cx, sole, scale, bone, profile_uv, drawing, profile, *, peacock=False):
    """Each section gives height, inside and outside, toe and heel in the side view."""
    for suffix,sign in [('L',1),('R',-1)]:
        foot,toes = 'Foot'+suffix,'Toes'+suffix
        def loft(rows,steps=12,roundness=.68,paint=None):
            rings = []
            for z,left,right,front,back in rows:
                ring = []
                for j in range(steps):
                    theta = j*math.tau/steps
                    def curve(x): return math.copysign(abs(x)**roundness,x)
                    x = (left+right+(right-left)*curve(math.cos(theta)))/2
                    y = (front+back+(back-front)*curve(math.sin(theta)))/2
                    ring.append((len(verts),x,y,z))
                    verts.append(Vector((sign*x*scale,y*scale,z*scale)))
                    t = min(1,max(0,(bone(toes).y+.025-y*scale)/.05))
                    weights.append({foot:1-t,toes:t})
                rings.append(ring)
            def face(points):
                if sign<0: points = points[::-1]
                faces.append([v[0] for v in points])
                rear = sum(v[2] for v in points)>len(points)*25
                a,b,c = (verts[q[0]] for q in points[:3])
                normal = (b-a).cross(c-a).normalized()
                lateral = abs(normal.x)>.52 or rear or (kind=="hoof" and min(q[3] for q in points)>18)
                use_profile = lateral or (kind=="talon" and min(p[3] for p in points)<46)
                uv = []
                for _,x,y,z in points:
                    px,pz = paint(x,y,z) if paint else (x,max(6,z))
                    outside = profile_uv(y,z) if (use_profile if peacock else lateral or kind=="talon" and z<46) else None
                    uv.append(outside or at('body',1,cx+sign*px,sole-pz))
                uvs.append(uv)
            face(rings[0][::-1])
            for a,b in zip(rings,rings[1:]):
                for j in range(steps): face([a[j-1],a[j],b[j],b[j-1]])
            face(rings[-1])

        if kind in ('cloven','paw','bare','talon'):
            # Width of the leg, ball and toe fan from the front. Instep,
            # contact patch and heel from the first profile.
            split = kind=='cloven'
            count = 3 if kind=='talon' else 2 if split else 5 if kind=='bare' else 4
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
            heights = [0,1,2,3,4,5,11,19,27,36,42,50,58,68,81,94,111]
            if kind=='talon': heights = [0,1,2,3,7,11,16,22,28,36,45,58,70,85,111]
            if peacock: heights = list(range(14)) + [18,23,34,48,83,108]
            for height in heights:
                h,left,right,fore,heel = measure(height)
                # The heel sits behind the toes, merging into the upper shaft.
                depth = max(0,1-h/(39 if split else 30))
                if kind=='talon':
                    # Keep the ankle narrow above the three splayed toes.
                    mid = (left+right)/2
                    left,right = mid+(left-mid)*(1-.48*depth),mid+(right-mid)*(1-.48*depth)
                if peacock:
                    # The collar of the foot loft belongs inside the cuff.
                    # Keep the standing contact patch and ankle profile.
                    overlap = min(1,max(0,(h-75)/33))
                    heel -= 29*overlap
                    fore += 13*overlap
                    middle = (left+right)/2
                    left += .36*overlap*(middle-left)
                    right -= .36*overlap*(right-middle)
                body.append((h,left+(right-left)*.08*depth,right-3*depth,fore+(heel-fore)*.34*depth,heel))
            loft(body,10,.8)
            for j in range(count):
                toe = []
                levels = [0,1,2,3,6,15,24,32,40] if split else [0,1,2,4,11,19,25]
                if kind=='talon': levels = [0,1,2,4,7,9,10,11,13,17,21,24,27,30]
                for h in levels:
                    _,left,right,fore,heel = measure(h)
                    step = (right-left)/count
                    centre = left+(j+.5)*step
                    half = step*(.48 if h<20 else .51)
                    outer = min(1,h/4)
                    far = fore
                    if kind=='talon':
                        half = min(10,step*.40)
                        if j!=1:
                            centre = left+half if j==0 else right-half
                            far += (heel-fore)*.15
                    if split and h>=2:
                        far = min(fore,max(fore-17, bone(toes).y/scale+5))
                    if peacock and h<14:
                        centre+=4
                        far-=6
                    toe.append((h,centre-half,centre+half,far+outer*abs(j-(count-1)/2)*2,fore+(heel-fore)*.56))
                loft(toe,8 if split else 6,.69)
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
