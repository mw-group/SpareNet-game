from check import *
def spans(ts):
 runs=[]
 for t in ts:
    if not runs or t-runs[-1][-1]>step+.00001:runs.append([])
    runs[-1].append(t)
 return ', '.join('%g-%g'%(a[0],a[-1]) if len(a)>1 else '%g'%a[0] for a in runs)
def status(n):
 bad=defaultdict(list);lo=0;ex=0;high=0;ps=[]
 for t in np.arange(0,lengths[n]+.001,step):
    f=animate(n,t)
    P=vertices(f)
    i,j=hits(skin,P)
    for a in set('/'.join(sorted([skin.labels[x],skin.labels[y]])) for x,y in zip(i,j)):bad[a].append(t)
    if n=='fill':
        P=P[~np.isin(np.arange(len(P)),np.unique(skin.T[np.isin(skin.labels,['cup','well','base','iron'])]))]
    if P[:,2].min()<-.0001:
        bad['floor'].append(t)
        if P[:,2].min()<lo:lo=P[:,2].min();tt=t
    for a,b in f.excess.items():
        if abs(b)>1.e-5:bad['excess '+a].append(t);ex=max(ex,abs(b))
    ps.append(f.p('bowl')+Y*travel(n,t))
 vel=np.linalg.norm(np.diff(ps,axis=0),axis=1)*30/step
 print(n,'low',round(lo,4),tt if lo else '','excess',round(ex,4),'speed',round(max(vel),1),'f',(np.argmax(vel)+1)*step,flush=True)
 for k,ts in bad.items():print(' ',k,spans(ts))
if __name__=='__main__':
 step=float(os.environ.get('STEP','1'))
 for n in sys.argv[1:] or lengths:status(n)
