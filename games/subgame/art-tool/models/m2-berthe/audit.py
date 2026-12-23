import bpy, numpy as np,rig
from collections import Counter
from mathutils.bvhtree import BVHTree
def motion(body,arm,boxes):
    me=body.data
    tags=[list(boxes)[t.value] for t in me.attributes['cloth'].data]
    ids=np.array([p.vertices[:] for p in me.polygons])
    sets=list(map(set,ids))
    neighbors=[{v.index} for v in me.vertices]
    for e in me.edges:
        a,c=e.vertices
        neighbors[a].add(c);neighbors[c].add(a)
    vg=np.array([v.co[:] for v in me.vertices])*1000
    for name in [None,'idle','wave','talk']:
        worst=Counter();sample={}
        for frame in (range(1,int(bpy.data.actions[name].frame_range[1])+1) if name else [1]):
            rig.action(arm,name,frame)
            d=bpy.context.evaluated_depsgraph_get()
            m=body.evaluated_get(d).data
            b=BVHTree.FromObject(body,d)
            count=Counter()
            for i,j in b.overlap(b):
                if i>=j or sets[i]&sets[j]:continue
                k=tags[i],tags[j]
                count[k]+=1
                if k not in sample:sample[k]=(frame,ids[i].tolist(),ids[j].tolist(),vg[ids[i]].mean(0).astype(int).tolist())
            for v in m.vertices:
                for point,n,i,dist in b.find_nearest_range(v.co,.004):
                    if not neighbors[v.index].isdisjoint(sets[i]):continue
                    if n.dot(v.normal)>.65:
                        count["near"]+=1
                        if 'near' not in sample:sample['near']=frame,v.index,ids[i],tags[i],dist
            worst|=count
        print(name,'intersections',worst)
        assert not worst,sample
    rig.action(arm,None,1)
    edge=min(np.linalg.norm(vg[e.vertices[0]]-vg[e.vertices[1]]) for e in me.edges)
    print('minimum edge in mm',round(float(edge),3))
    assert edge>=10
    import packing
    uv,small,groups=packing.sets(body)
    bounds=[(uv[index].min(0),uv[index].max(0)) for segs in groups.values() for index in segs]
    margin=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('UV islands',len(bounds),'minimum gap',margin)
    assert margin>=8 and np.min(uv)>=4 and np.max(uv)<=1020
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    remaining=set(bm.verts)
    shells=[]
    while remaining:
        comp=[remaining.pop()]
        for p in comp:
            for e in p.link_edges:
                q=e.other_vert(p)
                if q in remaining:
                    remaining.remove(q)
                    comp.append(q)
        shells.append(len(comp))
    bm.free()
    assert len(shells)==2
    print('welded shell sizes',sorted(shells))
    return margin
def plan(obj,arm,boxes):
    from mathutils import Vector
    me=obj.data
    tags=[list(boxes)[t.value] for t in me.attributes['cloth'].data]
    ids=[p.vertices[:] for p in me.polygons if tags[p.index]=='coat']
    for name in [None,'idle','talk','wave']:
        rig.action(arm,name,1)
        d=bpy.context.evaluated_depsgraph_get()
        mesh=obj.evaluated_get(d).data
        p=[v.co[:] for v in mesh.vertices]
        tree=BVHTree.FromPolygons(p,ids,all_triangles=True)
        c=[]
        for i in range(len(p)-66,len(p)-2):
            l,n,j,dist=tree.find_nearest(Vector(p[i]))
            c.append(int(dist*1000*(1 if (Vector(p[i])-l).dot(n)>0 else -1)))
        print('roll',name,np.array(c).reshape(-1,8).min(1))
    rig.action(arm,None,1)
