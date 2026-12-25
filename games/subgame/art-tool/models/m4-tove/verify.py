from mathutils.bvhtree import BVHTree
import numpy as np,bpy
from collections import Counter
import rig
def test(o,arm,layout,detail=False,allframes=False):
    t=list(layout)
    tags=[t[a.value] for a in o.data.attributes['cloth'].data]
    vert=[list(p.vertices) for p in o.data.polygons]
    fsets=[set(f) for f in vert]
    pairs=[(None,1)]+[(a.name,i) for a in bpy.data.actions for i in range(1,round(a.frame_range[1])+1,1 if allframes else 8)]
    deps=bpy.context.evaluated_depsgraph_get()
    count=Counter()
    for name,fr in pairs:
        rig.action(arm,name,fr)
        eo=o.evaluated_get(deps)
        pos=np.array([v.co[:] for v in eo.data.vertices])
        tree=BVHTree.FromPolygons(pos,vert,all_triangles=True)
        hits=Counter();ex={}
        for i,j in tree.overlap(tree):
            if i>=j or fsets[i]&fsets[j]:continue
            key=tuple(sorted((tags[i],tags[j])))
            hits[key]+=1
            ex.setdefault(key,set()).update([i,j])
        if not name or (fr in (1,9,25) and not allframes):print('intersections',name,fr,len(hits),hits)
        if detail and (not name or fr==9 and name=='wave'):
            for k,ii in ex.items():
                p=pos[list(set(v for i in ii for v in vert[i]))]*1000
                print(k,len(ii), np.round(p.min(0)).astype(int),np.round(p.max(0)).astype(int),sorted(ii)[:20])
        count.update(hits.keys())
    print('intersections by frame',count)
    assert not count
    rig.action(arm,None,1)

def atlas(obj,boxes):
    import packing
    uv,extra,groups=packing.sets(obj)
    assert not extra
    for k,(ix,) in groups.items():
        a,b,c=uv[ix].reshape(-1,3,2).transpose(1,0,2)
        ab=b-a
        ac=c-a
        area=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
        assert (area>0).all() or (area<0).all(), 'UV fold on '+list(boxes)[k]
    bounds=[(uv[ix].min(0),uv[ix].max(0)) for segs in groups.values() for ix in segs]
    gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('islands',len(bounds),'minimum UV gap',gap,'px')
    assert gap>=8
    ve=np.array([v.co[:] for v in obj.data.vertices])
    i,j=np.array([e.vertices[:] for e in obj.data.edges]).T
    dist=np.linalg.norm(ve[i]-ve[j],axis=-1)
    for ix in np.where(dist<.010)[0]:
        print('short edge',np.round(dist[ix]*1000,3),np.round(ve[[i[ix],j[ix]]]*1000,1).tolist())
    print('min edge', dist.min()*1000,'mm')
    assert dist.min()>.01

def record(o,arm):
    """Save skinned coordinates at every source frame, including loop endpoints."""
    deps=bpy.context.evaluated_depsgraph_get()
    frames={}
    for a in bpy.data.actions:
        for i in range(int(a.frame_range.x),int(a.frame_range.y)+1):
            rig.action(arm,a.name,i)
            eo=o.evaluated_get(deps)
            co=np.empty(len(eo.data.vertices)*3,'f')
            eo.data.vertices.foreach_get('co',co)
            frames[(a.name,i)]=co.reshape(-1,3)
    rig.action(arm,None,1)
    return np.array([v.co[:] for v in o.data.vertices]),frames

def compare(o,arm,rest,frames):
    from mathutils.kdtree import KDTree
    tree=KDTree(len(rest))
    for j,p in enumerate(rest):tree.insert(p,j)
    tree.balance()
    out,test=record(o,arm)
    ix=[tree.find(v)[1] for v in out]
    assert len(set(ix))==len(rest) and np.max(abs(out-rest[ix]))<1e-6
    assert frames.keys()==test.keys()
    worst=max(np.linalg.norm(test[k]-frames[k][ix],axis=1).max() for k in frames)
    print('Compared',len(test),'frames from reimported GLB. Worst vertex difference',worst,'m')
    assert worst<.00005
