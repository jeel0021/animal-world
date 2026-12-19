"""Retain the first run with at least 15 distinct in-window profiler frames."""
import json,subprocess,sys
from pathlib import Path
folder=Path('Review/Phase1')
def records(path):
    seen=set()
    active=False
    rows=[]
    for line in path.read_text().splitlines():
        kind,thread,data=json.loads(line)
        if kind=='phase:start': active=True
        if kind=='phase:end': active=False
        if kind!='visual:profile_frame' or data[0] in seen:continue
        seen.add(data[0])
        if active and data[-3]=='Internal End':rows.append(data)
    return rows
if __name__=='__main__':
    for f in sorted(folder.glob(sys.argv[1]+'-*.jsonl')):
        for i in range(3):
            n=len(records(f))
            if n>=15:break
            print(f,n,'retry',flush=True)
            stage,height,view=f.stem.split('-')
            subprocess.run(['sh','Tools/phase1.sh',stage,height[:-1],str(int(view)-1)],check=True)
