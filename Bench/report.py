from stats import ROOT,KEYS,produce
from html import escape
import csv
def rows(path):
    with path.open() as f:return list(csv.DictReader(f))
def num(v):
    if not v:return '—'
    try:return f'{float(v):,.2f}' if '.' in str(v) else str(v)
    except ValueError:return escape(str(v))
def grid(data,fields):
    a='<div class="grid"><table><thead><tr>'+''.join('<th>'+escape(title)+'</th>' for _,title in fields)+'</tr></thead><tbody>'
    for r in data:
        a+='<tr>'+''.join('<td class="'+('pass' if r[k]=='PASS' else 'fail' if r[k]=='FAIL' else '')+'">'+num(r[k])+'</td>' for k,_ in fields)+'</tr>'
    return a+'</tbody></table></div>'
def page(title):
    return '''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<style>body{background:#0f201e;color:#e7eee7;font:16px/1.55 system-ui;margin:3vw auto;max-width:1450px;padding:2vw}h1{font:44px Georgia;margin:.2em 0}p{max-width:87ch}a,h2,summary{color:#f1cb8f}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:14px}td,th{text-align:right;border-bottom:1px solid #35504a;padding:.5em;white-space:nowrap}th{color:#90c0b0}td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:#0f201e}tr:hover{background:#1c3530}.grid{overflow:auto}.pass{color:#99e6bb}.fail{color:#ffab92}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}img{width:100%;display:block}details{margin:16px 0}summary{cursor:pointer}small{color:#a7bcb3}</style><title>Monsoon · '''+title+'</title><small>MONSOON &nbsp; / &nbsp; APPLE M2 &nbsp; / &nbsp; GODOT 4.7.2</small><h1>'+title+'</h1>'
metrics=[('mode','Build'),('view','View'),('mean_ms','Avg'),('p50_ms','p50'),('p95_ms','p95'),('p99_ms','p99'),('max_ms','Max'),('over16_6','>16.6'),('over33','>33'),('cpu_core_ms','Core-ms'),('gpu_ms','GPU ms'),('gate','Gate')]
monitors=[('mode','Build'),('view','View'),('draw_calls','Calls'),('objects','Objects'),('primitives','Primitives'),('process_monitor_ms','Process ms'),('physics_monitor_ms','Physics ms'),('texture_MiB','Texture MiB'),('buffer_MiB','Buffer MiB'),('vram_MiB','Video MiB')]
def details(folder):
    views=rows(folder/'views.csv')
    runs=rows(folder/'runs.csv')
    return '''<p>Every view uses two launches, each with 600 warmup and 1,800 measured frames. Tables pool untrimmed intervals. A resolution fails if any run of any camera exceeds p95 14 ms, p99 16.6 ms or has any frame above 33 ms. Times in milliseconds. CPU is cumulative macOS user plus system execution per frame summed across threads. Process and physics are sampled Godot monitors. A dash means unavailable.</p>
<p><a href="runs.csv">All runs</a> · <a href="views.csv">By view</a> · <a href="resolution.csv">By resolution</a> · <a href="../../Bench/README.md">Counter definitions</a></p>'''+''.join('<details><summary>'+title+'</summary>'+grid(data,fields)+'</details>' for title,data,fields in [('View timings',views,metrics),('View monitors and memory',views,monitors),('Individual launches',runs,[('run','Run')]+metrics[1:])])
def pictures(left,right,names):
    text=''
    for k in KEYS:
        text+='<h3>'+k+'</h3><section>'
        for dst,name in zip([left,right],names):
            p=dst+'/'+k
            text+=f'<div><a href="{p}.png"><img loading="lazy" src="{p}.png" alt="{name} {k}">{name}</a> · <a href="{p}.csv">Frame log</a></div>'
        text+='</section>'
    return text
def first():
    folder=ROOT/'Results/phase15'
    produce(folder)
    data=rows(folder/'resolution.csv')
    order=['880536c','maps','ce5e900','fade']
    data.sort(key=lambda x:(-int(x['view']),order.index(x['mode'])))
    out=page('1.5 · Measurement and attribution')
    out+='<p>Compatibility · OpenGL · 2× MSAA · V-Sync off · uncapped. The maps control uses ce5e900 with only World/detail.gd restored from 880536c. Fade requests SELF on all 85 groups of ce5e900. Both committed versions were measured unchanged.</p>'
    out+=grid(data,metrics)+details(folder)
    out+='<h2>What changed the cost?</h2>'+grid(data,monitors)
    out+='<p>Step from 880536c to maps for the texture effect, then from maps to ce5e900 for projected LOD and visibility work. The LOD script tests individual extents when the camera moves. It can promote a whole group for one tree. The comparison captures both selection and geometry submission. It cannot attribute separate milliseconds to those two parts. Fade was already disabled. The SELF comparison applies to this path and backend only.</p>'
    out+='''<h2>Texture audit</h2><table><tr><th>Revision</th><th>512²</th><th>1024²</th><th>Above 1K</th><th>Images</th><th>Storage</th><th>GPU format compression</th></tr>
<tr><td><a href="880536c-textures.json">880536c</a></td><td>19</td><td>0</td><td>0</td><td>19</td><td>15 RSCC + 4 RSRC</td><td>None</td></tr>
<tr><td><a href="ce5e900-textures.json">ce5e900</a></td><td>4</td><td>15</td><td>0</td><td>19</td><td>15 RSCC + 4 RSRC</td><td>None</td></tr></table>
<p>All have full mip chains (9 or 10 additional levels). <a href="source-sizes.json">16 source images</a> are all 1024². One mask is packed into another map. No source larger than 1024 exists to test. RSCC compresses the file on disk. These are native ImageTextures with uncompressed L8, RGB8 or RGBA8 data. Godot video memory includes more than the serialized images.</p>
<h2>Anchor captures</h2>'''
    out+=pictures('a-880536c','a-ce5e900',['880536c','ce5e900'])
    (folder/'index.html').write_text(out+'</html>')
if __name__=='__main__':first()
