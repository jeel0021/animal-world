"""Guides for the painter: the built head from the angles that are not drawn yet, painted and in clay.
blender -b --factory-startup -P scripts/hero/head_guides.py -- Wolf : tmp/guides/<pic>_<a|b>_<paint|clay>.png, two sheets of three views, one scale, 2172 x 724."""
import sys,bpy,math; sys.path[:0]=['scripts/hero','scripts/models']
import numpy as np, heads as H; from pathlib import Path; from mathutils import Vector as V
name=sys.argv[sys.argv.index('--')+1]
if 'fake' in sys.argv:
    old=H.read
    def read(p):
        if 'depth' not in str(p): return old(p)
        a=old(str(p).replace('_depth','')); m=H.figure(a,.05); d=np.zeros(m.shape,np.float32); e=m.copy()
        for i in range(150): d+=e; e=e&np.roll(e,1,0)&np.roll(e,-1,0)&np.roll(e,1,1)&np.roll(e,-1,1)
        g=np.sqrt(1-(1-np.clip(d/150,0,1))**2)*.8+.1*m; return np.repeat(g[...,None],3,2)
    H.read=read
C=H.HEADS[name]
A=1024; atlas=np.zeros((A,A,3),np.float32); ground=np.ones((A,A),bool); verts,wts,faces,uvs=[],[],[],[]
H.build(name,(0,0,1.0),1,lambda x,y,z:(x*.002,-z*.002,-(y+C['eye'][1])*.002),lambda x,y,z:{'Head':1},atlas,ground,verts,wts,faces,uvs,(4,584,1014,434))
me=bpy.data.meshes.new('h'); me.from_pydata(verts,[],faces); uv=me.uv_layers.new()
for p,c in zip(me.polygons,uvs):
    p.use_smooth=True
    for l,q in zip(p.loop_indices,c): uv.data[l].uv=q
col=atlas
im=bpy.data.images.new('t',col.shape[1],col.shape[0]); im.pixels.foreach_set(np.dstack([col[::-1],np.ones(col.shape[:2])]).astype(np.float32).ravel()); im.pack()
mt=bpy.data.materials.new('m'); mt.use_nodes=True; q=mt.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; bs=mt.node_tree.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.9
if 'clay' not in sys.argv: mt.node_tree.links.new(q.outputs[0],bs.inputs[0])
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
o=bpy.data.objects.new('h',me); me.materials.append(mt); sc.collection.objects.link(o)
r=sc.render; r.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=8; r.resolution_x=2100; r.resolution_y=700; sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('S'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.38,1)

import os; os.makedirs('tmp/guides', exist_ok=True)
for q in list(bpy.data.objects): bpy.data.objects.remove(q)
bpy.ops.object.camera_add(); c = sc.camera = bpy.context.object; c.data.type = 'ORTHO'; c.data.ortho_scale = 2172*.002; c.data.clip_start = .01; r.resolution_x, r.resolution_y = 2172, 724
c.location = (0, -9, 0); c.rotation_euler = (math.pi/2, 0, 0); mid = sum((v.co for v in me.vertices), V())/len(me.vertices)
from mathutils import Matrix as M
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 2.2; l.rotation_euler = (.9, -.3, 0); sc.collection.objects.link(l)
SHEETS = dict(a=((45, 0), (135, 0), (45, 40)), b=((0, 89.9), (0, -89.9), (135, 40)))      # turn, height of the eye
import json; (Path.cwd()/f'concept/people/{C["pic"]}_head_views.json').write_text(json.dumps(dict(mid=[round(v, 5) for v in mid], px=500, sheets=SHEETS)))      # needed to lay the paintings back
link = lambda: mt.node_tree.links.new(q_.outputs[0], bs.inputs[0]); q_ = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
for tag, views in SHEETS.items():
    made = []
    for n, (turn, high) in enumerate(views):
        d = bpy.data.objects.new('v', me); sc.collection.objects.link(d); d.matrix_world = M.Translation(((n-1)*724*.002, 0, 0)) @ M.Rotation(math.radians(high), 4, 'X') @ M.Rotation(-math.radians(turn), 4, 'Z') @ M.Translation(-mid); made.append(d)
    for look in ('paint', 'clay'):
        if look == 'paint': link()
        else: mt.node_tree.links.remove(bs.inputs[0].links[0])
        r.filepath = str(Path.cwd()/f'tmp/guides/{C["pic"]}_{tag}_{look}'); bpy.ops.render.render(write_still=True)
    for d in made: bpy.data.objects.remove(d)
