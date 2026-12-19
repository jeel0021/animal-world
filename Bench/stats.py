"""Produce per-run and pooled tables. Keep failures, don't smooth or trim results."""
import csv,json,math,statistics as st,struct,sys
from pathlib import Path
from collections import defaultdict
from itertools import chain
ROOT=Path(__file__).resolve().parents[1]
KEYS=[f'{h}-{v}' for h in (720,1080) for v in ('River','Banyan','Waterfall')]
def read(p):return json.loads(p.read_text())
def table(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator=chr(10))
        w.writeheader()
        for row in rows:w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
def collect(folder):
    tests=defaultdict(dict)
    for p in sorted(folder.glob('*/settings.json')):
        run=p.parent
        meta=read(p)
        mode=meta['mode']
        assert meta['samples']==1800 and meta['warmup']==600
        assert meta['cap']==meta['vsync']==0 and meta['seed']==818
        cpu=read(run/'execution.json')
        for rec in meta['views']:
            k=rec['key']
            h=int(k.split('-')[0])
            with (run/(k+'.png')).open('rb') as png:
                png.seek(16)
                assert struct.unpack('>II',png.read(8))==(h*16//9,h)
            with (run/(k+'.csv')).open() as f:
                rows=list(csv.DictReader(f))
            assert len(rows)==1800 and all(int(r['frame'])==i and int(r['draw_delta'])==1 for i,r in enumerate(rows)),(run,k)
            fields={f:list(map(float,(r[f] for r in rows))) for f in rows[0]}
            tests[mode].setdefault(k,[]).append((run.name,fields,cpu[k]['cpu_ms_per_frame'],rec))
        assert set(cpu)==set(KEYS)
    return tests
def pct(series,p):return series[math.ceil(len(series)*p)-1]
def summarize(mode,key,samples,label):
    def values(field):return list(chain.from_iterable(row[1][field] for row in samples))
    def mean(field):return st.fmean(values(field))
    times=sorted(t/1000 for t in values('wall_us'))
    g=[a+b for a,b in zip(values('main_gpu_ms'),values('reflection_gpu_ms')) if a>0 and b>0 and math.isfinite(a+b)]
    stats=dict(mode=mode,run=label,view=key,n=len(times),mean_ms=st.fmean(times),p50_ms=pct(times,.5),p95_ms=pct(times,.95),p99_ms=pct(times,.99),max_ms=times[-1],over16_6=sum(t>16.6 for t in times),over33=sum(t>33 for t in times))
    stats['gate']='PASS' if stats['p95_ms']<=14 and stats['p99_ms']<=16.6 and stats['over33']==0 else 'FAIL'
    stats.update(process_monitor_ms=mean('process_ms'),physics_monitor_ms=mean('physics_ms'),cpu_core_ms=st.fmean(row[2] for row in samples),gpu_ms=st.fmean(g) if len(g)==len(times) else '',valid_gpu_samples=len(g),draw_calls=mean('draw_calls'),peak_calls=int(max(values('draw_calls'))),objects=mean('objects'),primitives=mean('primitives'))
    for f in ('texture','buffer','vram'):stats[f+'_MiB']=max(row[3][f+'_bytes'] for row in samples)/1048576
    return stats
def produce(folder,require=2):
    data=collect(folder)
    singles=[];pooled=[];by_res=[]
    for m,views in data.items():
        for key in KEYS:
            entries=views[key]
            assert len(entries)>=require,(m,key)
            pooled.append(summarize(m,key,entries,'pooled'))
            for e in entries: singles.append(summarize(m,key,[e],e[0]))
        for h in ('720','1080'):
            entries=[v for k in KEYS if k.startswith(h) for v in views[k]]
            row=summarize(m,h,entries,'pooled')
            if any(s['gate']=='FAIL' for s in singles if s['mode']==m and s['view'].startswith(h)):row['gate']='FAIL'
            by_res.append(row)
    for name,rows in [('runs',singles),('views',pooled),('resolution',by_res)]:table(folder/(name+'.csv'),rows)
    return by_res
if __name__=='__main__':
    for r in produce(ROOT/'Results'/sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2):
        print(*(round(v,3) if isinstance(v,float) else v for v in r.values()))
