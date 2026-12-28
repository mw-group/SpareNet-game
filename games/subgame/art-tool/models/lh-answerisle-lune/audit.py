import numpy as np
import collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def spacing(vert,faces):
    poly=[t for k,t,uv in faces]
    tr=BVHTree.FromPolygons(vert.tolist(),poly,all_triangles=True)
    hit=collections.Counter()
    example=[]
    close=1.
    a=vert[np.array(poly)]
    n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    n/=np.linalg.norm(n,axis=1)[:,None]
    nb=collections.defaultdict(set)
    for i,t in enumerate(poly):
        for v in t:nb[v].add(i)
    for i,v in enumerate(vert):
        for p,normal,j,d in tr.find_nearest_range(Vector(v),.004):
            if j in nb[i]:continue
            if any(set(poly[k]) & set(poly[j]) for k in nb[i]):continue
            close=min(close,d)
            dot=max((n[k]@n[j]) for k in nb[i])
            if dot>.3:
                hit[faces[min(nb[i])][0],faces[j][0]]+=1
                example.append((i,j,d,dot))
    print('spacing',hit,example[:12],'closest',close)

def islands(faces,box):
    edges=collections.defaultdict(list)
    for j,(k,f,u) in enumerate(faces):
        for m in range(3):
            edges[(k,*sorted(((f[p],*np.round(u[p],6)) for p in [m-1,m])))].append(j)
    nb=[set() for i in faces]
    for i,v in edges.items():
        if len(v)==2:
            a,b=v
            nb[a].add(b);nb[b].add(a)
    seen=set();groups=collections.defaultdict(list)
    for i in range(len(faces)):
        if i in seen:continue
        q=[i];seen.add(i)
        for a in q:
            for b in nb[a]-seen:seen.add(b);q.append(b)
        groups[faces[i][0]].append(len(q))
    print('charts',len(groups),{k:v for k,v in groups.items() if len(v)>1})
    assert set(groups)==set(box) and all(len(v)==1 for v in groups.values())
    margin=1024
    for i,(x,y,X,Y) in box.items():
        for j,(l,b,r,t) in box.items():
            if i!=j:margin=min(margin,max(l-X,x-r,b-Y,y-t))
    print('minimum chart margin',margin)
    assert margin>=12
