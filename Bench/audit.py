from pathlib import Path
import tempfile,subprocess as sp,shutil,os,json,collections
root=Path(__file__).resolve().parents[1]
os.chdir(root)
out=root/'Results/phase15'
for ref in ['880536c','ce5e900']:
    with tempfile.TemporaryDirectory() as scratch:
        sp.run(['tar','xf','-'],cwd=scratch,input=sp.check_output(['git','archive',ref,'Assets','Kit','project.godot']),check=True)
        shutil.copy('Bench/audit.gd',scratch)
        dst=out/(ref+'-textures.json')
        sp.run(['godot','--headless','-s','audit.gd','--',str(dst)],cwd=scratch,check=True)
        data=json.loads(dst.read_text())
        print(ref,len(data),collections.Counter((x[2],x[3],x[4],x[5],x[6],x[8]) for x in data))
        print('bytes',sum(x[7] for x in data))
src={}
for p in Path('Sources').rglob('*'):
    if p.suffix.lower() in ('.jpg','.png','.jpeg','.exr','.webp'):
        result=sp.check_output(['sips','-g','pixelWidth','-g','pixelHeight',str(p)],text=True)
        src[str(p)]=[int(line.split()[-1]) for line in result.splitlines() if 'pixel' in line]
print('source',collections.Counter(map(tuple,src.values())))
(out/'source-sizes.json').write_text(json.dumps(src,indent=2))
