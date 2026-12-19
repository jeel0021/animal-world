import json,struct,statistics
from retry import folder,records
stages=['before','maps','projected','final']
out=['''<!doctype html><meta charset="utf-8"><title>Monsoon / Phase 1</title>
<style>body{background:#122220;color:#dfebe0;font:16px/1.55 system-ui;margin:4% auto;max-width:1250px;padding:2%}a,h2{color:#edbf77}p{max-width:90ch}section{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}img{width:100%;display:block}table{width:100%;border-collapse:collapse;text-align:left;font-variant-numeric:tabular-nums}td,th{padding:6px;border-bottom:1px solid #304944}</style>
<h1>Monsoon · Phase 1</h1>
<p>Godot 4.7.2 · M2 · Compatibility · 2× MSAA · 60 fps limit. One existing 20 × 20 m river study area, x −10 to 10, z −1 to 19. Background remains visible. No expansion. View 1 is the playable ford, 2 the fig, 3 the falls.</p>
<p>Before = baseline. Maps = native textures. Projected = first LOD pass. Final = tuned thresholds and cached static views. Launches use fixed-resolution offscreen viewports and Godot's Visual Profiler over localhost. CPU is median render timeline duration (Internal End), excluding duplicate frame IDs. N counts unique profiler frames among 75 sampled per run. Brief runs with fewer than 15 were retried. GPU unavailable because timestamps were zero. The separate process-frame timer includes the limiter. Small differences may reflect scheduling. Neither counter isolates shader cost.</p>
<p><b>PASS</b> 1K maps, projected detail at both sizes, visibility ranges, three camera angles per resolution. <b>BLOCKED</b> GPU timing and strict 16.6 ms sign-off. A 60 fps limiter targets 16.67 ms. No claim of pop-free movement. The additional texture memory is a cost. The pre-existing layout.gd line 65 type warning remains outside scope.</p>
<table><tr><th>View</th><th>Build</th><th>CPU ms</th><th>N</th><th>GPU</th><th>Mean fps</th><th>Frame P95 ms</th><th>Max ms</th><th>Textures MiB</th><th>LOD 0/1/2 groups</th></tr>''']
pics=[]
for h in [720,1080]:
    for i,name in enumerate(['Ford','Fig','Falls'],1):
        label=f'{h}p-{i}'
        pics.append(f'<h2>{name} · {h}p</h2><section>')
        for stage in stages:
            path=folder/f'{stage}-{label}'
            data=json.loads(path.with_suffix('.json').read_text())[0]
            frames=records(path.with_suffix('.jsonl'))
            assert struct.unpack('>II',path.with_suffix('.png').read_bytes()[16:24])==(h*16//9,h)
            cpu=round(statistics.median(r[-2] for r in frames),2) if frames else '—'
            gpu=round(statistics.median(r[-1] for r in frames),2) if frames and all(r[-1]>0 for r in frames) else '—'
            numbers=[label,stage,cpu,len(frames),gpu,round(1000/data['avg_ms'],2),round(data['frame_p95_ms'],2),round(data['max_ms'],2),round(data['texture_bytes']/1048576,1),'/'.join(map(str,data['batches'][:3]))]
            print(*numbers)
            out.append('<tr>'+''.join(f'<td>{x}</td>' for x in numbers)+'</tr>')
            pics.append(f'<div><a href="{path.name}.png">{stage}<img src="{path.name}.png"></a><a href="{path.name}.jsonl">Profiler</a> · <a href="{path.name}.json">Frame timing</a></div>')
        pics.append('</section>')
out.append('</table>')
out+=pics
out.append('''<h2>Sources</h2><p>Poly Haven, <a href="https://polyhaven.com/license">CC0</a> for each linked set. No new asset acquisition.</p>''')
for asset in ['bark_willow','rock_moss_set_01','rock_face_03','forest_floor','fern_02']:
    out.append(f'<a href="https://polyhaven.com/a/{asset}">{asset}</a> · CC0<br>')
out.append('<p>Terrain, root geometry, canopy, bamboo, water, spray, lighting, procedural textures and shaders were generated for Monsoon. Other meshes and maps remain unchanged.</p>')
(folder/'index.html').write_text(''.join(out))
