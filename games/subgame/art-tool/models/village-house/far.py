# A second hull. Charts run over the ridge and return under both eaves.
def low():
    create('Distance',[])
    X=np.linspace(-R,R,5)
    def fw(s,p):
        x=[p[0],p[1],-p[0],-p[1]][s]
        if s%2:
            return (49+98*(s==3)+x*13.35,234-p[2]*15.4)
        return (64+128*(s==2)+x*16.1,112.85-p[2]*13.28)
    def skin(s,p):return p,fw(s,p)
    def rows(s,z):
        d= .106 if z<0 else .034 if z<1 else 0
        return [skin(s,loc(s,k*((2.7 if s%2 else 3.5)+d),z,d)) for k in (-1,1)]
    def zone(n):
        for f in list(bm.faces)[zone.index:]: f.material_index=n
        zone.index=len(bm.faces)
    zone.index=0
    face([(rows(s,-1)[0][0],t) for s,t in enumerate([(202,248),(250,248),(250,211),(202,211)])])
    zone(9)
    for s in range(4):
        a=rows(s,-1);b=rows(s,H)
        if s==0:
            # Let the step catch the skyline at grazing angles
            hole=[skin(s,loc(s,x,z,.045)) for x,z in rectangle(1.04,-.235,.181,-1.47)]
            fill(a+b[::-1],[hole])
            step=[(loc(0,x,z,.741),fw(s,loc(0,x,z))) for x,z in rectangle(.985,-.154,.111,-1.47)]
            bridge(hole,step,True);face(step)
        else:bridge(a,b)
        zone(s)
    under={}; top={}
    for sg in [-1,1]:
        s=0 if sg<0 else 2
        def pt(x,y,z,v):return (x,y*sg,z),(64+128*(sg>0)+x*14.78,v)
        a=[pt(x,0,T(x,0)+.197+.061*(x/R)**6,5) for x in X]
        b=[pt(x,.258,T(x,0)-.076,9) for x in X]
        c=[pt(x,1.628,T(x,1.628),31) for x in X]
        d=[pt(x,3.217,T(x,3.16)-.015,54) for x in X]
        e=[pt(x*.974,3.129,U(x,3.16)+.004,59) for x in X]
        f=[pt(x,2.7,H,64) for x in [-3.5,3.5]]
        under[sg]=e
        top[sg]=(b,c,d)
        if sg<0:peak=a
        bridge(a,b)
        zone(4+int(sg>0))
        if sg<0:bridge(b,c)
        else:
            flueA=[pt(x,y,T(x,y),9+22*(y-.258)/1.37) for x,y in rectangle(.422,.57,1.395,1.94)]
            fill(b+c[::-1],[flueA],axes=(0,1))
        bridge(c,d)
        zone(4+int(sg>0))
        bridge(d,e);fill(e+f[::-1],axes=(0,1))
        zone(6+int(sg>0))
    for s,sg,i in [(1,1,-1),(3,-1,0)]:
        l,r=rows(s,H)[::sg]
        apex=skin(s,(3.5*sg,0,U(3.5,0)))
        left=skin(s,(3.5*sg,-1.628,U(3.5,1.628)))
        right=skin(s,(3.5*sg,1.628,U(3.5,1.628)))
        fill([l,left,apex,right,r],axes=(1,2))
        bu=[l,left,apex,right,r]
        A=[skin(s,under[-1][i][0])]+[skin(s,(3.806*sg,y,U(3.806,y))) for y in (-1.628,0,1.628)]+[skin(s,under[1][i][0])]
        A=[(p,(uv[0],uv[1]-(1.05 if j in (1,2,3) else 0))) for j,(p,uv) in enumerate(A)]
        bridge(bu,A)
        to=[skin(s,r[i][0]) for r in top[-1][::-1]]+[skin(s,peak[i][0])]+[skin(s,r[i][0]) for r in top[1]]
        bridge(A[:2],to[:2]);bridge(A[-2:],to[-2:])
        fill(A[1:-1]+to[-2:0:-1],project=lambda p,t:t)
        zone(s)
    B=[(x,y,6.315) for x,y in rectangle(.403,.602,1.41,1.989)]
    for j in range(4):
        line=[]
        for i in range(j,j+2):
            p=flueA[i%4][0]
            line.append((p,(202+12*i,171+(5.15-p[2])*17)))
        bridge(line,[(B[i%4],(202+12*i,150)) for i in range(j,j+2)])
        zone(10+j)
    face(list(zip(B,[(202,150),(214,150),(214,138),(202,138)])))
    zone(8)
    ob=finish("Distance",False)
    check(ob)
    proximity(ob)
    charts(ob,256)
    log("far labels",Counter(p.material_index for p in ob.data.polygons))
    return ob
far=low()
def project():
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform
    m=near.data
    P=[v.co.copy() for v in m.vertices]
    faces=[list(t.vertices) for t in m.polygons]
    colors=np.array([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)
    colors[:,:,1]=1-colors[:,:,1]
    colors*=1024
    tex=[tuple(Vector((u,v,0)) for u,v in t) for t in colors]
    groups=[[] for i in range(8)]
    for i,(u,v) in enumerate(colors.mean(1)):
        if v<286:k=4
        elif v<500:k=0 if u<589 else 2
        elif v<600:k=0 if u<804 else 4
        elif u<400:
            if v<696 and u<88:k=0
            elif v<685 and u>308:k=1
            else:k=1
        elif u<801:
            if v<685 and u<485:k=2
            elif v<679 and u>724:k=5
            else:k=3
        elif v<768:k=5
        else:k=0 if v<852 else 1 if v<936 else 2
        groups[k].append(i)
    def make_tree(ids):
        return BVHTree.FromPolygons(P,[faces[i] for i in ids],all_triangles=True)
    groups=groups[:6]
    trees=list(map(make_tree,groups))
    L=3
    N=256*L
    mask=np.zeros((N,N),'f')
    lookup=np.zeros((N,N,2),'f')
    lows=far.data
    UV=np.array([l.uv[:] for l in lows.uv_layers.active.data]).reshape(-1,3,2)
    UV[:,:,1]=1-UV[:,:,1]
    UV*=N
    directions=[Vector(d) for d in [(0,-1,0),(1,0,0),(0,1,0),(-1,0,0),(0,-.4,1),(0,.4,1),(0,-1,-.27),(0,1,-.27),(0,0,1)]]
    for fs,t in zip(lows.polygons,UV):
        z=fs.material_index
        positions=np.array([lows.vertices[i].co[:] for i in fs.vertices])
        i,j=np.maximum(0,np.floor(t.min(0)).astype(int))
        a,b=np.minimum(N,np.ceil(t.max(0)).astype(int))
        y,x=np.mgrid[j:b,i:a]
        weights=(np.stack([x+.5,y+.5],2)-t[0])@np.linalg.inv(t[1:]-t[0])
        valid=(weights.min(axis=2)>=-1e-6)&(weights.sum(axis=2)<=1.000001)
        x=x[valid];y=y[valid]
        points=positions[0]+weights[valid]@(positions[1:]-positions[0])
        if z==9:
            mask[y,x]=1;lookup[y,x]=[365,589];continue
        k=z if z<4 else (4 if z<=7 else 5)
        vec=directions[z if z<10 else z-10]
        tree=trees[k]
        for xx,yy,co in zip(x,y,points):
            v=Vector(co)
            dr=vec
            d=.94 if k<4 else .32
            if z in (6,7) and abs(v.y)<3.046:
                dr=Vector((0,0,-1))
            hit,n,hid,r=tree.ray_cast(v+d*dr,-dr,d*2.3)
            if hit is None:hit,n,hid,r=tree.find_nearest(v)
            idx=groups[k][hid]
            f=faces[idx]
            tc=barycentric_transform(hit,P[f[0]],P[f[1]],P[f[2]],*tex[idx])
            lookup[yy,xx]=tc[0],tc[1]
            mask[yy,xx]=1
    col=sample(final,lookup[:,:,0]-.5,lookup[:,:,1]-.5)
    total=mask.reshape(256,L,256,L).sum((1,3))
    result=(scale(col,mask).reshape(256,L,256,L,3).sum((1,3))/np.maximum(total,1)[:,:,None])
    result=extend(result,total>1,14)
    # Modest detail restoration after the projection filter and trilinear sampling.
    result+=.46*(result-blur(result,1))
    far.data.materials.clear()
    for f in far.data.polygons:f.material_index=0
    far_image=save('tmp/mulberry-far',result)
    far.data.materials.append(mat("Mulberry_far",far_image))
    return far_image
far_image=project()
