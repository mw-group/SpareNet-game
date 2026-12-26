from reader import GLB
from collections import defaultdict,Counter
import numpy as np
def groups(P,F):
    xyz,ix=np.unique(P,axis=0,return_inverse=True)
    tri=ix.reshape(-1)[F]
    edge=Counter()
    conn=defaultdict(set)
    for f in tri:
        for a,b in zip(f,np.roll(f,-1)):
            conn[a].add(b);conn[b].add(a)
            edge[min(a,b),max(a,b)]+=1
    group=[]
    while conn:
        q=[next(iter(conn))]
        seen=set(q)
        for p in q:
            for other in conn.pop(p):
                if other not in seen:q.append(other);seen.add(other)
        group.append(q)
    return xyz,group,edge,tri
def verify_mesh():
    a=GLB()
    xyz,groups3,edges,F=groups(a.P,a.F)
    print('shells',sorted(map(len,groups3)),'edges',len(edges),'faces',len(F))
    assert all(e==2 for e in edges.values())
    assert len(groups3)==5 and len(F)<=2400
    uv,g2,ed,uf=groups(a.UV.reshape(-1,2),np.arange(a.UV.size//2).reshape(-1,3))
    print('UV charts',len(g2))
    best=1e6
    for chart in g2:
        own=np.zeros(len(uv),bool);own[chart]=True
        outside=[[i,j] for (i,j),n in ed.items() if not own[i] and n==1]
        P,Q=uv[np.array(outside)].transpose(1,0,2)
        d=Q-P;w=uv[chart,None]-P
        fac=np.clip((w*d).sum(2)/(d*d).sum(1),0,1)
        best=min(best,np.linalg.norm(w-fac[:,:,None]*d,axis=2).min())
    print('Closest islands',best,'pixels')
    assert best>=8
    def overlap(q):
        # strict separating axis test on triangles, excluding zero area boundary touch
        x,y=q.min(1),q.max(1)
        i,j=np.triu_indices(len(q),1)
        keep=((x[i]<y[j])&(x[j]<y[i])).all(1)
        i,j=i[keep],j[keep]
        def sep(t,u):
            v=t-np.roll(t,1,axis=1)
            axes=v[:,:,::-1]*[1,-1]
            a=t@axes.transpose(0,2,1)
            b=u@axes.transpose(0,2,1)
            return ((a.max(1)<=b.min(1)+1e-7)|(b.max(1)<=a.min(1)+1e-7)).any(1)
        return (~(sep(q[i],q[j])|sep(q[j],q[i]))).sum()
    print('Overlapping UV faces',overlap(a.UV))
    pose=a.pose()
    print('height',np.ptp(pose[:,2]),'ground',pose[:,2].min())
    print('weight sum residual',np.abs(a.W.sum(1)-1).max())
    for j in [n for n in a.ids if n.startswith(('cut','edge'))]:
        ix=a.sk['joints'].index(a.ids[j])
        print(j,'farthest point from wrist',np.linalg.norm(pose[(a.J==ix).any(1)]-a.loc(j),axis=1).max())
if __name__=='__main__':verify_mesh()
