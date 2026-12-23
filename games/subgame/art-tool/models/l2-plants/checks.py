from mathutils.bvhtree import BVHTree
import numpy as np
def geometry(m):
    solid=BVHTree.FromPolygons(m.v.tolist(),m.f.tolist(),all_triangles=True)
    pairs=solid.overlap(solid)
    bad=[(i,j) for i,j in pairs if i<j and not set(m.f[i])&set(m.f[j])]
    if bad: print(m.name,'INTERSECTIONS',bad)
    edges={}
    angles=[]
    for i,(A,B,C) in enumerate(m.f):
        for a,b in ((A,B),(B,C),(C,A)):
            j=edges.get((b,a))
            if j is not None:
                angles.append((round(np.rad2deg(np.arccos(np.clip(m.fn[i]@m.fn[j],-1,1))),2),i,j))
            edges[a,b]=i
    shortest=min(np.linalg.norm(m.v[a]-m.v[b]) for a,b in edges)
    boundary=[(i,j) for i,j in edges if (j,i) not in edges]
    if m.name!='m2-cotton':
        assert all(m.v[[u,v],2].max()<0 for u,v in boundary)
        assert m.parts==1
    if m.name=='m2-bent-far':assert not boundary
    assert max(angles)[0]<160. and shortest>=.03 and not bad
    # For disjoint faces with similar normals, rule out near-contact
    # by checking vertex projections and the closest pair of edge points.
    i,j=np.triu_indices(len(m.f),1)
    facing=(m.fn[i]*m.fn[j]).sum(1)>.5
    adjacent=(m.f[i,:,None]==m.f[j,None,:]).any(axis=(1,2))
    test=facing&~adjacent
    a=m.v[m.f[i[test]]]
    b=m.v[m.f[j[test]]]
    def dot(x,y):return np.sum(x*y,axis=-1)
    def distances(p,q):
        E=np.roll(q,-1,1)-q
        rel=p[:,:,None]-q[:,None]
        n=np.cross(E[:,0],E[:,1])
        n/=np.linalg.norm(n,axis=-1)[:,None]
        inside=(dot(np.cross(E[:,None],rel),n[:,None,None])>=0).all(2)
        dist=np.abs(dot(rel[:,:,0],n[:,None]))
        face=np.where(inside,dist,10).min(initial=10)
        projection=dot(rel,E[:,None])/dot(E,E)[:,None]
        edge=np.linalg.norm(rel-E[:,None]*np.clip(projection,0,1)[:,:,:,None],axis=-1).min(initial=10)
        # Interior extrema along two nonparallel edge segments
        d=(np.roll(p,-1,1)-p)[:,:,None]
        e=E[:,None]
        N=np.cross(d,e)
        L=np.maximum(dot(N,N),1e-24)
        s=dot(np.cross(e,rel),N)/L
        t=dot(np.cross(d,rel),N)/L
        sep=np.abs(dot(rel,N))/np.sqrt(L)
        pair=np.where((s>0)&(s<1)&(t>0)&(t<1),sep,10).min(initial=10)
        return min(face,edge,pair)
    gap=min(distances(a,b),distances(b,a))
    print(m.name,'minimum edge %.3f m, clearance %.3f m'%(shortest,gap))
    assert gap>=.01

def atlas(triangles):
    # Connected UV charts across all six files. Verify their separation on
    # the actual coordinates written to glTF, including between models.
    owners={}
    labels=np.arange(len(triangles))
    for i,tri in enumerate(triangles):
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):
            edge=tuple(sorted((tuple(a),tuple(b))))
            if edge in owners:
                j=owners[edge]
                labels[labels==labels[i]]=labels[j]
            else: owners[edge]=i
    assert triangles.min()>=0 and triangles.max()<=512
    lo=triangles.min(1);hi=triangles.max(1)
    i,j=np.triu_indices(len(triangles),1)
    keep=((lo[i]<hi[j]+16)&(lo[j]<hi[i]+16)).all(1)
    i,j=i[keep],j[keep]
    a,b=triangles[i],triangles[j]
    edges=np.concatenate([a-np.roll(a,1,1),b-np.roll(b,1,1)],axis=1)
    perp=edges[:,:,::-1]*[1,-1]
    u=a@perp.transpose(0,2,1)
    v=b@perp.transpose(0,2,1)
    overlap=np.minimum(u.max(1)-v.min(1),v.max(1)-u.min(1)).min(1)>1.e-5
    assert not overlap.any(),('Overlapping UV triangles',i[overlap],j[overlap])
    separate=labels[i]!=labels[j]
    a,b=a[separate],b[separate]
    def dist(a,b):
        q=a[:,:,None,:]-b[:,None,:,:]
        d=(np.roll(b,1,1)-b)[:,None,:,:]
        t=(q*d).sum(-1)/(d*d).sum(-1)
        return np.linalg.norm(q-d*np.clip(t,0,1)[:,:,:,None],axis=-1).min()
    gap=min(dist(a,b),dist(b,a))
    assert gap>=8, gap
    print(len(np.unique(labels)),'UV islands with no overlaps, minimum separation',gap,'pixels')
    return float(gap)
