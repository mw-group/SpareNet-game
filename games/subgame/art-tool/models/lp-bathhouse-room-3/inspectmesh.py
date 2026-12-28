import bpy
from mathutils.bvhtree import BVHTree
import collections
def review(M,model):
    from mathutils import Vector
    vs=[v.co for v in M.vertices]
    M.calc_loop_triangles()
    fs=[tuple(t.vertices) for t in M.loop_triangles]
    E=collections.defaultdict(list)
    for i,f in enumerate(fs):
        for j,v in enumerate(f):
            w=f[(j+1)%3]
            E[tuple(sorted([v,w]))].append((i,v<w))
    bad=[(e,u) for e,u in E.items() if len(u)>2 or (len(u)==2 and u[0][1]==u[1][1])]
    small=[e for e in E if (vs[e[0]]-vs[e[1]]).length<.00995]
    openE=[e for e in E if len(E[e])==1]
    ks=[next(k for k,(x,y,w,h) in model.panels.items() if x-1<=t[0][0]*2048<=x+w and y-1<=(1-t[0][1])*2048<=y+h) for t in model.coords]
    triK=[ks[t.polygon_index] for t in M.loop_triangles]
    tree=BVHTree.FromPolygons(vs,fs,all_triangles=True)
    inter=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(fs[a])&set(fs[b])]
    group=lambda L:collections.Counter(tuple(sorted((triK[a],triK[b]))) for a,b in L)
    print('winding',len(bad),group([(u[0][0],u[1][0]) for e,u in bad]))
    print('open edges',len(openE),collections.Counter(triK[E[e][0][0]] for e in openE))
    print('short edges',len(small),collections.Counter(triK[E[e][0][0]] for e in small))
    print('intersections',len(inter),group(inter))
    with open('tmp/issues','w') as log:
        for name,edges in [('small',small),('winding',[e for e,u in bad]),('open',openE)]:
            for e in edges:
                print(name,triK[E[e][0][0]],*[tuple(round(x,5) for x in vs[i]) for i in e],file=log)
        for a,b in inter:
            print('overlap',triK[a],triK[b],*[tuple(round(x,4) for x in vs[i]) for i in fs[a]+fs[b]],file=log)
    from mathutils.geometry import closest_point_on_tri,intersect_line_line
    bv=BVHTree.FromPolygons(vs,fs,all_triangles=True,epsilon=.005)
    tris=M.loop_triangles
    def d2(a,b,c,d):
        sol=intersect_line_line(a,b,c,d)
        if sol is None:return 1.0
        p,q=sol
        if (p-a).dot(p-b)<=0 and (q-c).dot(q-d)<=0:
            return (p-q).length_squared
        return 1.0
    close=[]
    for i,j in bv.overlap(bv):
        if i>=j or set(fs[i]) & set(fs[j]) or tris[i].normal.dot(tris[j].normal)<.9:continue
        a=[vs[q] for q in fs[i]]
        b=[vs[q] for q in fs[j]]
        if abs((a[0]-b[0]).dot(tris[i].normal))>.49:continue
        if any(min(p[t] for p in a)-max(p[t] for p in b)>.005 or min(p[t] for p in b)-max(p[t] for p in a)>.005 for t in range(3)):continue
        dist=min(min((p-closest_point_on_tri(p,*y)).length_squared for p in x) for x,y in [(a,b),(b,a)])
        if dist>.000025:dist=min(d2(a[g-1],a[g],b[h-1],b[h]) for g in range(3) for h in range(3))
        if dist<.000025:close.append((i,j))
    print('like-facing pairs (5mm)',len(close),group(close))
    with open('tmp/issues','a') as log:
        for a,b in close:
            print('close',triK[a],triK[b],*[tuple(round(x,4) for x in vs[i]) for i in fs[a]+fs[b]],file=log)
