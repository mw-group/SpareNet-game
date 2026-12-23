"""Closed low-detail silhouettes and projection of the finished near meshes."""
from stone import *
import paint

def far_slab(name):
    S=Skin(name+'-far')
    if name=='slab-a':
        z=-1.157
        bottom=[(-.85,-1.475),(1.01,-1.457),(1.47,-.44),(1.11,.99),(-.76,1.04),(-1.524,.03)]
        top=[(-.38,-1.041,3.33),(1.04,-1.05,3.07),(1.24,-.105,4.265),(.61,.53,2.95),(.64,1.418,4.0),(-.85,1.478,3.79),(-1.387,.49,2.92),(-.65,-.14,4.16)]
    else:
        z=-1.14
        bottom=[(-1.10,-2.302),(1.34,-2.29),(2.6,-1.21),(2.01,.898),(-1.48,1.583),(-2.423,-.71)]
        top=[(-1.03,-1.59,5.81),(.80,-1.618,6.11),(1.566,-.123,6.61),(2.249,1.17,5.10),(.63,2.1,5.83),(-.94,2.074,6.043),(-.871,1.23,5.17),(-2.31,.10,6.686)]
    bot=[S.pt(x,y,z) for x,y in bottom];cap=[S.pt(*p) for p in top]
    def blank(x,y,z):return (.1,.1)
    polygon(S,bot,(0,1),'base',blank)
    for i in range(6):
        j=(i+1)%6
        lo,hi=[(0,1),(1,2),(2,4),(4,5),(5,6),(6,8)][i] if name=='slab-a' else [(0,1),(1,2),(2,3),(3,5),(5,7),(7,8)][i]
        if hi-lo==1:S.face([bot[i],bot[j],cap[hi%8],cap[lo]])
        else:
            c=lo+1
            for k in range(lo,hi):
                S.face([bot[i if k<c else j],cap[k],cap[(k+1)%8]])
            S.face([bot[i],bot[j],cap[c]])
    for i in range(3):S.face([cap[-i],cap[i+1],cap[i+2],cap[-i-1]],'crown')
    return S.finish()
def far_heap():
    S=Skin('heap-far')
    # Put one edge of the silhouette at each walkable ledge.
    def ring(x,y,z):
        return [S.pt(x*u+.034,y*v-.051,z) for u,v in [(1,0),(.536,1),(-.56,.968),(-1,0),(-.52,-1),(.49,-.98)]]
    a=ring(4.575,3.565,-.60)
    b=ring(3.167,2.397,1.175)
    c=ring(2.282,1.798,1.295)
    d=[S.pt(x,y,2.774) for x,y in [(1.044,.775),(-.946,.79),(-1.098,-.79),(.952,-.779)]]
    S.face(a,'base',[(0,0)]*6);S.face(d,'crown')
    for i in range(6):
        j=(i+1)%6
        S.face([a[i],a[j],b[j],b[i]])
        S.face([b[i],b[j],c[j],c[i]])
        k=[0,0,1,2,2,3,4]
        S.face([c[i],c[j],d[k[j if j else 6]%4]]+([d[k[i]]] if k[i+1]!=k[i] else []))
    return S.finish()
def far_wall(name):
    S=Skin(name+'-far')
    if name=='wall-long':
        ridge=[(-3,3.38),(-1.89,3.383),(-1.69,3.12),(-.87,3.143),(-.673,3.37),(.49,3.38),(.727,3.09),(1.62,3.14),(1.914,3.357),(2.925,3.371),(3.022,3.24)]
        ridge[0]=(-3.023,3.38)
    else:ridge=[(-1.61,4.44),(-1.489,4.58),(-.19,4.613),(.014,4.226),(.19,4.33),(.852,4.25),(1.005,4.33),(1.49,4.39),(1.61,4.21)]
    rows=[]
    for s in (-1,1):
        L=[S.pt(x,.51*s,z) for x,z in ridge]
        a,b=[S.pt(x,.548*s,-1.005) for x in [ridge[0][0],ridge[-1][0]]]
        polygon(S,[a]+L+[b],(0,2),'wall',lambda *p:(0,0))
        rows.append([a]+L+[b])
    for i in range(len(L)+2):
        S.face([rows[0][i-1],rows[0][i],rows[1][i],rows[1][i-1]],'base' if i==0 else 'end' if i==1 or i==len(L)+1 else 'crown')
    return S.finish()
def far_arch():
    S=Skin('arch-far');ribs=[]
    for s in (-1,1):
        O=[S.pt(s*1.59,y,deck(y)+.566) for y in (-6.07,-3.06,0,3.06,6.07)]
        I=[S.pt(s*1.23,y,deck(y)+.566) for y in (-6.07,-3.06,0,3.06,6.07)]
        D=[S.pt(s*1.23,y,deck(y)-.039) for y in np.linspace(-6.07,6.07,7)]
        B=[S.pt(s*1.487,-6.07,-1.3)]+[S.pt(s*1.487,3.636*sin(i*pi/6),-1.3+2.654*cos(i*pi/6)) for i in range(-3,4)]+[S.pt(s*1.487,6.07,-1.30)]
        for i in range(4):S.face(O[i:i+2]+I[i:i+2][::-1],'crown')
        polygon(S,O+B[::-1],(1,2),'wall',lambda *p:(0,0))
        polygon(S,I+D[::-1],(1,2),'inner',lambda *p:(0,0))
        ribs.append((O,I,D,B))
    for k,key in [(2,'deck'),(3,'vault')]:
        a,b=ribs[0][k],ribs[1][k]
        for i in range(len(a)-1):S.face(a[i:i+2]+b[i:i+2][::-1],key)
    for e in [0,-1]:
        rim=[[r[i][e] for i in (3,0,1,2)] for r in ribs]
        polygon(S,rim[0]+rim[1][::-1],(0,2),'end',lambda *p:(0,0))
    return S.finish()

# Draw the surface colour into small orthogonal maps. Supersample triangles, then
# extend the colour of the outermost fragments, including into the gutters.
def ortho(A,S,box,axes):
    x,y,r,b=box
    w,h=r-x-10,b-y-10
    ss=3;W=w*ss;H=h*ss
    pos=S.v[:,[abs(k)-1 for k in axes]]*np.sign(axes)
    mn=pos.min(0);span=np.ptp(pos,axis=0)
    pos[:,:2]=(pos[:,:2]-mn[:2])/span[:2]*[W,H]
    zbuf=np.zeros((H,W))-1.e5
    tex=np.zeros((H,W,2))
    for j,t in enumerate(pos[S.f]):
        x0,y0=t[:,:2].min(0).astype(int)
        x1,y1=np.ceil(t[:,:2].max(0)).astype(int)
        if x1<=x0 or y1<=y0:continue
        u,v=np.meshgrid(np.arange(x0,x1)+.5-t[0,0],np.arange(y0,y1)+.5-t[0,1])
        (a,c,d),(e,f,g)=t[1:]-t[0];m=a*f-c*e
        if abs(m)<1e-7:continue
        p=(f*u-e*v)/m;q=(a*v-c*u)/m
        z=t[0,2]+d*p+g*q; sl=np.s_[y0:y1,x0:x1]
        mask=(p>=0)&(q>=0)&(p+q<=1)&(z>zbuf[sl])
        if mask.any():
            st=S.t[j]
            tex[sl][mask]=st[0]+(st[1]-st[0])*p[mask,None]+(st[2]-st[0])*q[mask,None]
            zbuf[sl][mask]=z[mask]
    pix=paint.sample(A,tex[:,:,0]-.5,tex[:,:,1]-.5)
    valid=(zbuf>-1.e5)
    D=(pix*valid[...,None]).reshape(h,ss,w,ss,3).sum((1,3))
    count=valid.reshape(h,ss,w,ss).sum((1,3))
    D/=np.maximum(count,1)[...,None]
    valid=count>0
    for _ in range(max(h,w)):
        if valid.all():break
        mask=np.pad(valid,1)
        colors=np.pad(D,((1,1),(1,1),(0,0)))
        n=mask[2:,1:-1].astype(int)+mask[:-2,1:-1]+mask[1:-1,2:]+mask[1:-1,:-2]
        C=colors[2:,1:-1]+colors[:-2,1:-1]+colors[1:-1,2:]+colors[1:-1,:-2]
        D=np.where(valid[...,None],D,C/np.maximum(1,n[...,None]))
        valid|=n>0
    # Restore the contrast lost to bilinear sampling at 512.
    Q=np.pad(D,((2,2),(2,2),(0,0)),mode='edge')
    blurred=(Q[:-4,2:-2]+Q[4:,2:-2]+Q[2:-2,:-4]+Q[2:-2,4:])*.25
    D+=np.clip(.91*(D-blurred),-36,40)
    A[y:b,x:r]=np.pad(D,((5,5),(5,5),(0,0)),mode='edge')
    def project(V):
        uv=(V[:,[abs(k)-1 for k in axes[:2]]]*np.sign(axes[:2])-mn[:2])/span[:2]
        return np.clip(uv,.002,.998)*[w-1,h-1]+[x+5.5,y+5.5]
    return project
def lods(group,A):
    near={s.name:s for s in group}
    L=[far_slab('slab-a'),far_slab('slab-c'),far_wall('wall-long'),far_wall('wall-end'),far_arch(),far_heap()]
    for S in L:
        name=S.name[:-4];s=near[name]
        def image(box,view):return ortho(A,s,box,view)
        face=(1,-3,-2);back=(1,-3,2);side=(2,-3,1)
        if name.startswith('slab'):
            dy=864 if name=='slab-a' else 944
            dx=546 if name=='slab-a' else 616
            fr=image((352,dy,416,dy+80),face);sd=image((416,dy,482,dy+80),side);bk=image((482,dy,546,dy+80),back)
            top=image((dx,960,dx+70,1024),(1,-2,3))
        if name=='wall-end':
            fr=image((686,864,790,974),face)
            top=image((686,974,790,1004),(1,-2,3))
        if name=='wall-long':
            fr=image((546,864,686,960),face)
            top=image((790,1000,1024,1024),(1,-2,3))
        if name=='arch':
            fr=image((790,864,1024,947),side);top=image((790,947,1024,1000),(2,-1,3))
        if name=='heap':top=image((900,750,1024,864),(1,-2,3))
        for i,t in enumerate(S.f):
            v=S.v[t];k=S.keys[i];n=np.cross(v[1]-v[0],v[2]-v[0])
            if name.startswith('slab'):
                if k=='crown':
                    tex=top(v)
                elif abs(n[0])>abs(n[1]):tex=sd(v)
                else:tex=(fr if n[1]<0 else bk)(v)
            elif name.startswith('wall'):
                tex=fr(v)
                if k=='end':tex[:,0]=616+v[:,1]*15;tex[:,1]=932-(v[:,2]+1.005)*10
                if k=='crown':tex=top(v)
            elif name=='heap':tex=top(v)
            else:
                tex=fr(v)
                if k=='deck':tex=top(v)
                if k=='crown' or k=='inner':
                    tex=top(v);tex[:,1]=953.2+((v[:,0]**2-1.49)*2 if k=='crown' else (deck(v[:,1])+.57-v[:,2])*8)
                if k=='vault':tex=np.column_stack([770+v[:,0]*3.5,920-v[:,1]*4.0])
                if k=='end':tex[:,0]=818+v[:,0]*9
            if k=='base' or abs(np.linalg.det(tex[1:]-tex[:1]))<.0001:
                if k=='base':tex=np.array([[767,931],[778,917],[781,928]],float)
                else:tex[0]+=[1.22,.2];tex[1]+=[0,1.27]
            S.t[i]=tex
    return L
