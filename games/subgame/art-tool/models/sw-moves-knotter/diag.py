import json,sys
from pathlib import Path
from collections import defaultdict
stats=json.loads(Path('tmp/contacts.json').read_text())
for n,frames in stats.items():
    if len(sys.argv)>1 and n not in sys.argv:continue
    by=defaultdict(list)
    for t,c in frames.items():
        for k,v in c.items():by[k].append((float(t),v))
    print(n)
    for k,z in by.items():
        print(' ',k,len(z),max(v for t,v in z),[round(t,1) for i,(t,v) in enumerate(z) if i==0 or i==len(z)-1 or t>z[i-1][0]+.5 or t<z[i+1][0]-.5])
