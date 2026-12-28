# Mesh checks on the actual GLB triangle soup using Blender's spatial index
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.geometry import closest_point_on_tri
from dims import load
def dd(a,b,c,d):
    u=b-a;v=d-c;w=a-c
    A=u.dot(u);B=u.dot(v);C=v.dot(v);D=u.dot(w);E=v.dot(w)
    k=A*C-B*B
    def sat(t):return min(1,max(0,t))
    s=sat((B*E-C*D)/k) if k>1e-20 else 0
    t=sat((B*s+E)/C)
    s=sat((B*t-D)/A)
    return (w+s*u-t*v).length
def measure(name):
    g,a,b=load('out/'+name+'.glb')
    T=np.vstack([a(p['attributes']['POSITION'])[a(p['indices']).reshape(-1,3)] for m in g['meshes'] for p in m['primitives']])
    v,f=np.unique(T.reshape(-1,3),axis=0,return_inverse=True)
    f=f.reshape(-1,3)
    def pairs(d):
        b=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True,epsilon=d)
        return [(i,j) for i,j in b.overlap(b) if i<j and not np.isin(f[i],f[j]).any()]
    hits=pairs(0)
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    N/=np.linalg.norm(N,axis=1,keepdims=True)
    close=[]
    lo,hi=T.min(1),T.max(1)
    def near():
        for i in range(len(T)):
            q=np.where(np.all(lo[i+1:]<=hi[i]+.005,axis=1)&np.all(hi[i+1:]>=lo[i]-.005,axis=1))[0]+i+1
            for j in q:
                if set(f[i]).isdisjoint(f[j]):yield i,j
    for i,j in near():
        if np.dot(N[i],N[j])<.75:continue
        p=[Vector(x) for x in T[i]];q=[Vector(x) for x in T[j]]
        h=min([(closest_point_on_tri(x,*q)-x).length for x in p]+[(closest_point_on_tri(x,*p)-x).length for x in q]+[dd(p[r-1],p[r],q[s-1],q[s]) for r in range(3) for s in range(3)])
        if h<.005:close.append((i,j,h))
    print('qa',name,'intersections',len(hits),hits[:3],'proximity',len(close),close[:3])
    for i,j in hits[:1]+[(p[0],p[1]) for p in close[:1]]:print(T[i].round(4),T[j].round(4))
    return hits,close
