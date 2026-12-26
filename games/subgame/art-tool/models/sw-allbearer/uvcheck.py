"""Test atlas overlap, packing and island separation on the indexed GLB."""
from verify import read
import numpy as np
def audit():
    g,acc,_=read()
    triangles=[]
    for ob in g['meshes']:
        p=ob['primitives'][0];f=acc(p['indices']).reshape(-1,3)
        u=acc(p['attributes']['TEXCOORD_0'])*1024
        triangles.append(u[f])
    tri=np.vstack(triangles).astype(float)
    mi=tri.min(1);ma=tri.max(1)
    area=abs(np.linalg.det(tri[:,1:]-tri[:,:1]))*.5
    print('UV area',round(area.sum()/1024**2*100,2),'%, minimum triangle',area.min().round(4))
    assert area.min()>0
    # Separating axis theorem with edge contact permitted.
    overlaps=0;par=np.arange(len(tri))
    def find(k):
        while par[k]!=k:k=par[k]
        return k
    close=[]
    for i in range(len(tri)):
        j=np.flatnonzero((mi[i,0]-11<ma[:,0])&(mi[i,1]-11<ma[:,1])&(ma[i,0]+11>mi[:,0])&(ma[i,1]+11>mi[:,1]))
        j=j[j>i]
        if not len(j):continue
        pair=tri[j]
        eq=((pair[:,:,None,:]==tri[i][None,None,:,:]).all(3)).any((1,2))
        for b in j[eq]:par[find(b)]=find(i)
        for b in j[~eq]:close.append((i,b))
        uv=np.stack((np.broadcast_to(tri[i],pair.shape),pair),1)
        e=(uv-np.roll(uv,1,2)).reshape(-1,6,2)
        n=e[:,:,[1,0]]*[1,-1]
        proj=np.einsum('nijk,nlk->nijl',uv,n)
        dist=proj.max(2).min(1)-proj.min(2).max(1)
        overlaps+=int((dist.min(1)>1e-7).sum())
    groups=np.array([find(i) for i in range(len(tri))])
    print('UV islands',len(np.unique(groups)),'overlaps',overlaps)
    assert overlaps==0
    i,j=np.array(close).T;mask=groups[i]!=groups[j]
    a=tri[i[mask]];b=tri[j[mask]]
    def distance(a,b):
        d=(np.roll(a,1,1)-a)[:,:,None,:];r=b[:,None,:,:]-a[:,:,None,:];u=np.clip((r*d).sum(-1)/(d*d).sum(-1),0,1)
        return np.linalg.norm(r-d*u[:,:,:,None],axis=3).min()
    gap=min(distance(a,b),distance(b,a));print('minimum gutter',gap,'pixels');assert gap>=8
if __name__=='__main__':audit()
