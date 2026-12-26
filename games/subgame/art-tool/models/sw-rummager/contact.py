from motion import *
from mathutils.bvhtree import BVHTree
def tests(m):
    a,b=m[0:2]
    for name,T in lengths.items():
        sub=Counter();other=Counter();errors=[]
        for t in np.arange(0,T,1):
            f=seat_load(moves[name](t),m)
            p=f.skin(a);u=f.skin(b)
            tree=BVHTree.FromPolygons(p.tolist(),a.f.tolist(),all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(a.f[i])&set(a.f[j])]
            if (name,t) in [('idle',44),('rummage',5),('rummage',39),('rummage',36),('rummage',42),('walk',1),('walk',8)]:
                print(name,t,[(a.f[i].tolist(),a.f[j].tolist()) for i,j in hits[::max(1,len(hits)//10)][:10]])
            masks=Counter(tuple(sorted([str(a.tag[i]),str(a.tag[j])])) for i,j in hits);sub.update(masks)
            overlaps=tree.overlap(BVHTree.FromPolygons(u.tolist(),b.f.tolist(),all_triangles=True))
            other.update([str(a.tag[i]) for i,j in overlaps])
            errors.append((len(hits),len(overlaps),t,p[:,2].min()))
        print(name,'crossings per frame',np.mean(errors,axis=0),'worst',max(errors),'floor',min(e[-1] for e in errors),sub.most_common(10),other.most_common())
