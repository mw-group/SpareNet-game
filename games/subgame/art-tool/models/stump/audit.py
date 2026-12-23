import bpy,bmesh,rig,packing
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import form
def rest(objects):
    boxes=[]; counts=[]
    for o in objects:
        me=o.data
        uv,_,lookup=packing.sets(o)
        for t,sets in lookup.items():
            for seg in sets:
                box=uv[seg]
                boxes.append((box.min(0),box.max(0),list(form.rect)[t]))
        bm=bmesh.new();bm.from_mesh(me)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        print('minimum edge length',round(min(e.calc_length() for e in bm.edges),4))
        bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        pairs=[]
        for v in bm.verts:
            for p,n,i,d in tree.find_nearest_range(v.co,.00601):
                f=bm.faces[i]
                if v in f.verts:continue
                if n.dot(v.normal)>.65:pairs.append((d,v.index,i))
        print('6 mm clearance',len(pairs),pairs[:5])
        assert not pairs
        seen=set(); count=0
        for v in bm.verts:
            if v in seen:continue
            seen.add(v);q=[v];count+=1
            for x in q:
                for e in x.link_edges:
                    k=e.other_vert(x)
                    if k not in seen:seen.add(k);q.append(k)
        counts.append(count)
        bm.free()
    print('shells by object',counts)
    assert counts==[1,1]
    gaps=[(float(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0))),t,u) for i,(a,b,t) in enumerate(boxes) for c,d,u in boxes[:i]]
    print('UV islands',len(boxes),'closest chart bounds', sorted(gaps)[:8])
    assert min(gaps)[0]>=8
def motion(body,arm,door):
    # On reimport Blender splits vertices at UV borders. Exclude incident triangles by position.
    mesh=body.data
    polys=[p.vertices[:] for p in mesh.polygons]
    coord=np.array([v.co[:] for v in mesh.vertices])
    _,indices=np.unique(coord,axis=0,return_inverse=True)
    adjacent=[set(indices[list(p)]) for p in polys]
    edges=np.array([e.vertices[:] for e in mesh.edges])
    def length(x):return np.linalg.norm(x[edges[:,1]]-x[edges[:,0]],axis=1)
    size=length(coord)
    deps=bpy.context.evaluated_depsgraph_get()
    all_frames=0
    for act in bpy.data.actions:
        hits=0;low=1;high=1
        a,b=map(round,act.frame_range)
        for i in range(a,b+1):
            rig.action(arm,act.name,i)
            all_frames+=1
            x=np.empty_like(coord,'f')
            body.evaluated_get(deps).data.vertices.foreach_get('co',x.ravel())
            ratio=length(x)/size
            assert np.isfinite(ratio).all()
            low=min(low,ratio.min());high=max(high,ratio.max())
            tree=BVHTree.FromPolygons(x,polys,all_triangles=True)
            for j,k in tree.overlap(tree):
                if k>j and not adjacent[j]&adjacent[k]:hits+=1
            hits+=len(tree.overlap(BVHTree.FromObject(door,deps)))
        print(act.name,a,b,'edge ratios',round(low,3),round(high,3),'intersections',hits)
        assert hits==0
    print('Poses checked:',all_frames)
    rig.action(arm,None,1)
