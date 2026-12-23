# Read the shipped GLB independently, including its actual triangles,
# animation samplers and inverse bind matrices.
def inspect_export():
    b=Path('out/np-lady.glb').read_bytes()
    nbytes=struct.unpack_from('<I',b,12)[0]
    G=json.loads(b[20:20+nbytes])
    binstart=nbytes+28
    def buf(n):
        a=G['accessors'][n];v=G['bufferViews'][a['bufferView']]
        return np.frombuffer(b,dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],offset=binstart+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    assert len(G['meshes'])==len(G['skins'])==len(G['images'])==len(G['materials'])==1
    assert G['images'][0]['mimeType']=='image/jpeg' and G['meshes'][0]['name']=='body'
    img=G['bufferViews'][G['images'][0]['bufferView']]
    start=binstart+img.get('byteOffset',0)
    assert b[start:start+img['byteLength']]==(root/'tmp/silk.jpg').read_bytes()
    assert tuple(tex.size)==(1024,1024)
    assert {a['name'] for a in G['animations']}==set(durations)
    p=G['meshes'][0]['primitives'][0]
    assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    P,N,U,J,W=[buf(p['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
    assert np.max(abs(np.linalg.norm(N,axis=1)-1))<1.e-4 and np.max(abs(W.sum(1)-1))<1e-5
    I=buf(p['indices']).reshape(-1,3)
    # Merge the texture splits only for inspection.
    pts,idx,weld=np.unique(P,axis=0,return_index=True,return_inverse=True)
    weld=weld.ravel()
    tri=weld[I]
    edges=np.vstack([tri[:,[a,c]] for a,c in [(0,1),(1,2),(2,0)]])
    ed,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(counts==2) and len(tri)<=3500
    # island test by matched geometric AND uv edges
    def comps(f):
        ids=list(range(len(f)))
        def follow(x):
            while ids[x]!=x:x=ids[x]
            return x
        e={}
        for i,(a,c,d) in enumerate(f):
            for j,k in ((a,c),(c,d),(d,a)):
                z=tuple(sorted((j,k)))
                if z in e:ids[follow(i)]=follow(e[z])
                else:e[z]=i
        return np.array([follow(i) for i in range(len(f))])
    assert len(set(comps(tri)))==1
    uvconn=comps(I)
    islands=np.unique(uvconn)
    boxes=[]
    for i in islands:
        q=U[I[uvconn==i]].reshape(-1,2)*1024
        boxes.append([q.min(0),q.max(0)])
    print('GLB',len(tri),'triangles,',len(islands),'UV charts')
    mindist=1024
    for i,(a,c) in enumerate(boxes):
        for e,f in boxes[i+1:]:
            mindist=min(mindist,np.linalg.norm(np.maximum(0,np.maximum(a-f,e-c))))
    assert mindist>=8 and len(pts)==len(V)
    print('UV gap pixels',mindist,'welded',len(pts))
    short=np.linalg.norm(pts[ed[:,0]]-pts[ed[:,1]],axis=-1)
    uvtris=U[I];aa=uvtris[:,1]-uvtris[:,0];bb=uvtris[:,2]-uvtris[:,0]
    areas=aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0]
    assert np.all(abs(areas)>1.e-10)
    print('UV fraction',np.sum(abs(areas))/2,'edges below 4mm',sum(short<.004),'min',short.min())
    def original(j):
        r=pts[j];return int(np.argmin(np.sum((np.array(V)-np.array([r[0]/S,-r[2]/S,1008-r[1]/S]))**2,axis=1)))
    assert short.min()>=.008
    # Test close approaches to remote patches of the same skin.
    ring1=[{i} for i in range(len(pts))]
    for i,j in ed:
        ring1[i].add(j);ring1[j].add(i)
    ref=BVHTree.FromPolygons(pts.tolist(),tri.tolist(),all_triangles=True)
    near=[]
    for i,point in enumerate(pts):
        for _,normal,j,distance in ref.find_nearest_range(Vector(point),.004):
            if ring1[i].isdisjoint(tri[j]) and normal.dot(Vector(N[idx[i]]))>0:
                near.append((i,j,distance))
    print('close facing surfaces',len(near))
    assert not near
    js=G['skins'][0]['joints'];ib=buf(G['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    allnodes=G['nodes']
    names={a['name']:i for i,a in enumerate(allnodes)}
    parent={k:i for i,node in enumerate(allnodes) for k in node.get('children',[])}
    def triarea(pts):
        return np.linalg.norm(np.cross(pts[tri[:,1]]-pts[tri[:,0]],pts[tri[:,2]]-pts[tri[:,0]]),axis=1)
    restarea=triarea(pts)
    ids3=[tuple(map(int,q)) for q in tri]
    adjacent=[set(f) for f in ids3]
    for act in G['animations']:
        name=act['name'];n=durations[name]+1
        paths={}
        for ch in act['channels']:
            samp=act['samplers'][ch['sampler']]
            assert np.max(abs(buf(samp['input']).ravel()-np.arange(n)/30))<2.e-6
            paths[ch['target']['node'],ch['target']['path']]=buf(samp['output'])
        def track(i,k,default):
            if (i,k) in paths:return paths[i,k]
            return np.repeat([allnodes[i].get(k,default)],n,axis=0)
        poses={}
        def world(i):
            if i in poses:return poses[i]
            t=track(i,'translation',[0,0,0])
            q=track(i,'rotation',[0,0,0,1])
            scales=track(i,'scale',[1,1,1])
            m=np.repeat(np.eye(4)[None],n,axis=0)
            for j,(x,y,z,w) in enumerate(q):
                m[j,:3,:3]=np.array(Quaternion((w,x,y,z)).normalized().to_matrix())*scales[j]
            m[:,:3,3]=t
            poses[i]=world(parent[i])@m if i in parent else m
            return poses[i]
        matrices=np.stack([world(i) for i in js],axis=1)@ib
        if name=='walk':
            for s,index in [('.L',0),('.R',18)]:
                fk=world(names['foot'+s])[index:index+19,:3,3].copy()
                fk[:,2]+=.8*np.arange(19)/30
                slide=np.max(abs(fk-fk[0]))
                print('planted foot',s,'max drift',slide)
                assert slide<1e-5
        if name=='turn':
            r=matrices[-1,js.index(names['head'])]
            yaw=math.degrees(math.atan2(r[0,2],r[2,2]))
            print('yaw',yaw)
            assert abs(yaw+70)<.001
        dist=np.max(abs(matrices[-1]-matrices[0]))
        if name!='turn':assert dist<1.e-5
        ground=1;ratio=1;coll=0;worst=0
        for frame,pose in enumerate(matrices):
            posed=(pose[J]*W[:,:,None,None]).sum(1)
            points=np.einsum('jik,jk->ji',posed[:,:3,:3],P)+posed[:,:3,3]
            vert=points[idx]
            assert np.max(abs(points-vert[weld]))<1.e-5
            ground=min(ground,vert[:,1].min())
            tree=BVHTree.FromPolygons(vert.tolist(),ids3,all_triangles=True)
            errors=[(i,j) for i,j in tree.overlap(tree) if i<j and adjacent[i].isdisjoint(adjacent[j])]
            if errors and coll==0:print('first crossing',frame,errors[:3])
            coll+=len(errors)
            r=triarea(vert)/restarea
            if r.min()<ratio:
                ratio=r.min();worst=[original(j) for j in tri[r.argmin()]]
        assert coll==0 and ground>-.0001 and ratio>.4
        print(name,'crossings',coll,'min area ratio',round(ratio,3),worst,'min Z',round(ground,6))
inspect_export()
