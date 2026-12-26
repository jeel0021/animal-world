#!/usr/bin/env python3
"""Fill the plain grey between the parts of a building sheet with the paint next to it.
Small copies of the sheet mix neighbours, so grey would creep into the edges of far walls.
Only flat background that no triangle uses is changed. Run it for a new building, then quality.py --fix."""
import json, struct, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
def mesh(path):
    b=path.read_bytes(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); off=20+n+8
    def arr(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]
        count={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        return np.frombuffer(b,dtype,a['count']*count,off+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,count)
    for nd in j['nodes']:
        if 'mesh' not in nd or nd.get('name','').lower().endswith(('-col','-colonly','-convcolonly')): continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            if 'TEXCOORD_0' in p['attributes']:
                yield arr(p['attributes']['TEXCOORD_0']).astype(np.float32),arr(p['indices']).astype(int).reshape(-1,3)

def read(path):
    with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as td:
        ppm=Path(td)/'in.ppm'
        subprocess.run(['dwebp',str(path),'-ppm','-o',str(ppm)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        f=ppm.open('rb'); magic=f.readline(); dims=f.readline(); maxval=f.readline()
        assert magic==b'P6\n' and maxval==b'255\n'
        w,h=map(int,dims.split()); data=np.frombuffer(f.read(),np.uint8).copy().reshape(h,w,3); f.close()
    return data

def write(path,img):
    with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as td:
        ppm=Path(td)/'in.ppm'; out=Path(td)/'out.webp'
        h,w=img.shape[:2]; ppm.write_bytes(f'P6\n{w} {h}\n255\n'.encode()+img.tobytes())
        subprocess.run(['cwebp','-quiet','-lossless','-z','6',str(ppm),'-o',str(out)],check=True)
        if out.stat().st_size <= path.stat().st_size*1.4:
            path.write_bytes(out.read_bytes()); return True
    return False

def mask_for(glbs,w,h):
    used=np.zeros((h,w),bool)
    for glb in glbs:
      for uv,faces in mesh(glb):
       for face in faces:
        t=uv[face].copy()
        if np.max(np.ptp(t,axis=0))>1.01: continue
        t[:,0]*=w; t[:,1]*=h  # glTF counts V from the top, like the picture
        for ox in range(-int(np.ceil(t[:,0].max()/w)),int(np.ceil((w-t[:,0].min())/w))+1):
         for oy in range(-int(np.ceil(t[:,1].max()/h)),int(np.ceil((h-t[:,1].min())/h))+1):
          p=t+np.array([ox*w,oy*h]); x0=max(0,int(np.floor(p[:,0].min()))-2); x1=min(w,int(np.ceil(p[:,0].max()))+3)
          y0=max(0,int(np.floor(p[:,1].min()))-2); y1=min(h,int(np.ceil(p[:,1].max()))+3)
          if x1<=x0 or y1<=y0: continue
          yy,xx=np.mgrid[y0:y1,x0:x1]; xx=xx+.5; yy=yy+.5
          a,b,c=p; den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
          if abs(den)<1e-8: continue
          u=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
          v=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den
          used[y0:y1,x0:x1]|=(u>=0)&(v>=0)&(u+v<=1)
    return used

def spread(img,used):
    h,w=used.shape; yy,xx=np.indices((h,w),dtype=np.int32)
    sx=np.where(used,xx,-1); sy=np.where(used,yy,-1)
    step=1<<(max(w,h)-1).bit_length()
    while step:
      best=(xx.astype(np.int64)-sx)**2+(yy.astype(np.int64)-sy)**2
      for dy,dx in ((0,step),(0,-step),(step,0),(-step,0),(step,step),(step,-step),(-step,step),(-step,-step)):
        cx=np.roll(sx,(dy,dx),(0,1)); cy=np.roll(sy,(dy,dx),(0,1))
        valid=(cx>=0)&(np.abs(xx-cx)<w)&(np.abs(yy-cy)<h)
        d=(xx.astype(np.int64)-cx)**2+(yy.astype(np.int64)-cy)**2
        take=valid&(d<best); sx=np.where(take,cx,sx); sy=np.where(take,cy,sy); best=np.where(take,d,best)
      step//=2
    out=img.copy(); outside=~used; out[outside]=img[np.maximum(sy[outside],0),np.maximum(sx[outside],0)]
    return out

def background(img,used):
    """Dots of the flat ground colour, with a rim of 2, that no triangle reads."""
    free=img[~used]
    if not len(free): return np.zeros(used.shape,bool)
    colours,counts=np.unique(free.reshape(-1,3)//4,axis=0,return_counts=True)
    if counts.max()<len(free)*.1: return np.zeros(used.shape,bool)
    ground=colours[counts.argmax()].astype(int)*4+2
    flat=(np.abs(img.astype(int)-ground).max(2)<=7)
    near=flat.copy()
    for axis in (0,1):
        near[1:-1,1:-1]&=(np.roll(flat,2,axis)&np.roll(flat,-2,axis))[1:-1,1:-1]
    for axis in (0,1):
        for step in (-4,-2,-1,1,2,4): near|=np.roll(near,step,axis)&~used
    return near&~used

def main():
    only=sys.argv[1:]
    kinds=json.loads((ASSETS/'island/island.json').read_text())['kinds']; changed=0; lines=[]
    for kind in kinds:
        folder=ASSETS/kind
        if only and kind not in only or not folder.is_dir(): continue
        glbs=list(folder.glob('*.glb'))
        for path in sorted(folder.glob('*.webp')):
            if path.stem.endswith('_RMA'): continue
            group=[g for g in glbs if g.stem==path.stem or g.stem.startswith(path.stem+'_')]
            if not group: continue
            img=read(path); used=mask_for(group,img.shape[1],img.shape[0]); bare=background(img,used)
            if not used.any() or bare.mean()<.002: continue
            new=spread(img,~bare)
            assert (new[used]==img[used]).all()
            if not write(path,new): lines.append(f'{path.stem}: file would grow, left alone'); continue
            changed+=1; lines.append(f'{path.stem}: {bare.mean():.0%} of the sheet filled, {used.mean():.0%} in use, change of used paint {np.abs(read(path)[used].astype(int)-img[used]).mean():.2f}')
            rma=folder/(path.stem+'_RMA.webp')
            if rma.exists():
                packed=read(rma); k=img.shape[0]//packed.shape[0]
                if k*packed.shape[0]==img.shape[0] and k*packed.shape[1]==img.shape[1]: write(rma,spread(packed,~bare[::k,::k]))
    print('\n'.join(lines)); print('Filled',changed,'sheets')
if __name__=='__main__': main()
