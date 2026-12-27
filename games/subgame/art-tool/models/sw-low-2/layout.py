"""Fit each painted patch to its physical proportions. Work in texels.
Never extrapolate outside the selected atlas window."""
import numpy as np
from collections import defaultdict

def fit(surface):
    pos=np.array(surface.v)
    F=surface.faces
    xyz=pos[[[i for i,u in f] for f in F]]
    uv=np.asarray([[u for i,u in f] for f in F])
    J=np.linalg.inv(uv[:,1:]-uv[:,:1])@(xyz[:,1:]-xyz[:,:1])
    def ratios(m):
        v=np.linalg.svd(m,compute_uv=False)
        return v[...,0]/v[...,1]
    # Neighbours that share their full UV edge must move as a patch
    # whenever the direction of the surface permits.
    patch=list(range(len(F)))
    edges={}
    for t,f in enumerate(F):
        for j in range(3):
            edge=tuple(sorted((v,*np.round(uv[t,k],4)) for k,v in [(j,f[j][0]),(j-1,f[j-1][0])]))
            if edge in edges:
                l,h=patch[t],patch[edges[edge]]
                patch=[h if q==l else q for q in patch]
            edges[edge]=t
    result=uv.copy()
    def attempt(ts):
        d=J[ts]
        if max(ratios(d))<1.496:return True
        mat=np.eye(2)
        # Balance the worst distortion first. Maintain the dominant paint direction.
        for count in range(18):
            m=np.linalg.inv(mat)@d
            ratio=ratios(m)
            if np.max(ratio)<1.495:break
            e=np.argmax(ratio)
            axes,sv,_=np.linalg.svd(m[e],full_matrices=False)
            mat=mat@axes@np.diag([1,1.37/ratio[e]])@axes.T
        else:return False
        old=uv[ts]
        def rect(a):
            low=a.min((0,1));high=a.max((0,1))
            return (high+low)*.5,high-low
        center,size=rect(old)
        new=(old-center)@mat
        mid,extent=rect(new)
        sc=min(size/extent)
        r=(new-mid)*sc+center
        result[ts]=r
        return True
    groups=defaultdict(list)
    for t,g in enumerate(patch):groups[g].append(t)
    def correct(ts):
        if not attempt(ts):
            k=len(ts)//2
            assert k
            correct(ts[:k])
            correct(ts[k:])
    for ts in groups.values():correct(ts)
    surface.faces=[[(i,tuple(result[a,b])) for b,(i,u) in enumerate(f)] for a,f in enumerate(F)]
    return surface
