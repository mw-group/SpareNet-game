import mathutils
from mathutils.bvhtree import BVHTree
import numpy as np
def clashes(me,coords=None,debug=3):
    if coords is None: coords=[v.co[:] for v in me.vertices]
    fs=[p.vertices[:] for p in me.polygons]
    b=BVHTree.FromPolygons(coords,fs,all_triangles=True)
    pairs=[(i,j) for i,j in b.overlap(b) if i<j and not set(fs[i]).intersection(fs[j])]
    if pairs and debug:
        print('intersections',len(pairs))
        for a,b in pairs[::max(1,len(pairs)//debug)][:debug]:
            print([np.round(np.array([coords[k] for k in fs[i]])*np.array([475.47,-475.47,-475.47])+[0,0,924]).astype(int).tolist() for i in (a,b)])
    return len(pairs)
def inspect(me):
    from mathutils.kdtree import KDTree
    v=[p.co for p in me.vertices]
    ee=[e for e in me.edges if (v[e.vertices[0]]-v[e.vertices[1]]).length<.008]
    print('short edges',len(ee))
    key=lambda p: np.round(np.asarray(p)*[475.47,-475.47,-475.47]+[0,0,924],2).tolist()
    for e in ee[:10]:print([key(v[j]) for j in e.vertices])
    tree=KDTree(len(v))
    for i,x in enumerate(v):tree.insert(x,i)
    tree.balance()
    pairs=[(i,j,d) for i,x in enumerate(v) for _,j,d in tree.find_range(x,.004) if i<j]
    print('near vertices',len(pairs),[(key(v[i]),key(v[j])) for i,j,d in pairs[:10]])
    uv=np.array([(p.uv.x*1024,p.uv.y*1024) for p in me.uv_layers.active.data]).reshape(-1,3,2)
    mids=uv.mean(1,keepdims=True)
    inset=.9999*uv+.0001*mids
    uvb=BVHTree.FromPolygons([(*q,0) for q in inset.reshape(-1,2)],np.arange(3*len(uv)).reshape(-1,3).tolist(),all_triangles=True)
    print('UV candidates',len(uvb.overlap(uvb)))
    # use separating axis theorem in 2D
    p,q=uv.min(1),uv.max(1)
    count=0
    for i in range(len(uv)):
        ids=np.nonzero(np.logical_and(q[i]>p[:i],p[i]<q[:i]).all(1))[0]
        if len(ids)==0:continue
        a=uv[i];b=uv[ids]
        test=np.concatenate([np.broadcast_to(a,b.shape),b],1)
        lines=test[:,[1,2,0,4,5,3]]-test
        normals=lines[:,:,[1,0]]*[-1,1]
        x=a@normals.transpose(0,2,1)
        y=b@normals.transpose(0,2,1)
        ok=(np.minimum(x.max(1),y.max(1))-np.maximum(x.min(1),y.min(1))>.0001).all(1)
        if np.any(ok) and count<5:print('bad uv',a,b[ok])
        count+=np.sum(ok)
    print('UV overlaps',count)
    assert not pairs and not ee and count==0

def close_faces(me):
    """Check short non-local distances on the rest skin, ignoring joined edges."""
    v=[p.co for p in me.vertices]
    fs=[t.vertices[:] for t in me.polygons]
    b=BVHTree.FromPolygons(v,fs,all_triangles=True)
    near=[]
    for i,x in enumerate(v):
        for y,n,j,d in b.find_nearest_range(x,.004):
            if i in fs[j] or n.dot(me.vertices[i].normal)<.7:continue
            near.append((i,j,round(1000*d,2)))
    print('close faces',len(near),near[:12])
    for i,j,d in near[:5]:
        print([np.round(np.asarray(v[t])*[475.47,-475.47,-475.47]+[0,0,924],2).tolist() for t in (i,*fs[j])])
    assert not near
