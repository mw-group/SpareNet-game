from rig import *
from mathutils.bvhtree import BVHTree
from collections import Counter
def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def scan(pal,verbose=False):
    results=Counter()
    data=[]
    for m in models:
        p=deform(m,pal)
        tr=tree(p,m.f)
        for n,q,tn in data+[(m,p,tr)]:
            for i,j in tr.overlap(tn):
                if m is n and (i>=j or set(m.f[i])&set(n.f[j])):continue
                if m is line and n is coil and n.f[j].max() in range(454,460):continue
                tag=(m.tri[i].item(),n.tri[j].item())
                if verbose and (results[tag]<2 or verbose==2):
                    print(tag,*[(a.tolist(),b[a].mean(0).round().astype(int).tolist()) for a,b in [(m.f[i],p),(n.f[j],q)]])
                results[tag]+=1
        data.append((m,p,tr))
    if verbose: print('cross',sum(results.values()),results)
    return results

def contact():
    import motion
    tr=tree(deform(coil,motion.key(0)@ib),coil.f[(coil.f.min(1)>=304)&(coil.f.max(1)<460)])
    for side,d in [('R',Z),('L',unit(X+.2*Z))]:
        p=deform(body,motion.key(0)@ib)
        f=body.f[np.isin(body.tri,['hand'+side,'fingers'+side])]
        ids=np.unique(f)
        def crosses(q):
            return bool(tr.overlap(tree(p+q*d,f)))
        print('contact',side,crosses(0),min(tr.find_nearest(p[i])[3] for i in ids))
        a,b=-14,38
        assert crosses(a) and not crosses(b)
        for step in range(17):
            mid=(a+b)/2
            if crosses(mid):a=mid
            else:b=mid
        motion.touch[side]=(b+.24)*d
        print('seat',side,motion.touch[side])
