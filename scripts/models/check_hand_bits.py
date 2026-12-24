"""Inspect real socket attachments. Run in Blender from the project root.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/check_hand_bits.py -- verify render all
Use -- fit verify to regenerate the table after rig or mesh changes.
Each character has four sheets per clip. Rows follow hand_bits.PARTS.
Columns are front, right, rear and left. No changes to the source rigs.
"""
import csv
import math
import sys
import json
from pathlib import Path
import bpy
from mathutils import Matrix as M, Vector as V, Euler, Quaternion
from mathutils.bvhtree import BVHTree

ROOT = Path.cwd()
sys.path.insert(0,str(ROOT/'scripts/models'))
from hand_bits import PARTS

PEOPLE = dict(Fox='Female', Goat='Male', Buffalo='Bear', Lioness="Female", Rhino="Bear", Peahen="Female", Macaque="Male", Nilgai="Male")
OUT = ROOT/'tmp/hand_bits'
OUT.mkdir(parents=True,exist_ok=True)
HEAD = ('VegBasket','WaterPot')


def setup(n,size):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/f'blender/people/{n}.blend'))
    rig = bpy.data.objects['HeroRig']
    with bpy.data.libraries.load(str(ROOT/f'blender/heroes/HeroRig_{size}.blend')) as (_,data):
        data.actions=['idle','walk','drive_bike']
    rig.data.pose_position='POSE'
    rig.animation_data_create()
    with bpy.data.libraries.load(str(ROOT/'blender/hand_bits/HandBits.blend')) as (_,items):
        items.objects=[p[0] for p in PARTS]
    return rig,bpy.data.objects[n],data.actions,items.objects


def play(r,act,frame):
    r.animation_data.action=act
    r.animation_data.action_slot=act.slots[0]
    bpy.context.scene.frame_set(frame)


TABLE = ROOT/'scripts/held_poses.gd'
FINGERS = ('Thumb','Middle','Index','Pinky','Ring')
UPRIGHT = ('TeaGlass','MobilePhone','Sickle','CameraSmall','Broom','Umbrella','UmbrellaOpen')


def mode(name):
    if name in HEAD: return 'head'
    if name=='UmbrellaOpen': return 'raised'
    if name in UPRIGHT: return 'forward'
    return 'low'


def turn(angles):
    return Euler(tuple(math.radians(t) for t in angles),'XYZ').to_matrix()


def arm(rig,kind):
    # Work relative to the chest so the arm still follows its breathing and sway.
    if kind=='head': return {}
    upper,lower,orient={
        'low': ((-.95,.04,-1),(-.64,-.32,-1),(90,0,36)),
        'forward': ((-.4,-.22,-1),(-.38,-1,.08),(0,0,0)),
        'raised': ((-.52,-.90,-.08),(-.45,-.68,.77),(-12,0,-6))
    }[kind]
    bones=rig.data.bones
    rest=lambda n:bones[n].matrix_local.to_quaternion()
    def aim(n,d):
        b=bones[n]
        return (b.tail_local-b.head_local).rotation_difference(V(d))@rest(n)
    q=turn(orient).to_quaternion()
    if kind=='low':
        q=turn((90,0,0)).to_quaternion()@turn((0,0,24)).to_quaternion()
    targets={'UpperArmR':aim('UpperArmR',upper),'LowerArmR':aim('LowerArmR',lower),
             'HandR':q@rest('Socket_HandR').inverted()@rest('HandR')}
    targets['LowerArmTwistR']=targets['LowerArmR'].slerp(targets['HandR'],.5)
    return {n:targets.get(bones[n].parent.name,rest(bones[n].parent.name)).inverted()@v
            for n,v in targets.items()}


def pose(rig,body,action,rotations,head,frame=1):
    play(rig,action,frame)
    rig.animation_data.action=None
    bones=rig.pose.bones
    for name,q in rotations.items():
        b=bones[name]
        rest=b.parent.bone.matrix_local.inverted()@b.bone.matrix_local
        b.rotation_quaternion=rest.to_quaternion().inverted()@Quaternion(q)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    socket=bones['Socket_Head' if head else 'Socket_HandR'].matrix.copy()
    inv=socket.inverted()
    verts=[inv@v.co for v in mesh.vertices]
    faces=[tuple(f.vertices) for f in mesh.polygons]
    return socket,BVHTree.FromPolygons(verts,faces),mesh,verts


def grasp(rig,action):
    play(rig,action,1)
    return {b.name:(b.parent.matrix.inverted()@b.matrix).to_quaternion() for b in rig.pose.bones
            if b.name.endswith('R') and b.name.startswith(FINGERS)}


def geometry(ob,angles):
    rot=turn(angles)
    points=[rot@v.co for v in ob.data.vertices]
    faces=[tuple(f.vertices) for f in ob.data.polygons]
    return lambda at:BVHTree.FromPolygons([v+at for v in points],faces)


def fit(ob,poses,body):
    name=ob.name
    targets=[p[1] for p in poses]
    def hit(at):
        b=tree(at)
        return any(t.overlap(b) for t in targets)
    if name in HEAD:
        tree=geometry(ob,(0,0,0))
        good,bad=V((0,.28,0)),V((0,-.15,0))
        for j in range(16):
            a=good.lerp(bad,.5)
            if hit(a): bad=a
            else: good=a
        return good,(0,0,0)
    angles=[(0,0,z) for z in (-24,-18,-30,-12,-36,0,-48,15,30)]
    if name in UPRIGHT:
        angles=[(0,0,0),(0,-10,0),(0,10,0),(0,0,90),(0,0,-90)]
    if name in ('Broom','Umbrella'):
        angles=[(0,0,0),(0,-12,0),(0,-22,0),(0,10,0)]
    mesh,coords=poses[0][2:]
    def samples(prefix):
        ids={g.index for g in body.vertex_groups if g.name.startswith(prefix) and g.name.endswith('R')}
        return [coords[v.index] for v in mesh.vertices if any(g.group in ids and g.weight>.34 for g in v.groups)]
    thumb,tip=samples('Thumb'),samples('Middle3')
    best=None
    for i,ang in enumerate(angles):
        tree=geometry(ob,ang)
        for z in (-.023,-.037,-.01,0,-.055):
            for y in (-.039,-.047,-.055,-.065,-.08,-.10,-.125,-.15):
                for x in (.027,.04,.05,.062,.075,.095,.12):
                    at=V((x,y,z))
                    cost=.6*(at-V((.04,-.045,-.026))).length+.003*i
                    if best and cost>best[0]: continue
                    if hit(at): continue
                    end=V((-.021,y*.8,z))
                    if not hit(end): continue
                    for _ in range(8):
                        mid=at.lerp(end,.5)
                        if hit(mid): end=mid
                        else: at=mid
                    b=tree(at)
                    gap=lambda vs:min((b.find_nearest(v)[3] for v in vs),default=.1)
                    score=cost+.4*gap(thumb)+.4*gap(tip)
                    if best is None or score<best[0]: best=(score,at,ang)
    return best


def inspect(n,size):
    rig,body,actions,items=setup(n,size)
    grip=grasp(rig,actions[2])
    result={'poses':{},'items':{}}
    cache={}
    bones=rig.data.bones
    for ob in items:
        kind=mode(ob.name)
        best=None
        for weight in ((1,) if kind=='head' else (1,.76,.55,1.16)):
            key=kind if weight==1 else kind+str(round(weight*100))
            if key not in cache:
                rot=arm(rig,kind)
                if kind!='head':
                    for bone,q in grip.items():
                        b=bones[bone]
                        rest=(b.parent.matrix_local.inverted()@b.matrix_local).to_quaternion()
                        delta=rest.inverted()@q
                        if delta.w<0: delta.negate()
                        rot[bone]=rest@Quaternion(delta.axis,delta.angle*(1 if bone.startswith('Thumb') else weight))
                result['poses'][key]={b:list(q) for b,q in rot.items()}
                cache[key]=[pose(rig,body,a,rot,kind=='head') for a in actions[:2]]
            trial=fit(ob,cache[key],body)
            if kind=='head':
                best=(0,key,*trial)
                break
            if trial is None: continue
            score,off,ang=trial
            score+=.009*abs(weight-1)
            if best is None or score<best[0]:
                best=score,key,off,ang
            if score<.016: break
        if not best: raise ValueError((n,ob.name))
        score,key,offset,ang=best
        print(n,ob.name,key,tuple(round(c,4) for c in offset),ang,flush=True)
        result['items'][ob.name]=[key,list(offset),ang]
    result['poses']={k:v for k,v in result['poses'].items() if any(row[0]==k for row in result['items'].values())}
    return result


def validate(n,size,result):
    rig,body,actions,items=setup(n,size)
    for kind,rot in result['poses'].items():
        poses=[]
        for action,frames in zip(actions,(72,24)):
            for frame in range(1,frames+1):
                poses.append(pose(rig,body,action,rot,kind=='head',frame))
        for ob in items:
            group,off,ang=result['items'][ob.name]
            if group!=kind: continue
            t=geometry(ob,ang)(V(off))
            bad=[i for i,p in enumerate(poses) if p[1].overlap(t)]
            if bad and 'fit' in sys.argv:
                for _ in range(3):
                    samples=[poses[i] for i in (0,72,*bad[::max(1,len(bad)//5)],bad[-1])]
                    trial=fit(ob,samples,body)
                    if trial is None: break
                    off,ang=trial[-2:]
                    result['items'][ob.name]=[kind,list(off),ang]
                    t=geometry(ob,ang)(off)
                    old=bad
                    bad=[i for i,p in enumerate(poses) if p[1].overlap(t)]
                    if not bad or bad==old: break
            if bad and 'fit' in sys.argv:
                # Find the nearest clear side of a grazing contact, within 1 mm.
                for step in (.00005,.0001,.0002,.0004,.0008,.001):
                    for axis in (1,-1,2,-2,3,-3):
                        at=V(off)
                        at[abs(axis)-1]+=math.copysign(step,axis)
                        trial=geometry(ob,ang)(at)
                        if not any(p[1].overlap(trial) for p in poses):
                            result['items'][ob.name]=[kind,list(at),ang]
                            bad=[]
                            break
                    if not bad: break
            if bad: raise ValueError((n,ob.name,bad))
            print('CHECK',n,ob.name,len(bad),bad[:5],flush=True)
        for p in poses: bpy.data.meshes.remove(p[2])


def pictures(n,size,result):
    rig,body,actions,items=setup(n,size)
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.58,.63,1)
    sc.render.engine='BLENDER_EEVEE'
    sc.eevee.taa_render_samples=3
    sc.render.resolution_percentage=100
    sc.render.resolution_x=sc.render.resolution_y=3072
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=94
    sc.view_settings.view_transform='Standard'
    bpy.ops.object.camera_add(location=(0,-10,0))
    cam=sc.camera=bpy.context.object
    cam.rotation_euler=(math.pi/2,0,0)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=10.4
    for xyz,brightness in [((-3,-6,5),2.4),((4,-2,3),1.4)]:
        bpy.ops.object.light_add(type='SUN',location=xyz)
        light=bpy.context.object
        light.rotation_euler=(-V(xyz)).to_track_quat('-Z','Y').to_euler()
        light.data.energy=brightness
        light.data.use_shadow=False
    body.hide_render=True
    for clip,action,f in zip(('idle','walk'),actions,(1,7)):
        poses={k:pose(rig,body,action,rot,k=='head',f) for k,rot in result['poses'].items()}
        for bank in range(4):
            shown=[]
            crops=[]
            for row,ob in enumerate(items[4*bank:4*bank+4]):
                kind,off,ang=result['items'][ob.name]
                socket,_,mesh,_=poses[kind]
                attachment=socket@M.Translation(V(off))@turn(ang).to_4x4()
                for col in range(4):
                    view=M.Translation(((col-1.5)*2.6,0,(1.5-row)*2.6-1.08))@M.Rotation(-col*math.pi/2,4,'Z')
                    centre=view@attachment.translation
                    crops.append([round((centre.x+5.2)*3072/10.4),round((5.2-centre.z)*3072/10.4)])
                    for data,matrix in ((mesh,view),(ob.data,view@attachment)):
                        copy=bpy.data.objects.new('View',data)
                        sc.collection.objects.link(copy)
                        copy.matrix_world=matrix
                        shown.append(copy)
            sc.render.filepath=str(OUT/f'{n}_{clip}_{bank+1}.jpg')
            bpy.ops.render.render(write_still=True)
            (OUT/f'{n}_{clip}_{bank+1}.json').write_text(json.dumps(crops))
            for o in shown: bpy.data.objects.remove(o,do_unlink=True)


def write_report(table,counts):
    with (OUT/'offsets.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('character','object','socket','x_m','y_m','z_m','rx_deg','ry_deg','rz_deg',
                         'triangles','pose','idle','walk','row'))
        for n,data in table.items():
            for j,(name,*_) in enumerate(PARTS):
                key,off,ang=data['items'][name]
                socket='Socket_Head' if key=='head' else 'Socket_HandR'
                paths=[OUT/f'{n}_{clip}_{j//4+1}.jpg' for clip in ('idle','walk')]
                writer.writerow((n,name,socket,*off,*ang,counts[name],key,*paths,j%4+1))


def compact(table):
    import re
    # Keep each socket transform and quaternion on a single line.
    return re.sub(r'\[\s*(?:"[^"]+",\s*\[[^]]+\],\s*\[[^]]+\]|[-0-9.e+,\s]+)\s*\]',
                  lambda m:json.dumps(json.loads(m.group())),json.dumps(table,indent='\t'))


if __name__=='__main__':
    _,_,_,objects=setup('Fox',PEOPLE['Fox'])
    counts={o.name:len(o.data.loop_triangles) for o in objects}
    table={} if 'fit' in sys.argv else json.loads(TABLE.read_text().split('const HOLDS := ',1)[1])
    for n,size in PEOPLE.items():
        if 'fit' in sys.argv:
            table[n]=inspect(n,size)
        if 'verify' in sys.argv:
            validate(n,size,table[n])
        if "render" in sys.argv and (n in sys.argv or "all" in sys.argv):
            pictures(n,size,table[n])
    write_report(table,counts)
    if 'fit' in sys.argv:
        assert 'verify' in sys.argv
        TABLE.write_text('# Generated by scripts/models/check_hand_bits.py -- fit verify\n'
                         '# Poses are local WXYZ rotations. Items specify pose, metres and XYZ degrees.\n'
                         'extends RefCounted\n\nconst HOLDS := '+compact(table)+'\n')
