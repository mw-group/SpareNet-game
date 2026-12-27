# Optional offline tool for refining the low-detail vertex positions. Result stored in cages.json.
from audit import *
import subprocess
cages=json.loads(Path('cages.json').read_text()) if Path('cages.json').exists() else {}
for name in names:
    if sys.argv[1:] and name not in sys.argv[1:]:continue
    if name=='mat' or name=='window-shut':continue
    views=orientations(name)
    if Path("tmp/targets.json").exists():views=json.loads(Path("tmp/targets.json").read_text()).get(name,views)
    a,b=load(name),load(name+'-far')
    v,f=b[:2]
    p=a[0]
    fp=io.StringIO()
    print(len(v),len(f),len(views),len(p),len(a[1]),file=fp)
    for arr in [np.asarray(cages.get(name,v)),f,p,a[1]]:np.savetxt(fp,arr,fmt='%s')
    for vec in views:
        uv=project(vec)
        xy=p@uv
        sc=463/np.ptp(xy,axis=0).max()
        print(*uv.T.flatten(),*(.5*(xy.max(0)+xy.min(0))),sc,file=fp)
    for pt in v:
        x,y,z=pt
        d=.099
        if name.startswith('robe'):
            if name=='robe-b':d=.161
        if name=='lamphook':
            d=.069 if z>-.1 else .052
        if name=='knot-slack':d=.031 if z<.1 else .06
        if name=='knot-taut':d=0 if z>.6 else .058
        lo=np.maximum(pt-d,p.min(0))
        hi=np.minimum(pt+d,p.max(0))
        if name=='lamphook' and z>-.06:lo[2]=-.06
        if name=="knot-slack":
            if z<.1:
                hi[2]=.051
                if z>.03:lo[2]=.027
                else:hi[2]=.01
                if .43<x<.45:hi[0]=.451
            else:lo[2]=max(lo[2],.42)
        if name=='robe-a':
            lo[1]=max(lo[1],-.313);hi[1]=min(hi[1],.313)
            if x<-.8 and z>.2 and y<0:lo[2]=.237
            if abs(x+.5)<.01 and z<-.2:hi[2]=-.241
        if name.startswith('robe'):
            if x<-.8:hi[0]=-.775
            if x>.77:lo[0]=.718
        print(*lo,*hi,d,file=fp)
    print(name,flush=True)
    proc=subprocess.run(['tmp/fit'],input=fp.getvalue(),text=True,stdout=subprocess.PIPE,check=True)
    new=np.loadtxt(io.StringIO(proc.stdout))
    cages[name]=new.tolist()
    print(np.round(measure(a,(new,f)),3))
Path('cages.json').write_text(json.dumps(cages,indent=1))
