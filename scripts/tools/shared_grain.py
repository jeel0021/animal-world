"""The one grain sheet that every shared material in the game reads. Red: woven cloth. Green: hair. Blue: wear and dirt. .5 is no change. It repeats without a seam.
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -B scripts/tools/shared_grain.py tmp/share/grain.ppm   then turn it into assets/shared/Grain.webp"""
import sys
import numpy as np
N = 512; R = np.random.default_rng(7); Y, X = np.mgrid[:N, :N]; fy, fx = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.fftfreq(N)*N, indexing='ij')
def noise(shape): q = np.fft.ifft2(np.fft.fft2(R.standard_normal((N, N)))*shape).real; return (q-q.mean())/q.std()
def even(q, s): q = q-q.mean(); return np.clip(.5+q/q.std()*s, 0, 1)
soft = lambda r: np.exp(-(fx**2+fy**2)/(2*r*r))
# cloth: threads over and under each other, each a little thicker or thinner than the next
p = 8; bend = noise(soft(10))*.5; u, v = (X+bend)*2*np.pi/p, (Y+bend)*2*np.pi/p; over = np.sin((u+v)/2); warp = np.abs(np.sin(u/2))**.7; weft = np.abs(np.sin(v/2))**.7; cloth = np.where(over > 0, warp, weft)*(.75+.25*np.abs(over))
slub = noise(np.exp(-(fx/60)**2-(fy/4)**2))+noise(np.exp(-(fx/4)**2-(fy/60)**2)); cloth = even(cloth, .8)+slub*.05+noise(soft(200))*.03
# hair: long thin strands that lean a little, in locks
lean = noise(soft(5))*5; at = (X+np.rint(lean).astype(int)) % N; strand = noise(np.exp(-(fx/110)**2-(fy/7)**2)*(np.abs(fx) > 14)); lock = noise(np.exp(-(fx/26)**2-(fy/4)**2)); hair = strand*.8+lock*.6; hair = hair[Y, at]
# wear: clouds with small specks
wear = noise(1/(1+np.hypot(fx, fy)**1.5)*(np.hypot(fx, fy) > 1.5)); wear = wear+np.maximum(noise(soft(70))-1.6, 0)*1.5
out = np.stack([even(cloth, .17), even(hair, .17), even(wear, .19)], 2); open(sys.argv[1], 'wb').write(b'P6 %d %d 255\n' % (N, N)+np.rint(out*255).astype(np.uint8).tobytes()); print('GRAIN', out.mean((0, 1)).round(3), 'seam', float(np.abs(out[0]-out[-1]).mean().round(3)), 'inside', float(np.abs(out[1]-out[0]).mean().round(3)))
