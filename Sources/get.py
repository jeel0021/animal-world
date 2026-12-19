import json,pathlib,subprocess,hashlib
for f in ('rock','fern_02','forest_floor','bark_willow','rock_face_03'):
 a=json.load(open('Sources/'+f+'.json'))
 def get(path,item):
  dst=pathlib.Path('Sources')/f/path
  assert not '..' in dst.parts and dst.resolve().is_relative_to(pathlib.Path('Sources').resolve())
  dst.parent.mkdir(parents=True,exist_ok=True)
  assert item['url'].startswith('https://dl.polyhaven.org/')
  if not dst.exists() or dst.stat().st_size!=item['size']:subprocess.run(['curl','-fsSL','--retry','2','-A','Monsoon Godot asset sourcing',item['url'],'-o',str(dst)],check=True)
  assert hashlib.md5(dst.read_bytes()).hexdigest()==item['md5'],dst
 if f=='fern_02':get('alpha.jpg',a['Alpha']['1k']['jpg'])
 if f in ('rock','fern_02'):
  b=a['gltf']['1k']['gltf']
  get('source.gltf',b)
  for path,item in b['include'].items():get(path,item)
 else:
  for k in ['Diffuse','nor_gl','arm']:get(k+'.jpg',a[k]['1k']['jpg'])
 print(f,'verified',flush=True)
