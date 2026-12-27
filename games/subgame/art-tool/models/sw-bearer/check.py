# Run against the actual bone matrices from the full game animation library.
import csv
def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist() if isinstance(f,np.ndarray) else f,all_triangles=True)
H,B,A,L=parts
def seamcheck():
    for d in [None,stand()]:
        if d is None:d=np.broadcast_to(np.eye(4)[:3],(len(rig),3,4))
        data=[]
        for i,m in enumerate(parts):
            p,w,f,u=old(i)
            W=np.array([[q.get(b,0) for b in rig] for q in w])
            P=np.einsum('bik,vbk->vi',d,W[:,:,None]*np.c_[p,np.ones(len(p))][:,None,:],optimize=True)
            data.append([(P,f),(m.pose(d),m.f)])
        for k in range(2):
            p,f=data[1][k];tr=tree(p,f)
            for j in [0,2,3]:
                for q in range(2):
                    if not q and not k:continue
                    pts,faces=data[j][q];tt=tree(pts,faces);hit=tr.overlap(tt)
                    near=min((tr.find_nearest(t)[3],i) for i,t in enumerate(pts))
                    other=min((tt.find_nearest(t)[3],i) for i,t in enumerate(p))
                    print('fit',k,j,q,'hits',len(hit),'near',round(near[0],2),near[1],pts[near[1]].round(), 'hit',hit[:1], 'reverse',round(other[0],2),other[1],flush=True)
                    if j==2:
                        # Test the seam in isolation from hand contact at the hip.
                        sleeve=tree(p,f[p[f,1].max(1)>1110])
                        cuff=tree(pts,faces[pts[faces,1].max(1)>1110])
                        print('cuff clearance', k,q,round(min(
                            min(sleeve.find_nearest(t)[3] for t in pts if t[1]>1110),
                            min(cuff.find_nearest(t)[3] for t in p if t[1]>1110)),3))
seamcheck()

def fit_audit():
    meters=['edge','leg','arm','upper','head','flask','flasklegs','handflask','forepad','upperpad','cheek']
    out=np.zeros((len(D),len(meters)))
    positions=[]
    for m in parts:
        P=m.pose(D);positions.append(P)
        for i in range(0,len(D),80):
            T=P[i:i+80];E=m.edges
            ratios=np.linalg.norm(T[:,E[:,1]]-T[:,E[:,0]],axis=2)/m.len
            out[i:i+80,0]=np.maximum(out[i:i+80,0],ratios.max(1))
            if ratios.max()>2.0:
                r,j=np.unravel_index(ratios.argmax(),ratios.shape)
                print('stretch',m.name,names[i+r],round(ratios.max(),2),m.edges[j],m.labels[m.edges[j]])
    def select(m,keys):
        return m.f[np.isin(m.tag,keys)]
    # At each crossing evaluate signed nearest distances on both surfaces.
    # Negative is inside oriented cloth. Sample incident faces and edge midpoints.
    trace=[]
    def depth(a,b,inv=False,place=None,flip=False):
        x,f,tr=a;y,g,tt=b
        pairs=tr.overlap(tt)
        if not pairs:return 0.
        def one(p,idx,t,sign):
            j=np.unique(idx)
            pts=p[j]
            ed=np.unique(np.sort(np.vstack([np.roll(idx,k,1)[:,:2] for k in range(3)]),axis=1),axis=0)
            pts=np.vstack([pts,p[ed].mean(1),p[idx].mean(1)])
            high=0
            for r in pts:
                co,no,_,dist=t.find_nearest(r)
                if dist>high:
                    penetration=-sum((r[l]-co[l])*no[l] for l in range(3))*sign
                    if penetration>high:
                        high=penetration
                        if high>(4 if target=='flask' else 18):
                            near=t.find_nearest(r)[2]
                            trace.append((target,str(names[i]),i,round(high,1),f[near].tolist(),j[np.argsort(np.linalg.norm(p[j]-r,axis=1))[:2]].tolist()))
            return high
        ii,j=np.array(pairs).T
        # Include the fabric folded under the pads when taking signed
        # distance. It is adjacent to the sleeve and excluded from the
        # crossing test above, but is part of the pad's actual surface.
        if target=='upperpad':
            tr=cap[2]
            f=pad
        d=one(y,g[np.unique(j)],tr,-1 if inv else 1)
        if not inv and not flip:d=max(d,one(x,f[np.unique(ii)],tt,1))
        return d
    def item(p,f):return (p,f,tree(p,f))
    bod=select(B,['quilt'])
    pad=select(B,['yoke'])
    upper=select(B,['sleeveR','sleeveL'])
    sleeve=A.f[~np.char.startswith(A.labels[A.f[:,0]],'fist')]
    pant=select(L,['seat','legR','legL'])
    bot=bod[B.p[bod,1].min(1)<1060]
    top=bod[B.p[bod,1].max(1)<1290]
    # The last ring of the yoke shares its armhole with the two
    # sleeve heads. Exclude triangles sharing an edge at this seam.
    padsurface=pad[~np.any(B.labels[pad]=='root',axis=1)]
    face=H.f[(H.p[H.f,1].min(1)>1540)&(H.p[H.f,2].mean(1)>0)]
    pf,ff=flask(2)
    pfx=np.c_[pf,np.ones(len(pf))]
    for i,(h,b,a,l) in enumerate(zip(*positions)):
        cap=item(b,pad);trunk=item(b,bod)
        skirt=item(b,bot);legs=item(l,pant)
        target='leg'
        out[i,1]=depth(legs,skirt,flip=True)
        target='fore'
        out[i,2]=depth(trunk,item(a,sleeve),flip=True)
        target='upper'
        out[i,3]=depth(item(b,top),item(b,upper),flip=True)
        target='head'
        out[i,4]=depth(item(h,H.f),cap,flip=True)
        o=item(pfx@D[i,rig.index('skirtB')].T,ff)
        target='flask'
        out[i,5]=depth(skirt,o,flip=True)
        target='pants'
        out[i,6]=depth(legs,o,flip=True)
        target='forepad'
        out[i,8]=depth(cap,item(a,sleeve),flip=True)
        target='upperpad'
        out[i,9]=depth(item(b,padsurface),item(b,upper),flip=True)
        target='cheek'
        out[i,10]=depth(item(h,face),cap,flip=True)
        target='hand'
        out[i,7]=depth(item(a,A.f),o,flip=True)
    Path("tmp/events.json").write_text(json.dumps(trace,default=float))
    with open('tmp/measure.csv','w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['clip','frame']+meters)
        for n,t,line in zip(names,frames,out):writer.writerow([n,round(t,3),*np.round(line,4)])
    for j,label in enumerate(meters):
        ids=out[:,j].argsort()[::-1]
        print(label,'max',out[ids[0],j].round(3),'counts >0 5 20 40',[(out[:,j]>v).sum().item() for v in [0,5,20,40]],[(str(names[i]),round(float(frames[i]),1),round(float(out[i,j]),2)) for i in ids[:6]])
if 'seams' not in args:fit_audit()
