import bpy, bmesh,numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import rig
def hits(o,ar,boxes,verbose=False):
    mesh=o.data
    polys=[list(f.vertices) for f in mesh.polygons]
    names=[list(boxes)[t.value] for t in mesh.attributes['cloth'].data]
    d=bpy.context.evaluated_depsgraph_get()
    for action in [None]+list(bpy.data.actions):
        counts=Counter();details={}
        for k in (range(1,int(action.frame_range[1])+1,1) if action else [1]):
            rig.action(ar,action.name if action else None,k)
            points=[v.co.copy() for v in o.evaluated_get(d).data.vertices]
            tree=BVHTree.FromPolygons(points,polys,all_triangles=True)
            for i,j in tree.overlap(tree):
                if i>=j or set(polys[i]).intersection(polys[j]):continue
                key=tuple(sorted([names[i],names[j]]))
                counts[key]+=1
                if key not in details:details[key]=(k,i,j,np.round(np.array([points[r] for r in polys[i]+polys[j]])*[1000,-1000,1000],1).tolist())
        print('overlap',action.name if action else 'REST',counts)
        if not action or verbose:
            for q,val in details.items():print('collision',q,val)
        assert not counts, "Intersecting triangles"
    rig.action(ar,None,1)
def detail(obj,boxes):
    m=obj.data
    v=np.array([v.co[:] for v in m.vertices])*1000
    e=np.array([e.vertices[:] for e in m.edges])
    d=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
    print('Shortest mesh edge in mm',d.min())
    assert d.min()>=10 and len(m.polygons)<=3500
