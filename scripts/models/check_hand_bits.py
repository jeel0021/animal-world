"""Inspect real socket attachments. Run in Blender from the project root.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/check_hand_bits.py -- verify render all
Use -- close all for close-ups. Use -- fit verify to regenerate the table after rig or mesh changes.
Each sheet shows four items per clip in PARTS order. See offsets.csv for row numbers.
Columns are front, right, rear and left. No changes to the source rigs.
"""
import csv
import math
import sys
import json
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix as M, Vector as V, Euler, Quaternion
from mathutils.bvhtree import BVHTree

ROOT = Path.cwd()
sys.path.insert(0,str(ROOT/'scripts/models'))
from hand_bits import PARTS

PEOPLE = dict(Fox='Female', Goat='Male', Buffalo='Bear', Lioness="Female", Rhino="Bear", Peahen="Female", Macaque="Male", Nilgai="Male",
              Langur="Male", Wolf="Male", Lion="Male")
SUBSETS = {
    'Langur': ('MobilePhone','TeaGlass','ShoppingBag','UmbrellaOpen'),
    'Wolf': ('Briefcase','Clipboard','UmbrellaOpen','CameraSmall'),
    'Lion': ('Newspaper','TeaGlass','Briefcase','UmbrellaOpen'),
}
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
        items.objects=[p[0] for p in PARTS if n not in SUBSETS or p[0] in SUBSETS[n]]
    return rig,bpy.data.objects[n],data.actions,items.objects


def play(r,act,frame):
    r.animation_data.action=act
    r.animation_data.action_slot=act.slots[0]
    bpy.context.scene.frame_set(frame)


TABLE = ROOT/'scripts/held_poses.gd'
FINGERS = ('Thumb','Middle')  # Town skins weight the four fingers to the Middle chain.
UPRIGHT = ('TeaGlass','MobilePhone','Sickle','CameraSmall','Broom','Umbrella','UmbrellaOpen')


def mode(name):
    if name in HEAD: return 'head'
    if name=='UmbrellaOpen': return 'raised'
    if name=='FishBasket': angles=[(0,0,z) for z in (-48,-36,-30,-24,0,15,30,-60)]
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
    angles=[(0,0,z) for z in (-24,-18,-30,-12,-36)]
    if name=='FishBasket': angles=[(0,0,z) for z in (-48,-36,-30,-24,0,15,30,-60)]
    if name in UPRIGHT:
        angles=[(0,0,0),(0,-10,0),(0,10,0),(0,0,90),(0,0,-90)]
    if name in ('Broom','Umbrella'):
        angles=[(0,0,0),(0,-12,0),(0,-22,0),(0,10,0)]
    mesh,coords=poses[0][2:]
    def samples(prefix):
        ids={g.index for g in body.vertex_groups if g.name.startswith(prefix) and g.name.endswith('R')}
        return [coords[v.index] for v in mesh.vertices if any(g.group in ids and g.weight>.34 for g in v.groups)]
    thumb,tip=samples('Thumb'),samples('Middle3')
    if name=='MobilePhone': angles=[(0,0,90),(0,0,70),(0,0,-90),(0,0,0)]
    if name=='TeaGlass': angles=[(0,0,0)]
    # Search the pocket between the thumb and the curled fingers. Approach
    # from inside the pocket as well as outside for broad objects.
    best=None
    for i,ang in enumerate(angles):
        tree=geometry(ob,ang)
        for z in (-.023,-.04,-.01,-.055,0):
            for y in (-.036,-.045,-.027,-.055,-.065,-.08,-.1,-.125,-.15):
                for x in (.03,.04,.05,.02,.06,.07,.08,.095,.12):
                    at=V((x,y,z))
                    cost=.32*(at-V((.035,-.039,-.026))).length+.002*i
                    if best and cost>best[0]: continue
                    if hit(at): continue
                    b=tree(at)
                    def nearest(vs):
                        return min((b.find_nearest(v)[3],k) for k,v in enumerate(vs))
                    dt,it=nearest(thumb)
                    df,jf=nearest(tip)
                    if best and cost+.55*(dt+df)>best[0]: continue
                    # Reward opposed contacts rather than balancing on a fingertip.
                    u=thumb[it]-at
                    v=tip[jf]-at
                    u.z=v.z=0
                    score=cost+.55*(dt+df)+.016*(1+u.normalized().dot(v.normalized()))
                    if best and score>=best[0]: continue
                    end=V((-.021,y*.8,z))
                    if not hit(end): continue
                    for _ in range(10):
                        mid=at.lerp(end,.5)
                        if hit(mid): end=mid
                        else: at=mid
                    best=(score,at,ang)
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
        wide=ob.name in ('TeaGlass','CameraSmall')
        weights=(.95,.8,1.07) if wide else (1.14,1.23,1,.88,1.32)
        for weight in ((1,) if kind=='head' else weights):
            key=kind if weight==1 else kind+str(round(weight*100))
            if key not in cache:
                rot=arm(rig,kind)
                if kind!='head':
                    for bone,q in grip.items():
                        b=bones[bone]
                        rest=(b.parent.matrix_local.inverted()@b.matrix_local).to_quaternion()
                        delta=rest.inverted()@q
                        if delta.w<0: delta.negate()
                        bend={'MiddleR':.93,'Middle2R':1,'Middle3R':1.13}
                        curl=weight*bend[bone] if bone in bend else 1
                        rot[bone]=rest@Quaternion(delta.axis,delta.angle*curl)
                    # Oppose the thumb across the palm, then fold its tip back.
                    base=rig.data.bones['HandR'].matrix_local.to_quaternion()
                    local=base.inverted()@rig.data.bones['Socket_HandR'].matrix_local.to_quaternion()
                    axis=local@V((0,0,1))
                    rot['ThumbR']=Quaternion(axis,math.radians(57))@rot['ThumbR']
                    rot['Thumb2R']=Quaternion(rot['ThumbR'].inverted()@axis,math.radians(-30))@rot['Thumb2R']
                result['poses'][key]={b:[round(c,6) for c in q] for b,q in rot.items()}
                cache[key]=[pose(rig,body,a,result['poses'][key],kind=='head') for a in actions[:2]]
            trial=fit(ob,cache[key],body)
            if kind=='head':
                best=(0,key,*trial)
                break
            if trial is None: continue
            score,off,ang=trial
            score+=.032*abs(weight-weights[0])
            if best is None or score<best[0]:
                best=score,key,off,ang
            if score<.012: break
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
            _,off,ang=result['items'][ob.name]
            for digits in ((5,6,7,8) if 'fit' in sys.argv else ()):
                rounded=[round(c,digits) for c in off]
                trial=geometry(ob,ang)(V(rounded))
                if not any(p[1].overlap(trial) for p in poses):
                    result['items'][ob.name]=[kind,rounded,ang]
                    break
            if bad: raise ValueError((n,ob.name,bad))
            print('CHECK',n,ob.name,len(bad),bad[:5],flush=True)
        for p in poses: bpy.data.meshes.remove(p[2])


def detail(data,matrix):
    # Trim a temporary copy to a 34 cm viewing window. Leave camera
    # depth intact so the closer arm and sleeve can occlude the grip.
    bm=bmesh.new()
    bm.from_mesh(data)
    bm.transform(matrix)
    for normal in (V((1,0,0)),V((0,0,1))):
        for side in (-1,1):
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                   plane_co=normal*side*.17,plane_no=normal*side,
                                   clear_outer=True)
    part=bpy.data.meshes.new('Detail')
    for mat in data.materials: part.materials.append(mat)
    bm.to_mesh(part)
    bm.free()
    return part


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
    close='close' in sys.argv
    if close:
        sc.render.resolution_x=8*256
        sc.render.resolution_y=len(items)*256
        cam.data.ortho_scale=max(8,len(items))*.35
    for clip,action,f in zip(('idle','walk'),actions,(1,7)):
        poses={k:pose(rig,body,action,rot,k=='head',f) for k,rot in result['poses'].items()}
        for bank in range(len(items)//4):
            shown=[]
            for row,ob in enumerate(items[4*bank:4*bank+4]):
                kind,off,ang=result['items'][ob.name]
                socket,_,mesh,_=poses[kind]
                attachment=socket@M.Translation(V(off))@turn(ang).to_4x4()
                pair=((mesh,M.Identity(4)),(ob.data,attachment))
                for col in range(4):
                    if close:
                        x=col+(4 if clip=='walk' else 0)-3.5
                        z=(len(items)-1)/2-4*bank-row
                        pos=(x*.35,0,z*.35)
                    else:
                        pos=((col-1.5)*2.6,0,(1.5-row)*2.6-1.08)
                    view=M.Rotation(-col*math.pi/2,4,'Z')
                    for data,local in pair:
                        if close:
                            data=detail(data,view@M.Translation(-attachment.translation)@local)
                            matrix=M.Translation(pos)
                        else:
                            matrix=M.Translation(pos)@view@local
                        copy=bpy.data.objects.new('View',data)
                        sc.collection.objects.link(copy)
                        copy.matrix_world=matrix
                        shown.append(copy)
            if close: continue
            sc.render.filepath=str(OUT/f'{n}_{clip}_{bank+1}.jpg')
            bpy.ops.render.render(write_still=True)
            for o in shown: bpy.data.objects.remove(o,do_unlink=True)
    if close:
        sc.render.filepath=str(OUT/f'{n}.jpg')
        bpy.ops.render.render(write_still=True)


def write_report(table,counts):
    with (OUT/'offsets.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('character','object','socket','x_m','y_m','z_m','rx_deg','ry_deg','rz_deg',
                         'triangles','pose','idle','walk','row'))
        for n,data in table.items():
            for j,name in enumerate(data['items']):
                key,off,ang=data['items'][name]
                socket='Socket_Head' if key=='head' else 'Socket_HandR'
                paths=[OUT/f'{n}_{clip}_{j//4+1}.jpg' for clip in ('idle','walk')]
                writer.writerow((n,name,socket,*off,*ang,counts[name],key,*paths,j%4+1))


def pack(table):
    # Equal arms and grips recur independently. Store each group only once.
    groups={}
    holds={}
    def intern(label,rotation):
        for key,stored in groups.items():
            if stored==rotation: return key
        key=label+str(len(groups))
        groups[key]=rotation
        return key
    for n,data in table.items():
        holds[n]={}
        for name,(key,off,ang) in data['items'].items():
            pose=data['poses'][key]
            keys=[]
            for label,prefix in [('arm',('Hand','Upper','Lower')),('thumb',('Thumb',)),('curl',('Middle',))]:
                part={bone:q for bone,q in pose.items() if bone.startswith(prefix)}
                if part: keys.append(intern(label,part))
            holds[n][name]=[keys,off,ang]
    def block(rows):
        return '{\n'+',\n'.join('\t'+json.dumps(k)+': {\n'+',\n'.join(
            '\t\t'+json.dumps(name)+': '+json.dumps(row) for name,row in vals.items()
        )+'\n\t}' for k,vals in rows.items())+'\n}'
    return ('# Generated by scripts/models/check_hand_bits.py -- fit verify\n'
            '# Local WXYZ turns. Rows give rotation groups (empty for head loads), socket metres and XYZ degrees.\n'
            'extends RefCounted\n\nconst TURNS := '+block(groups)+'\n\nconst HOLDS := '+block(holds)+'\n')


def unpack():
    a,b=TABLE.read_text().split('const HOLDS := ')
    groups=json.loads(a.split('const TURNS := ')[1])
    table={}
    for n,items in json.loads(b).items():
        data=table[n]={'poses':{},'items':{}}
        for name,(keys,off,ang) in items.items():
            key='_'.join(keys) or 'head'
            data['poses'][key]={bone:q for k in keys for bone,q in groups[k].items()}
            data['items'][name]=[key,off,ang]
    return table


if __name__=='__main__':
    _,_,_,objects=setup('Fox',PEOPLE['Fox'])
    counts={o.name:len(o.data.loop_triangles) for o in objects}
    table={} if 'fit' in sys.argv else unpack()
    for n,size in PEOPLE.items():
        if 'all' not in sys.argv and any(p in sys.argv for p in PEOPLE) and n not in sys.argv: continue
        if 'fit' in sys.argv:
            table[n]=inspect(n,size)
        if 'verify' in sys.argv:
            validate(n,size,table[n])
        if ("render" in sys.argv or "close" in sys.argv) and (n in sys.argv or "all" in sys.argv):
            pictures(n,size,table[n])
    if 'fit' in sys.argv and len(table)==len(PEOPLE):
        assert 'verify' in sys.argv
        TABLE.write_text(pack(table))
        table=unpack()
    write_report(table,counts)
