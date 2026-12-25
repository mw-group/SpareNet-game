def deformed(m,ds):
    if not hasattr(m,'skin'):
        w=np.zeros((len(m.p),len(allbones)))
        for i,wt0 in enumerate(m.w):
            for b,f in wt0.items():w[i,allbones.index(b)]=f
        co=np.array(m.p)*.001@GL.T
        m.skin=(w,np.column_stack([co,np.ones(len(co))]))
    w,co=m.skin
    mat=np.array([ds[b] for b in allbones])
    return np.einsum('nij,nj->ni',np.einsum('nk,kij->nij',w,mat),co)[:,:3]@GL*1000

def library():
    # External clips have a separate time accessor for each channel.
    lib,B=readgl('refs/sw-moves.glb')
    test=('roll','light3','heavy','guard','run','die','rest')
    for clip in lib['animations']:
        if clip['name'] not in test:continue
        samples=clip['samplers']
        ts=np.unique(np.concatenate([fetch(lib,B,s['input'])[:,0] for s in samples]))
        ts=np.unique(np.r_[ts,np.arange(0,ts[-1],1/60)])
        local=[np.repeat(trs(n)[None,:,:],len(ts),axis=0) for n in nodes]
        for ch in clip['channels']:
            s=samples[ch['sampler']];target=ch['target']
            name=lib['nodes'][target['node']]['name']
            l=local[ids[name]]
            keys=fetch(lib,B,s['input'])[:,0];values=fetch(lib,B,s['output'])
            assert s.get('interpolation','LINEAR')=='LINEAR'
            if target['path']=='translation':
                l[:,:3,3]=np.stack([np.interp(ts,keys,a) for a in values.T],1)
            else:
                assert target['path']=='rotation'
                quats=[Quaternion((w,x,y,z)) for x,y,z,w in values]
                for j,t in enumerate(ts):
                    i=np.clip(np.searchsorted(keys,t)-1,0,len(keys)-2)
                    l[j,:3,:3]=np.array(quats[i].slerp(quats[i+1],clamp((t-keys[i])/(keys[i+1]-keys[i]))).to_matrix())
        def rec(i):return rec(parents[i])@local[i] if i in parents else local[i]
        clips['lib-'+clip['name']]=(ts*30,{k:rec(ids[k]) for k in allbones})
library()
def collisions():
    md=list(models.values());m=md[1]
    region={'hood','mantle','plate','lining','knot','ribbon1','ribbon-1','sleeveR','sleeveL'}
    skip={'lining','sleeveR','sleeveL'}
    worst={};detail={}
    for name,(ts,mats) in clips.items():
        report=defaultdict(Counter);impact=Counter();fails=Counter()
        for t in ts:
            if 'fast' in args and abs(t/2-round(t/2))>.012:continue
            ds=coords(name,t);P=[deformed(q,ds) for q in md]
            trees=[BVHTree.FromPolygons(p.tolist(),q.f,all_triangles=True) for p,q in zip(P,md)]
            hit=Counter()
            for i in (0,2,3,4,1):
                for a,b in trees[1].overlap(trees[i]):
                    k=m.group[a];l=md[i].group[b]
                    if i==1:
                        if a>=b or set(m.f[a])&set(m.f[b]):continue
                        if not (k in region or l in region):continue
                        if k in skip or l in skip:continue
                    if k in skip:continue
                    if k not in region and i!=1 and not (k=='skirt' and i==3):continue
                    label=k+'-'+l
                    hit[label]+=1
                    if k in region or i==1:
                        impact[t]+=1
                        detail.setdefault((name,t),defaultdict(set))[label].update(m.f[a]+(m.f[b] if i==1 else []))
            fails.update(hit.keys())
            for k,c in hit.items():report[k][t]=c
        worst[name]=float(impact.most_common(1)[0][0] if impact else ts[len(ts)//2])
        print(name,len(ts),round(worst[name],2),'collisions by group [samples, maximum count, frame]',{k:(v,max(report[k].values()),round(float(report[k].most_common(1)[0][0]),2)) for k,v in fails.most_common(18)})
        if 'details' in args:
            for k in fails:
                t=report[k].most_common(1)[0][0]
                if (name,t) in detail: print(k,sorted(detail[name,t][k])[:32])
    return worst
worst=collisions()
if 'motion' in args or 'audit' in args or not args:
    def contact(names,path):
        a=sheet(1600,290*len(names))
        for j,name in enumerate(names):
            pose(name,worst[name])
            for i,ang in enumerate([0,90,180,270]):
                paste(a,fitpose(400,290,ang,5,1.10,['head','body','hands','legs']),i*400,j*290)
        output(a,path)
    contact(['lib-'+name for name in ('roll','light3','heavy','guard','run','die','rest')],'tmp/library.png')
    contact(list(clips)[:6],'tmp/critical.png')
