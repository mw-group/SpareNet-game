from loft import *
from mathutils.bvhtree import BVHTree
from collections import Counter
def inspect(o,debug=False):
    m=o.data
    t=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices for p in m.polygons],all_triangles=True)
    bad=Counter();seen=set();names=list(charts)
    tags=[names[l.value] for l in m.attributes['cloth'].data]
    for i,j in t.overlap(t):
        if i>=j or set(m.polygons[i].vertices)&set(m.polygons[j].vertices):continue
        k=(tags[i],tags[j])
        if debug and bad[k]<3:print(k,i,j,[np.round(m.polygons[id].center[:],3) for id in (i,j)])
        bad[k]+=1
    print("crossings",bad)
    assert not bad
    d=np.array([np.linalg.norm(m.vertices[e.vertices[0]].co-m.vertices[e.vertices[1]].co) for e in m.edges])
    print("short",np.sum(d<.01),round(d.min(),5))
    if debug:
        for i in np.where(d<.01)[0][:10]:
            print(i,d[i],np.round(m.vertices[m.edges[i].vertices[0]].co[:],3))
    assert d.min()>=.01

def poses(o,arm):
    from rig import action
    action(arm,None,1)
    m=o.data
    edges=np.array([e.vertices[:] for e in m.edges])
    v=np.array([v.co[:] for v in m.vertices])
    sizes=np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)
    deps=bpy.context.evaluated_depsgraph_get()
    names=list(charts);tags=[names[l.value] for l in m.attributes['cloth'].data]
    for a in bpy.data.actions:
        hit=Counter();peak=1;low=1
        frames=range(round(a.frame_range[0]),round(a.frame_range[1])+1)
        for i in frames:
            action(arm,a.name,i)
            eo=o.evaluated_get(deps)
            pts=np.empty(len(v)*3,'f')
            eo.data.vertices.foreach_get('co',pts)
            p=pts.reshape(-1,3)
            assert np.isfinite(p).all()
            ratio=np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1)/sizes
            if ratio.max()>peak:
                peak=ratio.max();k=ratio.argmax()
                position=v[edges[k]].mean(0)
            if ratio.min()<low:
                low=ratio.min()
                pos=v[edges[ratio.argmin()]].mean(0)
            t=BVHTree.FromObject(o,deps)
            contact={(tags[j],tags[k]) for j,k in t.overlap(t) if j<k and not set(m.polygons[j].vertices)&set(m.polygons[k].vertices)}
            for key in contact:hit[key]+=1
        print(a.name,len(frames),'frames, max',peak,position,'min',low,pos,'hit',hit)
        assert not hit
    action(arm,None,1)

def atlas(o):
    import packing
    uv,_,groups=packing.sets(o)
    bounds=[(uv[ix].min(0),uv[ix].max(0)) for parts in groups.values() for ix in parts]
    gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('UV islands',len(bounds),'min padding',gap)
    assert gap>=9 and len(bounds)==26

def angles(o):
    m=o.data
    edge={}
    worst=[]
    names=list(charts);tags=[names[l.value] for l in m.attributes['cloth'].data]
    for p in m.polygons:
        for k in p.edge_keys:
            if k in edge:
                q=edge[k]
                worst.append((round(p.normal.dot(q.normal),4),tags[q.index],tags[p.index],p.index,q.index,np.round(p.center[:],3).tolist()))
            edge[k]=p
    print('tight folds',sorted(worst)[:12])
