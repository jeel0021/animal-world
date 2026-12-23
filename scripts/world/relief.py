"""Draw the ground as a shaded relief beside the map picture, to judge its shape: tmp/shade.jpg. Prints the heights of every place."""
import numpy as np,json,subprocess
d=json.load(open('assets/island/island.json'));w,h=map(int,d['size']);raw=open('assets/island/ground.bin','rb').read();a=np.frombuffer(raw[:w*h*4],'<f4').reshape(h,w)
gy,gx=np.gradient(a,5.);n=1/np.sqrt(1+(gx*1.6)**2+(gy*1.6)**2);sh=np.clip((gx*.9+gy*.9)*n+.62*n+.15,0,1.15)
land=a>-2.95;t=np.clip(a/130,0,1)[...,None]
c=(1-t)*np.array([140,165,100])+t*np.array([215,200,175]);img=np.where(land[...,None],c*sh[...,None]*1.25,[30,80,130])
lines=(np.floor(a/10)!=np.floor(np.roll(a,1,0)/10))|(np.floor(a/10)!=np.floor(np.roll(a,1,1)/10));img=np.where((lines&land&(a<150))[...,None],img*.8,img)
np.clip(img,0,255).astype(np.uint8).tofile('tmp/s.raw')
subprocess.run(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {w}x{h} -i tmp/s.raw -i concept/map/island_map.webp -filter_complex \"[0]scale=1000:1500[a];[1]scale=1000:1500[b];[a][b]hstack=shortest=0\" -q:v 2 tmp/shade.jpg",shell=True)
q=a[land];gs=np.hypot(gx,gy)[land];print('max',a.max(),'flat share',round(float((gs<.02).mean()),2))
for p in d['places']:
    i=int((p[1]+1500)/5);j=int((p[2]+2250)/5);r=max(2,int(p[3]/5*.8));z=a[max(0,j-r):j+r,max(0,i-r):i+r];z=z[z>-2.9];print(p[0],'%.0f..%.0f std %.1f'%(z.min(),z.max(),z.std()),end=' | ')
