# Seam-aware colour bake. Sample drawn stencils and light the surface in tangent
# charts, then dilate directly into the empty gutters before compressing.
def pack(factor,method):
    space=[(0,0,1024,1024)]
    pos={}
    sortkey=[lambda d:d[0]*d[1],lambda d:max(d),lambda d:min(d),lambda d:sum(d)][method%4]
    for name in sorted(charts,key=lambda k:-sortkey(charts[k])):
        a,b=[round(x*factor) for x in charts[name]]
        gap=12;options=[]
        for x,y,w,h in space:
            for u,v,rot in [(a+gap,b+gap,0),(b+gap,a+gap,1)]:
                if u<=w and v<=h:
                    cost=[min(h-v,w-u),w*h-u*v,y+v,max(h-v,w-u)][method//4]
                    options.append((cost,max(h-v,w-u),y,x,rot,u,v))
        if not options:return
        _,_,y,x,rot,w,h=min(options)
        pos[name]=(x+gap/2,y+gap/2,w-gap,h-gap,rot)
        sp=[]
        for i,j,m,n in space:
            if i>=x+w or j>=y+h or i+m<=x or j+n<=y:
                sp.append((i,j,m,n));continue
            if i<x:sp.append((i,j,x-i,n))
            if i+m>x+w:sp.append((x+w,j,i+m-x-w,n))
            if j<y:sp.append((i,j,m,y-j))
            if j+n>y+h:sp.append((i,y+h,m,j+n-y-h))
        space=[r for r in sp if not any(i<=r[0] and j<=r[1] and i+m>=r[0]+r[2] and j+n>=r[1]+r[3] and (i,j,m,n)!=r for i,j,m,n in sp)]
    return pos
def layout():
    for f in np.arange(1.18,.51,-.01):
        for method in [0,1,3,4,5,8,9,13]:
            pos=pack(f,method)
            if pos:
                print('UV factor',round(f,2),sum(w*h for x,y,w,h,r in pos.values())/1024**2);return pos
    raise ValueError()
def ao_bake():
    normals=np.array([p.normal[:] for p in body.data.vertices])
    tree=BVHTree.FromPolygons(V,F,all_triangles=True)
    ambient=[]
    for v,n in zip(V,normals):
        n=Vector(n).normalized()
        t=n.orthogonal().normalized();b=n.cross(t)
        o=Vector(v)+n*1.1
        oc=0
        for i in range(72):
            r=sqrt((i+.5)/72);a=2.3999632*i
            d=tree.ray_cast(o,n*sqrt(1-r*r)+(t*cos(a)+b*sin(a))*r,150)[3]
            if d!=None:oc+=(1-d/150)**1.3
        ambient.append(oc/72)
    return np.column_stack([V,normals,ambient])
def raster():
    global uvmap
    attr=ao_bake()
    pos=layout()
    uvmap=[]
    patches=defaultdict(list)
    for i,(name,uv) in enumerate(zip(C,UV)):
        x,y,w,h,r=pos[name]
        a=np.array(uv)
        if r:a=np.stack([1-a[:,1],a[:,0]],axis=1)
        uvmap.append((a*(w,h)+(x,y))/1024)
        patches[name].append(i)
    uvmap=np.array(uvmap)
    layer=body.data.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',uvmap.astype('f').reshape(-1))
    tex=np.zeros((1024,1024,3),np.float32)
    S=2 if 'draft' in args else 3
    for name,idx in patches.items():
        x,y,w,h,r=pos[name];x=int(x);y=int(y)
        image=np.zeros((S*h,S*w,9),np.float32)
        for i in idx:
            p=(uvmap[i]*1024-(x,y))*S-.5
            x0,y0=np.ceil(p.min(0)).astype(int);x1,y1=np.floor(p.max(0)).astype(int)+1
            iy,ix=np.mgrid[y0:y1,x0:x1]
            a,b,c=p
            det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(det)<1e-8:print('bad UV',i);continue
            u=((b[1]-c[1])*(ix-c[0])+(c[0]-b[0])*(iy-c[1]))/det
            v=((c[1]-a[1])*(ix-c[0])+(a[0]-c[0])*(iy-c[1]))/det
            m=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
            f=np.stack([u[m],v[m],1-u[m]-v[m]],1)
            image[iy[m],ix[m]]=f@np.column_stack([attr[F[i]],UV[i]])
        mask=(image[:,:,3:6]**2).sum(axis=2)>.02
        data=image[mask]
        data[:,3:6]/=np.maximum(.1,np.linalg.norm(data[:,3:6],axis=1)[:,None])
        color=np.zeros((S*h,S*w,3),np.float32)
        color[mask]=paint(name,*data.T)
        sub=mask.reshape(h,S,w,S).sum((1,3))
        tex[y:y+h,x:x+w]=color.reshape(h,S,w,S,3).sum((1,3))/np.maximum(1,sub[:,:,None])
    print('Coverage',np.count_nonzero(tex[:,:,0])/1024**2)
    mask=tex[:,:,0]>0
    for i in range(12):
        old=mask.copy()
        for dim in (0,1):
            for step in (-1,1):
                empty=np.roll(old,step,axis=dim)&~mask
                tex[empty]=np.roll(tex,step,axis=dim)[empty]
                mask|=empty
    tex[~mask]=[115,52,57]
    im=bpy.data.images.new('Rose',width=1024,height=1024,alpha=False)
    rgba=np.concatenate([np.clip(tex/255,0,1),np.ones((1024,1024,1))],axis=-1)
    im.pixels.foreach_set(rgba.astype('f').reshape(-1))
    im.filepath_raw=path('tmp/rose.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
    im.reload()
    mat=bpy.data.materials.get('wax') or bpy.data.materials.new('wax')
    tree=mat.node_tree;tree.nodes.clear()
    texNode=tree.nodes.new('ShaderNodeTexImage');texNode.image=im
    emit=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(texNode.outputs[0],emit.inputs[0])
    tree.links.new(emit.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    tree.nodes.active=texNode
    body.data.materials.append(mat)
    bpy.context.view_layer.update()
def uvcheck():
    # Match corners by vertex and UV, then group connected faces on the atlas.
    # Separate charts must fit inside separate padded packing rectangles.
    adj=defaultdict(list)
    signs=defaultdict(Counter)
    for i,(face,r) in enumerate(zip(F,uvmap.astype("f"))):
        triuv=list(zip(face,map(tuple,r)))
        for a,b in zip(triuv,triuv[1:]+triuv[:1]):
            adj[tuple(sorted((a,b)))].append(i)
        a,b,c=r
        signs[C[i]][int(np.sign((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])))]+=1
    groups=defaultdict(set)
    for faces in adj.values():
        for i in faces:groups[i].update(faces)
    unseen=set(range(len(F)));islands=Counter()
    while unseen:
        i=unseen.pop();islands[C[i]]+=1
        visit=[i]
        while visit:
            j=visit.pop()
            visit+=list(unseen&groups[j])
            unseen-=groups[j]
    print('UV seams',len(islands),'multiple islands',[(k,n) for k,n in islands.items() if n>1])
    print('UV inversions',[(k,dict(n)) for k,n in signs.items() if len(n)>1])
    assert all(k==1 for k in islands.values())
    assert all(len(s)==1 and 0 not in s for s in signs.values())
    bounds=[]
    for key in islands:
        vs=uvmap[np.array(C)==key]*1024
        bounds.append((key,vs.min((0,1)),vs.max((0,1))))
    smallest=min((max(np.max(a-d),np.max(c-b)),i,j) for i,a,b in bounds for j,c,d in bounds if i<j)
    print('Minimum rectangular UV separation',smallest)
    assert smallest[0]>=8
