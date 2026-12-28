from examine import *
from collections import defaultdict,Counter
def tris(name):
    g,b,a=parse('out/'+name+'.glb')
    data=[]
    for m in g['meshes']:
        pr=m['primitives'][0]
        p=a(pr['attributes']['POSITION'])[:,[0,2,1]]*[-1,1,1]
        f=a(pr['indices']).reshape(-1,3)
        data.append(p[f])
        print(m['name'],len(f))
    return np.concatenate(data)
def nn(q):
    return np.linalg.norm(q,axis=-1)
def dot(x,y):return (x*y).sum(axis=-1)
def overlaps(t):
    # Broad phase hash grid followed by separation tests in the tangent plane
    d=.005
    T=t
    lo,hi=T.min(1),T.max(1)
    a,b,c=np.moveaxis(t,1,0)
    N=np.cross(b-a,c-a)
    assert nn(N).min()>1e-10
    N/=nn(N)[:,None]
    bins=defaultdict(list)
    for idx,(x0,y0,z0,x1,y1,z1) in enumerate(np.floor(np.hstack((lo-d/2,hi+d/2))*3.5).astype(int).tolist()):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    bins[x,y,z].append(idx)
    pairs=set()
    for group in bins.values():
        if len(group)<2:continue
        i,j=np.triu_indices(len(group),1)
        ii,jj=np.array(group,dtype=int)[np.stack([i,j])]
        ok=((hi[ii]+d>lo[jj])&(hi[jj]+d>lo[ii])).all(-1)
        pairs.update(zip(ii[ok].tolist(),jj[ok].tolist()))
    pairs=np.array(list(pairs))
    for k in range(0,len(pairs),25000):
        i,j=pairs[k:k+25000].T
        parallel=abs(dot(N[i],N[j]))>.9995
        i,j=i[parallel],j[parallel]
        a,b=T[i],T[j]
        sep=abs(dot(a-b[:,0,None,:],N[j,None,:])).max(1)
        sep=np.maximum(sep,abs(dot(b-a[:,0,None,:],N[i,None,:])).max(1))
        good=(sep<=d)
        for v,w,n in [(a,b,N[i]),(b,a,N[j])]:
            for r in range(3):
                axis=np.cross(n,v[:,r]-v[:,r-1])
                good&=(dot(w-v[:,r,None,:],axis[:,None,:]).max(1)>1e-6*nn(axis))
        yield from zip(i[good],j[good],dot(N[i[good]],N[j[good]]),sep[good])
def borders(T):
    p,ids=np.unique(T.reshape(-1,3),axis=0,return_inverse=True)
    tri=ids.reshape(-1,3)
    e=Counter((x,y) for a,b,c in tri.tolist() for x,y in [(a,b),(b,c),(c,a)])
    bad=[(p[a],p[b]) for (a,b),n in e.items() if n>1]
    print('duplicate directed edges',len(bad),'boundary',sum(1 for (a,b) in e if e[b,a]==0))
    return bad
if __name__=='__main__':
    t=tris('yard')
    bad=borders(t)
    with open('tmp/edges.txt','w') as f:
        for a,b in bad:print(*a,*b,file=f)
    o=list(overlaps(t))
    print('hits',len(o))
    with open('tmp/hits.txt','w') as f:
        for i,j,d,h in sorted(o):
            print('%d %d %.4f %.6f'%(i,j,d,h),t[i].mean(0).round(4),t[j].mean(0).round(4),file=f)
