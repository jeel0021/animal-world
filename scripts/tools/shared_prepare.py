"""Prepare smaller copies of existing paintings and masks for the shared paint trial.
Run from project root: python3 scripts/tools/shared_prepare.py
"""
import subprocess
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / 'tmp/shared_system/trial_assets'
OUT.mkdir(exist_ok=True)
ASSETS = {
    'CityGate': ('city_gate', 8),
    'TileHouseA': ('tile_house_a', 6),
    'Jeep': ('jeep', 2),
    'TileHouseB': ('tile_house_b', 6),
    'TileHouseC': ('tile_house_c', 6),
    'ShopHouse': ('shop_house', 6),
}
HOUSES = ['TileHouseA', 'TileHouseB', 'TileHouseC', 'ShopHouse']

def ffmpeg(source, output, filter_text):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-vf', filter_text,
                    str(output)], check=True)

def pixels(source, size):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(source), '-vf',
                                    f'scale={size}:{size}:flags=area', '-f', 'rawvideo',
                                    '-pix_fmt', 'rgb24', '-'])

def save_gray(data, size, path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray',
                    '-s', f'{size}x{size}', '-i', '-', str(path)], input=bytes(data), check=True)

def array_import(path, horizontal):
    path.with_suffix(path.suffix + '.import').write_text(
        '[remap]\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[params]\n'
        'compress/mode=2\ncompress/high_quality=false\ncompress/channel_pack=0\n'
        'mipmaps/generate=true\nmipmaps/limit=-1\n'
        f'slices/horizontal={horizontal}\nslices/vertical=1\n')

def strip(names, suffix, output):
    inputs = [OUT / (name + suffix) for name in names]
    command = ['ffmpeg', '-v', 'error', '-y']
    for path in inputs:
        command += ['-i', str(path)]
    command += ['-filter_complex', ''.join(f'[{i}:v]' for i in range(len(inputs))) +
                f'hstack=inputs={len(inputs)}', str(output)]
    subprocess.run(command, check=True)
    array_import(output, len(inputs))

for name, (folder, default_code) in ASSETS.items():
    original = ROOT / 'assets' / folder / (name + '.webp')
    rma = ROOT / 'assets' / folder / (name + '_RMA.webp')
    if not original.is_file() or not rma.is_file():
        raise SystemExit(f'missing source for {name}')
    for size, label in (((1024, 'half'), (512, 'quarter')) if name == 'CityGate' else ((512, 'half'), (256, 'quarter'))):
        output = OUT / f'{name}_{label}.png'
        ffmpeg(original, output, f'scale={size}:{size}:flags=lanczos,unsharp=5:5:0.85')
        array_import(output, 1)
    paint = pixels(original, 256)
    material = pixels(rma, 256)
    mask = bytearray(256 * 256)
    for index in range(256 * 256):
        r, g, b = paint[3 * index:3 * index + 3]
        rough, metal, _ = material[3 * index:3 * index + 3]
        code = default_code
        if metal > 115:
            code = 2 if rough > 85 else 3
        elif name.startswith(('TileHouse', 'ShopHouse')):
            if r > g * 1.22 and r > b * 1.18:
                code = 7
            elif r < 85 and g < 85 and b < 85:
                code = 8
        elif name == 'Jeep' and r < 65 and g < 65 and b < 65:
            code = 4
        mask[index] = round((code + 0.5) * 255 / 16)
    path = OUT / f'{name}_substance.png'
    save_gray(mask, 256, path)
    array_import(path, 1)

for label in ('half', 'quarter'):
    strip(HOUSES, '_' + label + '.png', OUT / f'Houses_{label}.png')
strip(HOUSES, '_substance.png', OUT / 'Houses_substance.png')

# Each source belongs to the named substance; only high-frequency brightness survives.
# Low-edge patches are chosen below, then mirrored and reduced to 128 pixels.
SAMPLES = [
    'Kurta', 'Tiger', 'Jeep', 'Jeep', 'Jeep', 'Props', 'TileHouseA', 'TileHouseA',
    'CityGate', 'Jeep', 'Nature', 'Tiger', 'Jeep', 'Props', 'Nature', 'Props',
]
PATHS = {'Props': ROOT / 'assets/props/Props.webp',
         'Jeep': ROOT / 'assets/jeep/Jeep.webp',
         'TileHouseA': ROOT / 'assets/tile_house_a/TileHouseA.webp',
         'CityGate': ROOT / 'assets/city_gate/CityGate.webp',
         'Nature': ROOT / 'assets/nature/Nature.webp',
         'Tiger': ROOT / 'assets/heroes/textures/Tiger.webp',
         'Kurta': ROOT / 'assets/outfits/TigerKurta.webp'}
SOURCE_GRAY = {}
for name in set(SAMPLES):
    SOURCE_GRAY[name] = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(PATHS[name]),
        '-vf', 'scale=512:512:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
for index, name in enumerate(SAMPLES):
    image = SOURCE_GRAY[name]
    candidates = []
    for gy in range(4):
        for gx in range(4):
            ox, oy = gx * 128, gy * 128
            score = 0
            for y in range(2, 126, 3):
                for x in range(2, 126, 3):
                    pos = (oy + y) * 512 + ox + x
                    score += abs(image[pos] - image[pos - 1]) + abs(image[pos] - image[pos - 512])
            candidates.append((score, ox, oy))
    candidates.sort()
    _, ox, oy = candidates[(index // 4) % min(4, len(candidates))]
    crop = [image[(oy + y) * 512 + ox + x] for y in range(128) for x in range(128)]
    fine = bytearray(128 * 128)
    for y in range(128):
        for x in range(128):
            near = sum(crop[min(127, max(0, y + dy)) * 128 + min(127, max(0, x + dx))]
                       for dy in (-2, 0, 2) for dx in (-2, 0, 2)) / 9
            fine[y * 128 + x] = max(0, min(255, round(128 + (crop[y * 128 + x] - near) * 0.7)))
    tile = bytearray(256 * 256)
    for y in range(256):
        sy = y if y < 128 else 255 - y
        for x in range(256):
            sx = x if x < 128 else 255 - x
            tile[y * 256 + x] = fine[sy * 128 + sx]
    small = bytearray(128 * 128)
    for y in range(128):
        for x in range(128):
            base = 2 * y * 256 + 2 * x
            small[y * 128 + x] = round((tile[base] + tile[base + 1] + tile[base + 256] + tile[base + 257]) / 4)
    save_gray(small, 128, OUT / f'Detail_{index:02d}.png')
strip([f'Detail_{i:02d}' for i in range(16)], '.png', OUT / 'DetailArray.png')
print('SHARED PAINT PREPARED', len(ASSETS), 'paintings, 16 detail tiles')
