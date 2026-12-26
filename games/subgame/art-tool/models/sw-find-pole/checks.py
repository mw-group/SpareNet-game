"""Checks in Blender metres and source pixels, run on decoded GLB accessors."""
import numpy as np

def check_spacing(uv):
    # Treat exact mirrored trim reuse as one sample area. Join painted
    # triangles by UV edge and test distances between distinct areas.
    groups=[{i} for i in range(len(uv))]
    pairs=np.isclose(uv[:,None,:,None,:],uv[None,:,None,:,:],rtol=0,atol=.00015).all(-1)
    for i,j in zip(*np.nonzero(np.triu(pairs.sum(axis=(2,3))>=2,1))):
        group=groups[i]|groups[j]
        for k in group:groups[k]=group
    def distance(a,b):
        side=np.roll(b,1,axis=1).reshape(-1,2)-b.reshape(-1,2)
        delta=a.reshape(-1,1,2)-b.reshape(-1,2)
        proj=(delta*side).sum(-1)/(side*side).sum(-1)
        return np.linalg.norm(delta-np.clip(proj,0,1)[:,:,None]*side,axis=-1).min()
    islands=[uv[sorted(g)] for i,g in enumerate(groups) if i==min(g)]
    gap=1e6
    for i,s in enumerate(islands):
        for t in islands[:i]:
            lo=np.maximum(s.min((0,1))-t.max((0,1)),t.min((0,1))-s.max((0,1)))
            if max(lo)>=gap:continue
            gap=min(gap,distance(s,t),distance(t,s))
    assert gap>=8, gap
    return gap

def check_contact(xyz,parts):
    # Sample the trough along its entire bearing length. In the low mesh
    # the top of the rest itself is the bearing surface.
    parts=np.asarray(parts)
    stone=xyz[parts=='stone']
    beam=xyz[parts=='shaft']
    rest_edges=np.vstack((stone[:,[0,1]],stone[:,[1,2]],stone[:,[2,0]]))
    ends=rest_edges[np.prod(rest_edges[:,:,1],axis=1)<0]
    high=ends[np.min(ends[:,:,2],axis=1)>.16]
    xmin,xmax=high[:,:,0].min(),high[:,:,0].max()
    assert xmax-xmin>.26
    def heights(tris,x):
        h=tris[:,0,:2]
        m=tris[:,1:,:2]-h[:,None,:]
        good=np.abs(np.linalg.det(m))>1e-9
        t=np.einsum('ij,ijk->ik',[x,0]-h[good],np.linalg.inv(m[good]))
        w=np.column_stack([1-t.sum(1),t])
        z=(w*tris[good,:,2]).sum(1)
        return z[w.min(1)>=-1e-6]
    errors=[min(heights(beam,x))-max(heights(stone,x)) for x in np.linspace(xmin,xmax,15)]
    assert max(abs(np.array(errors)))<1e-6,errors
    gap=xyz[parts=='poise',:,2].min()
    assert gap>.01
    return gap

def check_crossings(xyz):
    # Intersect all open edge segments against triangle interiors. Shared
    # points and tangencies within a micron of a bearing are permitted.
    a,b,c=xyz.transpose(1,0,2)
    u=b-a
    v=c-a
    n=np.cross(u,v)
    sizes=np.linalg.norm(n,axis=1)
    assert sizes.min()>1e-6
    n/=sizes[:,None]
    def dot(a,b):return (a*b).sum(-1)
    e0=xyz.reshape(-1,1,3)-a
    e1=np.roll(xyz,1,axis=1).reshape(-1,1,3)-a
    s0=dot(e0,n)
    s1=dot(e1,n)
    i,j=np.nonzero((np.minimum(s0,s1)<-1e-6)&(np.maximum(s0,s1)>1e-6))
    t=s0[i,j]/(s0[i,j]-s1[i,j])
    p=e0[i,j]+(e1[i,j]-e0[i,j])*t[:,None]
    x=dot(np.cross(p,v[j]),n[j])/sizes[j]
    y=dot(np.cross(u[j],p),n[j])/sizes[j]
    assert not np.any((x>1e-5)&(y>1e-5)&(x+y<.99999))
