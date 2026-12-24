"""Orthographic drafting for HighwayBits, in metres. Run with Blender's Python.
Front at negative Y, height Z. A drawing is a list of elevations and depths,
shared by the six projections and by the separate Blender builder.
"""
from pathlib import Path
import subprocess as sp
from math import sin,cos,pi
import numpy as np

OUT = Path('concept/highway_bits')
TMP = Path('tmp/hwy')
TMP.mkdir(parents=True,exist_ok=True)
def read(path):
    data=sp.check_output(['dwebp',str(path),'-quiet','-ppm','-o','-'])
    _,wh,_,raw=data.split(b'\n',3)
    w,h=map(int,wh.split())
    return np.frombuffer(raw,np.uint8).reshape(h,w,3)

def write(path,rgb):
    h,w=rgb.shape[:2]
    sp.run(['cwebp','-quiet','-lossless','-m','1','-o',str(path),'--','-'],
           input=f'P6\n{w} {h}\n255\n'.encode()+rgb.tobytes(),check=True)

# Pixel rectangles, excluding the neighbouring cells.
tiles={'white':(6,569,120,571),'speed':(1,569,195,763),'frame':(201,569,379,663),'shield':(386,570,470,698),
       'km':(444,444,511,492),'blank':(404,444,436,492)}
for j in range(19):
    x,y=j%4*256,j//4*88
    tiles['name'+str(j)]=(x+3,y+3,x+253,y+85)
for j in range(10):
    tiles[str(j)]=(40*j+2,444,40*j+38,492)
for j,k in enumerate(['left','right','ahead','slight_left','slight_right']):
    tiles[k]=(515+64*j,443,573+64*j,493)
for j,k in enumerate(['red','amber','green','off']):
    tiles[k]=(857+40*j,449,895+40*j,487)
small=['SpeedLimit','StopSign','GiveWay','BendLeft','BendRight','Crossroads','Roundabout',
       'SchoolZone','AnimalCrossing','ZebraCrossing','NarrowBridge','NoParking','PetrolAhead','FoodAhead']
for j,k in enumerate(small):
    tiles[k]=(j*72+1,497,j*72+71,567)

# Fixed swatches let the signs keep their UVs when another prop joins the set.
patches={
 'metal':(0,694,700,825,728,480,568,192,72),
 'post':(0,107,757,117,850,672,568,32,184),
 'stone':(3,1183,690,1424,745,704,568,160,72),
 'dark':(3,159,595,227,624,864,568,160,72),
 'cement':(4,228,768,238,873,640,640,32,112),
 'rust':(1,634,278,771,371,480,640,160,112),
 'yellow':(0,42,295,98,401,704,640,80,112),
 'roof':(0,1142,76,1418,207,784,640,240,112),
 'stripe':(3,75,681,308,756,0,768,160,56),
 'boom':(3,48,836,367,858,160,768,256,32),
 'glass':(0,444,155,495,200,416,768,88,80),
 'door':(0,674,156,699,201,504,768,48,80),
 'tin':(0,1476,86,1738,199,552,768,184,80),
 'seat':(1,65,148,350,162,160,800,256,24),
 'screen':(1,60,85,125,141,736,768,96,80),
 'edge':(1,29,201,380,210,832,768,192,32),
 'mango':(1,44,271,397,376,0,824,256,80),
 'tea':(1,44,488,397,591,0,904,256,80),
 'shrine':(1,139,755,252,839,256,824,136,104),
 'redwall':(1,698,760,805,840,256,928,136,96),
 'orange':(3,723,324,792,441,392,848,72,112),
 'phone':(3,157,322,232,446,464,848,80,136),
 'reflect':(3,179,18,214,241,544,848,36,176),
 'mile':(2,127,84,280,241,580,848,120,128),
 'gold':(2,155,35,249,76,580,976,120,48),
 'truck':(2,131,279,272,394,700,848,144,120),
 'rail':(2,21,575,370,619,700,968,320,56),
 'drain':(2,635,789,882,858,844,848,180,80),
 'flag':(1,141,685,150,695,844,928,88,40),
 'ceramic':(1,146,867,256,877,832,800,192,40),
 'shelter':(1,1193,73,1453,178,200,664,184,88)
}
def atlas():
    a=read(OUT/'lettering.webp').copy()
    sheets=[read(OUT/f'source{i}.webp') for i in range(5)]
    for k,(i,l,t,r,b,x,y,w,h) in patches.items():
        patch=sheets[i][t:b,l:r]
        a[y:y+h,x:x+w]=patch[np.arange(h)[:,None]*(b-t)//h,np.arange(w)*(r-l)//w]
        tiles[k]=(x+2,y+2,x+w-2,y+h-2)
    # Printed enamel has a fine grain even between the letters.
    noise=np.random.default_rng(27).normal(0,4,(1024,1024,1))
    return np.clip(a.astype(float)+noise,0,255).astype(np.uint8)

parts={}
def start(name):
    global current
    current=parts[name]=[]
def add(axis,outline,lo,hi,paint,front=None):
    current.append((axis,outline,lo,hi,paint,front))
def panel(x,y,z,w,d,h,paint='metal',front=None,cut=0):
    a,b=x-w/2,x+w/2
    points=[(a,z),(b,z),(b,z+h),(a,z+h)]
    if cut:
        points=[(a+cut,z),(b-cut,z),(b,z+cut),(b,z+h-cut),(b-cut,z+h),(a+cut,z+h),(a,z+h-cut),(a,z+cut)]
    add('Y',points,y-d/2,y+d/2,paint,front)
def post(x,y,z,r,h,sides=12,paint='post'):
    add('Z',[(x+r*cos(2*pi*j/sides),y+r*sin(2*pi*j/sides)) for j in range(sides)],z,z+h,paint)
def bar(x,y,z,u,v,thick,depth,paint='metal'):
    dx,dz=u-x,v-z
    f=thick/2/(dx*dx+dz*dz)**.5
    add('Y',[(x-dz*f,z+dx*f),(x+dz*f,z-dx*f),(u+dz*f,v-dx*f),(u-dz*f,v+dx*f)],y-depth/2,y+depth/2,paint)
def label(x,y,z,w,h,key):
    add('ink',[(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x-w/2,z+h)],y,y,key,key)
def route(x,y,z,w,h,j):
    label(x-w*.106,y,z+h*.065,w*.746,h*.87,'name'+str(j))
    label(x+w*.375,y,z+h*.62,w*.144,h*.30,['left','left','right','right'][j])
    for p,n in enumerate(['blank',str(j+1),str(j+4)]):
        label(x+w*(.312+.062*p),y,z+h*.29,w*.062,h*.32,n)
    label(x+w*.375,y,z+h*.065,w*.112,h*.225,'km')

def signs(far):
    suffix='Far' if far else ''
    start('HighwayGantry'+suffix)
    for x in [-8,8]:
        panel(x,0,0,1,1,.55,'stone')
        post(x,0,.55,.225,4.95,8 if far else 12)
        if not far:
            post(x,0,.55,.30,.11,8,'metal')
    panel(0,0,5.5,16.64,.54,1.7)
    for i in range(4):
        x=-6.45+3.7*i
        panel(x,-.305,5.5,3.7,.07,1.7,'metal','frame',0)
        route(x,-.345,5.5,3.7,1.7,i)
    panel(7.4,-.305,5.5,1.8,.07,1.7,'metal','shield')
    for name,w,h,offset in [('DistanceBoard',4.2,3.3,1.7),('SpeedBoard',3,3,1.15),('PlaceBoard',3,1.05,0)]:
        start(name+suffix)
        for x in [-offset,offset] if offset else [0]:
            d=.5 if offset else .4
            panel(x,0,0,d,d,.18,'stone')
            post(x,0,.18,.075,2.02,(5 if far else 6) if name=='DistanceBoard' else (6 if far else 9))
        if name=='DistanceBoard':
            panel(0,0,2.2,w,.16,3.3,'metal','frame')
            for i in range(3):
                z=2.2+1.1*(2-i)
                if i:label(0,-.085,z+1.086,w,.028,'white')
                route(0,-.085,z,w,1.1,i)
        else:
            panel(0,0,2.2,w,.16,h,'metal','speed' if offset else 'frame',0 if far else .04)
            if not offset:label(0,-.085,2.26,2.78,.93,'name0')
    for i,key in enumerate(small):
        start(key+suffix)
        # Square steel stem. A triangular channel is enough at distance.
        if far:
            add('Z',[(-.05,-.05),(.05,-.05),(0,.055)],0,2.36,'post')
        else:panel(0,0,0,.10,.10,2.36,'post')
        if i in (0,1,11):
            r=.375/cos(pi/8)
            pts=[(r*cos((j+.5)*pi/4),2.325+r*sin((j+.5)*pi/4)) for j in range(8)]
        elif i<12:
            pts=[(-.45,1.92),(.45,1.92),(0,2.7)] if i!=2 else [(0,1.92),(.45,2.7),(-.45,2.7)]
        else:
            pts=[(-.35,1.85),(.35,1.85),(.35,2.7),(-.35,2.7)]
        add('Y',pts,-.11,-.05,'metal',key)
    for name,x,z in [('SignalArm',7,5.5),('SignalPole',0,3.31)]:
        start(name+suffix)
        if x:
            panel(0,0,0,1,1,.5,'stone')
            post(0,0,.5,.145,6.8,8 if far else 12)
            panel(3.625,0,7.1,7.25,.20,.20)
            if not far:bar(0,0,5.95,2,7.18,.11,.12)
        else:
            post(0,.115,0,.269,.09,8 if far else 12,'dark')
            post(0,.115,.09,.093,3.22,6 if far else 9)
        face_y=-.17 if x else .043
        panel(x,face_y+.17,z,.50 if x else .582,.34,1.60 if x else 1.69,'dark')
        for j in range(3):
            centre=z+(.28+j*.52 if x else .33+j*.53)
            pts=[(x+.192*cos(i*pi/5),centre+.192*sin(i*pi/5)) for i in range(10)]
            add('ink',pts,face_y-.006,face_y-.006,'off',['green','amber','red'][j])
            if not far:panel(x,face_y-.095,centre+.195,.46,.19,.04,'dark')
    start('VillageLamp'+suffix)
    panel(0,0,0,.24,.24,7.7,'cement')
    panel(0,0,7.57,1.2,.22,.14,'stone')
    for x in [-.46,0,.46]:post(x,0,7.71,.08,.29,5 if far else 8,'ceramic')
    bar(0,0,5.15,.55,5.65,.075,.09)
    bar(.52,0,5.63,1.5,5.72,.075,.09)
    panel(1.7,0,5.64,.6,.36,.14,'metal','stone')
    if not far:panel(1.7,0,5.61,.52,.30,.03,'ceramic')

def draw(name,tex):
    """Fill the outline and orthogonal intervals of each elevation in depth order."""
    shapes=[]
    for axis,poly,a,b,paint,front in parts[name]:
        p=np.asarray(poly)
        if axis=='Z':lo=np.array([*p.min(0),a]);hi=np.array([*p.max(0),b])
        else:lo=np.array([p[:,0].min(),a,p[:,1].min()]);hi=np.array([p[:,0].max(),b,p[:,1].max()])
        shapes.append((axis,p,lo,hi,paint,front))
    low=np.min([r[2] for r in shapes],0)
    high=np.max([r[3] for r in shapes],0)
    centre=(low+high)/2
    scale=470/max(high-low)
    panels=[]
    for side,(u,v,f,g) in enumerate([(0,2,1,-1),(1,2,1,1),(0,2,-1,1),(1,2,-1,-1),(0,1,1,1),(0,1,1,-1)]):
        art=np.full((512,512,3),128,np.uint8)
        depth=3-u-v
        for axis,p,lo,hi,paint,front in sorted(shapes,key=lambda r:r[3 if g>0 else 2][depth]*g):
            if axis=='ink' and side!=0:continue
            x=np.arange(512);y=np.arange(512)
            a=centre[u]+f*(x-255.5)/scale
            b=centre[v]-(y-255.5)/scale*(-1 if side==5 else 1)
            x=x[(a>=lo[u])&(a<=hi[u])];y=y[(b>=lo[v])&(b<=hi[v])]
            if not len(x)*len(y):continue
            X,Y=np.meshgrid(a[x],b[y])
            mask=np.ones(X.shape,bool)
            if (axis=='Z' and depth==2) or (axis!='Z' and depth==1):
                mask[:]=False
                for q,r in zip(p,np.roll(p,1,axis=0)):
                    if q[1]!=r[1]:mask^=((q[1]>Y)!=(r[1]>Y))&(X<(r[0]-q[0])*(Y-q[1])/(r[1]-q[1])+q[0])
            l,t,r,bottom=tiles[front if front and side==0 else paint]
            U=((X-lo[u])/(hi[u]-lo[u])*(r-l-1)).astype(int)+l
            V=((hi[v]-Y)/(hi[v]-lo[v])*(bottom-t-1)).astype(int)+t
            iy,ix=np.where(mask)
            art[y[iy],x[ix]]=tex[V[mask],U[mask]]
        panels.append(art)
    return panels

def sheets(names,tex,prefix):
    for j in range(0,len(names),4):
        cols=[draw(n,tex) for n in names[j:j+4]]
        for i,tail in enumerate(['','_back','_top']):
            sheet=np.full((1024,1536,3),128,np.uint8)
            for k,views in enumerate(cols):
                for row in range(2):
                    sheet[row*512+64:row*512+448,k*384:k*384+384]=views[i*2+row][np.arange(384)[:,None]*4//3,np.arange(384)*4//3]
            write(OUT/f'{prefix}{j//4}{tail}.webp',sheet)

if __name__=='__main__':
    tex=atlas()
    signs(False)
    signs(True)
    sheets(list(parts),tex,'signs')
    write(TMP/'palette.webp',tex)
