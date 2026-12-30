"""Build the 16-cell colour atlas, or derive tileable relief from the current atlas.
Use the Blender Python with NumPy. `relief` preserves the existing colour painting.
The relief sheet stores world X/Z normal in RG, height in B, roughness in A.
"""
import subprocess
import sys
import numpy as np
# Keep ochre on the old paving and ripe patches. Separate the cool
# harbour slabs, grey crags and deep green understory at long distances.
TONE = {0:(1.04,1.10,1.42), 1:(1.06,1.1,1.1), 2:(.43,1.18,.90),
        3:(.89,1.37,1.14), 4:(1.02,1.12,1.27), 5:(.87,1.29,1.5),
        6:(.90,.93,.95), 7:(.85,.95,.95), 9:(.84,.95,1.11),
        10:(.98,1.16,1.29), 12:(1.16,1.12,1.1), 13:(1.02,1.29,1.22)}
SIDE, RIM = 512, 16; IN = SIDE-2*RIM


def blur(a, radius):
    """Small, wrapping box filter. Its periodic boundary is essential at tile edges."""
    out = np.zeros_like(a)
    for offset in range(-radius, radius + 1):
        out += np.roll(a, offset, axis=0)
    out /= 2 * radius + 1
    result = np.zeros_like(a)
    for offset in range(-radius, radius + 1):
        result += np.roll(out, offset, axis=1)
    return result / (2 * radius + 1)


def relief_sheet():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'assets/island/Ground.jpg',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    original = np.frombuffer(raw, np.uint8).reshape(2048, 2048, 3).copy()
    colour = original.copy()
    packed = np.zeros((2048, 2048, 4), np.uint8)
    # Medium form comes from value, but each material has its own spatial filter.
    # Fine random colour variations are not treated as height.
    coarse = (3, 5, 3, 5, 4, 4, 3, 5, 2, 3, 5, 4, 3, 3, 4, 4)
    gain = (.48, .32, .42, .32, .55, .40, .65, .38,
            .13, .25, .32, .42, .38, .40, .40, .34)
    for kind in range(16):
        y, x = divmod(kind, 4)
        rgb = original[y*SIDE+RIM:(y+1)*SIDE-RIM,
                       x*SIDE+RIM:(x+1)*SIDE-RIM].astype(np.float32) / 255.0
        value = rgb @ np.array([.2126, .7152, .0722], np.float32)
        base = blur(value, coarse[kind])
        shape = base - blur(base, 15)
        if kind in (4, 9, 10, 11):  # Facets and joints, with less colour noise.
            shape = np.sign(shape) * np.sqrt(np.abs(shape)) * .33
        elif kind in (0, 2, 12, 13, 14, 15):  # Fine vegetation clumps.
            shape += .30 * (blur(value, 1) - blur(value, 5))
        elif kind in (1, 6):  # Sand ripples and rounded gravel.
            shape = blur(shape, 2)
        shape *= gain[kind]
        shape -= shape.mean()
        height = np.clip(.5 + shape * 2.2, .13, .87)
        # Edge taper makes the two ends agree before wrap padding and mips.
        edge = np.minimum(np.minimum(np.arange(IN), np.arange(IN)[::-1]), 24) / 24.0
        edge = edge[:, None] * edge[None, :]
        height = .5 + (height - .5) * edge
        height = blur(height, 1)
        gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 2.4
        gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 2.4
        normal = np.stack((-gx, -gy, np.ones_like(gx)), 2)
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        cavity = np.clip(1.0 + (height - blur(height, 7)) * 1.0, .88, 1.06)
        rough = np.clip(.89 - .18 * np.abs(shape) + .12 * (blur(value, 3) - value), .70, .98)
        data = np.stack(((normal[:,:,0] + 1) * .5, (normal[:,:,1] + 1) * .5,
                         height, rough), 2)
        yy, xx = y*SIDE, x*SIDE
        packed[yy:yy+SIDE, xx:xx+SIDE] = np.pad(
            np.uint8(np.clip(data * 255, 0, 255)), ((RIM,RIM),(RIM,RIM),(0,0)), mode='wrap')
        colour[yy:yy+SIDE, xx:xx+SIDE] = np.pad(
            np.uint8(np.clip(rgb * cavity[:,:,None] * 255, 0, 255)),
            ((RIM,RIM),(RIM,RIM),(0,0)), mode='wrap')
    small = subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgba',
                            '-s','2048x2048','-i','-','-vf','scale=1024:1024:flags=area','-frames:v','1',
                            '-f','image2pipe','-c:v','png','-'], input=packed.tobytes(), capture_output=True, check=True).stdout
    # WebP, not PNG: the app export leaves every .png out
    subprocess.run(['cwebp','-quiet','-lossless','-exact','-o','assets/island/GroundRelief.webp','--','-'], input=small, check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                    '-s','2048x2048','-i','-','-frames:v','1','-q:v','2',
                    '-pix_fmt','yuvj444p','assets/island/Ground.jpg'],
                   input=colour.tobytes(), check=True)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'relief':
    subprocess.run([sys.executable, __file__], check=True)
    relief_sheet()
    sys.exit(0)

sheet = np.zeros((SIDE*4, SIDE*4, 3), np.uint8); mean = []
for s, name in enumerate(('wild', 'rock', 'road', 'field')):
    for q in range(4):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'concept/buildings/ground_{name}.webp', '-vf', f'crop=iw/2:ih/2:{q%2}*iw/2:{q//2}*ih/2,scale={IN}:{IN}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        a = np.minimum(np.frombuffer(raw, np.uint8).reshape(IN, IN, 3)*np.array(TONE.get(s*4+q, (1, 1, 1))), 255.0); w = np.clip((RIM*2-np.arange(IN))/(RIM*4), 0, .5)   # soften the join
        a = a*(1-w[:, None, None])+a[::-1]*w[:, None, None]; a = a*(1-w[None, :, None])+a[:, ::-1]*w[None, :, None]
        n = s*4+q; mean.append('#%02x%02x%02x' % tuple(int(v) for v in a.mean((0, 1)))); sheet[n//4*SIDE:n//4*SIDE+SIDE, n % 4*SIDE:n % 4*SIDE+SIDE] = np.pad(a, ((RIM, RIM), (RIM, RIM), (0, 0)), 'wrap')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SIDE*4}x{SIDE*4}', '-i', '-', '-q:v', '2', '-pix_fmt', 'yuvj444p', 'assets/island/Ground.jpg'], input=sheet.tobytes(), check=True); print(mean)
