# Rasterize surface samples in atlas space for lighting and feathered junctions.
def maps():
    global hit,pts,nrm,types,uvpts
    uvpts=np.array([q.uv[:] for q in mesh.uv_layers.active.data])*[1024,-1024]+[0,1024]
    pts=np.zeros((N,N,3),'f')
    nrm=pts.copy();types=np.full((N,N),-1,dtype='i')
    normals=np.array([v.normal[:] for v in mesh.vertices])
    overlap=0;rev={}
    for k,(ids,loops) in enumerate(zip(tri,triloop)):
        uv=uvpts[loops]
        low=np.floor(uv.min(axis=0)).astype(int);high=np.ceil(uv.max(axis=0)).astype(int)
        x,y=np.meshgrid(np.arange(low[0],high[0])+.5,np.arange(low[1],high[1])+.5)
        m=np.c_[uv,np.ones(3)]
        rev.setdefault(ttag[k],[]).append(np.linalg.det(m))
        q=np.stack([x,y,x*0+1],axis=-1)@np.linalg.inv(m)
        valid=q.min(axis=2)>=-1e-5
        sl=np.s_[low[1]:high[1],low[0]:high[0]]
        pts[sl][valid]=q[valid]@P[ids]
        nrm[sl][valid]=q[valid]@normals[ids]
        overlap+=np.sum((types[sl]>=0)&(q.min(axis=2)>1.e-4))
        types[sl][valid]=k
    hit=types>=0
    nrm/=np.maximum(np.linalg.norm(nrm,axis=2),.00001)[:,:,None]
    print('uv overlap',overlap,'coverage',hit.mean(),{str(t):(sum(1 for i in l if i<0),sum(1 for i in l if i>0),round(min(map(abs,l)),2)) for t,l in rev.items()})
    assert not overlap
def regions_of(*kinds):
    return np.isin(ttag[types],kinds)&hit
def junctions():
    # Interpolate the parent's paint out over the first row of a branch.
    for name,source,left,span,end in [('wing','body',420,304,.093),('fist','body',8,158,.18),('ant','face',348,224,.06)]:
        baseuv={}
        for ids,k in zip(tri[ttag==source],triloop[ttag==source]):
            for i,j in zip(ids,k):baseuv[i]=uvpts[j]
        for nr in [0,1]:
            x0=left+(170*nr if name=='fist' else 0)
            y0={'fist':420,'wing':8+207*nr,'ant':421+77*nr}[name]
            count={'fist':148,'wing':194,'ant':65}[name]
            line=[]
            for ids,kk in zip(tri[ttag==name],triloop[ttag==name]):
                for i,k in zip(ids,kk):
                    u,v=uvpts[k]
                    if abs(u-x0)<.01 and y0-.5<=v<=y0+count+.5:
                        line.append([v,*baseuv[i]])
            keys=np.unique(line,axis=0).T
            w=round(span*end)+1
            v,u=np.mgrid[:count,:w]+.5
            t=u/(span*end)
            us,vs=[np.interp(v+y0,keys[0],a) for a in keys[1:]]
            sub=np.s_[y0:y0+count,x0:x0+w]
            center=keys[1:,:-1].mean(axis=1)
            us+=(center[0]-us)*t*.81;vs+=(center[1]-vs)*t*.81
            under=sample(atlas,us,vs)
            if name=='ant':
                y=pts[sub][:,:,1]
                light=smooth(-640,-706,y)
                under=mix([226,119,14],[255,193,33],light)
            rim={'fist':.72,'wing':.68,'ant':.57}[name]
            under=mix(under,[73,24,33] if name!='wing' else [23,13,48],smooth(0,rim,t)*.6)
            atlas[sub]=mix(under,atlas[sub],smooth(rim-.085,rim+.095,t))
def polish():
    # Gold brushed cowlick, across both the loft and the tip.
    use=regions_of('curl','curltip')
    x,y,z=pts[use].T
    nx,ny,nz=nrm[use].T
    a=x/62
    strand=z-6*np.sin(a*2.8)-21*a*a-4*np.sin(y*.073+1.7*a)
    gleam=.49+.21*nz-.16*ny-.057*nx+.087*np.cos(strand*.206)+.042*np.sin(strand*.57+a*2)
    gleam+=.16*bell((z-645)/10)*bell((x-13)/40)
    gleam+=fibres(strand*1.35,x+.3*y)*.088
    c=ramp(gleam,[(-.08,(151,57,6)),(.20,(211,80,2)),(.42,(242,135,4)),(.61,(254,177,11)),(.77,(255,204,31)),(.96,(255,230,91)),(1.18,(255,251,155))])
    atlas[use]=mix(c,[252,188,34],.65*smooth(-795,-732,y))
    # highlight the curves of the feelers
    use=regions_of('ant','cap')
    x,y,z=pts[use].T
    nx,ny,nz=nrm[use].T
    bright=.40-.23*ny+.29*nz-.05*nx
    high=sat(-.72*ny+.68*nz-.15*nx)**10
    bright+=high*.22+.11*smooth(690,808,z)+.026*fibres(z*1.4,x)
    c=ramp(bright,[(0,(29,17,43)),(.38,(46,32,67)),(.65,(64,50,92)),(.88,(86,72,129)),(1.21,(141,132,194))])
    atlas[use]=c
    # Warm edging, directional bounce and some of the rich reflected color on the dark bands.
    use=regions_of('body','fist')
    x,y,z=pts[use].T
    nx,ny,nz=nrm[use].T
    along=sat(nz*.67+ny*.71-nx*.25)
    atlas[use]=plus(atlas[use],[24,21,36],along**7*.86+.13*(nz-.3))
    atlas[use]=plus(atlas[use],[13,8,28],sat(-nz*.61+ny*.74)**9)
    junctions()
    # Local washes soften the roots over the UV boundaries
    use=regions_of('ant','face')
    x,y,z=pts[use].T
    shade=np.hypot(abs(x)-62,y+677)
    w=smooth(43,22,shade)*smooth(580,611,z)*smooth(665,640,z)
    gold=ramp(y,[(-710,(255,194,29)),(-679,(246,161,20)),(-640,(226,124,13))])
    root=mix([48,31,63],gold,smooth(11,15,shade))
    root=mix(root,[128,48,10],.52*bell((shade-17)/6))
    atlas[use]=mix(atlas[use],root,w)
    use=regions_of('wing','body')
    x,y,z=pts[use].T
    shade=np.hypot((abs(x)-109)*1.11,(y+369)*.60)
    w=smooth(49,20,shade)*smooth(592,645,z)*smooth(688,661,z)
    atlas[use]=mix(atlas[use],[47,32,69],w*.91*smooth(673,652,z))
    use=regions_of('fist','body')
    x,y,z=pts[use].T
    shade=np.hypot(y+450,z-468)
    w=smooth(68,45,shade)*smooth(136,180,abs(x))*smooth(245,211,abs(x))
    edge=shade+.12*(201-abs(x))
    rim=mix([33,17,46],[184,75,7],smooth(32,39,edge))
    rim=mix(rim,[103,39,18],.48*bell((edge-40)/5))
    atlas[use]=mix(atlas[use],rim,w*.84)
def occlusion():
    # Low discrepancy visibility samples. Smooth and reconstruct in atlas space.
    bvh=BVHTree.FromPolygons(P.tolist(),tri.tolist(),all_triangles=True)
    vv=regions_of('face','curl','curltip','body','ant','wing','fist','shaft')
    stride=3
    sl=np.s_[1::stride,1::stride]
    keep=vv[sl]
    p=pts[sl][keep];norm=nrm[sl][keep]
    n=64
    a=np.arange(n)*pi*(3.-math.sqrt(5))
    z=(np.arange(n)+.5)*2/n-1
    f=np.sqrt(1-z*z)
    dirs=np.stack((f*np.cos(a),f*np.sin(a),z),axis=1)
    ao=np.zeros(len(p))
    tot=ao.copy()
    for d in dirs:
        d=Vector(d)
        co=np.sum(norm*np.array(d),axis=1)
        ids=np.where(co>.025)[0]
        cast=bvh.ray_cast
        origins=(p[ids]+norm[ids]*1.3).tolist()
        depths=np.fromiter((cast(o,d,162)[3] or 162 for o in origins),float,count=len(ids))
        ao[ids]+=co[ids]*(1-depths/162)**1.3
        tot[ids]+=co[ids]
    out=np.zeros(keep.shape)
    out[keep]=ao/tot
    w=keep*1.
    for axis in (0,1):
        out=out*2+np.roll(out,1,axis)+np.roll(out,-1,axis)
        w=w*2+np.roll(w,1,axis)+np.roll(w,-1,axis)
    shade=out/np.maximum(w,1)
    yy,xx=np.where(vv)
    q=sample(np.repeat(shade[:,:,None],3,axis=2),(xx+.5)/stride,(yy+.5)/stride)[:,0]
    pos=pts[vv]
    q*=1-.97*glow(pos[:,0],pos[:,2],0,470,87,66)*smooth(-749,-830,pos[:,1])
    c=atlas[vv]
    c*=1-f3(q)*np.array([.81,1.04,.74])
    c+=f3(q)*[10.,4.,16.]
    atlas[vv]=c
def soften():
    # Blend across cuts in UV space with a narrow feather into each island.
    # Preserve genuine material edges (e.g. leaf against brass collar).
    table={}
    for i,(ids,ls) in enumerate(zip(tri,triloop)):
        for j in range(3):
            p,q=ids[j-1],ids[j]
            uv=uvpts[ls[[j-1,j,(j+1)%3]]]
            if p>q:p,q=q,p;uv=uv[[1,0,2]]
            table.setdefault((p,q),[]).append((ttag[i],uv))
    original=atlas.copy()
    for (a,va),(b,vb) in table.values():
        if np.max(abs(va[:2]-vb[:2]))<.0001:continue
        if a!=b and {a,b}&{'shaft','leaf','leaftip'}:continue
        radius=5 if a!=b else 3
        if {a,b}=={'body','face'}:continue
        for tgt,src in ((va,vb),(vb,va)):
            def axes(uv):
                u=uv[1]-uv[0];n=unit(u[::-1]*[1,-1])
                if np.dot(n,uv[2]-uv[0])<0:n=-n
                return u,n
            u,n=axes(tgt);u1,n1=axes(src)
            l,h=np.maximum(np.floor(tgt[:2].min(axis=0)-radius).astype(int),0)
            m,k=np.minimum(np.ceil(tgt[:2].max(axis=0)+radius).astype(int),1024)
            X,Y=np.meshgrid(np.arange(l,m)+.5,np.arange(h,k)+.5)
            pts2=np.stack([X,Y],-1)-tgt[0]
            r=pts2@u/np.dot(u,u);d=pts2@n
            sl=np.s_[h:k,l:m]
            keep=(d>=0)&(d<radius)&(r>=0)&(r<=1)&hit[sl]
            if not np.any(keep): continue
            r=r[keep];d=d[keep]
            x,y=(src[0]+r[:,None]*u1+np.minimum(d[:,None]+.85,2.6)*n1).T
            x=np.clip(x.astype(int),0,1023);y=np.clip(y.astype(int),0,1023)
            amount=.54*smooth(radius,0,d)*hit[y,x]
            atlas[sl][keep]=mix(atlas[sl][keep],original[y,x],amount)
