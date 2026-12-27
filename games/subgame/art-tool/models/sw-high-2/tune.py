"""Refine the shoulder of each knot and the rim. Keep the ring interface, cord thickness and sweep intact."""
from audit import *
import subprocess
tune=json.loads(Path("refine.json").read_text())
for name in ['knot-taut','knot-slack','lamphook']:
    if sys.argv[1:] and name not in sys.argv[1:]:continue
    views=orientations(name)
    if Path("tmp/targets.json").exists():views=json.loads(Path("tmp/targets.json").read_text()).get(name,views)
    a,b=load(name+'-far'),load(name)
    v,f=b[:2];p=a[0]
    fp=io.StringIO()
    print(len(v),len(f),len(views),len(p),len(a[1]),file=fp)
    for arr in [np.asarray(tune.get(name,v)),f,p,a[1]]:np.savetxt(fp,arr,fmt='%s')
    for vec in views:
        uv=project(vec);xy=v@uv
        sc=463/np.ptp(xy,axis=0).max()
        print(*uv.T.flatten(),*(.5*(xy.max(0)+xy.min(0))),sc,file=fp)
    for pt in v:
        x,y,z=pt;d=0
        if name=='knot-slack':
            d=.009 if x<.128 else .003
            if x>.35:d=.013
            if x<-.2:d=.002
            if abs(x)<.06 and y*y+(z-.486)**2<.0014:d=0
        if name=='knot-taut':
            if z<.618 and y*y+(z-.486)**2>.001:d=.006
        if name=='lamphook':
            d=.01 if z>-.08 else .013
            if z==0:d=.075
        lo=np.maximum(pt-d,v.min(0))
        hi=np.minimum(pt+d,v.max(0))
        if name=='lamphook':
            if z==0:lo[2]=hi[2]=0
            if abs(z+.05)<.001:lo[2]=-.058;hi[2]=-.04
        if name=='knot-slack':
            if x<.1 and x>-.1:lo[2]=max(lo[2],.42)
            if z<.003:hi[2]=z
        print(*lo,*hi,d,file=fp)
    print(name,flush=True)
    proc=subprocess.run(['tmp/fit'],input=fp.getvalue(),text=True,stdout=subprocess.PIPE,check=True)
    new=np.loadtxt(io.StringIO(proc.stdout))
    tune[name]=new.tolist()
    print(np.round(measure(a,(new,f)),3))
Path('refine.json').write_text(json.dumps(tune,indent=1))
