import bpy
from collections import Counter
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import shape
def test(me):
    me.calc_loop_triangles()
    xyz=np.array([tuple(v.co) for v in me.vertices])*1000
    fv=np.array([t.vertices[:] for t in me.loop_triangles])
    tags=[shape.tags[t.polygon_index] for t in me.loop_triangles]
    p=xyz[fv]
    normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    areas=np.linalg.norm(normals,axis=1)
    lengths=np.linalg.norm(p-np.roll(p,axis=1,shift=1),axis=2)
    print('smallest facet',min(areas)/2,tags[np.argmin(areas)],'short edge',lengths.min(),tags[np.argmin(lengths.min(1))])
    print('tiny facets',Counter(np.asarray(tags)[areas<8]))
    tree=BVHTree.FromPolygons(xyz,fv,all_triangles=True)
    overlap=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(fv[i])&set(fv[j])]
    print('triangle intersections',len(overlap),Counter((tags[i],tags[j]) for i,j in overlap))
    assert not overlap
    face_tree=BVHTree.FromPolygons(xyz,[t for i,t in enumerate(fv) if tags[i].startswith(('hair','face','nose','ear','jaw'))],all_triangles=True)
    for part in ['bridge','templeL','templeR','rimL','rimR']:
        test_pts=[xyz[k] for i in range(len(tags)) if tags[i]==part for k in fv[i]]
        spacing=min(face_tree.find_nearest(v)[3] for v in test_pts)
        print('minimum vertex clearance in mm',part,round(spacing,2))
        assert spacing>4
    proximity=[]
    for i,t in enumerate(me.loop_triangles):
        q=p[i].mean(0)
        for hit,n,j,d in tree.find_nearest_range(q,4.0):
            if j>i and n.dot(t.normal)>.5 and not set(fv[i])&set(fv[j]):
                a=abs(t.normal.dot(hit-Vector(q)))/max(.0001,d)
                proximity.append((d,a,tags[i],tags[j],q))
    print('proximity',len(proximity),Counter((i,j) for d,a,i,j,q in proximity))
    print('near facing',[(round(d,1),round(a,2),i,j,np.round(q)) for d,a,i,j,q in proximity if a>.41][:18])
    import atlas
    rects=atlas.regions
    for i,(a,b,c,d) in rects.items():
        for j,(x,y,w,h) in rects.items():
            if i==j:continue
            gap=max(x-a-c,a-x-w,y-b-d,b-y-h)
            assert gap>=8,(gap,i,j)
    # edge-connected components of the final UV layout
    local=me.uv_layers.active.data
    parent={};uvs={}
    def root(k):
        while parent.get(k,k)!=k:k=parent[k]
        return k
    for i,t in enumerate(me.loop_triangles):
        key=[(v,local[u].uv[:]) for v,u in zip(t.vertices,t.loops)]
        for a,b in zip(key,key[1:]+key[:1]):
            e=tuple(sorted((a,b)))
            if e in uvs:parent[root(i)]=root(uvs[e])
            uvs[e]=i
    counts=Counter()
    for i,t in enumerate(me.loop_triangles):
        if root(i)==i:counts[tags[i]]+=1
    assert len(counts)==len(rects)==sum(counts.values())
    print('uv charts',sum(counts.values()),len(rects),'split',[(i,j) for i,j in counts.items() if j>1])
