import json,subprocess,hashlib,zipfile
from pathlib import Path
out=Path('../../Kit/Fort')
out.mkdir(exist_ok=True)
# Optional source refresh. A clean checkout already has all eleven modules.
if Path('Castle.zip').exists():
 with zipfile.ZipFile('Castle.zip') as z:
  for f in z.namelist():
   if f.endswith('.glb') and not any(s in f for s in ['corner','gate_doors','round_door']):
    (out/Path(f).name).write_bytes(z.read(f))
   if f.endswith('License.txt'):Path('License.txt').write_bytes(z.read(f))
def get(url):return subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','70',url])
for name,res in [('castle_brick_01','2k'),('mossy_cobblestone','1k')]:
 data=json.loads(get('https://api.polyhaven.com/files/'+name))
 print(name,list(data),flush=True)
 for role in ['Diffuse','nor_gl','arm']:
  if role not in data:continue
  entry=data[role][res]['jpg']
  b=get(entry['url'])
  assert hashlib.md5(b).hexdigest()==entry['md5']
  (out/(name+'_'+role+'.jpg')).write_bytes(b)
