"""Short-range sky and cavity pass, evaluated in the sculpt's coordinates."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from atlas import texels
import time
def scene(models):
    v=[];f=[]
    for m in models.values():
        f.extend(m.f+len(v));v.extend(m.v)
    return BVHTree.FromPolygons(v,f,all_triangles=True)
def ambient(models,reuse=False):
    fn='tmp/cavity.npy'
    if reuse:return np.load(fn)
    start=time.time()
    tree=scene(models)
    res=512
    out=np.ones((res,res))
    mask=np.zeros_like(out,dtype=bool)
    j=np.arange(104)
    y=2*(j+.5)/len(j)-1
    r=np.sqrt(1-y*y)
    phi=j*2.3999632297
    world=np.stack([np.cos(phi)*r,np.sin(phi)*r,y],axis=1)
    for name,m in models.items():
        i,y,x,b=texels(m.uv,res)
        norm=np.array([v.normal[:] for v in m.me.vertices])*[1,1,-1]
        face=np.array([p.normal[:] for p in m.me.polygons])*[1,1,-1]
        pos=np.einsum('ij,ijk->ik',b,m.v[m.f[i]])+face[i]*.34
        n=np.einsum('ij,ijk->ik',b,norm[m.f[i]])
        n/=np.maximum(.01,np.linalg.norm(n,axis=1,keepdims=True))
        v=[Vector(p) for p in pos]
        ao=np.zeros(len(i));den=np.zeros(len(i))
        for d in world:
            weight=np.maximum(0,n@d)*(.77-.43*d[2]-.24*d[1])
            den+=weight
            active=np.flatnonzero((weight>.01)&(np.einsum('ij,j->i',face[i],d)>0))
            vec=Vector(d)
            dist=np.fromiter((tree.ray_cast(v[a],vec,88.)[3] or 88. for a in active),float)
            ao[active]+=weight[active]*(1-dist/88)**1.22
        out[y,x]=ao/np.maximum(.001,den)
        mask[y,x]=True
    for _ in range(3):
        s=np.zeros_like(out); k=np.zeros_like(out)
        for d in [(1,0),(-1,0),(0,1),(0,-1)]:
            s+=np.roll(out*mask,d,(0,1));k+=np.roll(mask,d,(0,1))
        fill=(~mask)&(k>0)
        out[fill]=s[fill]/k[fill];mask|=fill
    # A tent kernel suppresses directional sampling bands near the lips.
    for axis in [1,0]:
        out=.58*out+.21*(np.roll(out,1,axis)+np.roll(out,-1,axis))
        out=np.repeat(out,2,axis=axis)
        out=.5*out+.25*(np.roll(out,1,axis)+np.roll(out,-1,axis))
    print('Cavity pass',round(time.time()-start,2),'s')
    np.save(fn,out)
    return out
