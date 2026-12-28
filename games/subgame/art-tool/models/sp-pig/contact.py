# Track triangle pairs by walking the local surface from the intersection curves.
import itertools
from collections import defaultdict, Counter
def neighbors():
    ring=[set() for _ in P]
    for idx,t in enumerate(tri):
        for i in t:ring[i].add(idx)
    return [list(s) for s in ring]
rings=neighbors()
nbr=[list(set(itertools.chain.from_iterable(tri[i] for i in r))-{v}) for v,r in enumerate(rings)]
tri_list=tri.tolist()
excl=[set(t) for t in tri_list]
tnear=[set(itertools.chain.from_iterable(rings[i] for i in t)) for t in tri_list]
def contacts(pos,refine=True):
    tree=BVHTree.FromPolygons(pos.tolist(),tri_list,all_triangles=True)
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and a not in tnear[b]]
    if not pairs:return [],[]
    p=list(map(Vector,pos.tolist()))
    # Seed local closest-point walks on both sides of the contact curve
    from mathutils.geometry import closest_point_on_tri as closest
    from mathutils.geometry import normal
    fs=[[p[i] for i in f] for f in tri_list]
    def inside(v):
        a=rings[v][0]
        origin=p[v].lerp(sum(fs[a],Vector())/3,.01)+normal(*fs[a])*.05
        dr=Vector((.77,-.29,.62)).normalized()
        crossings=0
        for k in range(18):
            hit,no,idx,dist=tree.ray_cast(origin,dr,2300)
            if hit==None:break
            crossings+=1 if no.dot(dr)>0 else -1
            origin=hit+dr*.008
        return crossings>=1
    queue={};cache={}
    for a,b in pairs:
        for i in tri_list[a]:queue.setdefault(i,b)
        for i in tri_list[b]:queue.setdefault(i,a)
    done=set()
    found=[]
    while queue:
        v,f=queue.popitem()
        done.add(v)
        if not inside(v):continue
        d=1e10;best=f
        for step in range(6):
            last=best
            for a in tnear[last]:
                if v in excl[a]:continue
                h=closest(p[v],*fs[a])
                r=(h-p[v]).length_squared
                if r<d:
                    best=a;d=r;point=h
            if best==last:break
        if d<.00001 or d>135**2 or any(j in excl[best] for j in nbr[v]):continue
        n=normal(*fs[best])
        if n.dot(point-p[v])<.1*sqrt(d):continue
        if not refine and best not in tnear[f] and d>65**2:continue
        if refine and d>12**2:
            for h,nn,fi,dist in tree.find_nearest_range(p[v],sqrt(d)):
                if dist<.001 or dist**2>=d:continue
                if v in excl[fi] or not excl[fi].isdisjoint(nbr[v]):continue
                if nn.dot(h-p[v])>=.4*dist:
                    point=h;d=dist**2;best=fi
        found.append((v,best,tuple(point-p[v]),sqrt(d)))
        for i in nbr[v]:
            if i not in done and i not in queue:queue[i]=best
    return pairs,found
