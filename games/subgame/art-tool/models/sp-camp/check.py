from collections import Counter
for name,M in assets.items():
    print(name)
    parts=[]
    for k,p in enumerate(M.parts):
        mesh=bpy.data.meshes.new('audit')
        mesh.from_pydata(p.pos,[],p.fs)
        mesh.update()
        ps=[Vector(v) for v in p.pos]
        ts=[tuple(t.vertices) for t in mesh.loop_triangles]
        tree=BVHTree.FromPolygons(ps,ts,all_triangles=True)
        edges=[tuple(e.vertices) for e in mesh.edges]
        def low(e):return (ps[e[0]]-ps[e[1]]).length
        e=min(edges,key=low)
        if low(e)<.02:print(' small edge',p.key,e,low(e))
        selfx=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(ts[i]).intersection(ts[j])]
        if selfx:print(' SELF',p.key,selfx[:7])
        for k2,(q,other,ops,ots) in enumerate(parts):
            o=tree.overlap(other)
            ds=[]
            for j,coords in enumerate([ps,ops]):
                for pt in coords:
                    hit,norm,ind,d=(other,tree)[j].find_nearest(pt)
                    if hit:ds.append((d,-norm.dot(pt-hit)))
            coll=max([i[1] for i in ds])
            if len(o) or min(ds)[0]<.047: print('  ',p.key,k,'/',q.key,k2, len(o),'crossings | max inside %.4f min dist %.4f'%(coll,min(ds)[0]))
        parts.append((p,tree,ps,ts))
        bpy.data.meshes.remove(mesh)
M=assets['arch']
ar=bvh(M.parts[:1])
for z in [0,.1,.22,.4,.7,1.,1.25,1.5]:
    a,b=[ar.ray_cast((0,0,z),(j,0,0),3)[0] for j in [-1,1]]
    print('Arch aperture',z, b[0]-a[0])
print('Clearance',min(v[2] for v in M.parts[-1].pos))
for name,M in assets.items():
    def samples(p):
        me=bpy.data.meshes.new('sample');me.from_pydata(p.pos,[],p.fs);me.update()
        ts=[(tuple(t.vertices),t.normal.copy(),t.center.copy()) for t in me.loop_triangles]
        bpy.data.meshes.remove(me)
        return ts
    batches=[samples(p) for p in M.parts]
    trees=[bvh([p]) for p in M.parts]
    for i,p in enumerate(M.parts):
        for j,q in enumerate(M.parts):
            if i==j:continue
            close=hidden=0
            for ids,n,center in batches[i]:
                hit,norm,idx,dist=trees[j].find_nearest(center,.01)
                if hit is not None:
                    if norm.dot(n)>.65:close+=1;print('FACING',i,j,ids,center,n,hit,norm,dist)
                    if (center-hit).dot(norm)<0 and abs((center-hit).normalized().dot(norm))>.96:hidden+=1;print("COVER",i,j,center,ids,dist)
            if close or hidden:print('AUDIT',name,p.key,i,q.key,j,'like-facing',close,'centres sunk',hidden)
