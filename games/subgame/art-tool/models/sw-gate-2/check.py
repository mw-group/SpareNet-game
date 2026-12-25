import form as f,distant as d, scale, timber,freight
import numpy as np
def intersect(verts,tri):
    # Open segment vs face interiors.
    t=verts[tri]
    a,b,c=t.transpose(1,0,2)
    BA=b-a;CA=c-a
    n=np.cross(BA,CA)
    e=np.stack((tri,tri[:,[1,2,0]]),2).reshape((-1,2))
    i,j=np.unique(np.sort(e,axis=1),axis=0).T
    dist=np.einsum('ij,kj->ik',verts,n)-(n*a).sum(1)
    x,y=np.where(dist[i]*dist[j]<-1e-14)
    start=verts[i[x]]
    end=verts[j[x]]
    d=dist[i[x],y]/(dist[i[x],y]-dist[j[x],y])
    p=start+(end-start)*d[:,None]
    o=p-a[y]
    D=(n[y]**2).sum(1)
    u=(n[y]*np.cross(o,CA[y])).sum(1)/D
    v=(n[y]*np.cross(BA[y],o)).sum(1)/D
    valid=(u>1.e-6)&(v>1.e-6)&(u+v<.999999)&(d>1e-5)&(d<.99999)
    return list(zip(i[x][valid].tolist(),j[x][valid].tolist(),y[valid].tolist(),np.round(p[valid],3).tolist()))
if __name__=='__main__':
 for lod in [False,True]:
    for gen in (d.builders if lod else [timber.gallery,timber.hoist,scale.great,scale.little,freight.crates]):
        f.begin(gen.__name__,lod)
        gen()
        if lod:d.fit(gen);d.closed()
        tris=np.array(f.tris);verts=np.array(f.vertices)
        collisions=intersect(verts,tris)
        edges=f.Counter((a,b) for t in f.tris for a,b in f.cycle(t))
        bad=[(a,b) for (a,b),c in edges.items() if c>1]
        print('far' if lod else '',gen.__name__,f.counts()['triangles'],'intersections',len(collisions),'inconsistent edges',len(bad),bad[:3])
        if lod:
            for i,j,k,p in collisions:print(i,j,'through',f.tris[k],p)
        if len(bad):print(verts[list(bad[0])])
