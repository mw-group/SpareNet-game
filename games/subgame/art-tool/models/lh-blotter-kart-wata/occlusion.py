"""Low-frequency bounce shadows at mesh vertices, for an unlit material."""
import numpy as np
from mathutils.bvhtree import BVHTree
def sample(pts,faces,normals):
    tree=BVHTree.FromPolygons(pts.tolist(),faces.tolist(),all_triangles=True)
    n=224
    z=2*(np.arange(n)+.5)/n-1
    phase=np.arange(n)*2.39996323
    samples=np.stack([np.cos(phase)*np.sqrt(1-z*z),np.sin(phase)*np.sqrt(1-z*z),z],axis=1)
    vals=[]
    for p,normal in zip(pts,normals):
        dots=samples@normal
        origin=(p+.003*normal).tolist()
        shade=0
        for j in np.where(dots>0)[0]:
            t=tree.ray_cast(origin,samples[j].tolist(),.325)[3]
            if t is not None:shade+=dots[j]*(1-t/.325)**1.8
        vals.append(shade*4/n)
    V=np.array(vals)
    adjacent=[set() for _ in pts]
    for tri in faces:
        for k in tri:adjacent[k].update(tri)
    return V*.65+np.array([V[list(s)].mean() for s in adjacent])*.35
