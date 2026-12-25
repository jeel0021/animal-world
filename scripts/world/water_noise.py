"""The waves of all water: one tile of smooth cubic noise that repeats without a join.
/Applications/Blender.app/Contents/Resources/*/python/bin/python3* scripts/world/water_noise.py
Red and green: slope of the surface along x and y. Blue: its height. Alpha: calm wide patches for wind, depth colour and foam."""
import subprocess
import numpy as np
SIDE = 256
rng = np.random.default_rng(47)


def cubic(nx, ny):
    """Random heights on a lattice, joined by cubic B-splines: slope and bend run on without a kink."""
    grid = rng.uniform(-1, 1, (ny, nx))

    def axis(n):
        at = np.arange(SIDE)*n/SIDE
        i, f = at.astype(int), at % 1
        w = np.stack([(1-f)**3, 3*f**3-6*f**2+4, -3*f**3+3*f**2+3*f+1, f**3])/6
        m = np.zeros((SIDE, n))
        for k in range(4): np.add.at(m, (np.arange(SIDE), (i+k-1) % n), w[k])
        return m
    out = axis(ny) @ grid @ axis(nx).T
    return out/out.std()


def ease(a, share=.002):
    low, high = np.quantile(a, [share, 1-share])
    return np.clip((a-low)/(high-low), 0, 1)


# Waves are longer along their crest than across it. Narrow crests, wide troughs.
height = sum(gain*(1-abs(np.tanh(.8*cubic(nx, ny)))) for gain, nx, ny in ((1, 4, 9), (.62, 7, 15), (.36, 15, 27), (.2, 31, 47), (.1, 63, 83)))
f = np.fft.fft2(height); q = np.hypot(*np.meshgrid(np.fft.fftfreq(SIDE), np.fft.fftfreq(SIDE)))
height = ease(np.fft.ifft2(f*np.exp(-(q/.16)**2)).real)   # no detail thinner than the picture can show
sx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))/2
sy = (np.roll(height, -1, 0)-np.roll(height, 1, 0))/2
top = np.quantile(np.hypot(sx, sy), .995)
patch = ease(cubic(4, 4)+.55*cubic(9, 8)+.3*cubic(17, 19)+.15*cubic(37, 33))
patch = .1+.9*patch   # a picture forgets the colour of clear pixels
out = np.stack([np.clip(sx/top, -1, 1)*.5+.5, np.clip(sy/top, -1, 1)*.5+.5, height, patch], -1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{SIDE}x{SIDE}', '-i', '-', 'assets/island/Waves.tga'],
               input=np.round(out*255).astype(np.uint8).tobytes(), check=True)
print('height mean', height.mean().round(3), 'patch mean', patch.mean().round(3))
