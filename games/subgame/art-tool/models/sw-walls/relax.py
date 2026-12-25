"""Area equalization within each trim. Maintain UV continuity and matched borders."""
import numpy as np
from pigment import RECT

def fit(m):
    field=m.uv_layers.active.data
    tex=np.array([(v.uv.x,1-v.uv.y) for v in field])*1024
    pts=np.column_stack(([l.vertex_index for l in m.loops],tex))
    a,lookup=np.unique(pts,axis=0,return_inverse=True)
    lookup=lookup.ravel()
    q=a[:,1:].copy()
    low=np.zeros_like(q)
    high=np.zeros_like(q)
    for i,j,w,h in RECT.values():
        sel=(q[:,0]>=i)&(q[:,0]<=i+w)&(q[:,1]>=j)&(q[:,1]<=j+h)
        low[sel]=[i+.5,j+.5]
        high[sel]=[i+w-.5,j+h-.5]
    assert np.all(high>0)
    movable=(q>low+.02)&(q<high-.02)
    tri=lookup[np.array([t.loops for t in m.loop_triangles])]
    areas=np.array([t.area for t in m.loop_triangles])*2
    def det(p):
        s=p[:,1:]-p[:,:1]
        return s[:,0,0]*s[:,1,1]-s[:,0,1]*s[:,1,0]
    signs=np.sign(det(q[tri]))
    for _ in range(400):
        p=q[tri]
        err=areas*101**2-signs*det(p)
        ids=np.flatnonzero(err>.001)
        if not len(ids):break
        # Local projection back into the feasible area half-space.
        grad=(p[ids][:,[1,2,0]]-p[ids][:,[2,0,1]])[:,:,::-1]*[1,-1]
        grad*=movable[tri[ids]]*signs[ids,None,None]
        adj=err[ids]/np.maximum(.01,(grad**2).sum(axis=(1,2)))
        np.add.at(q,tri[ids],grad*adj[:,None,None]*.49)
        q=np.maximum(low,np.minimum(high,q))
    for loop,p in zip(field,q[lookup]):
        loop.uv=(p[0]/1024,1-p[1]/1024)
