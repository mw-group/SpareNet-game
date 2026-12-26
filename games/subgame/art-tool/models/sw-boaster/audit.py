from mathutils.bvhtree import BVHTree
from mathutils import Vector
import bpy,bmesh
from collections import Counter
import numpy as np
def audit(skins):
    summary={}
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
