"""Sweep all triangles of the closed castings at 30 fps with optional subframes, driven by the exported joints."""
from inspectmesh import *
from verify import Glb
mm=casting.model()
d,r=layout(mm)
labels=np.array([n for m in mm for n,f,u in m.faces])
joints=np.arange(len(labels))
def collisions(p,ids):
 a=p[d[2][ids]];lo=a.min(1);hi=a.max(1)
 # narrow down pairs by sorted sweep
 order=np.argsort(lo[:,2])
 a=a[order];lo=lo[order];hi=hi[order];ids=ids[order]
 m=np.searchsorted(lo[:,2],hi[:,2],side='right')
 ar=np.arange(len(m));lens=m-ar-1
 i=np.repeat(ar,lens)
 j=np.arange(len(i))-(np.cumsum(lens)-lens)[i]+i+1
 ok=np.all((hi[i,:2]>=lo[j,:2])&(hi[j,:2]>=lo[i,:2]),1)
 i=i[ok];j=j[ok];f=d[2][ids]
 ok=~np.any(f[i,:,None]==f[j,None,:],axis=(1,2))
 i=i[ok];j=j[ok]
 def check(i,j):
    tr=a[i];b=a[j]
    e=b[:,1]-b[:,0];g=b[:,2]-b[:,0]
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    flag=False
    for k in range(3):
        p=tr[:,k];delta=tr[:,k-1]-p
        h=np.cross(delta,g);den=dot(e,h)
        iz=np.where(abs(den)>1e-12,1/(den+1e-25),0)
        s=p-b[:,0];u=iz*dot(s,h)
        q=np.cross(s,e);v=iz*dot(delta,q);r=iz*dot(g,q)
        flag=flag|((u>=0)&(v>=0)&(u+v<=1)&(r>0)&(r<1))
    return flag
 hit=check(i,j)|check(j,i)
 return np.stack([ids[i[hit]],ids[j[hit]]],1)
if __name__=='__main__':
    import sys
    step=.5 if "--half" in sys.argv else 1.
    gl=Glb()
    margin(gl.data)
    export_pts=gl.data[0][:,:3]
    base=d[0][:,:3]
    # Rejoin glTF's attribute splits to recover face adjacency.
    # Index splits by geometric distance rather than rounding at half a decimal ulp.
    take=[]
    for q in base:
        ds=np.max(np.abs(export_pts-q),1)
        assert np.min(ds)<1e-6
        take.append(np.argmin(ds))
    for n in list(DUR)+['apart','raised','belly','reach','rest']:
        ct=Counter()
        if n in DUR:frames=[gl.points(n,t)[take] for t in np.arange(0,DUR[n]+.01,step)]
        elif n=='rest':frames=[export_pts[take]]
        else:frames=[skin(gl.data,stress(n,gl.data))[take]]
        for p in frames:
            for i,j in collisions(p,joints):
                ct[tuple(sorted((labels[i],labels[j])))]+=1
        print(n,len(frames),'poses, crossings',sum(ct.values()),dict(ct))
