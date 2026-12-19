"""macOS only. Launch one isolated scene at a time and sample OS execution at markers."""
import subprocess as sp, ctypes as c, sys, os, json, time, pathlib, tempfile, shutil
P=pathlib.Path
base=P(__file__).resolve().parents[1]
proc=c.CDLL('/usr/lib/libproc.dylib')
tb=(c.c_uint32*2)()
assert c.CDLL(None).mach_timebase_info(c.byref(tb))==0
def execution(pid):
    d=(c.c_uint64*32)()
    if proc.proc_pidinfo(pid,4,0,d,c.sizeof(d))!=96:raise RuntimeError('PROC_PIDTASKINFO unavailable')
    return [t*tb[0]/tb[1]/1e6 for t in d[2:4]]
def run(project,mode,out,smoke):
    out.mkdir(parents=True,exist_ok=True)
    cmd=['godot','--position','40,60','--resolution','480x270','--disable-vsync','--max-fps','0','-s','Bench/run.gd','--',mode,str(out)]
    if smoke:cmd+=['smoke']
    cpu={}
    with (out/'engine.log').open('w') as log,sp.Popen(cmd,cwd=project,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,bufsize=1) as p:
        for l in p.stdout:
            if l.startswith(('BEGIN ','END ')):
                times=execution(p.pid)
                tag,key=l.strip().split()
                cpu.setdefault(key,{})[tag]=times
            log.write(l);log.flush()
            if not l.startswith(('BEGIN ','END ')):print(l.strip(),flush=True)
        assert p.wait()==0
    meta=json.loads((out/'settings.json').read_text())
    assert len(cpu)==len(meta['views'])
    for key,d in cpu.items():
        d['cpu_ms_per_frame']=sum(b-a for a,b in zip(d['BEGIN'],d['END']))/meta['samples']
    (out/'execution.json').write_text(json.dumps(cpu,indent=2))
def main():
    phase,tag,modes=sys.argv[1:4]
    smoke='--smoke' in sys.argv
    with tempfile.TemporaryDirectory(prefix='monsoon-') as scratch:
        for mode in modes.split(','):
            project=base
            if mode in ('880536c','ce5e900','fade','maps'):
                ref='ce5e900' if mode in ('fade','maps') else mode
                project=P(scratch)/mode
                if not project.exists():
                    project.mkdir()
                    tar=sp.check_output(['git','archive',ref,'Assets','Kit','World','Tools','project.godot'],cwd=base)
                    sp.run(['tar','xf','-'],input=tar,cwd=project,check=True)
                    if mode=='maps':
                        (project/'World/detail.gd').write_bytes(sp.check_output(['git','show','880536c:World/detail.gd'],cwd=base))
                    (project/'Bench').mkdir()
                    shutil.copy(base/'Bench/run.gd',project/'Bench/')
            dest=base/'Results'/phase/(tag+'-'+mode)
            for attempt in range(2):
                try:
                    run(project,mode,dest,smoke)
                    break
                except FileNotFoundError:
                    if attempt or not (dest/'engine.log').exists():raise
                    print('Interrupted capture, rerunning complete configuration',dest,flush=True)
                    dest.rename(base.parent/'Recovery'/(dest.name+'-incomplete-'+str(time.time_ns())))
if __name__=='__main__':main()
