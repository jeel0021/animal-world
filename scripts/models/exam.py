"""Large pictures of one finished building for the check by eye. blender -b file.blend -P scripts/models/exam.py -- out_prefix
Front and side exactly like the concept picture, from straight above, front corner and back corner. Used by exam.sh."""
import bpy,sys,math,mathutils,os
V=mathutils.Vector; s=bpy.context.scene; out=os.path.abspath(sys.argv[-1])
for o in bpy.data.objects:
    if 'col' in o.name: o.hide_render=True
b=[o for o in bpy.data.objects if o.type=='MESH' and 'col' not in o.name]; P=[o.matrix_world@v.co for o in b for v in o.data.vertices]
lo=V([min(p[i] for p in P) for i in range(3)]); hi=V([max(p[i] for p in P) for i in range(3)]); c=(lo+hi)/2; R=(hi-lo).length/2; D=hi-lo
l=bpy.data.lights.new('l','SUN'); l.energy=2.4; q=bpy.data.objects.new('l',l); s.collection.objects.link(q)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
cam=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cam); s.collection.objects.link(o); s.camera=o; cam.clip_end=5000
s.render.resolution_x=s.render.resolution_y=760; s.view_settings.view_transform='Standard'; s.eevee.taa_render_samples=12; s.render.image_settings.file_format='PNG'
for n,a,e in (('front',0,0),('side',90,0),('fc',-40,14),('bc',140,30),('top',0,89.9)):
    a=math.radians(a); e=math.radians(e); d=V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    if n in('front','side','top'): cam.type='ORTHO'; cam.ortho_scale=1.06*(max(D.x,D.y) if n=='top' else max(D.z,D.x if n=='front' else D.y))
    else: cam.type='PERSP'; cam.lens=50
    o.location=c+d*R*2.75; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); q.rotation_euler=(d+V((.35,.1,.7))).to_track_quat('Z','Y').to_euler(); s.render.filepath=f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
