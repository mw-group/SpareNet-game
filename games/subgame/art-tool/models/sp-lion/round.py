# Adaptive edge refinement. Give the silhouette another circular arc at
# corners, interpolating the two endpoint tangent planes.
def rounded():
    global P,F,C,T,N,G
    star=collections.defaultdict(list)
    for j,f in enumerate(F):
        for a,b in zip(f,np.roll(f,-1)):
            star[tuple(sorted((a,b)))].append(j)
    selection=collections.defaultdict(list)
    for (a,b),js in star.items():
        ca,cb=C[js]
        if ca!=cb:continue
        d=P[b]-P[a];length=np.linalg.norm(d)
        if length<28 or length>121:continue
        n0,n1=N[a],N[b]
        mid=(P[a]+P[b])/2.
        if np.dot(d,n0-n1)>=-10:continue
        if ca=='mane' and (mid[2]<738 or mid[1]<-193):continue
        if np.dot(n0,n1)<-.39:continue
        if ca=='face' and (abs(mid[0])<215 and mid[2]>738):continue
        if ca.startswith('leg') and mid[2]>124:continue
        k=ca.strip('-1')
        if k not in ('mane','puff','tail','leg','arm','digits','ends','face','thumb'):continue
        # permit curved edges, avoid cutting long internal diagonals
        if np.linalg.norm(d)>max(np.linalg.norm(P[F[j][q]]-P[F[j][q-1]]) for j in js for q in range(3))*.99:
            penalty=.46
        else:penalty=1.
        score=-np.dot(d,n0-n1)*penalty
        selection[k].append((score,a,b))
    refine={}
    points=P.tolist()
    for k,num in dict(mane=96,puff=32,tail=24,face=12,leg=32,arm=10,thumb=6,digits=16,ends=14).items():
        for score,a,b in sorted(selection[k],reverse=True)[:num]:
            m=(P[a]+P[b])*.5
            offset=np.clip(.13*np.dot(P[b]-P[a],N[b]-N[a]),1,10)
            pt=m+unit(N[a]+N[b])*offset
            pt[2]=max(pt[2],0.)
            refine[(a,b)]=len(points)
            points.append(pt)
            W.append(tw(W[a],.5,W[b],.5))
    newF=[];newC=[];newT=[];newG=[]
    def split(f,st):
        for j in range(3):
            a,b=f[j-1],f[j]
            mid=refine.get(tuple(sorted((a,b))))
            if mid is None:continue
            t=(st[j-1]+st[j])/2
            split([a,mid,f[j-2]],[st[j-1],t,st[j-2]])
            split([mid,b,f[j-2]],[t,st[j],st[j-2]])
            return
        newF.append(f);newC.append(c);newT.append(st);newG.append(g)
    for f,c,st,g in zip(F,C,T,G):split(f,st)
    P=np.array(points);F=np.array(newF);C=np.array(newC);G=np.array(newG);T=np.array(newT)
    print('Refined:',len(P),len(F))
    bm=bmesh.new()
    vs=[bm.verts.new(p*.001) for p in P]
    ff=[bm.faces.new(tuple(vs[i] for i in f)) for f in F]
    bm.normal_update()
    N=np.array([vtx.normal[:] for vtx in vs])
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.free()
rounded()
UV=np.array([atlas(c,t) for c,t in zip(C,T)])
