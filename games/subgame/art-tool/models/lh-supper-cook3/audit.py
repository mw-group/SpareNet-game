def audit():
    mesh.calc_loop_triangles()
    tri=np.array([list(t.vertices) for t in mesh.loop_triangles])
    kinds=[parts[t.polygon_index] for t in mesh.loop_triangles]
    def surface(q):
        a,b,c=np.array(q)[tri].transpose((1,0,2))
        return np.linalg.norm(np.cross(a-c,b-c),axis=-1)
    ref=surface(V)
    print('shortest edges and triangles',min((p-V[q]).length for i,p in enumerate(V) for q in adj[i]),min(ref))
    print('shortest',[(tuple(round(r) for r in p),tuple(round(r) for r in V[q])) for i,p in enumerate(V) for q in adj[i] if (p-V[q]).length<6 and q>i][:12])
    B=BVHTree.FromPolygons(V,tri,all_triangles=True)
    extremes=[]
    for a in bpy.data.actions:
        ctr=Counter();cnt=0;minimum=1;location='';worst=0;idx=-1
        for t in np.linspace(0,1,round(a.frame_range[1]*1.6)+1):
            q=pose(a.name,t)
            b=BVHTree.FromPolygons(q,tri,all_triangles=True)
            hits=[(kinds[i],kinds[j]) for i,j in b.overlap(b) if i<j and set(tri[i]).isdisjoint(tri[j])]
            if hits and cnt==0 and a.name!='glad':
                for i,j in b.overlap(b):
                    if i<j and set(tri[i]).isdisjoint(tri[j]):
                        print('cross',tri[i],tri[j])
                        for k in set(tri[i])|set(tri[j]):print(k,'(%d %d %d)'%tuple(V[k]),'(%d %d %d)'%tuple(q[k]),W[k])
            if hits:cnt+=1
            if len(hits)>worst:worst=len(hits);idx=t
            ctr.update(hits)
            r=surface(q)/ref
            if r.min()<minimum:
                minimum=r.min();location=[kinds[r.argmin()],round(t,3),tri[r.argmin()].tolist()]
        print(a.name,cnt,worst,idx,ctr,round(minimum,3),location)
    pose('',0)
audit()
