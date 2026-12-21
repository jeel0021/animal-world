"""Index all GLBs, extracting only named models from the supplied archive."""
import csv, json, struct, zipfile
from pathlib import Path
root = Path(__file__).resolve().parents[1]
wanted = set((root/'Design/selection.txt').read_text().split())
out = root/'Kit/PSX'
out.mkdir(exist_ok=True)
with zipfile.ZipFile(root.parent/'PSX Mega Pack v3.2.1.zip') as z, (root/'Design/pack.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['name','category','meshes','triangles','images','selected','archive_path'])
    for path in sorted(z.namelist()):
        if not path.endswith('.glb'):continue
        b=z.read(path)
        assert b[:4]==b'glTF'
        g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
        name=Path(path).stem
        meshes=g.get('meshes',[])
        triangles=sum(g['accessors'][p.get('indices',p['attributes']['POSITION'])]['count']//3 for m in meshes for p in m['primitives'])
        w.writerow([name,path.split('/')[-2],len(meshes),triangles,'|'.join(i.get('name','') for i in g.get('images',[])),int(name in wanted),path])
        if name in wanted:
            assert all('uri' not in i for i in g.get('images',[])+g['buffers'])
            (out/(name+'.glb')).write_bytes(b)
            wanted.remove(name)
assert not wanted,wanted
