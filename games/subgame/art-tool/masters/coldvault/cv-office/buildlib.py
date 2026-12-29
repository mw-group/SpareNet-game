from mathutils.geometry import delaunay_2d_cdt
def rr(x,X,y,Y,r,n=3):
    if HIGH:n*=3
    return [(a+r*cos(j*pi/2+i*pi/(2*n)),b+r*sin(j*pi/2+i*pi/(2*n))) for a,b,j in [(X-r,y+r,-1),(X-r,Y-r,0),(x+r,Y-r,1),(x+r,y+r,2)] for i in range(n+1)]
def bevelrect(x,X,y,Y,z,r,n=3):
    p=rr(x,X,y,Y,r,n)
    return [(a,b,z) for a,b in p[-1:]+p[:-1]]
def panel(x,X,y,z,Z,r,n=3):return [(a,y,b) for a,b,c in bevelrect(x,X,z,Z,0,r,n)]
def chart(p,ax=1):
    i,j=[a for a in range(3) if a!=ax]
    a,b=min(v[i] for v in p),min(v[j] for v in p)
    w,h=max(v[i] for v in p)-a,max(v[j] for v in p)-b
    return lambda q:((q[i]-a)/w,1-(q[j]-b)/h)
def project(p,q,m,ax=1):
    fn=chart(p,ax)
    for i in range(len(p)):
        a=[p[i-1],p[i],q[i],q[i-1]]
        F(a,m,list(map(fn,a)))
def perforate(loop,holes,m,ax=1,fn=None):
    # Cut mounting openings before joining the hardware, keeping the underlying grain continuous.
    if not fn:fn=chart(loop,ax)
    if not holes:return F(loop,m,list(map(fn,loop)))
    pts=[];ps=[];groups=[]
    for ring0 in [loop]+holes:
        groups.append(list(range(len(pts),len(pts)+len(ring0))))
        pts.extend(ring0)
        ps.extend([Vector([v[i] for i in range(3) if i!=ax]) for v in ring0])
    vv,ee,ff,oid,_,_=delaunay_2d_cdt(ps,[],groups,1,.00000015)
    def inside(X,Y,inds):
        hit=False
        for k,j in enumerate(inds):
            a,b=ps[inds[k-1]];c,d=ps[j]
            if (b>Y)!=(d>Y) and X<(c-a)*(Y-b)/(d-b)+a:hit=not hit
        return hit
    for face in ff:
        pt=sum((vv[j] for j in face),Vector((0.,0.)))/len(face)
        if any(inside(*pt,g) for g in groups[1:]):continue
        poly=[pts[oid[j][0]] for j in face]
        F(poly,m,list(map(fn,poly)))
def repeating(p,q,m,parts):
    n=len(p)
    for i in range(n):
        j=(i+1)%n; k=math.floor(i*parts/n);a=round(k*n/parts);b=round((k+1)*n/parts)
        u=(i-a)/(b-a);v=(i+1-a)/(b-a)
        F([p[i],p[j],q[j],q[i]],m,[(u,1),(v,1),(v,0),(u,0)])
def arc_ring(p,q,m):
    d=[math.dist(a,b) for a,b in zip(p,p[1:]+p[:1])]
    ring(p,q,m,wrap=list(np.r_[0,np.cumsum(d)]/sum(d)))
def lens(x,y,z,r,dep,mat='lamp',n=12,side=-1):
    # Pressed socket and convex jewel
    return turn(x,z,[(y,r),(y+side*dep*.28,r),(y+side*dep*.41,r*.82),(y+side*dep*.42,r*.71),(y+side*dep*.87,r*.67),(y+side*dep,r*.5)],n,['iron','rim','void',mat,mat],mat,None,1,wraps=range(5))[0]
def plug(x,y,z,r,d,tex='hub',n=16):
    return turn(x,z,[(y,r),(y-d*.55,r),(y-d,r*.83)],n,['iron','rim'],tex,None,1,wraps=[0,1])[0]
def slit(x,X,y,z,h,back=False):
    sign=1 if back else -1
    p=front(x,X,y,z,z+h)
    # Flared louvers are raised out of the door. Each lower edge returns to a dark throat.
    q=front(x+.009,X-.009,y+.021*sign,z+.004,z+.015)
    r=front(x+.017,X-.017,y+.024*sign,z+.005,z+.012)
    ring(p,q,['void','shade','edge','shade'])
    ring(q,r,['void','lip','edge','lip']);cap(r,'edge',1)
    return p
def grip(x,y,z,w=.154,h=.035):
    # One folded cup pull with an undercut return
    def edge(d,w0,lo,hi,r):
        return panel(x-w*w0,x+w*w0,y-d,z+lo*h,z+hi*h,r,3)
    p=edge(0,.5,-.57,.57,.009)
    q=edge(.008,.494,-.54,.56,.008)
    r=edge(.012,.448,-.04,.48,.006)
    s=edge(.029,.434,-.29,.34,.007)
    t=edge(.034,.397,-.52,.18,.007)
    v=edge(.038,.375,-.48,.09,.006)
    for a,b,m in [(p,q,'iron'),(q,r,'steel'),(r,s,'nickel'),(s,t,'rim'),(t,v,'steel')]:
        ring(a,b,m)
    cap(v,'nickel',1)
    return p
def cupboard_pull(x,y,z,h=.117,vertical=False):
    # swept solid steel handle with genuine open grip
    def plane(a,b,c):return (x+c,y-b,z+a) if vertical else (x+a,y-b,z+c)
    path=[(-h*.5,0,0),(-h*.5,.022,0)]
    for i in range(1,5):
        a=i*pi/8
        path.append((-h*.5+.018*(1-cos(a)),.022+.018*sin(a),a))
    holes=[];prev=None
    for t,d,ang in path+[(-t,d,pi-ang) for t,d,ang in reversed(path)]:
        ring0=[plane(t+.0105*cos(a)*cos(ang),d-.0105*cos(a)*sin(ang),.0105*sin(a)) for a in np.arange(8 if not HIGH else 20)*(pi/(4 if not HIGH else 10))]
        if not prev:holes.append(ring0)
        else:arc_ring(prev,ring0,'steel')
        prev=ring0
    return holes+[prev]
def fold_edges(bm,name):
    threshold={'chair':.043,'fume':.24,'board':.15}.get(name,.22)
    edges=[e for e in bm.edges if e.is_manifold and e.calc_length()>threshold and e.is_convex and 1.2<e.calc_face_angle(0)<1.9 and min(b.calc_length() for v in e.verts for b in v.link_edges)>.008]
    if name in ('bench-lab','board'):edges=[e for e in edges if abs((e.verts[0].co-e.verts[1].co).normalized().z)>.999]
    uvset=bm.loops.layers.uv.active
    if not edges:return
    amount=.002 if name=='board' else .003 if name=='chair' else .005
    new=bmesh.ops.bevel(bm,geom=edges,offset=amount,segments=6 if HIGH else 2,profile=.5,affect='EDGES',clamp_overlap=True)
    bm.normal_update()
    for face in new['faces']:
        if not face.is_valid:continue
        main=max(face.edges,key=lambda e:e.calc_length())
        along=(main.verts[0].co-main.verts[1].co).normalized()
        across=face.normal.cross(along).normalized()
        center=face.calc_center_median()
        for loop in face.loops:
            d=loop.vert.co-center
            loop[uvset].uv=uv('steel' if name=='chair' else 'edge',.5+.82*d.dot(along)/main.calc_length(),.5+29*d.dot(across))
def reproject(bm,name):
    # After bevel, rebuild distorted trim charts on the new planar triangles.
    layer=bm.loops.layers.uv.active
    def lookup(x,y):
        for k,(u,v,w,h) in tiles.items():
            if u<x<u+w and v<y<v+h:return k
    for face in bm.faces:
        cs=[(loop[layer].uv.x*4096,(1-loop[layer].uv.y)*4096) for loop in face.loops]
        ids=[lookup(*c) for c in cs]
        (a,b),(c,d),(e,f)=cs
        area=abs((a-c)*(b-f)-(a-e)*(b-d))*.5
        if None not in ids and len(set(ids))==1 and area>face.calc_area()*1202**2:continue
        target=Counter(k for k in ids if k!=None).most_common(1)
        target=target[0][0] if target else 'edge'
        main=max(face.edges,key=lambda e:e.calc_length())
        axis=(main.verts[1].co-main.verts[0].co).normalized()
        side=face.normal.cross(axis).normalized()
        coords=[(v.co.dot(axis),v.co.dot(side)) for v in face.verts]
        a,b=min(x for x,y in coords),min(y for x,y in coords)
        w=max(x for x,y in coords)-a;h=max(y for x,y in coords)-b
        W,H=tiles[target][2:]
        if w*h*1204**2>W*H*.8:target='steel' if name=='chair' else 'sea'
        W,H=tiles[target][2:]
        dx=min(.91,1530*w/W);dy=min(.89,max(.06,(w*h*1330**2)/(W*H*dx)))
        for loop,(x,y) in zip(face.loops,coords):
            loop[layer].uv=uv(target,.5+dx*((x-a)/w-.5),.5+dy*((y-b)/max(1e-10,h)-.5))
