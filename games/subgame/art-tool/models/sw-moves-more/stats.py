from inspectpose import *
from validate import maxturn
def summary(n):
    ts=np.arange(0,lengths[n]+.001,.25)
    fs=[pose(n,t) for t in ts]
    mins=np.array([body(f)[:,2].min() for f in fs])
    turns=[(*maxturn(f,g),float(t)) for t,f,g in zip(ts,fs,fs[4:])]
    print('%-11s %.3f %.4f @ %04.2f'%(n,mins[0],mins.min(),ts[mins.argmin()]),*(('%d %s %.2f'%(x,j,t)) for x,j,t in sorted(turns,reverse=True)[:3]))
for n in sys.argv[1:] or lengths:summary(n)
