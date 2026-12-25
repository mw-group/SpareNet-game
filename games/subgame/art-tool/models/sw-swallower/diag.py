import numpy as np
from mathutils.bvhtree import BVHTree
from moves import *
from collections import Counter,defaultdict
def diagnose(ms,obs,geometry):
    geom=[geometry(m,o) for m,o in zip(ms,obs)]
    tests=[(name,t) for name in clips for t in range(0,clips[name],1)]+[(n,0) for n in ['raise','floor','level','lift','flight','spindle',.35,.4,.55,.7,.85,1.1,1.25]]
    totals=defaultdict(Counter);bounds=defaultdict(list)
    for name,time in tests:
        index=int(name in ['flight','spindle','float'])
        P,N,F,W,ids,lab,uv=geom[index]
        if type(name)==float:
            f=Pose();f.gut(scales=(name,)*3)
        else:f=sample(name,time) if name in ('walk','idle','float') else test_pose(name)
        pos=skin(P,W,f)
        tree=BVHTree.FromPolygons(pos.tolist(),F.tolist(),all_triangles=True)
        hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
        stats=Counter('-'.join(sorted([lab[a],lab[b]])) for a,b in hits)
        totals[name]+=stats
        bounds[name].append([pos[:,2].min(),pos[F[lab=='gut'],2].min()])
        if name in ('walk','idle','float'):
            if hits:print(name,time,len(hits),stats.most_common(6))
        if name in (.35,.4,.7,1.25,'floor','spindle','lift') or name in ('walk','idle','float') and time in (0,15,30,50):
            if hits:print('first',name,ids[F[hits[0][0]]],ids[F[hits[0][1]]])
            for typ in stats:
                ind=[(a,b) for a,b in hits if '-'.join(sorted([lab[a],lab[b]]))==typ]
                res=P[F[ind]].reshape(-1,3)
                print(typ,res.min(0).round(2),res.max(0).round(2))
    for n in totals:print(n,totals[n],np.min(bounds[n],0).round(4),np.max(bounds[n],0).round(4))
