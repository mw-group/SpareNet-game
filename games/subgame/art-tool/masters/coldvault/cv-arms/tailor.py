# Runs in make.py. Coordinates for the two costume rows of the atlas.
def page(box,xy):
    x,y,w,h=box
    return [(x+w*u,y+h*v) for u,v in xy]
def subdivide(cage,levels,rob,left):
    me=bpy.data.meshes.new(cage.name)
    me.from_pydata(cage.p,[],cage.f)
    uv=me.uv_layers.new(name='Pattern')
    uv.data.foreach_set('uv',np.array([[(u+.5)/4096,1-(v+.5)/4096] for f in cage.uv for u,v in f],'f').ravel())
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new('Tailor form',me);sc.collection.objects.link(ob)
    groups={}
    for k,w in enumerate(cage.weights):
        for key,value in w.items():
            if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
            groups[key].add([k],value,'REPLACE')
    mod=ob.modifiers.new('Quilt surface','SUBSURF')
    mod.levels=levels;mod.render_levels=levels;mod.uv_smooth='NONE';mod.use_limit_surface=True
    obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=bpy.data.meshes.new_from_object(obj)
    s=Shell(cage.name)
    # displacement in tailoring coordinates. Each panel owns its hem and two lines of welting.
    nv=len(m.vertices)
    uvs=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',uvs)
    idx=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',idx)
    uv=np.zeros((nv,2),'f');uv[idx]=uvs.reshape(-1,2)
    x=uv[:,0]*4096-.5;y=(1-uv[:,1])*4096-.5-2048*rob
    h=np.zeros(nv,'f')
    def bell(t,w=1):return np.exp(-(t/w)**2)
    def sat(t):return np.clip(t,0,1)
    def coords(x0,y0,w,h):
        u=(x-x0)/w;v=(y-y0)/h
        return u,v,sat(np.minimum.reduce([u,1-u,v,1-v])*48)
    u,v,mask=coords(*( (12,12,1920,2024) if left else (3344,12,740,738) ))
    a=(u-.5)*2*pi
    fabric=np.zeros(nv,'f')
    for i,(z,depth,span,th,drift) in enumerate([
      (.136,4,.031,2.2,.052),(.22,5,.025,-1.5,-.038),(.291,7,.027,.8,.071),
      (.34,7,.024,-1,.047),(.425,7,.029,2.7,-.065),(.484,6,.024,.1,-.049),
      (.55,5,.024,-1.8,.037),(.62,7,.033,1.2,.067),(.731,7,.027,-1.8,-.053),
      (.814,6,.023,.6,-.047),(.88,5,.021,2.5,.029),(.94,3,.014,-.3,-.026)]):
        t=a+th+(.23 if rob else 0)
        d=(v-z+drift*np.sin(t)+.012*np.cos(3*t+i))/span
        strength=sat(.48+.6*np.cos(t*2+i*.68))
        fabric+=depth*strength*(-bell(d,.6)+.68*bell(d+1.38,1.15)+.22*bell(d-1.03,.65))
    seam=np.minimum(abs(u-.16),abs(u-.68+.018*np.sin(v*8)))*335
    fabric+=1.65*bell(seam-2,2.3)-1.6*bell(seam,1.05)
    fabric+=2.6*np.sin(6*a+v*14)*sat((v-.62)*3.3)*sat((.96-v)*20)
    h+=mask*fabric*((.62 if left else .22)*(.33+.67*sat((.72-v)*12)) if rob else (.62 if left else .24))
    u,v,mask=coords(1956,12,1364,574);X=(u-.5)*212;Y=v*91
    d=Y-44+7*np.cos(X*.071)+.11*X
    e=Y-78+4*np.cos(X*.089)
    inside=sat(d/4)*sat(-e/4)*sat((52-abs(X))/7)
    diamond=(np.abs((Y+X*.92)%16-8)*np.abs((Y-X*.92)%16-8)/64)**.47
    h+=mask*((2.8*diamond+.45)*inside-1.1*bell(d,1.2)-.84*bell(e,1.4)+.88*bell(d-3,2)+.8*bell(e+3,2)
       +1.2*np.sin((Y+4*np.cos(X*.08))*.53)*bell(Y-13,14)-1.15*bell(Y-60-X*.21,1.6)*rob)
    for i in range(5):
        u,v,mask=coords(1956+i*430,1214,408,570);X=(u-.5)*66;Y=v*90
        line=abs(X)-9-1.1*np.sin(Y*.16)
        h+=mask*((.52*bell(line-1.3,1.7)-.53*bell(line,1.1))*sat((31 if rob else 69)-Y))
        for j in (27,32,55,60):
            d=Y-j-2.25*np.cos(X*.27+i*.4+j*.06)
            h+=mask*bell(X,14)*(.52*bell(d-2,1.45)-.68*bell(d,1.23))*(.55 if rob else 1)
    pp=np.empty((nv,3),'f');nn=np.empty_like(pp)
    m.vertices.foreach_get('co',pp.ravel());m.vertices.foreach_get('normal',nn.ravel())
    pp+=nn*h[:,None]
    m.vertices.foreach_set('co',pp.ravel());m.update()
    if levels>1:
        s.me=m
        bpy.data.objects.remove(ob,do_unlink=True)
        return s
    for vertex in m.vertices:
        g=sorted(vertex.groups,key=lambda q:-q.weight)[:4]
        g=[v for v in g if v.weight>.003]
        total=sum(v.weight for v in g)
        s.vert(vertex.co,{ob.vertex_groups[v.group].name:v.weight/total for v in g})
    uvs=uvs.reshape(-1,2)
    for f in m.polygons:s.face(f.vertices,[(4096*u-.5,4096*(1-v)-.5) for u,v in uvs[f.loop_start:f.loop_start+f.loop_total]])
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(m)
    return s
def watch(s,el,wrist,A,fore,hi):
    z=norm(V((-.34,0,1))-A*A.dot(V((-.34,0,1))))
    x=norm(A.cross(z));y=A
    center=mix(el,wrist,.913)+z*33.4
    n=128 if hi else 48
    profile=[(0,16.8),(1.5,19),(3,20),(6.1,20),(6.6,19.2),(7.3,20.7),(9.2,20.7),(10,20),(10.4,17.7),(10,16.7),(9.1,16.1),(9.1,15.5)]
    for j,(t,r) in enumerate(profile):
        ids=[];uv=[]
        for i in range(n):
            a=i*2*pi/n
            rr=r+(.35*(i%2) if j in (5,6) else 0)
            ids.append(s.vert(center+rr*(x*cos(a)+y*sin(a))+z*t,{fore:1}))
            uv.append((3876+r*9.65*cos(a),983-r*9.65*sin(a)))
        if j:
            for i in range(n):
                k=(i+1)%n
                s.face([ring[i],ring[k],ids[k],ids[i]],([lastUV[i],lastUV[k],uv[k],uv[i]] if j>=8 else rect(3044+i*1030/n,1808+(j-1)*30,1030/n,30)))
        if j==0:s.face(ids,[(3470+90*cos(i*2*pi/n),889-90*sin(i*2*pi/n)) for i in range(n)])
        if j==len(profile)-1:s.face(ids,uv)
        ring=ids;lastUV=uv
