import numpy as np
def inspect(F,uv,verbose=False):
    d={}
    for i,tri in enumerate(F):
        for a,b in zip(tri,tri[[1,2,0]]):
            d.setdefault(tuple(sorted((a,b))),[]).append(i)
    adj=[set() for f in F]
    for li in d.values():
        for i in li:adj[i].update(li)
    todo=set(range(len(F)));regions=[]
    while todo:
        ids=[todo.pop()]
        for j in ids:
            for k in adj[j]:
                if k in todo:
                    ids.append(k);todo.remove(k)
        A=uv[F[ids]].reshape(-1,2)*1024
        regions.append([A.min(0),A.max(0)])
        if verbose: print(len(ids),ids[:3],np.round(regions[-1],2).ravel())
    gap=min(np.linalg.norm(np.maximum(0,np.maximum(amin-bmax,bmin-amax))) for j,(amin,amax) in enumerate(regions) for bmin,bmax in regions[:j])
    print('UV charts',len(regions),'minimum gutter',gap)
    return len(regions),gap
if __name__=='__main__':
    from verify import *
    inspect(F,uv,True)
    A,B=np.unique(np.round(np.column_stack([uv,P]),6),axis=0,return_inverse=True)
    inspect(B.ravel()[F],A[:,:2])
