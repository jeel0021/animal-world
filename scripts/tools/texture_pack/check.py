"""Reject missing or partial Android texture remaps in a Godot 4.7 pack or APK."""
import re
from pathlib import Path
from struct import unpack
from zipfile import ZipFile


def check_project(root):
    config = (root / 'project.godot').read_text()
    plugin = 'scripts/tools/texture_pack/plugin.cfg'
    if not re.search(r'^enabled=PackedStringArray\([^\n]*"res://' + re.escape(plugin) + '"', config, re.M):
        raise SystemExit('STOP: Android texture packing is disabled in project.godot')
    if not (root / plugin).is_file():
        raise SystemExit('STOP: missing ' + plugin)


def directory(stream):
    if stream.read(4) != b'GDPC' or unpack('<I', stream.read(4))[0] != 4:
        raise SystemExit('STOP: unexpected Godot pack format')
    stream.seek(24)
    base, index = unpack('<QQ', stream.read(16))
    stream.seek(index)
    count, = unpack('<I', stream.read(4))
    files = {}
    for _ in range(count):
        length, = unpack('<I', stream.read(4))
        name = stream.read(length).rstrip(b'\0').decode()
        offset, size = unpack('<QQ', stream.read(16))
        stream.read(20)
        files[name] = (base + offset, size)
    return files


def check_pack(stream):
    files = directory(stream)
    packed = [key for key in files if key.endswith(('.webp.res', '.jpg.res'))]
    if not packed:
        raise SystemExit('STOP: Android export did not pack any ETC2 textures')
    for key in files:
        if key.endswith('.etc2.ctex'):
            raise SystemExit('STOP: unpacked ETC2 texture in the Android build: ' + key)
    for key in packed:
        if key[:-4] + '.remap' not in files:
            raise SystemExit('STOP: missing texture remap for ' + key)
    print('Android textures packed:', len(packed))


def check_apk(path):
    with ZipFile(path) as apk, apk.open('assets/jungle.pck') as pack:
        check_pack(pack)


if __name__ == '__main__':
    import sys
    path = Path(sys.argv[1])
    if path.suffix == '.apk':
        check_apk(path)
    else:
        with path.open('rb') as stream:
            check_pack(stream)
