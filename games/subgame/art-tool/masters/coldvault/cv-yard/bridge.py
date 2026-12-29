# Surface controls shared by the foundry and runtime meshes
def sides(n):return n*2 if HIGH else n
def turn(p,ax,rows,ks,n=16,start=None,end=None):
    p=Vector(p);ax=Vector(ax).normalized();u=ax.orthogonal().normalized();v=ax.cross(u)
    n=sides(n)
    rs=[[p+ax*t+r*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n)] for t,r in rows]
    for i,(a,b) in enumerate(zip(rs,rs[1:])):
        k=ks if isinstance(ks,str) else ks[i]
        band(a,b,k,split=isinstance(k,str) and tiles[k][4]==[0,0,1,1])
    for k,r in [(start,rs[0]),(end,rs[-1])]:
        if k:face(r,k)
def pathpipe(points,r,k,n=8,caps=False):
    ps=list(map(Vector,points));last=None;n=sides(n);rs=[]
    for i,p in enumerate(ps):
        d=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        u=d.orthogonal().normalized() if last is None else (last-last.dot(d)*d).normalized()
        last=u;v=d.cross(u)
        rs.append([p+(u*cos(j*tau/n)+v*sin(j*tau/n))*(r[i] if type(r)==list else r) for j in range(n)])
    for a,b in zip(rs,rs[1:]):band(a,b,k,split=True)
    if caps:face(rs[0],k);face(rs[-1],k)
def flange(o,U,V,w,h,r,d,depth,k,edge='iron',inside=None,n=3):
    # Radiused open stamping. U,V set the local plane and d points out.
    U,V,d,o=map(Vector,(U,V,d,o));rs=[]
    n=sides(n);b=min(h*.28,w*.28,r*.77)
    for dist,trim in [(0,0),(.7*depth,0),(depth,b*.24),(depth,b),(.68*depth,1.25*b),(0,1.25*b)]:
        rs.append([o+d*dist+U*(qx*(w-r)+(r-trim)*cos(t))+V*(qy*(h-r)+(r-trim)*sin(t))
                   for j,(qx,qy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
                   for t in [j*pi/2+pi/2*l/n for l in range(n+1)]])
    for a,b,key in zip(rs,rs[1:],['gasket',edge,k,edge,'gasket']):band(a,b,key)
    if inside:face(rs[-1],inside)
def bolt(p,d,r,k='bolt',n=6):
    turn(p,d,[(0,r),(r*.43,r),(r*.74,r*.79)],['iron','galv'],n,end=k)
def extrude(p,U,V,D,w,h,c,k,edge=None,caps=True):
    p,U,V,D=map(Vector,(p,U,V,D))
    def plane(w,h,c):return [p+U*x+V*y for x,y,_ in ring(0,0,0,w,h,c)]
    l=plane(w,h,c);rs=[l,[q+.78*D for q in l],[q+D for q in plane(w-c*.27,h-c*.27,c*.8)]]
    levels(rs,[edge or k,k],(edge or k) if caps else None,k)
def soften(bm,angle):
    bm.normal_update()
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(4)<angle
def finish():
    if subset and asset not in subset:return
    dims=spec[asset][:3]
    verts=np.array(vs);lo=verts.min(0);hi=verts.max(0)
    verts=(verts-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*dims/(hi-lo)
    me=bpy.data.meshes.new(asset+('.master' if HIGH else ''))
    me.from_pydata(verts.tolist(),[],fs)
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    me.uv_layers.new().data.foreach_set("uv",np.array(uvs,dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(me)
    # split the few T-junctions on the perimeter of the coachwork
    if asset in ['van-police','truck-robbers','car-wreck','booth']:
        bd=[e for e in bm.edges if e.is_boundary];bv=list({v for e in bd for v in e.verts})
        if bv:
            pts=np.array([v.co for v in bv])
            for edge in bd:
                if not edge.is_valid:continue
                a,b=edge.verts;vv=np.array(b.co)-np.array(a.co);dist=np.linalg.norm(vv)
                if dist<.033:continue
                dt=pts-np.array(a.co);u=(dt@vv)/dist**2
                ii=np.flatnonzero((u>.00001)&(u<.99999)&(np.sum((dt-u[:,None]*vv)**2,axis=1)<2.e-12))
                start=0
                for j in sorted(ii,key=lambda j:u[j]):
                    _,a=bmesh.utils.edge_split(edge,a,float((u[j]-start)/(1-start)));start=u[j]
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.5e-6)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1.e-10],context='FACES')
    if HIGH:
        master(bm,me)
        return
    inspect(bm,vs,asset)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
    # legalize zero-area projections along the returns of sheet metal
    layer=bm.loops.layers.uv.active;bad=0
    for f in bm.faces:
        l=list(f.loops);a,b,c=[q[layer].uv.copy() for q in l]
        if abs((b-a).cross(c-a))<1.e-10:
            k='patina' if asset=='car-wreck' else 'iron'
            for q,xy in zip(l,rect(k)):q[layer].uv=xy
            bad+=1
    grid_seams(bm)
    soften(bm,radians(51 if asset.startswith('rock') else 38))
    todo=set(bm.verts);sizes=[]
    while todo:
        q=[todo.pop()];n=1
        while q:
            v=q.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in todo:q.append(w);todo.remove(w);n+=1
        sizes.append(n)
    print(asset,len(bm.faces),'/',spec[asset][3],'shells',len(sizes),'multi',sum(1 for e in bm.edges if len(e.link_faces)>2),'bad',bad,flush=True)
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(asset,me);scene.collection.objects.link(ob)
    objs[asset]=ob;stats[asset]=[len(me.polygons),len(sizes),dims,spec[asset][3]]
    labels=remap(me)
    if not set(args)&{"draft","reuse","layout"}:transfer(me,labels)
