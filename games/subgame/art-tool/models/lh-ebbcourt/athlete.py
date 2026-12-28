from form import *
import bmesh,bpy,mathutils
from mathutils import Vector,Matrix
from collections import Counter,defaultdict
def makegeo():
    forms();tune()
    # fit the rig without rescaling bones
    top=max(x[2] for x in P)
    for x in P:x[2]-=(top-1783.203125)*ramp(1680,top,x[2])
    mesh=bpy.data.meshes.new('soft')
    mesh.from_pydata(np.array(P)/1000,[],F)
    mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    print('nonmanifold',[(e.index,[v.index for v in e.verts]) for e in bm.edges if not e.is_manifold][:40])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for e in bm.edges:
        a,b=[v.index for v in e.verts]
        e.seam=(edge(a,b) in cuts or len(set(G[f.index] for f in e.link_faces))>1)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new('soft',mesh);scene.collection.objects.link(ob)
    for o in scene.objects:o.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    for bone in arm.data.bones:
        vg=ob.vertex_groups.new(name=bone.name)
        for i,w in enumerate(W):
            if bone.name in w:vg.add([i],w[bone.name],'REPLACE')
    ob.parent=arm;ob.modifiers.new('Rig','ARMATURE').object=arm
    return ob
def check(mesh):
    tr=mathutils.bvhtree.BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    pairs=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i])&set(F[j])]
    print('intersections',len(pairs),Counter((G[i],G[j]) for i,j in pairs).most_common(30),pairs[:12])
    assert not pairs
def build(context):
    for name in ("scene","arm","old","screen","dupe","args","math"):globals()[name]=context[name]
    if 'sheet' in args:sheet(None);return
    old.name='previous';old.data.name='previous';old.hide_render=True
    ob=makegeo();check(ob.data);near(ob)
    bpy.context.view_layer.update()
    ob.hide_render=True
    if 'clay' in args:
        screen('tmp/sculpt',[dupe(ob,a,x) for a,x in zip([0,-85,180,36],[-1.05,-.34,.32,1.04])],height=1.95,w=1640,h=1100,vertex=True)
        screen('tmp/portrait',[dupe(ob,a,x) for a,x in zip([0,-90,136],[-.51,0,.51])],(0,0,1.55),.59,1600,580,True)
        return
    finish(ob)
def uv(ob):
    mesh=ob.data
    mesh.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.0001)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    data=mesh.uv_layers.active.data
    for p,g in zip(mesh.polygons,G):
        fac=2.15 if g=='face' else 1.38 if g in ['bloom','bun'] else 1.12 if g.startswith(('roll','shorts','ear','jersey')) else .95
        for i in p.loop_indices:data[i].uv*=fac
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00425,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh.calc_loop_triangles()
    A=Counter();neg=Counter()
    uvs=np.array([d.uv[:] for d in mesh.uv_layers.active.data])*1024
    for t in mesh.loop_triangles:
        a,b,c=uvs[list(t.loops)]
        det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if det<=0:neg[G[t.polygon_index]]+=1
        A[G[t.polygon_index]]+=int(det*.5)
    print('pixels',sum(A.values()), 'inverted',neg)
import hashlib,os
def prepare(ob):
    mesh=ob.data
    key=hashlib.sha1((repr(F)+repr(G)+repr(sorted(cuts))).encode()+np.array(P).tobytes()).hexdigest()[:10]
    path='tmp/map'+key+'.npz'
    if os.path.exists(path) and args and 'repack' not in args:
        data=np.load(path)
        layer=mesh.uv_layers.new()
        layer.data.foreach_set('uv',data['uv'].ravel())
        mesh.update()
        return data['ao']
    uv(ob)
    ao=occlude(mesh)
    np.savez(path,ao=ao,uv=np.array([d.uv[:] for d in mesh.uv_layers.active.data],np.float32))
    return ao
def occlude(mesh):
    tr=mathutils.bvhtree.BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    ao=[]
    dirs=[]
    for i in range(144):
        h=1-(2*i+1)/144
        b=i*2.39996;r=math.sqrt(1-h*h)
        dirs.append(Vector([r*math.cos(b),r*math.sin(b),h]))
    for v in mesh.vertices:
        a=b=0
        p=v.co+v.normal*.001
        for d in dirs:
            w=v.normal.dot(d)
            if w<.02:continue
            b+=w
            _,_,j,l=tr.ray_cast(p,d,.24)
            if j!=None:a+=w*(1-l/.24)**1.7
        ao.append(1-a/max(.001,b))
    return np.array(ao)
def bake(mesh,ao,size=1024):
    import paint
    mesh.calc_loop_triangles()
    uv=np.array([d.uv[:] for d in mesh.uv_layers.active.data])*size
    ids=np.full((size,size),-1,dtype=np.int32)
    pts=np.zeros((size,size,7),dtype=np.float32)
    vn=np.c_[P,np.array([v.normal[:] for v in mesh.vertices]),ao]
    area=0;dup=Counter()
    for t in mesh.loop_triangles:
        a,b,c=uv[list(t.loops)]
        x0,y0=np.maximum(0,np.floor(np.min([a,b,c],axis=0)).astype(int))
        x1,y1=np.minimum(size,np.ceil(np.max([a,b,c],axis=0)).astype(int))
        u,v=b-a,c-a
        det=u[0]*v[1]-u[1]*v[0];area+=abs(det)*.5
        if abs(det)<.000001:continue
        y,x=np.mgrid[y0:y1,x0:x1]
        X=x+.5-a[0];Y=y+.5-a[1]
        U=(X*v[1]-Y*v[0])/det;V=(u[0]*Y-u[1]*X)/det
        mask=(U>=0)&(V>=0)&((U+V)<=1)
        ix=y[mask],x[mask]
        collisions=ids[ix];collisions=collisions[collisions>=0]
        if collisions.size:dup[(G[t.polygon_index],G[collisions[0]])]+=len(collisions)
        ids[ix]=t.polygon_index
        A,B,C=vn[list(t.vertices)]
        pts[ix]=A+U[mask][:,None]*(B-A)+V[mask][:,None]*(C-A)
    print('atlas',area/size**2,dup)
    img=np.zeros((size,size,3),np.float32)
    pix=ids>=0
    tags=np.array(T)[ids[pix]];gs=np.array(G)[ids[pix]];p=pts[pix]
    col=np.zeros((len(tags),3),np.float32)
    for tag in np.unique(tags):
        pick=tags==tag
        col[pick]=paint.surface(tag,gs[pick],p[pick])
    img[pix]=col
    for step in range(round(9*size/1024)):
        halo=np.zeros_like(img);ws=np.zeros((size,size),np.float32)
        for j,k in [(-1,0),(1,0),(0,-1),(0,1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            halo+=np.roll(img,(j,k),(0,1));ws+=np.roll(pix,(j,k),(0,1))
        fill=(ws>0)&~pix
        img[fill]=halo[fill]/ws[fill][:,None]
        pix|=fill
    img[~pix]=[96,55,56]
    if size==2048:img=img.reshape(1024,2,1024,2,3).mean(axis=(1,3))
    return np.clip(img,0,255)/255
def showmat(ob,raw):
    im=bpy.data.images.new('Poolside',1024,1024,alpha=False)
    im.pixels.foreach_set(np.concatenate([raw,np.ones((1024,1024,1))],axis=-1).astype('f').ravel())
    im.update()
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.quality=98
    scene.view_settings.view_transform='Standard'
    im.save_render(os.path.abspath('tmp/dye.jpg'),scene=scene)
    im=bpy.data.images.load(os.path.abspath('tmp/dye.jpg'))
    mat=old.data.materials[0];mat.name='wax'
    nt=mat.node_tree
    n=nt.nodes.new('ShaderNodeTexImage');n.image=im
    nt.links.new(n.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    nt.nodes.active=n
    ob.data.materials.append(mat)
def finish(ob):
    ao=prepare(ob)
    if 'uv' in args:return
    raw=bake(ob.data,ao,1024 if any(x in args for x in ['test','analyze','view','pack']) else 2048)
    showmat(ob,raw)
    screen('tmp/painted',[dupe(ob,a,x) for a,x in zip([0,-90,180,36,90],[-1.45,-.71,0,.75,1.47])],height=1.92,w=2000,h=1010)
    screen('tmp/close',[dupe(ob,a,x) for a,x in zip([0,-52,133],[-.52,0,.52])],(0,0,1.54),.59,1760,640)
    if 'analyze' in args:samples(ob);return
    if 'test' in args:proofs(ob);return
    if 'view' in args:return
    deliver(ob)
def pose(ob,name,t,angle=0,x=0,z=0,frame=None,zoom=1):
    arm.data.pose_position='POSE'
    arm.animation_data_create()
    arm.animation_data.use_nla=False
    a=bpy.data.actions[name]
    arm.animation_data.action=None
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    arm.animation_data.action=a;arm.animation_data.action_slot=a.slots[0]
    f=a.frame_range[0]+t*(a.frame_range[1]-a.frame_range[0]) if frame is None else frame
    scene.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
    evalob=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=bpy.data.meshes.new_from_object(evalob)
    n=bpy.data.objects.new('still',mesh);scene.collection.objects.link(n)
    rot=Matrix.Rotation(math.radians(angle),4,'Z')
    co=np.array([rot@v.co for v in mesh.vertices if len(v.groups)])
    c=(co.max(axis=0)+co.min(axis=0))/2
    w,d,h=np.ptp(co,axis=0)
    n.matrix_world=Matrix.Translation((x,0,z))@Matrix.Scale(zoom,4)@Matrix.Translation(-Vector(c))@rot
    print(name,round(f,3),round(w,2),round(h,2))
    return n
def proofs(ob):
    for i,actions in enumerate([['idle','ready','pass','set'],['serve','spike','block','dive'],['glad','cheer','sad','clap','run']]):
        stills=[]
        for j,a in enumerate(actions):
            for k in range(6):
                stills.append(pose(ob,a,k/5,[-34,15,32,0,81,166][k],(k-2.5)*1.72,((len(actions)-1)/2-j)*2.13))
        screen('tmp/action'+str(i),stills,(0,0,0),2.13*len(actions),2040,420*len(actions))
def samples(ob):
    base=np.array(P)
    E=np.array(list(set(edge(a,b) for f in F for a,b in zip(f,f[1:]+f[:1]))))
    def lengths(X):return np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)
    init=lengths(base)
    print('min edge',min(init),E[np.argmin(init)])
    pts=np.zeros(3*len(base),'f')
    sel=[]
    import pack
    doc,data=pack.read(pack.SRC)
    for a in bpy.data.actions:
        name=a.name
        worst=np.ones(len(E));longest=np.ones(len(E));ints=Counter()
        clip=next(anim for anim in doc['animations'] if anim['name']==name)
        times=sorted({float(t) for sam in clip['samplers'] for t in pack.arr(doc,data,sam['input']).ravel()})
        for t in times:
            ob1=pose(ob,name,0,frame=t*scene.render.fps)
            ob1.data.vertices.foreach_get('co',pts)
            x=pts.reshape(-1,3)*1000
            l=lengths(x)/init
            worst=np.minimum(worst,l);longest=np.maximum(longest,l)
            tr=mathutils.bvhtree.BVHTree.FromPolygons(x,F)
            pairs=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i])&set(F[j])]
            ints|=Counter((G[i],G[j]) for i,j in pairs)
            bpy.data.meshes.remove(ob1.data,do_unlink=True)
        print('RESULT',name,round(min(worst),2),E[np.argmin(worst)],len(worst[worst<.35]),round(max(longest),2),E[np.argmax(longest)],ints.most_common(14))
    for j,(name,t) in enumerate([('block',.5),('set',.46),('cheer',.45),('pass',.4)]):
        for i,a in enumerate([0,65,166]):
            o=pose(ob,name,t,a);sel.append(o)
            bm=bmesh.new();bm.from_mesh(o.data)
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if not .06<(o.matrix_world@v.co).z<.63],context='VERTS')
            bm.to_mesh(o.data);bm.free()
            o.location.x+=.98*(i-1);o.location.z+=(1.5-j)*.65-.34
    screen('tmp/pits',sel,(0,0,0),2.6,1600,1370)
def near(ob):
    mesh=ob.data
    mesh.calc_loop_triangles()
    a=[v.co for v in mesh.vertices];f=[t.vertices[:] for t in mesh.loop_triangles]
    v=mathutils.bvhtree.BVHTree.FromPolygons(a,f,all_triangles=True)
    small=sorted([(round((a[i]-a[j]).length*1e3,2),i,j) for i,j in [e.vertices[:] for e in mesh.edges]])
    print('small',small[:2])
    nb=defaultdict(set);tag={}
    for i,poly in enumerate(F):
        for k in poly:
            nb[k].update(poly);tag[k]=G[i]
    dist=[]
    for i,b in enumerate(a):
        if i not in nb:continue
        for u,n,j,d in v.find_nearest_range(b,.008):
            if not (set(f[j])&nb[i]):dist.append((round(d*1000,2),i,j,tag[i],G[mesh.loop_triangles[j].polygon_index],round(n.dot(mesh.vertices[i].normal),2)))
    bad=[v for v in dist if v[0]<4 and v[-1]>0]
    print('same-facing near surfaces',bad[:6])
    assert not bad
    print('min flower',sorted([d for d in dist if 'calyx' in str(d)])[:2])
def deliver(ob):
    import pack
    pack.write(ob)
    pack.verify()
    if 'pack' not in args:sheet(ob)
def stage(width,height,stills,scale,split,shadows):
    # Printed backdrop and grounding marks for Workbench only
    y,x=np.ogrid[:height,:width]
    y=height-y-1
    value=(1-(x/width-.5)**2)*(.48+.38*y/height)
    base=np.array([233.,240.,238.])[None,None,:]+value[...,None]*np.array([16.,9.,-1.])
    matte=np.array([191,219,219.])[None,None,:]+value[...,None]*np.array([28.,21.,13.])
    base=np.where((y<split)[...,None],base,matte)
    for u,v,w,h,k in shadows:
        base-=np.exp(-((x-u)/w)**2-((y-v)/h)**2)[...,None]*np.array([75,62,48])*k
    raster=bpy.data.images.new('Ground',width,height,alpha=False)
    raster.pixels.foreach_set(np.concatenate([base/255,np.ones((height,width,1))],-1).astype('f').ravel())
    raster.update()
    mat=bpy.data.materials.new('proof');mat.use_nodes=True
    nt=mat.node_tree;n=nt.nodes.new('ShaderNodeTexImage');n.image=raster;nt.nodes.active=n
    nt.links.new(n.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh=bpy.data.meshes.new('ground')
    uv=[(0,0),(1,0),(1,1),(0,1)]
    mesh.from_pydata([((u-.5)*width/scale,2,(v-.5)*height/scale) for u,v in uv],[],[[0,1,2,3]])
    layer=mesh.uv_layers.new()
    for i,p in enumerate(uv):layer.data[i].uv=p
    mesh.materials.append(mat);mesh.update()
    ground=bpy.data.objects.new('paper',mesh);scene.collection.objects.link(ground)
    stills.append(ground)
def sheet(ob):
    # Read the actual game file back, including its compressed image and action slots.
    import pack
    global arm,scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(pack.OUT))
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    ob=next(o for o in scene.objects if o.type=='MESH')
    print('reimport',ob.name,len(ob.data.polygons),len(arm.data.bones),[a.name for a in bpy.data.actions])
    ob.hide_render=True
    nt=ob.data.materials[0].node_tree
    nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    # 6.5 m and 3 m review with a 46 degree vertical field of view
    review=[]
    for i,a in enumerate(['ready','run','set','idle']):
        n=pose(ob,a,.44,171+6*i,(-1.5+i)*.57,0,zoom=3/6.5)
        review.append(n)
    for j,ang in enumerate([-25,37]):
        review.append(pose(ob,'idle',.6,ang,(-1 if j==0 else 1)*1.6,0))
    screen('tmp/distance',review,(0,0,0),2.55,1370,770)
    w,h,split=1600,1340,910
    scale=454
    objects=[];shadows=[]
    for j,(a,px) in enumerate([(0,225),(-90,601),(180,977),(-38,1363)]):
        n=pose(ob,'idle',.58,a,(px-w/2)/scale,(h/2-450)/scale)
        objects.append(n)
        feet=np.array([n.matrix_world@v.co for v in n.data.vertices])
        level=h*.5-scale*np.min(feet[:,2])
        foot=feet[feet[:,2]<np.min(feet[:,2])+.031]
        shadows.append((px,level,126,13,.29))
        for xx in [foot[:,0].min(),foot[:,0].max()]:
            loc=foot[np.abs(foot[:,0]-xx)<.104,0]
            shadows.append((w/2+loc.mean()*scale,level-2,42,6,.45))
    for j,(name,t,ang,px,py,mag) in enumerate([
        ('ready',.53,24,124,1138,190),
        ('dive',.375,-51,406,1186,180),
        ('run',.76,47,708,1133,190),
        ('set',.54,-33,935,1115,182),
        ('spike',.42,27,1176,1117,195),
        ('cheer',.57,-19,1441,1117,182)]):
        n=pose(ob,name,t,ang,(px-w/2)/scale,(h/2-py)/scale,zoom=mag/scale)
        objects.append(n)
        feet=np.array([n.matrix_world@v.co for v in n.data.vertices])
        print('still',name,feet[:,0].min()*scale+800,feet[:,0].max()*scale+800,py+np.ptp(feet[:,2])*scale/2)
        shadows.append((px,1291,96 if j!=1 else 143,9,.36 if j in [0,2,5] else .24))
    stage(w,h,objects,scale,split,shadows)
    screen('out/sheet',objects,(0,0,0),h/scale,w,h)
