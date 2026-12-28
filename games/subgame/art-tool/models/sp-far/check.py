def check(s):
    from collections import defaultdict
    from mathutils.bvhtree import BVHTree
    edges=defaultdict(list)
    assert len(s.f)<= (700 if s.name=='hamlet' else 500)
    for fi,tri in enumerate(s.f):
        for i,a in enumerate(tri):
            b=tri[(i+1)%3]
            edges[tuple(sorted((a,b)))].append((a,b))
    border=[]
    for key,value in edges.items():
        if len(value)==1:border.append(key)
        elif len(value)>2 or value[0][0]==value[1][0]:raise AssertionError(('BAD edge',value))
    v=np.array(s.v)
    print('boundaries:',len(border),'elevated:',sum(1 for a,b in border if max(v[a,2],v[b,2])>-.099))
    print('min/max:',v.min(axis=0),v.max(axis=0))
    lengths={key:np.linalg.norm(v[key[0]]-v[key[1]]) for key in edges}
    print('min edge',min(lengths.values()),[(k,round(t,3)) for k,t in lengths.items() if t<.20])
    assert min(lengths.values())>=.2
    uv=np.array(s.uv).reshape(-1,3,2)*1024
    du=uv[:,1]-uv[:,0];dv=uv[:,2]-uv[:,0]
    area=du[:,0]*dv[:,1]-du[:,1]*dv[:,0]
    print('min uv',min(abs(area)),'uv area',sum(abs(area))/2048/1024)
    bvh=BVHTree.FromPolygons(v.tolist(),s.f,all_triangles=True,epsilon=.005)
    crossings=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(s.f[i])&set(s.f[j])]
    print('crossings',len(crossings),[(s.f[i],s.f[j]) for i,j in crossings])
    assert not crossings and min(abs(area))>1
    if s.name!='hamlet':
        end=[Vector(p) for p in v if abs(p[0]-p[1])<1e-4]
        start=[Vector(p) for p in v if abs(p[0]+p[1])<1e-4]
        rot=Matrix.Rotation(pi/2,3,'Z')
        errors=[min((rot@q-p).length for p in start) for q in end]
        assert len(errors)==7 and max(errors)<.00002
        print('Maximum join distance',max(errors),'m')
