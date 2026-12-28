def material(name,img):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear()
    out=n.new('ShaderNodeOutputMaterial')
    shader=n.new('ShaderNodeEmission')
    tx=n.new('ShaderNodeTexImage');tx.image=img
    m.node_tree.links.new(tx.outputs[0],shader.inputs[0])
    m.node_tree.links.new(shader.outputs[0],out.inputs[0]);n.active=tx
    return m
def generate(name,p,faces,st,mat,weights=None):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(p.tolist(),[],faces.tolist());mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    sc.collection.objects.link(obj)
    mesh.materials.append(mat)
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.ascontiguousarray(st,dtype='f').flatten())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    if weights:
        obj.parent=rig
        mod=obj.modifiers.new('Snowball','ARMATURE');mod.object=rig
        vg={b.name:obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
        for j,w in enumerate(weights):
            for n,t in w.items():vg[n].add([j],t,'REPLACE')
    return obj
img=bpy.data.images.load(str(root/'tmp/coat.jpg'))
mats=[];objs=[];idx=[]
for j,n in enumerate(['body','team']):
    mat=material(n,img)
    pick=np.unique(F[G==j]);f=np.searchsorted(pick,F[G==j])
    o=generate(n,P[pick]*.001,f,UV[G==j],mat,[W[i] for i in pick])
    objs.append(o);mats.append(mat);idx.append(pick)
    o.hide_render=True
sc.render.engine='CYCLES'
sc.cycles.samples=2
sc.cycles.use_denoising=False
sc.cycles.device='CPU'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('proof');cam.type='ORTHO'
sc.camera=camera=bpy.data.objects.new('proof',cam);sc.collection.objects.link(camera)
camera.location=(0,-10,0);camera.rotation_euler.x=pi/2
def pose(name,fr):
    if name==None:return P*.001
    if rig.animation_data.action!=acts[name]:
        for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
    rig.animation_data.action=acts[name]
    sc.frame_set(fr)
    dg=bpy.context.evaluated_depsgraph_get()
    p=np.zeros_like(P)
    for o,pick in zip(objs,idx):
        deformed=o.evaluated_get(dg).data
        a=np.empty(len(pick)*3,dtype='f')
        deformed.vertices.foreach_get('co',a)
        p[pick]=a.reshape(-1,3)
    return p
def view(p,az,el):
    a=math.radians(az);e=math.radians(el)
    return p@np.array([[cos(a),sin(a),0],[-cos(e)*sin(a),cos(e)*cos(a),sin(e)],[sin(e)*sin(a),-sin(e)*cos(a),cos(e)]]).T
def proof(fn,moments,cols,cw,ch,scl=0,preview=None):
    rows=math.ceil(len(moments)/cols);w=cw*cols;h=ch*rows
    pp=[];ff=[];tt=[]
    for i,(name,fr,az,el) in enumerate(moments):
        p=view(pose(name,fr),az,el)
        size=np.ptp(p,axis=0)
        scale=min((cw-6)/size[0],(ch-8)/size[2])
        if scl:scale=min(scl,scale)
        p-=(p.max(axis=0)+p.min(axis=0))/2
        p=p*scale+np.array([(i%cols+.5)*cw-w/2,0,h/2-(i//cols+.5)*ch])
        pp.append(p*.001);ff.append(F+i*len(P));tt.append(UV)
    temp=generate('Review',np.vstack(pp),np.vstack(ff),np.vstack(tt),mats[0])
    if preview:
        choices=preview if isinstance(preview,list) else [preview]*len(pp)
        temp.data.materials.append(teal);temp.data.materials.append(red)
        temp.data.polygons.foreach_set('material_index',np.hstack([G*(1 if opt==teal else 2) for opt in choices]).astype('i'))
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    cam.ortho_scale=max(w,h)*.001
    sc.render.filepath=str(root/('tmp/'+fn+'.png'))
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(temp,do_unlink=True)
turns=[(None,0,a,b) for a,b in [(0,1),(47,6),(90,0),(180,4),(-90,0),(-142,29)]]
if 'quick' in args:proof('turns',turns,3,486,546)
if 'face' in args:proof('acting',[(n,f,a,e) for n,f,a,e in [('idle',4,0,5),('sad',12,-20,0),('glad',3,6,0),('fall-back',5,6,8),('dizzy',35,10,-6),('aim',7,-41,4),('knead',7,26,4),('run',0,-4,12)]],4,400,480)
