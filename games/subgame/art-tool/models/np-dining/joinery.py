from workshop import *
from mathutils.geometry import delaunay_2d_cdt
def puncture(outline,holes,uv,axes=(0,2)):
    # Constrained triangulation with the same boundary vertices as the sweeps.
    loops=[outline]+holes
    verts=[];edges=[];polys=[]
    for loop in loops:
        ids=list(range(len(verts),len(verts)+len(loop)))
        i,j=axes
        area=sum(v[i]*w[j]-v[j]*w[i] for v,w in zip(loop,loop[1:]+loop[:1]))
        polys.append(ids if area>0 else ids[::-1])
        verts.extend(loop)
    p=[Vector((v[axes[0]],v[axes[1]])) for v in verts]
    coords,edges,tris,sources,_,owners=delaunay_2d_cdt(p,[],polys,0,1e-6)
    for ids,parents in zip(tris,owners):
        if list(parents)==[0]:
            pts=[verts[sources[j][0]] for j in ids]
            uv(pts)
