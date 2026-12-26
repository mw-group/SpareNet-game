# Evaluate trial changes in a local strip across problem samples. One set of
# attributes is used across every frame. Only the static cut and binding change.
def allposes():
    tests={'run':[1,2,2.5,3,3.5,4,5,6,7.5,8,8.5,9,9.5,10,11,11.5,12,12.5,13,14,15.5,16,17],
        'roll':[1,1.5,2,2.5,3,3.5,4,4.5,5,7,10,11,12.5,13.5,14,14.5,15,15.5,16,17],
        'heavy':[2,3,4,5,6,8,10,13,14,14.5,15,16,17,18,19,20,20.5,21,21.5,22,22.5,23,24,25,26,27,29,32],
        'climb':[1,2,3,6,8,9,9.5,10,10.5,11,12,15,17,20,22,23,24,24.5,25,26],
        'sit-down':[2,13,18,19,19.5,20,20.5,21,21.5,22,22.5,23,24,25,26,27,28,30,32,33,35,37,39,41],
        'ready':[8,24,51]}
    D=[];bv=[]
    for name,ts in tests.items():
        for t in ts:
            ds=coords(name,t)
            T=np.array([ds[k] for k in allbones])
            T[:,:3,:3]=GL.T@T[:,:3,:3]@GL;T[:,:3,3]=T[:,:3,3]@GL*1000
            D.append(T[:,:3,:])
            bv.append([BVHTree.FromPolygons(deformed(n,ds).tolist(),n.f,all_triangles=True) for n in [models['legs'],old['legs']]])
    return np.array(D),bv
def adjust():
    import itertools
    m=models['body']
    D,trees=allposes()
    p=np.array(m.p);p0=p.copy()
    w=np.array([[q.get(b,0) for b in allbones] for q in m.w]);w0=w.copy()
    def transform(p,w):
        return np.einsum('tbnk,vbk->tvn',D,w[:,:,None]*np.c_[p,np.ones(len(p))][:,None,:],optimize=True)
    P=transform(p,w)
    current=defaultdict(float)
    def trial(pts,bones0,dirs,tag):
        nonlocal P
        take=np.nonzero(np.isin(m.F,pts).any(1))[0]
        V,sub=np.unique(m.F[take],return_inverse=True)
        sub=sub.reshape(-1,3).tolist()
        def evalcost(g,stops=1e6):
            count=0
            for i in seq:
                q=BVHTree.FromPolygons(g[i].tolist(),sub,all_triangles=True)
                for h,tr in enumerate(trees[i]):
                    n=len(q.overlap(tr))
                    if n:
                        count+=(2.5 if h else 6)+(.38 if h else 1)*n
                        bad[i]+=n
                if count>stops:break
            return count
        loc=np.searchsorted(V,pts)
        seq=list(range(len(trees)));bad=Counter()
        G=P[:,V]
        cost=evalcost(G)
        if cost<.01:return
        seq=sorted(seq,key=lambda h:-bad[h])
        def reg(a,b):
            return ((a-p0[pts])**2).mean()*.011+((b-w0[pts])**2).sum()/len(pts)*32
        C=cost+reg(p[pts],w[pts]);best=None
        choices=[(0,b) for b in dirs]+[(alpha,key) for key in bones0 for alpha in (.085,.21,.42,.72)]
        for alpha,key in choices:
            a=p[pts].copy();b=w[pts].copy()
            if not alpha:a+=key
            else:
                b*=1-alpha
                b[:,allbones.index(key)]+=alpha
                b[b<.006]=0
                np.put_along_axis(b,np.argsort(b,axis=1)[:,:-4],0,axis=1)
                b/=b.sum(1,keepdims=True)
            if np.max(abs(a-p0[pts]))>51:continue
            r=reg(a,b)
            if r>=C:continue
            H=transform(a,b)
            G[:,loc]=H
            v=evalcost(G,C-r)+r
            if v<C-1e-4:C=v;best=(a,b,H,key,alpha)
        if best:
            a,b,H,key,alpha=best
            P[:,pts]=H;p[pts]=a;w[pts]=b
            print(tag,'change',key,alpha,round(cost,1),round(C,1),flush=True)
    def panel(cols,rows):
        return [i*34+j for i in rows for j in cols]
    for turn in range(2):
        jobs=[
            ('Rhip',panel([1,2,3],(6,7)),['legR','skirtF','hips']),
            ('Lhip',panel([24,25,26,27,28],(6,7)),['legL','skirtF','hips']),
            ('Lside',panel([25,26],(2,3,4,5)),['legL','skirtF','shinL']),
            ('front',panel([0],(2,3,4)),['legL','legR','skirtF','shinR']),
            ('front1',panel([1],(2,3,4)),['legR','skirtF','shinR']),
            ('hem',panel([0,1],(0,1,2)),['legL','legR','skirtF','shinR']),
            ('seat',panel([12,13,14,15],(3,4,5)),['skirtB','cape1']),
            ('back',panel([9,10,11,12,13,14,32],(0,1,2)),['skirtB','cape1','cape2','shinR','footR']),
            ('gR',panel([32],(0,1,2,3))+[j+i for j in (556,562) for i in range(4)],['legR','shinR','skirtB','cape1','cape2','footR']),
            ('gL',panel([33],(0,1,2,3))+[j+i for j in (574,580) for i in range(4)],['legL','shinL','skirtB','cape1','cape2','footL'])]
        for tag,pts,bs in jobs:
            ds=[np.array(ax)*d for d in (12,-12,25,-25,42,-42) for ax in ([1,0,0],[0,1,0])]
            trial(pts,bs,ds,tag)
    changed={}
    for i in np.where((np.abs(w-w0).max(1)>1e-7)|(np.abs(p-p0).max(1)>1e-4))[0]:
        changed[int(i)]=[(p[i]-p0[i]).tolist(),{b:round(float(a),7) for b,a in zip(allbones,w[i]) if a>0}]
    json.dump(changed,open('tmp/fitted.json','w'),indent=2)
adjust()
