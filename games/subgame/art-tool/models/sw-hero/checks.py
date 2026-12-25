def check():
    for m in models.values():
        me=m.obj.data
        bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        graph=defaultdict(set)
        for e in bm.edges:
            a,b=e.verts
            graph[a].add(b);graph[b].add(a)
        seen=set();shells=[]
        for a in bm.verts:
            if a in seen:continue
            seen.add(a);lst=[a]
            for b in lst:
                for c in graph[b]-seen:seen.add(c);lst.append(c)
            shells.append(len(lst))
        m.shells=shells
        hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not (set(m.f[a])&set(m.f[b]))]
        def tags(h):return Counter((m.group[a],m.group[b]) for a,b in h)
        near=[]
        for a in bm.verts:
            for co,no,i,d in tree.find_nearest_range(a.co,.006):
                if a in bm.faces[i].verts or no.dot(a.normal)<.65 or graph[a]&set(bm.faces[i].verts):continue
                near.append((a.index,m.group[i]))
        print(m.name,'shells',shells,'flipped',sum(e.is_manifold and not e.is_contiguous for e in bm.edges),'cross',len(hits),tags(hits),'tight',len(near),near[:8])
        if hits:
            for tag in tags(hits):
                print(tag, sorted(set(i for a,b in hits if (m.group[a],m.group[b])==tag for i in m.f[a]+m.f[b])))
        bm.free()
check()
def distances():
    m=models['body']
    for k,others in [('knot',['hood','mantle']),('ribbon1',['knot','mantle']),('ribbon-1',['knot','mantle']),('tie',['waist','skirt']),('stone1',['tie']),('stone-1',['tie']),('coil',['tie','waist']),('plate',['sleeveL','hood','mantle'])]:
        inds=sorted(set(i for f,l in zip(m.f,m.group) if l.startswith(k) for i in f))
        for other in others:
            tree=BVHTree.FromPolygons(m.p,[f for f,l in zip(m.f,m.group) if l.startswith(other)],all_triangles=True)
            r=sorted((tree.find_nearest(m.p[i])[3],i,tree.find_nearest(m.p[i])[0]) for i in inds)
            d,i,p=r[0]
            print(k,other,round(d,2),i,tuple(round(q) for q in m.p[i]),tuple(round(q) for q in p))
    for i in range(448,625):
        if abs(m.p[i][0])<50 and m.p[i][1]<0:print(i,m.p[i].round())
if 'check' in args:distances()
def joincheck():
    m=models['body']
    for name in ['hands','head','legs']:
        n=models[name];tree=BVHTree.FromPolygons(m.p,m.f,all_triangles=True)
        r=[]
        for i,p in enumerate(n.p):
            co,no,j,d=tree.find_nearest(p)
            if d<10:r.append((round(d,1),m.group[j],i))
        print('gap',name,len(r),sorted(r)[:15])
    p=np.array(models['head'].p)
    print('height',p.max(0))
if 'check' in args:joincheck()
