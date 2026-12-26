from mathutils.bvhtree import BVHTree
from mathutils import Vector
import bpy,bmesh
from collections import Counter
import numpy as np
def hair_depth(m):
    h,w,_=m.bare_head.shape
    faces=[t for i in range(h-1) for j in range(w-1) for p in [i*w+j]
           for t in [(p,p+1,p+w),(p+w,p+w+1,p+1)]]
    bare=BVHTree.FromPolygons(m.bare_head.reshape(-1,3).tolist(),faces,all_triangles=True)
    ids=[f for f,tag in zip(m.F,m.tags) if tag.startswith(('occiput','temple'))]
    tri=np.array(m.V)[ids]
    sample=np.array([[a,b,8-a-b] for a in range(9) for b in range(9-a)])/8
    dist=max(bare.find_nearest(Vector(p))[3] for p in (sample@tri).reshape(-1,3))
    counts=Counter(tuple(sorted((f[j-1],f[j]))) for f in m.F for j in range(3))
    assert all(counts[tuple(sorted((f[j-1],f[j])))]==2 for f in ids for j in range(3))
    print('continuous hair, maximum depth in mm',round(dist*1000,3))
    assert dist<=.04
    return dist
def audit(skins):
    summary={'hair':hair_depth(skins[0])}
    for m in skins:
        mesh=m.mesh
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        tr=BVHTree.FromBMesh(bm)
        seen=set();islands=[];near=[]
        for v in bm.verts:
            if v not in seen:
                a=[v];seen.add(v)
                for p in a:
                    for e in p.link_edges:
                        q=e.other_vert(p)
                        if q not in seen:seen.add(q);a.append(q)
                islands.append(len(a))
            for p,n,i,d in tr.find_nearest_range(v.co,.006):
                f=bm.faces[i]
                if v in f.verts or n.dot(v.normal)<.63 or any(e.other_vert(v) in f.verts for e in v.link_edges):continue
                near.append((v.index,m.tags[i],round(d*1000,3)))
        print(mesh.name,'shells',islands,'tight',len(near),near[:16])
        summary[mesh.name]=(len(m.F),len(islands))
        bm.free()
        # overlaps in texture space, ignoring edge and corner contacts
        uv=np.array([[*loop.uv,0.] for loop in mesh.uv_layers.active.data]).reshape(-1,3,3)
        st=uv[:,:,:2]
        det=np.linalg.det(st[:,1:]-st[:,:1])
        print('chart area',sum(abs(det))*.5,'collapsed',np.where(abs(det)<1e-10))
        uv=uv*.9998+.0002*uv.mean(axis=1,keepdims=True)
        tr=BVHTree.FromPolygons(uv.reshape(-1,3).tolist(),np.arange(3*len(uv)).reshape(-1,3).tolist(),all_triangles=True)
        hits=[(i,j,m.tags[i],m.tags[j]) for i,j in tr.overlap(tr) if i<j]
        print('overlap',len(hits),hits[:10])
    return summary
