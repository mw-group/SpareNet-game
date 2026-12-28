# Fit small skin corrections over the actual sampled actions. Contacts are
# measured on the posed mesh. Propagate over adjacent vertices before solving.
def fitting():
    names=[b.name for b in rig.data.bones]
    count=len(names)
    def makew(w):
        return np.array([[i.get(n,0.) for n in names] for i in w])
    weights=makew(W)
    inds=np.argsort(-weights,axis=1)[:,:4]
    base=np.take_along_axis(weights,inds,1)
    edit=(base>0)
    anchors=np.zeros(len(W))
    for i,tg in enumerate(tags):
        if any(t.startswith(('leg','arm','thumb','ends','digits','body','tab','scarf','tail','tongue')) for t in tg):
            anchors[i]=1
    # sample motion including each contact range, reducing repeated holds
    frames=[]
    listed={'carry':(0,61,7),'dizzy':(0,61,3),'dodge':(5,15,1),'fall-back':(10,19,2),'glad':(3,46,1),'glad-2':(6,61,4),'hit':(0,14,1),'idle':(22,40,2),'knead':(4,20,1),'run':(0,15,1),'sad':(59,76,1),'sad-2':(42,69,2),'throw':(0,20,2),'up':(7,22,1),'up-front':(6,17,2),'walk':(0,24,1)}
    for name in listed:
        rig.animation_data.action=acts[name]
        for frame in range(*listed[name]):
            sc.frame_set(frame)
            m=np.array([(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones])[:,:3,:]
            m[:,:,3]*=1000
            frames.append(m)
    frames=np.array(frames)
    pp=np.column_stack([P,np.ones(len(P))])
    # local regularization
    edges=np.array([(i,j) for i,nb in enumerate(adj) for j in sorted(nb)])
    degrees=np.bincount(edges[:,0])[:,None]
    def diffuse(d,k):
        for it in range(k):
            p=np.zeros_like(d)
            np.add.at(p,edges[:,0],d[edges[:,1]])
            d=.46*d+.54*p/degrees
        return d
    w=base.copy()
    start=pp[:,:3].copy()
    leverage=anchors.copy()
    for i,tg in enumerate(tags):
        if any(a.startswith(('tongue','scarf','tab')) for a in tg):leverage[i]=.18
        if any(a.startswith(('mane','puff','face')) for a in tg):leverage[i]=0
    rms=np.zeros_like(leverage)
    for it in range(45):
        corrections=[];vid=[];fi=[];peaks=[]
        D=np.zeros_like(weights);np.put_along_axis(D,inds,w,1)
        M=(D@frames.reshape(len(frames),count,-1))
        mesh=np.einsum('fvij,vj->fvi',M.reshape(len(frames),len(P),3,4),pp)
        for fr in range(it%3,len(mesh),3) if it<36 else range(len(mesh)):
            result=depth(mesh[fr],9 if it<25 else 13,True)
            peaks.append(max([0]+[d[0] for d in result]))
            for dist,i,j,vec in result:
                ft=F[j]
                wt=anchors[i]+np.mean(anchors[ft])
                if wt<.01:continue
                corr=vec*min(dist+1,57)/wt
                if anchors[i]:
                    vid.append(i);fi.append(fr);corrections.append(corr)
                for k in ft:
                    if anchors[k]:
                        vid.append(k);fi.append(fr);corrections.append(-corr*.88)
        if not vid:break
        fi,vid=np.array(fi),np.array(vid)
        d=np.einsum('vkij,vj->vki',frames[fi[:,None],inds[vid]],pp[vid])
        d-=mesh[fi,vid][:,None,:]
        d*=edit[vid,:,None]
        grad=np.einsum('vki,vi->vk',d,corrections)/(3600+(d*d).sum((1,2)))[:,None]
        R=M.reshape(len(frames),len(P),3,4)[fi,vid,:,:3]
        push=np.einsum('vij,vi->vj',R,corrections)
        strain=np.zeros_like(start)
        np.add.at(strain,vid,push)
        strain/=np.maximum(3,np.bincount(vid,minlength=len(W)))[:,None]
        strain=diffuse(strain,1)
        dp=pp[:,:3]-start
        alpha=(.28 if it>10 else .1)
        correction=dp+strain*alpha*leverage[:,None]
        correction=.76*correction+.23*diffuse(correction,1)
        correction*=np.minimum(1,leverage*23/np.maximum(.01,np.linalg.norm(correction,axis=1)))[:,None]
        correction[:,2]*=np.clip(start[:,2]/79,0,1)
        pp[:,:3]=start+correction
        delta=np.zeros_like(base)
        np.add.at(delta,vid,grad)
        delta/=np.maximum(3,np.bincount(vid,minlength=len(W)))[:,None]
        delta-=delta.sum(1)[:,None]*w
        update=np.zeros_like(weights)
        np.put_along_axis(update,inds,delta,axis=1)
        update=diffuse(update,3)
        dw=np.take_along_axis(update,inds,axis=1)*edit
        dw-=dw.sum(axis=1)[:,None]*w
        delta=mix(delta,dw,.68)
        proposal=w+delta*1.26
        prior=np.zeros_like(weights);np.put_along_axis(prior,inds,proposal-base,axis=1)
        prior=np.take_along_axis(diffuse(prior,1),inds,axis=1)*edit
        w=base+(.71*(proposal-base)+.28*prior)*anchors[:,None]
        w=np.clip(w,np.maximum(base-.18,0),base+.18)
        w/=w.sum(1)[:,None]
        print('fit',it,len(vid),np.round(np.percentile(peaks,[50,80,95,100])),round(np.abs(w-base).max(),3))
    P[:]=pp[:,:3]
    for i,b in enumerate(w):
        W[i]=tw(dict(zip([names[j] for j in inds[i]],b)),1)
fitting()
