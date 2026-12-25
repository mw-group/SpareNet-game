import bpy, numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
def contacts(obj,boxes,arm=None,full=False):
    import rig
    pol=[tuple(p.vertices) for p in obj.data.polygons]
    tags=[list(boxes)[t.value] for t in obj.data.attributes['cloth'].data]
    def examine(o):
        v=[v.co.copy() for v in o.data.vertices]
        tree=BVHTree.FromPolygons(v,pol,all_triangles=True)
        hits=Counter()
        for a,b in tree.overlap(tree):
            if b<=a or set(pol[a])&set(pol[b]):continue
            hits[tags[a],tags[b]]+=1
            if full and 'L' not in tags[a] and hits[tags[a],tags[b]]<4:
                print(a,b,tags[a],tags[b],[[np.round(np.array(v[i])*1000).astype(int).tolist() for i in pol[f]] for f in [a,b]])
        return hits
    rest=examine(obj);print('intersections',rest);assert not rest
    if arm:
        full=False
        deps=bpy.context.evaluated_depsgraph_get()
        for a in bpy.data.actions:
            hits=Counter()
            for i in range(1,round(a.frame_range[1])+1,1):
                rig.action(arm,a.name,i)
                hits|=examine(obj.evaluated_get(deps))
            print(a.name,hits);assert not hits
        rig.action(arm,None,1)
def stretch(obj,arm,boxes):
    import rig
    m=obj.data
    edges=np.array([e.vertices[:] for e in m.edges])
    v=np.array([v.co[:] for v in m.vertices])*1e3
    sizes=np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)
    d=bpy.context.evaluated_depsgraph_get()
    print('shortest edges',sizes.min(),np.sum(sizes<9.99))
    assert sizes.min()>=10
    for a in bpy.data.actions:
        rig.action(arm,a.name,8)
        p=np.array([v.co[:] for v in obj.evaluated_get(d).data.vertices])*1e3
        ratio=np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1)/sizes
        def wt(i):return {obj.vertex_groups[g.group].name:round(g.weight,2) for g in m.vertices[i].groups}
        for k in ratio.argsort()[:3]:
            e=edges[k]
            print(a.name,round(ratio[k],3),v[e].round().astype(int).tolist(),[wt(i) for i in e])
    rig.action(arm,None,1)
def margins(o):
    import packing
    uv,other,groups=packing.sets(o)
    charts=[a for g in groups.values() for a in g]
    bounds=[(uv[ix].min(0),uv[ix].max(0)) for ix in charts]
    sep=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print(len(charts),'charts',sep,'island gap')
    assert sep>=8

def edges_and_folds(o,boxes):
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert all(f.calc_area()>.000015 for f in bm.faces)
    lay=bm.faces.layers.int['cloth']
    folds=Counter()
    for e in bm.edges:
        a,b=e.link_faces
        if a.normal.dot(b.normal)<-.73:
            pair=(list(boxes)[a[lay]],list(boxes)[b[lay]])
            folds[pair]+=1
    print('tight turns',folds)
    print('volume',bm.calc_volume(signed=True))
    bm.free()

def triangles(o):
    m=o.data
    uv=np.array([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)*1024
    areas=np.linalg.det(uv[:,1:]-uv[:,0:1])*.5
    tags=np.array([c.value for c in m.attributes['cloth'].data])
    flips={k for k in set(tags) if len(set(np.sign(areas[tags==k])))>1}
    print('Flipped UVs',flips,'smallest UV triangle',np.min(abs(areas)))
    assert not flips
