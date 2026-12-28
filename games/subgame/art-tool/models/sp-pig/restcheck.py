from mathutils.geometry import closest_point_on_tri
tree=BVHTree.FromPolygons(P.tolist(),F,all_triangles=True)
eq=[]
for a,b in tree.overlap(tree):
    if a<b and not set(F[a])&set(F[b]):print("cross",F[a],F[b],P[F[a]].round().astype(int).tolist(),P[F[b]].round().astype(int).tolist())
around=[set() for i in P]
for i,f in enumerate(F):
    for v in f:around[v].update(f)
for v,p in enumerate(P):
    for pt,no,idx,dist in tree.find_nearest_range(Vector(p),6):
        if len(around[v].intersection(F[idx])):continue
        if Vector(N[v]).dot(no)>.65:eq.append((v,idx,round(dist,3)))
print('rest check',len(eq),eq[:16])
for v,idx,d in eq[:6]:print(P[v],P[F[idx]].mean(0))
print('height range',P.min(0),P.max(0))
