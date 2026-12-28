# Texture-space bake. Interpolate the signed sculpt attributes and soft
# occlusion, then paint the patterns and expression features at texel resolution.
def occlusion():
    if 'fast' in args:return np.ones(len(P))*.91
    out=[]
    samples=96
    for p,n in zip(P,N):
        ori=Vector(p*.001)+Vector(n)*.0012
        nv=Vector(n)
        u=nv.orthogonal().normalized();v=nv.cross(u)
        total=0
        for k in range(samples):
            a=k*2.399963
            b=sqrt((k+.5)/samples)
            d=nv*sqrt(1-b*b)+b*(u*cos(a)+v*sin(a))
            hit=bvh.ray_cast(ori,d,.175)[3]
            if hit!=None:total+=1/(1+(hit/.084)**2)
        out.append(1-total/samples)
    return np.array(out)
ao=occlusion()
print('bake')
canvas=np.zeros((1024,1024,3))
attr=np.column_stack((P,N,ao))
maps=np.zeros((1024,1024,7))
for t in mesh.loop_triangles:
    a,b,c=np.array([tuple(uvlayer.data[l].uv) for l in t.loops])*1024-.5
    p,q,r=t.vertices
    x0,y0=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
    x1,y1=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
    y,x=np.mgrid[y0:y1+1,x0:x1+1]
    ab=b-a;ac=c-a
    det=ab[0]*ac[1]-ab[1]*ac[0]
    assert abs(det)>.001
    g=((x-a[0])*ac[1]-(y-a[1])*ac[0])/det
    h=((y-a[1])*ab[0]-(x-a[0])*ab[1])/det
    ok=(g>=-1e-6)&(h>=-1e-6)&(g+h<=1.000001)
    maps[y[ok],x[ok]]=attr[p]+g[ok,None]*(attr[q]-attr[p])+h[ok,None]*(attr[r]-attr[p])
def paint(t,x0,y0,w,h):
    global x,y,z,nx,ny,nz,occ,u,v,a,C,L,noise,rand,sun
    Y,X=np.mgrid[y0:y0+h,x0:x0+w]
    x,y,z,nx,ny,nz,occ=maps[Y,X].transpose(2,0,1)
    size=np.maximum(.001,np.sqrt(nx*nx+ny*ny+nz*nz))
    nx/=size;ny/=size;nz/=size
    u=(X+.5-x0)/w;v=(Y+.5-y0)/h
    if t=='curl':v,u=u,v
    a=abs(x)
    sun=-.42*nx-.46*ny+.76*nz
    L=np.clip(.6+.52*sun,0,1)
    rand=np.random.default_rng(348)
    noise=rand.normal(0,1,x.shape)
    C=np.zeros((*x.shape,3))+[255,167,137]
    pigment(t)
    canvas[Y,X]=C/255
run('paint.py')
for t,r in rects.items():paint(t,*r)
ok=maps[:,:,6]>0
for _ in range(6):
    for ax,step in ((0,1),(1,-1),(0,-1),(1,1)):
        change=np.roll(ok,step,axis=ax)&~ok
        canvas[change]=np.roll(canvas,step,axis=ax)[change]
        ok[change]=True
saveimg('tmp/plush.jpg',canvas,'JPEG',99)
