"""Blender --background --factory-startup --python Sources/waterwheel.py [-- --render]
Optional --export FILE.glb writes all three LODs to a staging path. No scene or game logic.
Coordinates in metres. Shaft is Blender Y (glTF -Z), origin at the rotor centre.
"""
import bpy
import math
import random
import json
import struct
import sys
import tempfile
import zlib
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
BUILD.mkdir(exist_ok=True)
ARGS = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
TAU = math.tau
X, Y, Z = (Vector(v) for v in ((1,0,0),(0,1,0),(0,0,1)))
rng = random.Random(818)
# Trim intervals along V. Coordinates are bottom-up, with inset padding.
STRIPS = dict(wet=(0,256), teak=(256,640), iron=(640,896), brass=(896,1024))


def atlas():
    """Paint original trim strips in sRGB. Alpha encodes roughness and metal class."""
    rand = np.random.default_rng(818)
    y,x = np.mgrid[:1024,:1024].astype(np.float32)
    def noise(nx,ny,u=x,v=y):
        grid = rand.uniform(-1,1,(ny,nx)).astype(np.float32)
        a,b = u*nx/1024, v*ny/1024
        i,j = np.floor(a).astype(int),np.floor(b).astype(int)
        a,b = a-i,b-j
        a,b = a*a*(3-2*a),b*b*(3-2*b)
        def row(k):
            return (1-a)*grid[k%ny,i%nx]+a*grid[k%ny,(i+1)%nx]
        return row(j)*(1-b)+row(j+1)*b

    def clip(q):
        return np.clip(q,0,1)
    def mix(a,b,t):
        return a+(np.array(b)-a)*t[...,None]
    grit = rand.normal(0,1,x.shape)
    cloud = noise(8,12)+.53*noise(26,33)+.23*noise(68,84)
    warp = y+6*noise(4,15)+1.6*noise(9,30)+.5*noise(16,88)
    knots = np.zeros_like(x)
    for k in range(13):
        dx,dy = (x-rand.uniform(60,968))/2.9,y-rand.uniform(8,632)
        radius = np.sqrt(dx*dx+dy*dy)
        warp += dy*1.9*np.exp(-radius*radius/500)
        knots += np.exp(-radius*radius/112)*(.8+.45*np.sin(radius*1.5))
    fibers = noise(12,570,x,warp)
    growth = np.sin(.81*warp+1.8*noise(4,38))
    weather = noise(4,128,x,warp)
    splits = clip((noise(10,400,x,warp)-.68)*5)*clip(.58+noise(6,52))
    tone = (1+.148*cloud+.2*weather+.18*fibers+.091*grit+.078*growth
            -.65*splits-.34*knots+.04*noise(45,800))
    wood = tone[...,None]*np.array([125,78,41])
    wood = mix(wood,[173,153,121],clip((weather+cloud-.46)*.29))
    wet = y<256
    wood[wet] *= [.57,.63,.69]
    fleck = noise(66,91)+.46*noise(160,230)+.24*grit
    moss = clip((cloud+.44*fleck+wet*.50-1.03)*2.1)
    wood = mix(wood,(1+.21*fleck[...,None])*np.array([61,73,31]),moss)
    iron = (1+.22*cloud[...,None]+.105*grit[...,None])*np.array([72,76,76])
    iron[y>=896] *= [2.18,1.62,1.04]
    oxide = clip((cloud+.56*fleck-.57)*1.8)
    iron = mix(iron,[136,66,32],oxide*.92)
    metal = y>=640
    rgb = np.where(metal[...,None],iron,wood)
    roughness = np.where(metal,.43+.15*oxide+.052*grit,
                         np.where(wet,.39,.66)+.06*weather+.13*moss)
    # Dielectric roughness = 2*A, metallic roughness = 2*A - 1.
    alpha = (np.clip(roughness,.16,.92)+metal)*127.5
    rgba = np.clip(np.dstack((rgb,alpha)),0,255).astype('uint8')
    def chunk(tag,payload):
        return (struct.pack(">I",len(payload))+tag+payload+
                struct.pack(">I",zlib.crc32(tag+payload)))
    raw = b"".join(b"\0"+r.tobytes() for r in rgba[::-1])
    png = (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1024,1024,8,6,0,0,0))
           +chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b""))
    with tempfile.NamedTemporaryFile(dir=BUILD,suffix=".png") as tmp:
        tmp.write(png)
        tmp.flush()
        img = bpy.data.images.load(tmp.name)
        img.name = "River Mill | 1K RGBA"
        img.alpha_mode = 'CHANNEL_PACKED'
        img.pack()
        img.filepath = "//RiverMill.png"
    return img


def material():
    mat = bpy.data.materials.new("River Mill | shared atlas")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bsdf = nodes.get("Principled BSDF")
    def new(kind,x,y):
        obj = nodes.new(kind)
        obj.location = (x,y)
        return obj
    tex = new('ShaderNodeTexImage',-990,120)
    tex.image = atlas()
    link(tex.outputs['Color'],bsdf.inputs['Base Color'])
    mask = new('ShaderNodeMath',-680,-165)
    mask.operation = 'GREATER_THAN'
    mask.inputs[1].default_value = .5
    link(tex.outputs['Alpha'],mask.inputs[0])
    link(mask.outputs[0],bsdf.inputs['Metallic'])
    rough = new('ShaderNodeMath',-450,-185)
    rough.operation = 'MULTIPLY'
    rough.inputs[1].default_value = 2.
    link(tex.outputs['Alpha'],rough.inputs[0])
    dec = new('ShaderNodeMath',-250,-175)
    dec.operation = 'SUBTRACT'
    link(rough.outputs[0],dec.inputs[0])
    link(mask.outputs[0],dec.inputs[1])
    link(dec.outputs[0],bsdf.inputs['Roughness'])
    bump = new('ShaderNodeBump',-360,-425)
    bump.inputs['Strength'].default_value = .32
    bump.inputs['Distance'].default_value = .026
    link(tex.outputs['Color'],bump.inputs['Height'])
    link(bump.outputs['Normal'],bsdf.inputs['Normal'])
    nodes.active = tex
    return mat


MAT = material()


class Part:
    """Mesh builder. Repeated shells deliberately reuse the same trim UVs."""
    def __init__(self):
        self.verts, self.faces, self.uvs = [], [], []
        self.ids = {}
        self.paddles = []

    def face(self, pts, kind, uv, out):
        pts = list(pts)
        if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(out)<0:
            pts.reverse()
            uv = uv[::-1]
        indices = []
        for p in pts:
            key = tuple(round(c,6) for c in p)
            if key not in self.ids:
                self.ids[key] = len(self.verts)
                self.verts.append(key)
            indices.append(self.ids[key])
        self.faces.append(indices)
        lo,hi = STRIPS[kind]
        self.uvs.extend([(u,(lo+5+v*(hi-lo-10))/1024) for u,v in uv])

    def block(self, center, axes, size, kind, bevel=0, open_axis=-1):
        # Cut planar chamfers on all twelve edges and trihedral corners.
        base = len(self.verts)
        self.ids = {}
        half = np.array(size)/2
        cut = min(bevel,min(half)*.65)
        def corner(code, inset):
            return center+sum((axes[i]*(1 if code>>i&1 else -1)*
                               float(half[i]-(cut if inset!=i else 0))
                               for i in range(3)), Vector())
        def patch(pts):
            e = pts[1]-pts[0]
            n = e.cross(pts[-1]-pts[0]).normalized()
            if n.length<.1:raise ValueError("degenerate face")
            u = max(range(3),key=lambda i:size[i]*(1-n.dot(axes[i])**2))
            a = (axes[u]-n*axes[u].dot(n)).normalized()
            b = n.cross(a)
            uv = [((p-center).dot(a),(p-center).dot(b)) for p in pts]
            us,vs = zip(*uv)
            strip = STRIPS[kind]
            scale = min(365.,1000/(max(us)-min(us)),(strip[1]-strip[0]-12)/(max(vs)-min(vs)))
            du = rng.uniform(6,1018-scale*(max(us)-min(us)))
            dv = rng.uniform(0,1-scale*(max(vs)-min(vs))/(strip[1]-strip[0]-10))
            self.face(pts,kind,[((du+(x-min(us))*scale)/1024,
                          dv+(y-min(vs))*scale/(strip[1]-strip[0]-10)) for x,y in uv],
                      sum(pts,Vector())/len(pts)-center)
        for i in range(3):
            if i==open_axis:continue
            a,b = 1<<((i+1)%3),1<<((i+2)%3)
            for c in (0,1<<i):
                patch([corner(c|j,i) for j in (0,a,a|b,b)])
            if cut:
                for c in (0,a,b,a|b):
                    j,k = (i+1)%3,(i+2)%3
                    patch([corner(c,j),corner(c,k),corner(c|1<<i,k),corner(c|1<<i,j)])
        if cut:
            for c in range(8):patch([corner(c,i) for i in range(3)])
        return (base,len(self.verts))

    def drum(self, center, radius, depth, kind, steps, bore=0, bevel=0):
        # Lathe profile along Y. Cylindrical unwrap, separate planar end caps.
        self.ids = {}
        h = depth/2
        profile = [(radius,-h),(radius,h)]
        if bevel:
            profile=[(radius-bevel,-h),(radius,-h+bevel),(radius,h-bevel),(radius-bevel,h)]
        def at(r,y,i):
            return center+radial(i*TAU/steps)*r+Y*y
        def plane(pts,normal):
            uv=[(.5+.119*(p-center).x/radius,.5+.46*(p-center).z/radius) for p in pts]
            self.face(pts,kind,uv,normal)
        for i in range(steps):
            j = i+1
            outward = radial((i+.5)*TAU/steps)
            for (r,a),(s,b) in zip(profile,profile[1:]):
                self.face([at(r,a,i),at(r,a,j),at(s,b,j),at(s,b,i)],kind,
                          [(u*.96+.02,.5+v/depth*.91) for u,v in
                           ((i/steps,a),(j/steps,a),(j/steps,b),(i/steps,b))],outward)
            if bore:
                self.face([at(bore,-h,i),at(bore,h,i),at(bore,h,j),at(bore,-h,j)],
                          kind,[(i/steps,.1),(i/steps,.9),(j/steps,.9),(j/steps,.1)],-outward)
            for sign in (-1,1):
                y = sign*h
                ring = [at(radius-bevel,y,i),at(radius-bevel,y,j)]
                if bore:plane(ring+[at(bore,y,j),at(bore,y,i)],sign*Y)
                elif 0<i<steps-1:plane(ring+[at(radius-bevel,y,0)],sign*Y)

    def finish(self,name,collection,parent):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.update()
        assert not mesh.validate(),name
        mesh.materials.append(MAT)
        layer = mesh.uv_layers.new(name="Atlas")
        layer.uv.foreach_set("vector",np.array(self.uvs,dtype=np.float32).ravel())
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            a,b,c = (self.uvs[i] for i in tri.loops)
            assert abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))>1e-11,name
        obj = bpy.data.objects.new(name,mesh)
        collection.objects.link(obj)
        obj.parent = parent
        for i,(a,b) in enumerate(self.paddles):
            obj.vertex_groups.new(name=f"Paddle_{i+1:02}").add(list(range(a,b)),1,'REPLACE')
        return obj


def radial(angle):
    return X*math.cos(angle)+Z*math.sin(angle)


def rim(part, y, lod):
    # The gaps between plank ends and the edge chamfers are modelled up close.
    segments,steps = [(16,3),(1,48),(1,24)][lod]
    r,R,w = 1.205,1.495,.067
    b = .013
    profile = [(r,-w),(R,-w),(R,w),(r,w)]
    if lod==0:
        profile=[(r+b,-w),(R-b,-w),(R,-w+b),(R,w-b),
                 (R-b,w),(r+b,w),(r,w-b),(r,-w+b)]
    for j in range(segments):
        part.ids={}
        def angle(i):
            return TAU*((j-.5)/segments+(i/steps)/segments)+(.002-.004*i/steps if lod==0 else 0)
        def point(i,k):
            radius,dy=profile[k]
            return radial(angle(i))*radius+Y*(y+dy)
        offset=rng.uniform(.02,.66)
        band=rng.uniform(.23,.77)
        for i in range(steps):
            n=radial((angle(i)+angle(i+1))/2)
            for k,(a,c) in enumerate(profile):
                l=(k+1)%len(profile)
                d,e=profile[l]
                start=(i%4)/4 if segments==1 else i/steps
                end=start+1/(4 if segments==1 else steps)
                width=math.hypot(d-a,e-c)
                if segments>1:
                    start,end=offset+start*.30,offset+end*.30
                t=.211*width/.29
                part.face([point(i,k),point(i+1,k),point(i+1,l),point(i,l)],"teak",
                          [(start,band-t),(end,band-t),(end,band+t),(start,band+t)],
                          n*(e-c)-Y*(d-a))
        if segments>1:
            for i in [0,steps]:
                part.face([point(i,k) for k in range(len(profile))],"teak",
                          [(.5+(s-1.35)*.45,.5+dy*2) for s,dy in profile],
                          radial(angle(i)+math.pi/2)*(1 if i else -1))


def rotor(lod):
    wheel=Part()
    for i in range(16):
        r=radial(TAU*i/16)
        t=radial(TAU*i/16+math.pi/2)
        # Flat radial boards bridge the two rims. Their tips sweep a 1.80 m radius.
        tip=math.sqrt(1.8**2-.06**2)
        wheel.paddles.append(wheel.block(r*((1.29+tip)/2),(Y,r,t),(1.06,tip-1.29,.12),
                                       "wet",(.012 if lod==0 else 0)))
    for side in [-1,1]:
        y=side*.533
        rim(wheel,y,lod)
        for i in range(8):
            r=radial(TAU*i/8)
            t=radial(TAU*i/8+math.pi/2)
            if lod==2:
                # Triangular section with the broad face outward and ends buried in hub/rim.
                section=[Y*(side*.064)+t*.084,Y*(side*.064)-t*.084,Y*(-side*.064)]
                for a,b in zip(section,section[1:]+section[:1]):
                    wheel.face([Y*y+v+r*d for v,d in ((a,.2),(a,1.27),(b,1.27),(b,.2))],
                               "teak",[(0,.3),(.5,.3),(.5,.6),(0,.6)],a+b)
            else:
                wheel.block(r*.71+Y*y,(r,Y,t),(1.125,.128,.167),"teak",.012 if lod==0 else 0)
        if lod<2:
            for i in range(16):
                r=radial((i+.5)*TAU/16)
                t=radial((i+.5)*TAU/16+math.pi/2)
                wheel.block(r*1.345+Y*(side*.606),(r,Y,t),(.276,.026,.085),"iron")
                if lod==0:
                    for radius in [1.265,1.425]:
                        wheel.drum(r*radius+Y*(side*.633),.024,.033,"brass",6)
            for i in range(8):
                r=radial(TAU*i/8)
                t=radial(TAU*i/8+math.pi/2)
                wheel.block(r*1.212+Y*(side*.605),(r,Y,t),(.1,.043,.21),"teak")
        if lod<2:
            wheel.drum(Y*(side*.58),.349,.073,"iron",[28,16][lod],.095)
            wheel.drum(Y*(side*.63),.158,.058,"brass",[20,12][lod],.095)
            if lod==0:
                for i in range(8):
                    wheel.drum(radial((i+.5)*TAU/8)*.266+Y*(side*.635),.039,.051,"brass",6)
    wheel.drum(Vector(),.254 if lod<2 else .32,1.14 if lod<2 else 1.24,"teak",
               [24,16,8][lod],.095 if lod<2 else 0)
    axle=Part()
    axle.drum(Vector(),.096,2.,"iron",[20,16,8][lod],bevel=.009 if lod<2 else 0)
    return wheel,axle


def bearing(lod,side):
    obj=Part()
    y=.811*side
    # Outboard bearing pedestal, inside surface remains clear of the rotating flange.
    def block(x,z,width,height,depth,kind,chamfer=0):
        obj.block(Vector((x,y,z)),(X,Y,Z),(width,depth,height),kind,
                  chamfer if lod==0 else 0)
    block(0,-1.993,1.97,.195,.24,"wet",.016)
    for d in [-1,1]:
        p=Vector((.765*d,y,-1.91))
        q=Vector((.116*d,y,-.21)) if lod<2 else Vector((.11*d,y,-.13))
        a=(q-p).normalized()
        obj.block((p+q)*.5,(a,Y,a.cross(Y)),((p-q).length,.166,.167),"teak",
                  .012 if lod==0 else 0,0 if lod==2 else -1)
        if lod==0:
            for f in [.077,.89]:
                c=p.lerp(q,f)
                obj.block(c,(a,Y,a.cross(Y)),(.095,.185,.187),"iron")
                obj.drum(c+Y*(side*.098),.028,.03,"brass",6)
    if lod<2:
        block(0,-1.09,1.04,.13,.145,"wet",.007)
        block(0,-.239,.708,.142,.228,"teak",.012)
        block(0,-.178,.57,.052,.233,"iron")
        obj.drum(Y*y,.194,.215,"iron",[20,12][lod],.105)
        obj.drum(Y*(y+.109*side),.14,.031,"brass",[14,10][lod],.103)
        for d in [-1,1]:
            block(d*.194,-.117,.071,.117,.159,"iron")
            if lod==0:
                obj.drum(Vector((d*.231,y+.117*side,-.25)),.027,.031,"brass",6)
    else:
        # Square split-bearing proxy with a clear through hole.
        obj.drum(Y*y,.293,.214,"iron",4,.156)
    return obj


def empty(name,coll):
    obj=bpy.data.objects.new(name,None)
    obj.empty_display_type='PLAIN_AXES'
    obj.empty_display_size=.23
    coll.objects.link(obj)
    return obj


def make_level(lod):
    coll=bpy.data.collections.new(f"LOD{lod}")
    scene.collection.children.link(coll)
    rotor_node=empty(f"Rotor_LOD{lod}",coll)
    rotor_node["waterline_z"]=-1.35
    rotor_node["flow"]="+X river current, rotate about -Y"
    wheel,axle=rotor(lod)
    objects=[part.finish(f"{name}_LOD{lod}",coll,parent) for part,name,parent in [
        (wheel,"Wheel",rotor_node),(axle,"Axle",rotor_node),
        (bearing(lod,-1),"Bearing_A",None),(bearing(lod,1),"Bearing_B",None)]]
    counts=[len(o.data.loop_triangles) for o in objects]
    print("LEVEL",lod,counts,sum(counts),flush=True)
    assert len(objects[0].vertex_groups)==16
    assert all(len(o.material_slots)==1 and o.active_material==MAT for o in objects)
    return coll,objects,rotor_node


levels=[make_level(i) for i in range(3)]


def isolate(index):
    for i,(collection,_,_) in enumerate(levels):
        collection.hide_render=i!=index
        collection.hide_viewport=i!=index
    bpy.context.view_layer.update()


def studio():
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.render.image_settings.file_format='PNG'
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Sky")
    scene.world.color=(.25,.32,.34)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    def light(name,pos,power,color,size):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=power
        data.shape='DISK'
        data.size=size
        data.color=color
        obj=bpy.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        obj.location=pos
        obj.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    light("Sun",(-3,-4,6),815,(1,.84,.66),3.8)
    light("Sky",(4,-2,3),510,(.67,.85,1.),3.5)
    light("Rim",(1,4,4.5),760,(1,.88,.67),3)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-2.095))
    floor=bpy.context.object
    m=bpy.data.materials.new("Preview stage")
    m.diffuse_color=(.285,.325,.316,1)
    floor.data.materials.append(m)
    camera=bpy.data.cameras.new("Orthographic")
    cam=bpy.data.objects.new("Camera",camera)
    scene.collection.objects.link(cam)
    scene.camera=cam
    camera.type='ORTHO'
    def shot(name,position,target,width,height,span):
        cam.location=Vector(position)
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        camera.ortho_scale=span
        scene.render.resolution_x=width
        scene.render.resolution_y=height
        scene.render.filepath=str(BUILD/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    def move(i,offset,angle):
        _,objs,parent=levels[i]
        for o in [parent,*objs[2:]]:
            o.location.x=offset
            o.rotation_euler.z=angle
    shot('wheel_hero',(4.8,-8,3.1),(0,0,-.14),1200,1080,5.65)
    if '--quick' in ARGS:return
    # Both views are orthographic and share a common floor.
    move(0,-1.41,0)
    for obj in levels[0][1]:
        dup=obj.copy()
        dup.parent=None
        dup.location.x=2.01
        dup.rotation_euler.z=math.pi/2
        scene.collection.objects.link(dup)
        dup.name="Profile_"+obj.name
    shot('wheel_views',(0,-10,-.14),(0,0,-.14),1680,1060,7.18)
    for obj in list(scene.objects):
        if obj.name.startswith("Profile_"):bpy.data.objects.remove(obj,do_unlink=True)
    for i,(collection,objs,parent) in enumerate(levels):
        collection.hide_render=False
        collection.hide_viewport=False
        move(i,4.18*(i-1),.37)
    shot('wheel_lods',(0,-10,1.3),(0,0,-.12),2040,800,12.7)



def check(level):
    # Check the whole swept volume. Rotation about Y preserves both axial
    # distance and radial distance, so these bounds hold for every angle.
    coll,(wheel,shaft,left,right),parent=level
    assert wheel.parent==shaft.parent==parent and left.parent is right.parent is None
    assert parent.location.length==0 and all(o.location.length==0 for o in (wheel,shaft))
    def coords(o):
        return np.array([tuple(v.co) for v in o.data.vertices])
    def radius(a):
        return np.hypot(a[:,0],a[:,2])
    w=coords(wheel)
    tips=[]
    for group in wheel.vertex_groups:
        indices=[v.index for v in wheel.data.vertices if v.groups and v.groups[0].group==group.index]
        section=w[indices]
        assert abs(radius(section).max()-1.80)<.001
        x,_,z=section.mean(axis=0)
        tips.append(math.atan2(z,x))
    assert np.allclose(np.diff(np.unwrap(tips)),TAU/16,atol=1e-5)
    assert abs(np.ptp(coords(shaft)[:,1])-2)<1e-5
    assert radius(coords(shaft)).max()<.09601
    gap=min(abs(coords(o)[:,1]).min() for o in (left,right))-abs(w[:,1]).max()
    assert gap>.015
    # Distance to each bearing triangle in the XZ plane, checked with a
    # full-length cylinder as a conservative enclosure of the journal.
    from mathutils.bvhtree import BVHTree
    import bmesh
    for obj in [left,right]:
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        tree=BVHTree.FromBMesh(bm)
        bm.free()
        journal=bmesh.new()
        bmesh.ops.create_cone(journal,cap_ends=True,segments=64,radius1=.097,
                              radius2=.097,depth=2.,matrix=Matrix.Rotation(math.pi/2,4,'X'))
        assert not tree.overlap(BVHTree.FromBMesh(journal))
        journal.free()
    print(coll.name,"16 paddles; radius",radius(w).max(),"m; side gap",gap,"m",flush=True)


def export_glb(path):
    """Write all variants in one GLB. A receiving material must decode alpha."""
    assert path.suffix=='.glb'
    bpy.ops.object.select_all(action='DESELECT')
    for coll,objs,parent in levels:
        coll.hide_viewport=False
    bpy.context.view_layer.update()
    for coll,objs,parent in levels:
        for obj in [parent,*objs]:obj.select_set(True)
    MAT["alpha_encoding"]="metal = step(0.5,A); roughness = 2*A - metal"
    # Avoid glTF baking separate maps from the packed alpha and bump nodes.
    tree = MAT.node_tree
    inputs = tree.nodes["Principled BSDF"].inputs
    sockets = [inputs[name] for name in ("Normal", "Metallic", "Roughness")]
    connections = [(socket.links[0].from_socket, socket) for socket in sockets]
    for socket in sockets:
        tree.links.remove(socket.links[0])
    try:
        result=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',
               use_selection=True,export_yup=True,export_animations=False,
               export_extras=True,export_image_format='AUTO',export_cameras=False,
               export_lights=False,export_skins=False)
    finally:
        for output, socket in connections:
            tree.links.new(output, socket)
    assert 'FINISHED' in result
    with path.open('rb') as src:
        src.seek(12)
        size,tag=struct.unpack('<II',src.read(8))
        doc=json.loads(src.read(size))
    assert len(doc['meshes'])==12 and len(doc['materials'])==1 and len(doc['images'])==1
    assert "baseColorTexture" in doc['materials'][0]['pbrMetallicRoughness']
    isolate(0)


for level in levels:check(level)
isolate(0)
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.objects.active=levels[0][2]
levels[0][2].select_set(True)
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='TEXTURE'
        space.region_3d.view_rotation=Vector((4.8,-8,3.1)).to_track_quat("Z","Y")
        space.region_3d.view_distance=6.2
        space.region_3d.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Sources'/'Waterwheel.blend'),compress=True)
if '--export' in ARGS:export_glb(Path(ARGS[ARGS.index('--export')+1]).resolve())
if '--render' in ARGS or '--quick' in ARGS:studio()
