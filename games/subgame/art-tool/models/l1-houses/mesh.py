# Each chart returns a 3D point and an independent pair of texel coordinates.
models={}; stats={}; lids={};ground={}
def start(name,base=-.6):
    global name_now,bm,layer,points,detail
    log('Building',name)
    name_now=name;ground[name]=base
    bm=bmesh.new();layer=bm.loops.layers.uv.new('UVMap')
    points={};detail=Counter()
def uv(n,u,v):
    x,y,w,h=rect[n]
    if min(u,v,1-u,1-v)<-.0001:detail[n+' outside']+=1
    return (x+w*min(1,max(0,u)),y+h*min(1,max(0,v)))
def tex(p,n,u,v):return (p,uv(n,u,v))
def raw(row):return [a[0] for a in row]
def face(seq,lit=0):
    vs=[]
    for p,t in seq:
        k=tuple(round(float(x),5) for x in p)
        if k not in points:points[k]=bm.verts.new(p)
        vs.append(points[k])
    try:f=bm.faces.new(vs)
    except:log(seq);raise
    f.material_index=lit
    for l,(_,t) in zip(f.loops,seq):l[layer].uv=(t[0]/1024,1-t[1]/1024)
    return f
def bridge(a,b,loop=False,lit=0):
    assert len(a)==len(b)
    for i in range(0 if loop else 1,len(a)):face([a[i-1],a[i],b[i],b[i-1]],lit)
def fill(ring,holes=(),axes=(0,2),project=None,extra=(),lit=0):
    # Cut apertures before welding. Coordinates for the CDT are local to the patch.
    pts=[];polys=[]
    for loop in [ring,*holes]:
        polys.append(list(range(len(pts),len(pts)+len(loop))))
        pts.extend(loop)
    pts.extend(extra)
    xy=[Vector(project(p,t) if project else (p[axes[0]],p[axes[1]])) for p,t in pts]
    vv,_,ff,src,_,_=mathutils.geometry.delaunay_2d_cdt(xy,[],polys,3,.000005,True)
    for f in ff:
        if any(len(src[i])!=1 for i in f):raise ValueError(('cdt overlap',[(vv[i][:],src[i]) for i in f],xy))
        if holes:
            x,y=sum((vv[i] for i in f),Vector((0,0)))/3
            def inside(seq):
                hits=0
                for j,k in enumerate(seq):
                    u,v=xy[seq[j-1]];a,b=xy[k]
                    if (v>y)!=(b>y) and x<u+(y-v)*(a-u)/(b-v):hits+=1
                return hits%2
            if any(inside(poly) for poly in polys[1:]):continue
        face([pts[src[i][0]] for i in f],lit)
def quad(seq,n='beam',u=0,v=0,w=1,h=1,lit=0):
    face([tex(p,n,u+a*w,v+b*h) for p,a,b in zip(seq,[0,1,1,0],[0,0,1,1])],lit)
def band(a,b,n='beam',v=0,h=1,loop=False,span=3,off=0,lit=0):
    # Mirror whole lengths at a timber joint
    if loop:a=a+[a[0]];b=b+[b[0]]
    total=off
    for i in range(1,len(a)):
        length=max((Vector(r[i])-Vector(r[i-1])).length for r in [a,b])
        d=min(1,max(.1,length/span))
        if total+d>1:total=0
        quad([a[i-1],a[i],b[i],b[i-1]],n,total,v,d,h,lit)
        total+=d
def capxy(seq,n='beam',lit=0):
    x,y,_=np.min(seq,0);w,h,_=np.ptp(seq,axis=0)
    face([tex(p,n,(p[0]-x)/w,(p[1]-y)/h) for p in seq],lit)
def geomring(x,y,w,d,e):
    return [(x+u,y+v) for u,v in [(-w+e,-d),(w-e,-d),(w,-d+e),(w,d-e),(w-e,d),(-w+e,d),(-w,d-e),(-w,-d+e)]]
def components(fs):
    pool=set(fs);parts=[]
    while pool:
        todo=[pool.pop()];c=[]
        while todo:
            f=todo.pop();c.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in pool:todo.append(g);pool.remove(g)
        parts.append(c)
    return parts
def finish():
    n=name_now
    bm.normal_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    for group in components(bm.faces):
        if sum(f.normal.z*f.calc_area()*(f.calc_center_median().z-ground[n]) for f in group)<0:
            bmesh.ops.reverse_faces(bm,faces=group)
    bm.normal_update()
    bad=[e for e in bm.edges if not e.is_manifold and ('far' in n or not e.is_boundary or any(v.co.z>-.025+.00001 for v in e.verts))]
    short=[e for e in bm.edges if e.calc_length()<.05999]
    for k,errs in [('OPEN',bad),('SHORT',short)]:
        if errs:log(k,len(errs),[[tuple(round(x,4) for x in v.co) for v in e.verts] for e in errs[:30]])
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<.86
    stats[n]=[len(bm.faces)]+[len(components([f for f in bm.faces if f.material_index==i])) for i in [0,1]]
    log(n,stats[n],detail,'open bottom',sum(e.is_boundary for e in bm.edges))
    me=bpy.data.meshes.new(n)
    bm.to_mesh(me);bm.free();me.update()
    fit_trims(me,'-far' in n)
    models[n]=me
