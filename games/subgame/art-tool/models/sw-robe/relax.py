# Smooth skin weighting, rejecting changes that cause leg penetrations in the six motions
# (offline fitting pass, not needed to rebuild).
def relax():
    m=models['body']
    palette=[]
    for k,(ts,M) in clips.items():
        if k=='idle':continue
        for t in ts[::(6 if k=='ready' else 1)]:
            palette.append((k,t,coords(k,t)))
    D=np.array([[ds[k] for k in allbones] for _,_,ds in palette])
    D[:,:,:3,:3]=GL.T@D[:,:,:3,:3]@GL
    D[:,:,:3,3]=D[:,:,:3,3]@GL*1000
    D=D[:,:,:3]
    trees=[]
    for _,_,ds in palette:
        trees.append([BVHTree.FromPolygons(deformed(n,ds).tolist(),n.f,all_triangles=True) for n in (models['legs'],old['legs'])])
    p0=np.array(m.p)
    p=p0.copy()
    w0=np.array([[q.get(b,0) for b in allbones] for q in m.w])
    w=w0.copy()
    def transform(p,w):return np.einsum('tbnk,vbk->tvn',D,w[:,:,None]*np.c_[p,np.ones(len(p))][:,None,:],optimize=True)
    P=transform(p,w)
    inds=[v for v in range(332)]+list(range(556,592))
    ab=defaultdict(set)
    for f in m.f:
        for i,j in zip(f,f[1:]+f[:1]):ab[i].add(j);ab[j].add(i)
    rng=np.random.default_rng(45)
    fails=Counter()
    def iterate():
        changed=0
        rng.shuffle(inds)
        for v in inds:
            ids=np.array([v]+list(ab[v]))
            tri=np.array([f for f in FF[v]])
            sub=np.vectorize(ids.tolist().index)(tri).tolist()
            q=ids[1:]
            edge0=np.maximum(np.linalg.norm(p0[v]-p0[q],axis=-1),30)
            edge=np.linalg.norm(P[:,v:v+1]-P[:,q],axis=-1)
            stretch=np.maximum(edge/edge0-1.03,0)
            f=(1+np.mean(stretch**2,axis=0)*.9)/np.maximum(45,edge0)
            f=f/f.sum()
            # soften the transition between skirt and thigh weights
            wmean=f@w[q]
            target=wmean*.88+w0[v]*.12
            pmean=f@p[q]
            dp=(pmean-p[v])*.18+(p0[v]-p[v])*.48
            if v<204 and (8<v%34<24 or v%34>=32):
                z=p0[v,2];s=max(0,min(1,(910-z)/620))
                y=-138-s*(159+48*np.clip(p0[v,0]/146,0,1))
                dp[1]+=np.clip(y-p[v,1],-23,37)*.80
            elif v<204 and v%34 in (0,1,2,30,31):
                dp[1]-=max(p[v,1]-189,0)*.28
            else:dp*=.10
            for rate in (.59,.22):
                a=w[v]+(target-w[v])*rate
                a[np.argsort(a)[:-4]]=0;a[a<.013]=0;a/=a.sum()
                b=p[v]+dp*rate
                H=np.einsum('tbnk,b,k->tn',D,a,np.r_[b,1],optimize=True)
                if np.linalg.norm(b-p[v])<.1 and np.max(abs(a-w[v]))<.002:break
                G=P[:,ids];G[:,0]=H
                for i in seq:
                    tr=BVHTree.FromPolygons(G[i].tolist(),sub,all_triangles=True)
                    if tr.overlap(trees[i][0]) or tr.overlap(trees[i][1]):
                        fails[i]+=1;break
                else:
                    P[:,v]=H;p[v]=b;w[v]=a
                    changed+=1
                    break
        print('smoothed',changed,flush=True)
    FF=defaultdict(list)
    for f in m.f:
        for i in f:FF[i].append(f)
    seq=list(range(len(palette)))
    for j in range(4):
        iterate()
        seq.sort(key=lambda h:-fails[h])
        altered={}
        for i in inds:
            if np.linalg.norm(p[i]-p0[i])>.001 or abs(w[i]-w0[i]).max()>.001:
                altered[i]=[(p[i]-p0[i]).round(5).tolist(),{b:round(float(a),7) for b,a in zip(allbones,w[i]) if a>0}]
        json.dump(altered,open('tmp/drape%d.json'%j,'w'))
relax()
