"""Flight feathers on the same surface and skeleton as the clothed body."""
from pathlib import Path
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector as V, Matrix
from build_person import ease, grow, mix, PEOPLE, SIZES, SPECS
from outline import figure

root = Path.cwd()
# Tip-to-tip span in standing heights, then the top and bottom feather banks.
BIRDS = {'Eagle':(2.60,81,352), 'Parrot':(2.12,78,351), 'Peahen':(2.10,69,337), 'Peacock':(2.10,82,352)}
BODY = 804


def tail_arc(t):
    return math.sqrt(max(0,1-(2*t-1)**2))


def plumage(name, label, street):
    """Use separate dorsal and ventral paint. Keep the original body UV islands together."""
    _,top,bottom = BIRDS[name]
    im = bpy.data.images.load(str(root/f'concept/people/npc_{name.lower()}_wings.webp'))
    w,h = im.size
    source = np.array(im.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]
    bpy.data.images.remove(im)
    train = None
    if name == 'Peacock':
        drawing = bpy.data.images.load(str(root/'concept/people/npc_peacock_train.webp'))
        sw,sh = drawing.size
        train = np.array(drawing.pixels[:],np.float32).reshape(sh,sw,4)[::-1,:,:3]
        bpy.data.images.remove(drawing)
    # Take the secondary and primary feather rows below the sleeve and hand.
    cloth = np.zeros((1024-BODY,1024,3),np.float32)
    mask = np.ones(cloth.shape[:2],bool)
    for x,off in ((0,top),(404,bottom),(808,top)):
        tail = x==808
        width = 216 if tail else 404
        u,v = np.meshgrid(np.linspace(0,1,width),np.linspace(0,1,len(cloth)))
        if tail and train is not None:
            across = np.clip((2*u-1)*4.7,-1,1)
            x_sample = 177 + across*(24+116*v)
            y_sample = 540 - v*(72-40*across**2)
            part = train[(y_sample*sh/800).astype(int),(x_sample*sw/800).astype(int)]
        elif tail:
            px = 389+u*18
            py = 193+v*39-u*10
        else:
            px = 413+u*185
            py = off+v*(44 if name=="Parrot" else 51)-u*8
        if not tail or train is None:
            part = source[(py*h/720).astype(int),(px*w/720).astype(int)]
        bg = np.median(source[:8].reshape(-1,3),axis=0)
        keep = np.abs(part-bg).max(2)>.07
        cloth[:,x:x+width] = grow(part*keep[:,:,None],keep,24)
        mask[:,x:x+width] = ~keep
    if train is not None:
        u,v = np.meshgrid(np.linspace(-.5,.5,68),np.linspace(0,1,len(cloth)))
        # The eye on the upper central feather in the display drawing.
        # One coordinate system follows its shaft instead of the fan arc.
        x = 179 + u*25 - 24*np.clip((.68-v)/.32,0,1)
        y = 553 - 108*v
        head = train[(y*sh/800).astype(int),(x*sw/800).astype(int)]
        picked = np.abs(head-np.median(train[:8].reshape(-1,3),axis=0)).max(2)>.07
        cloth[:,812:880] = grow(head*picked[:,:,None],picked,24)
        mask[:,812:880] = ~picked
        brown = cloth[:,64:132]
        value = brown @ np.array([.24,.58,.18])
        cloth[:,953:1021] = np.stack((value*1.03,value*.89,value*.72),axis=2)
        mask[:,953:1021] = mask[:,64:132]
    for suffix,band in [('',cloth),('_MASK',np.repeat(mask[:,:,None],3,2))]:
        image = bpy.data.images[label+suffix]
        image.scale(1024,BODY)
        pixels = np.array(image.pixels[:],np.float32).reshape(BODY,1024,4)
        full = np.concatenate((np.dstack((band[::-1],np.ones(band.shape[:2]))),pixels)).astype(np.float32)
        image.scale(1024,1024)
        image.pixels.foreach_set(full.ravel())
        image.update()
        image.pack()
        if street: continue
        path = root/'assets/people'/f'{name}{suffix}.webp'
        if suffix:
            path = path.with_name(name+'_RMA.webp')
            old = bpy.data.images.load(str(path))
            old.colorspace_settings.name='Non-Color'
            old.scale(256,BODY//4)
            values = np.array(old.pixels[:],np.float32).reshape(BODY//4,256,4)
            bpy.data.images.remove(old)
            full = np.concatenate((np.tile([.86,0,1,1],(256-BODY//4,256,1)),values)).astype(np.float32)
        out = bpy.data.images.new('Paint',full.shape[1],full.shape[0],alpha=False)
        out.colorspace_settings.name='Non-Color'
        out.pixels.foreach_set(full.ravel())
        out.update()
        out.filepath_raw=str(path)
        out.file_format='WEBP'
        out.save(quality=100 if suffix else 92)
        bpy.data.images.remove(out)


def build(name, street=False):
    label = name+('Street' if street else '')
    path = root/f'blender/people/{label}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    bpy.context.preferences.filepaths.save_version=0
    body = bpy.data.objects[label]
    rig = body.find_armature()
    bones = rig.data.bones
    me = body.data
    assert not me.shape_keys
    plumage(name,label,street)
    height = max(v.co.z for v in me.vertices)
    base = bones['Tail0'].head_local
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    if name == 'Peacock':
        # The side painting includes feathers at the hip. Follow the body
        # beneath them and raise the center of the cloth into a shallow vent.
        for vertex in bm.verts:
            p = vertex.co
            rear = ease(.070,.18,p.y)
            coat = ease(.61,.685,p.z)*(1-ease(.96,1.15,p.z))
            vent = (1-ease(.016,.052,abs(p.x)))*(1-ease(.70,.82,p.z))
            p.y -= .063*rear*coat
            p.z += .077*rear*coat*vent
    deform = bm.verts.layers.deform.verify()
    for f in bm.faces:
        for l in f.loops: l[uv].uv.y = 1-(1-l[uv].uv.y)*BODY/1024
    targets = {}
    display_targets = {}

    def hidden(p):
        # On the ground a bird has no tail to see. It waits inside the hips and
        # grows out with the wings, or with the fan of the display.
        return base+V((0,-.026,.026))+(p-base)*.03
    def vertex(p,q,weights):
        v = bm.verts.new(p)
        for bone,value in weights.items():
            if value>0: v[deform][body.vertex_groups[bone].index]=value
        targets[v]=q
        return v
    def surface(count, section, sign, tail=False):
        # A closed lenticular section. Both sides share every leading and
        # trailing edge, including across the elbow and wrist.
        rows=[]
        ring = ((0,0),(.42,1),(1,0),(.42,-1))
        if tail and name == 'Peacock':
            ring = ((0,0),(.24,.73),(.69,.83),(1,0),(.69,-.83),(.24,-.73))
        for i in range(count+1):
            row=[]
            for d,z in ring:
                p,q,weights=section(i/count,d,z,i)
                if tail: p = hidden(p)
                vert = vertex(p,q,weights)
                if tail and name == 'Peahen':
                    spread = 2*i/count - 1
                    display_targets[vert] = base + V((
                        spread*(.039+.54*d), -.01+.33*d+z*.018, (.78-.28*spread**2)*d,
                    ))
                row.append((vert,i/count,d))
            rows.append(row)
        def face(points,under,cap=False):
            if sign<0: points=points[::-1]
            f=bm.faces.new([p[0] for p in points])
            f.smooth=True
            for corner,(loop,(_,t,d)) in enumerate(zip(f.loops,points)):
                x = 815+192*t if tail else (404 if under else 0)+7+386*t
                if tail:
                    x = 910+(t-.5)*((12+26*d) if name == 'Peacock' else (29+165*d))
                    chord = .98-.17*(2*t-1)**2 if name == 'Peacock' else .53+.45*tail_arc(t)
                else:
                    chord = .74+.25*math.sin(math.pi*t)-.53*t**5
                if cap and name == 'Peacock':
                    x += (1 if corner==1 else -1 if corner==3 else 0)*8
                loop[uv].uv=(x/1024,1-(BODY+6+205*d*chord)/1024)
        for a,b in zip(rows,rows[1:]):
            for j in range(len(ring)):
                k=(j+1)%len(ring)
                face([a[j],b[j],b[k],a[k]],j>=len(ring)//2)
        face(rows[0],False,True)
        face(rows[-1][::-1],False,True)

    for sd,sign in [('L',1),('R',-1)]:
        up,lo,hand = [n+sd for n in ('UpperArm','LowerArm','Hand')]
        shoulder,wrist = bones[up].head_local,bones[hand].head_local
        axis=(wrist-shoulder).normalized()
        down=V((axis.z*sign,0,-abs(axis.x))).normalized()
        back=V((0,1,0))
        length=(wrist-shoulder).length
        span=height*BIRDS[name][0]/2-abs(shoulder.x)
        elbow = (bones[lo].head_local-shoulder).dot(axis)
        forearm = length-elbow

        def wing(t,d,z,i):
            a = t*span
            root_blend = ease(-.012,.38*elbow,a)
            lower = ease(elbow-.40*elbow,elbow+.42*forearm,a)
            palm = ease(length-.42*forearm,length+.40*forearm,a)
            weights = {
                'Shoulder'+sd:1-root_blend,
                up:root_blend*(1-lower),
                lo:root_blend*lower*(1-palm),
                hand:root_blend*lower*palm,
            }
            # The shoulder carries the biggest section. From the wrist the
            # leading edge turns aft and the primaries taper into rounded tips.
            outer = ease(length/span,.86,t)
            finger = 0 if street else (.5-.5*math.cos(math.tau*3*(t-.67)/.33))*ease(.66,.75,t)
            taper = math.sqrt(max(.002,1-t**6))
            breadth = .82 if name == 'Parrot' else 1 if name == 'Eagle' else .92
            chord = height*breadth*(.225+.14*math.sin(math.pi*t*.96))*taper
            chord *= 1-.12*finger
            sweep = -.087*math.sin(math.pi*min(1,a/length)*.72)+.24*outer**1.65+.071*ease(.87,1,t)
            reach = a-.049*(1-ease(0,.22,t))+outer*min(.18,span-a)*d
            fullness = (.062+.031*math.sin(math.pi*t))*taper
            camber = (.049+.026*outer)*math.sin(math.pi*d)
            q = shoulder+axis*reach+down*(sweep+d*chord)+back*(.042+camber+fullness*z+.042*outer*d*d)
            # Match the palm's bind roll so the dorsal banks follow the same
            # arc as the shoulder and forearm in the flight actions.
            roll = math.radians(54*sign)*weights[hand]
            q = wrist+Matrix.Rotation(roll,3,axis)@(q-wrist)
            # Closed, the wing waits inside the arm. Where two bones share a row it sits
            # on their joint, which no bend can move, so nothing sticks out of an elbow.
            joint = bones[lo].head_local
            if root_blend < 1: p = shoulder
            elif lower <= 0: p = shoulder.lerp(joint,ease(.38*elbow,.60*elbow,a))
            elif lower < 1: p = joint
            else: p = joint.lerp(wrist,ease(.42*forearm,.58*forearm,a-elbow))
            p = p+down*(d-.5)*.004+back*z*.002
            return p,q,weights
        surface((4 if street else 20) if name == 'Peacock' else (6 if street else 30),wing,sign)
    def fan(t,d,z,i):
        x=2*t-1
        reach = .53+.47*tail_arc(t)
        p = base+V((x*(.038+.032*d),-.01+.11*d+z*.011,-.24*d*reach))
        q = base+V((
            x*(.053+.33*d),
            .016+.86*d*reach+z*.032,
            -.62*d*reach+.091*d*x*x+.025*math.sin(math.pi*d)+z*.026,
        ))
        return p,q,mix('Tail0','Tail1',d*.52)

    def train_section(t,d,z,i):
        across = 2*t-1
        round_end = .86+.14*math.sqrt(max(0,1-across**2))
        drop = (base.z-.055)*d*round_end
        width = .034+.095*math.sin(math.pi*d*.80)
        clearance = .046+.194*math.sin(math.pi*d*.48)+.151*d
        folded = base+V((
            across*width,clearance-.041*across**2+z*.025,-drop,
        ))
        # The train follows the pelvis. The swept, rounded tip streams behind.
        flight = base+V((
            across*(.034+.110*d),.027+.47*d*round_end+.021*z,
            -1.15*d*round_end+.026*z,
        ))
        return folded,flight,{'Hips':1}
    if name == 'Peacock':
        surface(3 if street else 5,train_section,1,True)
        # The display plumes fold into the root of the compact train. Each
        # plume has its own UV island in the open pose and a separate reverse.
        arcs = [(4,.57),(6,.86),(8,1.24)] if street else [(5,.55),(7,.77),(9,1.01),(12,1.25)]
        for layer,(number,radius) in enumerate(arcs):
            step = math.radians(188)/number
            for feather in range(number):
                angle = (feather-(number-1)/2)*step + (step*.17 if layer%2 else 0)
                length = radius*(1-.085*abs(math.sin(angle)))
                width = 2*radius*math.sin(step/2)*1.03
                along = V((math.sin(angle),math.cos(angle),0))
                across = V((along.y,-along.x,0))
                outline = [(0,.02),(-.5,.82),(-.32,.961),(.08,1.015),(.50,.874)]
                for reverse in (False,True):
                    vertices = []
                    for u,v in outline:
                        radial = length*v
                        dish = .020*radial*radial-.032*abs(along.x)*radial
                        depth = -.235*radial + dish + .029*layer + (-.0015 if reverse else .0015)
                        point = base + along*(v*length) + across*(u*width) + V((0,.018,depth))
                        folded = base + V((.001*(feather-number/2) + u*.013,
                                           .028+v*.047 + layer*.004,
                                           -.035-v*.055+(.001 if reverse else 0)))
                        folded = hidden(folded)
                        vert = vertex(folded,folded,{'Tail0':1})
                        display_targets[vert] = point
                        vertices.append((vert,u,v))
                    for corners in ((0,1,4),(1,2,4),(2,3,4)):
                        points = [vertices[i] for i in corners]
                        if not reverse:
                            points.reverse()
                        face = bm.faces.new([v for v,_,_ in points])
                        face.smooth = True
                        for loop,(_,u,v) in zip(face.loops,points):
                            x = (987 if reverse else 846) + 62*u
                            loop[uv].uv = (x/1024,1-(BODY+7+204*v)/1024)
    else:
        surface((4 if name == 'Peahen' else 6) if street else 22,fan,1,True)
    bm.verts.index_update()
    opened = {v.index:q for v,q in targets.items()}
    displayed = {v.index:q for v,q in display_targets.items()}
    bm.to_mesh(me)
    bm.free()
    me.validate()
    body.shape_key_add(name='Basis')
    key=body.shape_key_add(name='Wings',from_mix=False)
    key.value=0.0
    for index,q in opened.items(): key.data[index].co=q
    # Retract the spread toe fan in flight. Keep the ankle hinge in place.
    for v in me.vertices:
        if name == 'Peacock' or v.index in opened or v.co.z>.17: continue
        side='L' if v.co.x>0 else 'R'
        ankle=bones['Foot'+side].head_local
        factor=ease(.16,.035,v.co.z)
        toe=ease(.025,.155,ankle.y-v.co.y)
        # Blend across the ball instead of hinging the entire toe fan as
        # one slab. The upper shaft keeps the original leg weights.
        if v.co.z<.085 and all(body.vertex_groups[g.group].name.startswith(("Foot","Toes")) for g in v.groups):
            hinge=bones["Toes"+side].head_local.y
            curl=ease(-.045,.033,hinge-v.co.y)*ease(.085,.035,v.co.z)
            body.vertex_groups["Foot"+side].add([v.index],1-curl,"REPLACE")
            body.vertex_groups["Toes"+side].add([v.index],curl,"REPLACE")
        delta=v.co-ankle
        delta.x*=1-.44*factor
        delta.y*=1-.26*factor
        delta.z+=.043*factor*toe*toe
        key.data[v.index].co=ankle+Matrix.Rotation(math.radians(13*factor+19*toe),3,'X')@delta
    if displayed:
        fan_key = body.shape_key_add(name='Fan',from_mix=False)
        fan_key.value = 0.0
        for index, point in displayed.items():
            fan_key.data[index].co = point
    me.calc_loop_triangles()
    print('WINGS',label,len(me.loop_triangles),round(height,3),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    if street:
        rig.data.pose_position='POSE'
        bpy.ops.object.select_all(action='DESELECT')
        body.select_set(True)
        rig.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(root/f'assets/people/{label}.glb'),use_selection=True,
            export_format='GLB',export_animations=False,export_yup=True,export_def_bones=False,
            export_image_format='NONE',export_morph_normal=False)
