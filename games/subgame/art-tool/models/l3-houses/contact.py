import numpy as np
from collections import Counter
def contacts(ob):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    o=ob.data
    v=[a.co.copy() for a in o.vertices]
    polygons=[tuple(f.vertices) for f in o.polygons]
    normals=[p.normal.copy() for p in o.polygons]
    tree=BVHTree.FromPolygons(v,polygons,all_triangles=True)
    intersect=[]
    def location(i):
        return sum((v[k] for k in polygons[i]),Vector())/3
    for i,j in tree.overlap(tree):
        if i>=j or set(polygons[i])&set(polygons[j]):continue
        a=location(i);b=location(j)
        intersect.append((i,j,round(normals[i].dot(normals[j]),3),tuple(round(u,2) for u in (a+b)*.5)))
    close=[];behind=[]
    for i,f in enumerate(polygons):
        p=location(i)
        hit,n,k,d=tree.ray_cast(p+normals[i]*.0001,normals[i],.25)
        if hit is not None and normals[i].dot(n)>.65:
            behind.append((i,k,round(d,4),tuple(round(u,3) for u in p)))
            if d<.02:close.append(behind[-1])
    print(ob.name,'contact',len(intersect),'of which aligned',sum(k[2]>.9 for k in intersect),'covered',len(behind),'close',len(close))
    with open('tmp/'+ob.name+'.contact','w') as fp:
        for tag,rows in [('close',close),('covered',behind),('cross',intersect)]:
            fp.write(tag+'\n'+'\n'.join(map(str,rows))+'\n')
