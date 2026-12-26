"""The fine grain that every building shares. Red: plaster grit with hairline cracks. Green: upright streaks of wood and sheet metal. Blue: rough stone.
.5 is no change. It repeats without a seam. One tile covers 1.3 m, see Houses.gdshader.
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -B scripts/tools/wall_grain.py tmp/wall.ppm && ffmpeg -i tmp/wall.ppm tmp/wall.png && cwebp -q 95 tmp/wall.png -o assets/shared/WallGrain.webp"""
import sys
import numpy as np
N = 512; R = np.random.default_rng(11); fy, fx = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.fftfreq(N)*N, indexing='ij'); f = np.hypot(fx, fy)
def noise(shape): q = np.fft.ifft2(np.fft.fft2(R.standard_normal((N, N)))*shape).real; return (q-q.mean())/q.std()
def even(q, s): q = q-q.mean(); return np.clip(.5+q/q.std()*s, 0, 1)
band = lambda a, b: np.exp(-(f/b)**2)*(1-np.exp(-(f/a)**2))   # no clouds wider than a tenth of a tile, or the repeat would show
# plaster: trowel grit, small pits, a few hairlines where a slow noise crosses zero
line = noise(band(6, 16)); crack = np.exp(-(line/.035)**2)*(noise(band(5, 12)) > .9)
plaster = noise(band(24, 150))*.8+noise(band(10, 45))*.5-np.maximum(noise(band(30, 90))-1.7, 0)*2.2-crack*2.6
wood = noise(np.exp(-(fx/120)**2-(fy/7)**2)*(np.abs(fx) > 12))+noise(np.exp(-(fx/40)**2-(fy/5)**2)*(np.abs(fx) > 8))*.6+noise(band(40, 180))*.35
# stone: chips with a lit and a dark side
chip = noise(band(12, 60)); stone = (np.roll(chip, 2, 0)-np.roll(chip, -2, 0)+np.roll(chip, 2, 1)-np.roll(chip, -2, 1)); stone = stone/stone.std()+noise(band(30, 200))*.6
out = np.stack([even(plaster, .16), even(wood, .16), even(stone, .17)], 2)
open(sys.argv[1], 'wb').write(b'P6 %d %d 255\n' % (N, N)+np.rint(out*255).astype(np.uint8).tobytes()); print('GRAIN', out.mean((0, 1)).round(3), 'seam', float(np.abs(out[0]-out[-1]).mean().round(3)), 'inside', float(np.abs(out[1]-out[0]).mean().round(3)))
