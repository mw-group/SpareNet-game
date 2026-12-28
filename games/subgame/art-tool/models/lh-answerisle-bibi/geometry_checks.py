from mathutils.bvhtree import BVHTree
import numpy as np
import bpy

def clearance(me):
    v=[t.co*1000 for t in me.vertices]
    f=[list(p.vertices) for p in me.polygons]
    b=BVHTree.FromPolygons(v,f,all_triangles=True)
    short=[]
    for i,p in enumerate(v):
        for q,n,j,d in b.find_nearest_range(p,4.0):
            if i not in f[j]:
                short.append((i,j,d,n.dot(me.vertices[i].normal)))
    print('Close point-triangle pairs',len(short))
    for i,j,d,k in short[:40]:
        print(i,j,round(d,2),round(k,2),tuple(round(x) for x in v[i]),[tuple(round(x) for x in v[l]) for l in f[j]])
    # segment vs segment in nearby faces
    lo=[];hi=[];pts=[]; normals=[]
    for edge in me.edges:
        i,j=edge.vertices
        a,c=v[i],v[j]
        lo.append([min(h,k) for h,k in zip(a,c)])
        hi.append([max(h,k) for h,k in zip(a,c)])
        pts.append((a[:],c[:]))
        normals.append((me.vertices[i].normal+me.vertices[j].normal).normalized()[:])
    lo,hi,pts,normals=map(np.array,[lo,hi,pts,normals])
    order=np.argsort(lo[:,2])
    lo,hi,pts,normals=lo[order],hi[order],pts[order],normals[order]
    l=np.searchsorted(lo[:,2],hi[:,2]+4)
    pp=[]
    for i in range(len(lo)):
        a=lo[i+1:l[i]];c=hi[i+1:l[i]]
        sel=(a[:,0]<hi[i,0]+4)&(a[:,1]<hi[i,1]+4)&(c[:,0]>lo[i,0]-4)&(c[:,1]>lo[i,1]-4)
        pp.extend((i,i+1+j) for j in np.where(sel)[0])
    i,j=np.array(pp).T
    a=pts[i,0];b=pts[i,1]-a;c=pts[j,0];d=pts[j,1]-c
    def dot(a,b):return (a*b).sum(axis=1)
    n=np.cross(b,d)
    m=np.maximum(1e-10,dot(n,n))
    t=dot(np.cross(c-a,d),n)/m
    h=dot(np.cross(c-a,b),n)/m
    dist=abs(dot(c-a,n))/np.sqrt(m)
    k=(dist<4)&(t>1e-5)&(h>1e-5)&(t<.99999)&(h<.99999)
    print('Near edge interiors',k.sum())
    for q in np.where(k)[0][:15]:print(order[i[q]],order[j[q]],round(dist[q],2),round(normals[i[q]]@normals[j[q]],2),a[q].round(),(a[q]+b[q]).round(),c[q].round(),(c[q]+d[q]).round())
    return len(short)+k.sum()
