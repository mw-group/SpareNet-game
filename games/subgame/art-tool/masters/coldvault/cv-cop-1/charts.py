def checkuv(obj):
    me=obj.data
    b=bmesh.new();b.from_mesh(me)
    b.faces.ensure_lookup_table()
    chart={};edges={};signs=[];uv=b.loops.layers.uv.active
    for f in b.faces:
        tri=[tuple(x[uv].uv) for x in f.loops]
        s=1 if (tri[1][0]-tri[0][0])*(tri[2][1]-tri[0][1])>(tri[1][1]-tri[0][1])*(tri[2][0]-tri[0][0]) else -1
        signs.append(s)
        for i in range(3):
            e=tuple(sorted((tri[i],tri[(i+1)%3])))
            edges.setdefault(e,[]).append(f.index)
    a={i:{i} for i in range(len(signs))}
    for k,adj in edges.items():
        if len(adj)>1:
            m=a[adj[0]];n=a[adj[1]]
            if m is n: continue
            if len(m)<len(n):m,n=n,m
            m.update(n)
            for f in n:a[f]=m
    islands={min(v):v for v in a.values()}
    print(len(islands),'uv islands')
    lines=[]
    for i,group in islands.items():
        st=np.array([list(l[uv].uv) for j in group for l in b.faces[j].loops])*1024
        st[:,1]=1024-st[:,1]
        sg=sum(signs[j] for j in group)
        lines.append('%s %s %4d flips %3d'%(str(np.round(st.min(0),1)),str(np.round(st.max(0),1)),len(group),(len(group)-abs(sg))//2))
    Path('tmp/islands'+str(len(me.polygons))+'.txt').write_text('\n'.join(lines))
    b.free()
checkuv(body)
checkuv(far)
def checkclear(obj):
    me=obj.data
    bm=bmesh.new(); bm.from_mesh(me)
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    faces=[];norm=[]; shells=[];rem=set(bm.verts)
    while rem:
        cur={rem.pop()};n=0
        while cur:
            v=cur.pop();n+=1
            for e in v.link_edges:
                t=e.other_vert(v)
                if t in rem:
                    rem.remove(t);cur.add(t)
        shells.append(n)
    for f in bm.faces:
        c=f.calc_center_median()
        n=f.normal
        if sum(v.normal.dot(n) for v in f.verts)<0:norm.append(str(list(map(lambda v:round(v,3),c))))
        for d in [-1,1]:
            pt,no,i,dist=tree.ray_cast(c+n*d*.00001,n*d,.00399)
            if pt is None or no.dot(n)<.55 or set(f.verts).intersection(bm.faces[i].verts):continue
            faces.append('%s %s %.2f %.4f'%(c,pt,no.dot(n),dist))
    print('Shell sizes',sorted(shells),'close',len(faces),'hard creases',len(norm))
    Path('tmp/distance'+str(len(me.polygons))+'.txt').write_text('\n'.join(faces+norm))
    bm.free()
checkclear(body)
checkclear(far)
