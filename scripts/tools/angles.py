"""How many depth pictures does a true shape need? blender -b --factory-startup -P scripts/tools/angles.py -- head|body"""
import bpy, sys, math, numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
what=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True)
if what=='head':
    bpy.ops.mesh.primitive_monkey_add(); o=bpy.context.object; m=o.modifiers.new('s','SUBSURF'); m.levels=2; high=.25
else: bpy.ops.import_scene.gltf(filepath='assets/heroes/Tiger.glb'); high=1.8
dg=bpy.context.evaluated_depsgraph_get(); P=[]; T=[]
for o in bpy.data.objects:
    if o.type!='MESH' or (what=='body' and not o.find_armature()): continue
    e=o.evaluated_get(dg) if what=='head' else o; me=e.to_mesh(); me.calc_loop_triangles(); b=len(P); P+=[o.matrix_world@v.co for v in me.vertices]; T+=[[b+i for i in t.vertices] for t in me.loop_triangles]
P=np.array(P); lo,hi=P.min(0),P.max(0); s=high/(hi[2]-lo[2]); P=(P-(lo+hi)/2)*s; size=(P.max(0)-P.min(0)); R=float(np.linalg.norm(size)/2)*1.02
tree=BVHTree.FromPolygons([V(p) for p in P],T); N=220; rng=np.random.default_rng(3)
def view(az,el):      # direction from the thing to the eye; 0 is the front (-Y)
    a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); r=np.array([math.cos(a),math.sin(a),0]); return d,r,np.cross(d,r)
def shot(az,el):
    d,r,u=view(az,el); D=np.full((N,N),-9.); g=(np.arange(N)+.5)/N*2*R-R; dv=V(-d)
    for j,y in enumerate(g):
        for i,x in enumerate(g):
            h=tree.ray_cast(V(d*R*1.5+r*x+u*y),dv)
            if h[0]: D[j,i]=R*1.5-h[3]
    return D
ring=lambda n,e:[(360*i/n,e) for i in range(n)]
S={'3 front side back':[(0,0),(90,0),(180,0)],'4 level':ring(4,0),'8 level':ring(8,0),'12 level, flat ring':ring(12,0),'12: 8 level, top, under, 2 high':ring(8,0)+[(0,89),(0,-89),(45,40),(225,40)],
 '18: 8 level, 8 high, top, under':ring(8,0)+ring(8,35)+[(0,89),(0,-89)],'20: the same, 2 low':ring(8,0)+ring(8,35)+[(0,89),(0,-89),(45,-35),(225,-35)],'26: 8 level, 8 high, 8 low, top, under':ring(8,0)+ring(8,35)+ring(8,-35)+[(0,89),(0,-89)]}
both=lambda q:q
shots={k:shot(*k) for k in {x for q in S.values() for x in both(q)}}
# places anybody can see from outside
seen=[]
for _ in range(6000):
    d=rng.normal(size=3); d/=np.linalg.norm(d); a=np.cross(d,[.3,.5,.8]); a/=np.linalg.norm(a); b=np.cross(d,a); x,y=rng.uniform(-R,R,2); h=tree.ray_cast(V(d*R*1.5+a*x+b*y),V(-d))
    if h[0]: seen.append(h[0])
box=size/2*1.06; step=max(box)*2/170; ax=[np.arange(-b,b+step,step) for b in box]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); tr=step*5
def wave():      # smooth error of a drawn map
    c=rng.normal(size=(5,5)); t=np.linspace(0,3.999,N); i=t.astype(int); f=(t-i); f=f*f*(3-2*f); a=c[i]*(1-f)[:,None]+c[i+1]*f[:,None]; return (a[:,i]*(1-f)+a[:,i+1]*f)
def unseen(q):      # part of the surface that no picture shows, or only at a slant of more than 70 degrees
    n=0
    for p in seen:
        near=tree.find_nearest(p); m=near[1]; ok=False
        for k in q:
            d=V(view(*k)[0]); c=m.dot(d)
            if abs(c)>.34 and tree.ray_cast(p+d*.002,d)[0] is None: ok=True; break
        n+=not ok
    return n/len(seen)*100
def build(q,wrong):
    s=np.zeros(G.shape[:3]); w=np.zeros(G.shape[:3]); cut=np.zeros(G.shape[:3])
    for k in both(q):
        d,r,u=view(*k); D=shots[k]
        if wrong: D=np.where(D>-8,D+wave()*wrong*high*(.5 if what=='head' else .12),D)
        sh=rng.normal(size=2)*wrong*high*.25 if wrong else (0,0); x,y,z=G@r+sh[0],G@u+sh[1],G@d; i=np.clip(((x+R)/(2*R)*N).astype(int),0,N-1); j=np.clip(((y+R)/(2*R)*N).astype(int),0,N-1); f=D[j,i]; miss=f<-8; e=np.where(miss,-tr,f-z)      # >0 inside
        ok=e>-9; near=np.abs(e)<tr; gy,gx=np.gradient(np.where(D>-8,D,np.nan)); face=1/np.sqrt(1+np.nan_to_num(gx**2+gy**2,nan=9)/(2*R/N)**2); face=face[j,i]
        ww=np.where(miss,.6,np.where(near,face**2+.02,np.where(e<0,.5,0))); s+=ww*np.clip(e,-tr,tr); w+=ww
    F=np.where(w>0,s/np.maximum(w,1e-9),tr); pts=[]
    for k in range(3):
        a=np.moveaxis(F,k,0); g=np.moveaxis(G,k,0); c=(a[1:]>0)!=(a[:-1]>0); t=(a[:-1]/(a[:-1]-a[1:]+1e-12))[c][:,None]; pts.append(g[:-1][c]*(1-t)+g[1:][c]*t)
    p=np.vstack(pts); p=p[rng.permutation(len(p))[:5000]]; e1=np.array([tree.find_nearest(V(x))[3] for x in p]); return p,e1*1000,None
lim=4 if what=='head' else 15; print('ANGLES',what,'| pictures | not seen | mean mm at 0, 2, 5 % drawing error | wrong by over',lim,'mm')
for n,q in S.items():
    v=[np.mean([(e.mean(),(e>lim).mean()*100) for _,e,_ in [build(q,w) for _ in range(1 if not w else 5)]],0) for w in (0,.02,.05)]; print('ANGLES',what,'|',n,'| %.1f%% |'%unseen(q),' '.join('%.1f'%x[0] for x in v),'|',' '.join('%.0f%%'%x[1] for x in v),flush=True)
