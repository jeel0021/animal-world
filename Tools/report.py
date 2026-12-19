from pathlib import Path
import json
def read(path):
    return json.loads(Path(path).read_text())
a=read('Review/after/measurements.json')
b=read('Review/before/measurements.json')
assert len(a)==len(b)==8
out=['''<!doctype html><meta charset="utf-8"><title>Monsoon • Scene review</title>
<style>body{background:#101e1e;color:#dae6dc;max-width:1160px;margin:auto;padding:4vw;font:17px/1.55 system-ui}h1{font:52px Georgia;margin:0}h2,a,b{color:#e4ad52}img{max-width:100%}table{width:100%;font-variant-numeric:tabular-nums;text-align:left;font-size:15px}th,td{border-bottom:1px solid #355353;padding:6px}figure{margin:16px 0;display:grid;grid-template-columns:1fr 1fr;gap:8px}p{max-width:82ch}</style>
<h1>Monsoon / Western Ghats</h1>
<p>Godot 4.7.2 • Apple M2 • OpenGL Compatibility • 2× MSAA • one shadowed sun</p>
<a href="../Design/Art.md">Art direction</a> · <a href="../Kit/assets.json">Asset records</a> · <a href="../Concepts/Valley.png">Concept</a> · <a href="../README.md">Editing</a>
<h2>Frame samples</h2><p>VSync off. Wall time between process frames, not GPU timestamps. The old project used 45 samples per fixed view. The new scene used fixed-size offscreen targets with 60 frames per view after 12 settling frames. The older 1080p-labelled window was actually 1920 × 933. Its legacy images are for composition only, with no comparable baseline call count. FAIL on strict frame time due to a spike on resolution change. Calls include visible and shadow passes. Memory shows Godot video and static counters in MiB, not total process memory. No memory cap was specified.</p>
<table><tr><th>View</th><th>Calls old → new</th><th>Mean ms</th><th>P95</th><th>Worst</th><th>Peak primitives</th><th>Video / static</th></tr>''']
for r,o in zip(a,b):
    out.append(f'<tr><td>{r[0]}</td><td>{o[4] if r[0].startswith("720") else "n/a"} → {r[4]}</td><td>{r[1]}</td><td>{r[2]:.2f}</td><td>{r[3]:.2f}</td><td>{r[5]:,}</td><td>{r[6]/1048576:.1f} / {r[7]/1048576:.1f}</td></tr>')
out.append('</table><h2>Moving camera</h2><p>Two separate launches, opposite resolution orders. 900 frames per crossing. Before Arrival, launch frames reached 477 ms. The title renders over the world for about 1.4 s before input. All gameplay frames after the fade count here.</p>')
for f in ['traverse','traverse-reverse']:
    for r in read('Review/'+f+'.json'):
        out.append(f'<div>{r["height"]}p · P95 {r["p95_ms"]:.2f} ms · max {r["max_ms"]:.2f} ms · {len(r["over_budget"])} over 16.6 ms · {r["peak_calls"]} peak calls</div>')
out.append('''<h2>Kit and silhouettes</h2><img src="silhouettes.png"><p>LOD0 to LOD2 from top. Distance is measured to each instance group with a 1 m hysteresis. At 720p the initial level is LOD1. Terrain has 42 fixed tiles of at most 2,048 triangles and the pool has two triangles. Neither switches levels.</p>
<table><tr><th>Form</th><th>LOD0</th><th>LOD1</th><th>LOD2</th><th>Switch (m)</th></tr>''')
for name,r in read('Kit/assets.json').items():
    out.append('<tr><td>'+name+'</td>'+''.join('<td>'+str(v['tris'])+'</td>' for v in r['lod'])+'<td>'+str(r['switch_m'])+'</td></tr>')
out.append('''</table><h2>Review findings</h2>
<p><b>PASS</b> Draw-call and light ceilings. The capsule grounded, navigation returned the full 24 m test route and forward collision sweeps found no centerline obstruction. Collision covers the ford only. Forest, rocks and water use procedural geometry. The original concept art is excluded from runtime.</p>
<p><b>PARTIAL</b> The split falls, fig and bamboo frame read at both resolutions. The 64 px sheet separates the broad tree from the upright canopy but sparse distant foliage and the waterfall strips remain stylized. No obvious flashing seams in the sampled images. Motion artifacts and shadow acne are not ruled out. The three detail levels approximate the requested ratios. Group swaps can pop. Terrain and pool lack tiered LODs. Close rocks repeat and some banks are dark. No exact pixel-value ratio or uniform texel density certification.</p>
<p><b>OPEN</b> The 512 px world-projected albedo, normal and ORM use procedural noise. They lack sculpted high-to-low AO and normal bakes. Prioritize authored bark and basalt relief, fern and bamboo leaf textures, then blend LOD changes and add terrain transitions. No lightmap bake, reflection capture, authored LUT, billboard atlas or SSAO pass. Scene generation logs texture release errors at tool shutdown. Runtime verification logs are separate. No in-game HUD or character art to grade.</p>
<h2>Original / modular</h2><p>Open either image at full size. The new opening camera stands at walking height. Free views show the roots, waterfall and ridge.</p>''')
for row in a:
    name=row[0]
    out.append(f'<b>{name}</b><figure>'+''.join(f'<a href="{p}/{name}.png"><img src="{p}/{name}.png"></a>' for p in [('before' if name.startswith('720') else 'legacy'),'after'])+'</figure>')
Path('Review/index.html').write_text(''.join(out))
