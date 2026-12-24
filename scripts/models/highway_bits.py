"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/highway_bits.py"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'scripts/models'))
import highway_views as drawings
from kit import Atlas, Mesh, V, bpy, material, pivot, save, start
import numpy as np

start()
tex = drawings.atlas()
atlas = Atlas({},1024)
atlas.rgb = tex.astype(float)/255
atlas.ground = (tex==128).all(2)
mat = material('HighwayBits',atlas,metal=.44)
bpy.data.images['HighwayBits_RMA'].scale(512,512)
root = pivot('HighwayBits',(0,0,0))

def project(key,whole=False):
    l,t,r,b=drawings.tiles[key]
    def uv(points,normal):
        if whole:
            a,basis=V((1,0,0)),V((0,0,-1))
        elif abs(normal.z)>.99:
            a,basis=V((1,0,0)),V((0,1,0))
        else:
            a=V((-normal.y,normal.x,0)).normalized()
            basis=a.cross(normal)
        x,y=zip(*[(p.dot(a),p.dot(basis)) for p in points])
        w,h=max(x)-min(x),max(y)-min(y)
        assert min(w,h)>1e-8,(key,normal,points)
        ratio=w*(b-t)/(h*(r-l))
        u,v=(1,1) if whole else (min(1,ratio*2),min(1,2/ratio))
        return [((l+(r-l)*(.5+u*((i-min(x))/w-.5)))/1024,
                 1-(t+(b-t)*(.5+v*((j-min(y))/h-.5)))/1024) for i,j in zip(x,y)]
    return uv

def build(name,shapes):
    mesh=Mesh(None)
    mesh.edge=0
    for axis,profile,lo,hi,key,front in shapes:
        plain=project(key)
        face=project(front,True) if front else plain
        def paint(points,n):
            return face(points,n) if n.y<-.999 else plain(points,n)
        if axis=='ink':
            mesh.face([(x,lo,z) for x,z in profile],face,True)
        elif axis=='Z':
            mesh.loft([[(x,y,z) for x,y in profile] for z in [lo,hi]],paint)
        else:
            mesh.loft([[(x,y,z) for x,z in profile] for y in [lo,hi]],paint)
    ob=mesh.build(name,mat,root,angle=49)
    bpy.context.view_layer.update()
    assert abs(min(v.co.z for v in ob.data.vertices))<.001,name
    kind=name.removesuffix('Far')
    limit={'HighwayGantry':350,'DistanceBoard':120,'SpeedBoard':120,'PlaceBoard':120,
           'SignalArm':160,'SignalPole':160,'VillageLamp':160}.get(kind,40)
    print('BUILT',name,mesh.tris,tuple(round(d,3) for d in ob.dimensions))
    assert mesh.tris<=limit,(name,mesh.tris,limit)

drawings.signs(False)
drawings.signs(True)
for name,shapes in drawings.parts.items():
    build(name,shapes)
save('HighwayBits','highway_bits')
# A weak return from reflective enamel keeps the lettering visible after sunset.
with Path('assets/highway_bits/HighwayBits.tres').open('a') as out:
    out.write('emission_enabled = true\nemission_energy_multiplier = 0.1\nemission_texture = ExtResource("1")\n')
