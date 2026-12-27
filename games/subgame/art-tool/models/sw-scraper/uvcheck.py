from playback import File
from collections import Counter
import numpy as np
def islands(faces):
 adj={}
 for a,b,c in faces:
    adj.setdefault(a,set()).update((b,c))
    adj.setdefault(b,set()).update((a,c))
    adj.setdefault(c,set()).update((a,b))
 remaining=set(adj)
 while remaining:
    x=remaining.pop()
    cluster=[x]
    for j in cluster:
        add=remaining & adj[j]
        remaining-=add;cluster.extend(add)
    yield cluster
def uv_check():
 g=File()
 edges=[];area=0
 for m in g.mesh.values():
    undup,indices=np.unique(m.p,axis=0,return_inverse=True)
    welded=indices.flatten()[m.f]
    c=sum(1 for j in islands(welded))
    assert c==1 and len(welded)==len(undup)*2-4
    print(m.name,c,'shell, maximum weights',np.count_nonzero(m.w,axis=1).max())
    a,b,d=m.uv.transpose(1,0,2)
    size=abs((b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0]))*.5
    area+=np.sum(size)
    assert np.min(size)>0
    vs,j=np.unique(np.round(m.uv.reshape(-1,2),4),axis=0,return_inverse=True)
    f=j.reshape(-1,3)
    counts=Counter(tuple(sorted((t[i-1],t[i]))) for t in f for i in range(3))
    assert max(counts.values())==2
    for chart in islands(f):
        edges.append(vs[np.asarray([(a,b) for (a,b),n in counts.items() if n==1 and a in chart])])
 best=1000
 for i,chart in enumerate(edges):
    points=chart.reshape(-1,2)
    for j,segments in enumerate(edges):
        if i==j:continue
        a,b=segments.transpose(1,0,2)
        d=b-a
        u=points[:,None]-a
        nearest=np.clip((d*u).sum(2)/(d*d).sum(1),0,1)
        gap=np.linalg.norm(u-nearest[:,:,None]*d,axis=2).min()
        best=min(best,gap)
 print(len(edges),'UV islands, closest borders',best,'px, coverage',area/1024**2)
 assert best>=8
if __name__=='__main__':uv_check()
