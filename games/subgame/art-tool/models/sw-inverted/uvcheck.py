import numpy as np
from collections import defaultdict
def coverage():
 d=np.load('tmp/unwrap.npz');F=d['F'];UV=d['UV'];G=d['G']
 ids={}
 cross=defaultdict(list)
 atlas=np.zeros((1024,1024),int)-1
 for idx,tri in enumerate(F):
    p=UV[idx]*1024-.5
    a,b,c=p
    lo=np.maximum(0,np.ceil(p.min(0)).astype(int));hi=np.minimum(1023,np.floor(p.max(0)).astype(int))
    y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
    if not len(x):continue
    M=np.array([a-c,b-c]).T
    w=np.linalg.inv(M)@(np.stack([x,y])-c[:,None])
    w=np.array([*w,1-w.sum(0)]).T
    good=(w>=-1.e-6).all(1)
    y,x=y[good],x[good]
    if (atlas[y,x]>=0).any():
        for j in np.unique(atlas[y,x][atlas[y,x]>=0]):
            # Shared UV edges can include the same pixel centre on both sides.
            if len(set(map(tuple,UV[idx]))&set(map(tuple,UV[j])))==2:continue
            cross[(str(G[idx]),str(G[j]))].append((idx,int(j),int((atlas[y,x]==j).sum())))
    atlas[y,x]=idx
 for k,v in cross.items():print(k,len(v),sum(a[2] for a in v),v[:3])
 assert not cross, 'interior overlap'
 print('Atlas fraction',(atlas>=0).mean())
 # contour pairs and minimum distance to a different UV chart
 E=defaultdict(list);neigh=[set() for _ in F]
 for i,u in enumerate(UV):
    for a,b in zip(u,np.roll(u,-1,axis=0)):E[tuple(sorted((tuple(a),tuple(b))))].append(i)
 for e,q in E.items():
    if len(q)==2:
        i,j=q;neigh[i].add(j);neigh[j].add(i)
 groups=np.full(len(F),-1);n=0
 for i in range(len(F)):
    if groups[i]>=0:continue
    todo=[i];groups[i]=n
    for j in todo:
        for t in neigh[j]:
            if groups[t]<0:
                groups[t]=n;todo.append(t)
    n+=1
 print(n,'islands')
 edges=np.array([e for e,q in E.items() if len(q)==1])
 idx=np.array([groups[q[0]] for q in E.values() if len(q)==1])
 a,b=edges.transpose(1,0,2)*1024
 x=b-a
 d=a[:,None]-a[None,:]
 t=np.clip((d*x[None]).sum(2)/(x**2).sum(1)[None],0,1)
 dd=np.linalg.norm(d-t[:,:,None]*x[None],axis=2)
 dd[idx[:,None]==idx[None,:]]=1e5
 print('margin',dd.min())
 assert dd.min()>=8
if __name__=='__main__':coverage()
