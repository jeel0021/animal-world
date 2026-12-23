"""The 16 ground surfaces of the island on one sheet, in the order of SURFACES in island.py.
/Applications/Blender.app/Contents/Resources/*/python/bin/python3* scripts/world/ground_paint.py
Each keeps a rim of 16 px that repeats its other side, so neighbours never shine through. Prints the average colours for island.gd."""
import subprocess
import numpy as np
TONE = {2: (.66, .92, .72), 6: (.90, .93, .95), 7: (.85, .95, .95), 9: (.88, .96, 1.02), 10: (.80, 1.12, 1.25), 0: (1.0, .93, .95)}   # number of the surface: red, green, blue, to match the colours of the map picture
SIDE, RIM = 512, 16; IN = SIDE-2*RIM; sheet = np.zeros((SIDE*4, SIDE*4, 3), np.uint8); mean = []
for s, name in enumerate(('wild', 'rock', 'road', 'field')):
    for q in range(4):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'concept/buildings/ground_{name}.webp', '-vf', f'crop=iw/2:ih/2:{q%2}*iw/2:{q//2}*ih/2,scale={IN}:{IN}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        a = np.minimum(np.frombuffer(raw, np.uint8).reshape(IN, IN, 3)*np.array(TONE.get(s*4+q, (1, 1, 1))), 255.0); w = np.clip((RIM*2-np.arange(IN))/(RIM*4), 0, .5)   # soften the join
        a = a*(1-w[:, None, None])+a[::-1]*w[:, None, None]; a = a*(1-w[None, :, None])+a[:, ::-1]*w[None, :, None]
        n = s*4+q; mean.append('#%02x%02x%02x' % tuple(int(v) for v in a.mean((0, 1)))); sheet[n//4*SIDE:n//4*SIDE+SIDE, n % 4*SIDE:n % 4*SIDE+SIDE] = np.pad(a, ((RIM, RIM), (RIM, RIM), (0, 0)), 'wrap')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SIDE*4}x{SIDE*4}', '-i', '-', '-q:v', '2', '-pix_fmt', 'yuvj444p', 'assets/island/Ground.jpg'], input=sheet.tobytes(), check=True); print(mean)
