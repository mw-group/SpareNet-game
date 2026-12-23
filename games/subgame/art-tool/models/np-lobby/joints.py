"""Bridge contact loops into their host surfaces before rendering or exporting."""
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
import numpy as np
def pierce(m):
    for index,loops in sorted(m.cuts.items(),reverse=True):
        outer=m.faces.pop(index)
        uv=m.uv.pop(index)
        tile=m.tex.pop(index)
        ids=outer+sum(loops,[])
        origin=m.v[outer].mean(0)
        basis=np.linalg.svd(m.v[outer]-origin,full_matrices=False)[2][:2].T
        xy=(m.v[ids]-origin)@basis
        rows=[];k=0
        for face in [outer]+loops:
            rows.append(list(range(k,k+len(face))))
            k+=len(face)
        segments=[(i,j) for r in rows for i,j in zip(r,r[1:]+r[:1])]
        verts,edges,faces,vertids,_,faceids=delaunay_2d_cdt([Vector(v) for v in xy],segments,[],0,0.0000001,True)
        def inside(pt):
            x,y=pt
            return sum((a[1]>y)!=(b[1]>y) and x<a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a,b in xy[segments])%2
        xyz=np.column_stack([xy,np.ones(len(xy))])
        paint=xyz@np.linalg.lstsq(xyz[:len(outer)],np.array(uv),rcond=None)[0]
        paint[:len(outer)]=uv
        for f in faces:
            if inside(np.mean([verts[i] for i in f],axis=0)):
                assert all(len(vertids[i])==1 for i in f),(m.name,index)
                lst=[vertids[i][0] for i in f]
                m.faces.append([ids[i] for i in lst]);m.uv.append([np.clip(paint[i],0,1) for i in lst]);m.tex.append(tile)
