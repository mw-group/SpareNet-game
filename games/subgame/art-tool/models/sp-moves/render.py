from stage import *
# Single orthographic emission contact print. Each figure here is obtained
# by decoding the final binary's sampled pose and skin, including UV seams.
def printsheet(file,panels,cols,px,py,dest,samples=3,props=True,distance=None,portrait=False,film=False):
    a=File(file)
    poses={};sockets={};heads={}
    for clip in a.doc['animations']:
        name=clip['name']
        if any(p[0]==name for p in panels):
            mat,_=sample(a,clip)
            poses[name]=deform(a,mat)
            head=a.bones.index("head")
            heads[name]=mat[:,head]@a.inv[head]
            sockets[name]=mat[:,a.bones.index("hold.R"),:3,3]
    if portrait=='face':
        # Bust studies omit the distant tail tip that would otherwise be
        # cut in half at the lateral edge of each crop. Both sides use
        # the identical triangle filter. The action sheet uses all faces.
        tail=sum(a.weights(b) for b in a.bones if b.startswith('tail'))
        a.faces=a.faces[~np.any(tail[a.faces]>.01,axis=1)]
    rows=math.ceil(len(panels)/cols)
    sc=bpy.context.scene
    for o in sc.objects:o.hide_render=True
    # Each print reads its own base colour, including paired before/after views.
    import hashlib
    from pathlib import Path
    filename=Path('tmp')/(hashlib.sha256(a.tex).hexdigest()[:16]+'.jpg')
    filename.write_bytes(a.tex)
    tex=bpy.data.images.load(str(filename.absolute()),check_existing=True)
    mat=[]
    for rgb in [(1,1,1),(.83,.019,.025)]:
        m=bpy.data.materials.new('Ink')
        mat.append(m)
        m.use_nodes=True
        tree=m.node_tree;tree.nodes.clear()
        def new(t):return tree.nodes.new('ShaderNode'+t)
        im=new('TexImage');im.image=tex
        c=new('MixRGB');c.blend_type='MULTIPLY';c.inputs[0].default_value=1;c.inputs[2].default_value=(*rgb,1)
        em=new('Emission');out=new('OutputMaterial')
        tree.links.new(im.outputs[0],c.inputs[1]);tree.links.new(c.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],out.inputs[0])
    allpos=[];info=[]
    if film:
        # Fixed limits shared by every frame of a clip, including the socket.
        name,_,yaw,alt=panels[0]
        view=np.array(rx(alt)@rz(-yaw))
        arr=poses[name]
        screen=np.stack((arr[:,:,0],-arr[:,:,2],arr[:,:,1]),2)@view.T
        if distance:
            screen-=view[:,2]*.64
            screen[...,::2]*=distance/(distance+screen[...,1:2])
        bottom=screen.min((0,1));top=screen.max((0,1))
        for f,(x,z,w) in enumerate(sockets[name]):
            if name in ('aim','carry','carry-run') or name=='throw' and f<=9 or name=='throw-big' and f<=24 or name=='knead' and f>=21:
                vec=view@np.array([x,-w,z])
                radius=.37 if name=='throw-big' else .091
                if distance:
                    vec-=view[:,2]*.64
                    vec[::2]*=distance/(distance+vec[1])
                    radius*=distance/(distance+vec[1])
                bottom=np.minimum(bottom,vec-radius*1.03)
                top=np.maximum(top,vec+radius*1.03)
        cam_center=(top+bottom)*.5
        width=max(1.52,1.07*(top-bottom)[::2].max()) if not distance else 2.45
        if distance:cam_center[:]=0
        if not distance and name in ('aim','throw','fall-back','up','fall-front','up-front'):
            width=1.98;cam_center[:]=(0,0,.718)
        if not distance and name=='throw-big':
            width=2.2;cam_center[:]=(.195,0,.715)
    for j,(name,f,yaw,alt,*etc) in enumerate(panels):
        xyz=poses[name][f] if name else a.pos
        xyz=np.stack((xyz[:,0],-xyz[:,2],xyz[:,1]),1)
        view=np.array(rx(alt)@rz(-yaw))
        def project(x):
            x=x@view.T
            if distance:
                x=x-view[:,2]*.64
                x[...,::2]*=distance/(distance+x[...,1:2])
            return x
        xyz=project(xyz)
        lo,hi=xyz.min(0),xyz.max(0)
        ball=props and (name in ("aim","carry","carry-run") or name=="knead" and f>=21 or name=="throw" and f<=9 or name=="throw-big" and f<=24)
        if ball:
            x,z,w=sockets[name][f]
            center=project(np.array([x,-w,z]))
            radius=.37 if name=="throw-big" else .091
            if distance:radius*=distance/(distance+center[1])
            lo=np.minimum(lo,center-radius)
            hi=np.maximum(hi,center+radius)
        span=hi-lo
        scale=min(.92*px/span[0],.90*py/span[2])
        if etc:scale=min(scale,py/etc[0])
        shift=(np.array([px*((j%cols)+.5),0,py*(rows-(j//cols)-.5)])-scale*(lo+hi)*.5)
        if film:
            scale=px/width
            shift=np.array([px*((j%cols)+.5),0,py*(rows-(j//cols)-.5)])-scale*cam_center
        if portrait=='face':
            # Track head only. Same centre and magnification for both versions.
            # Neck and shoulders intentionally continue off the bottom edge.
            point=(heads[name][f] if name else np.eye(4))@np.array([0,.991 if name else .918,.104 if name else .126,1])
            anchor=project(np.array([point[0],-point[2],point[1]]))
            scale=px/(.926 if name else .816)
            shift=np.array([px*((j%cols)+.5),0,py*(rows-(j//cols)-.5)])-scale*anchor
        elif portrait:
            mask=a.weights('head')+a.weights('jaw')+a.weights('tongue')>.5
            top=xyz[mask].max(0);bottom=xyz[mask].min(0)
            scale=px/.88
            shift=np.array([px*((j%cols)+.5),0,py*(rows-(j//cols)-.5)])-scale*(top+bottom)*.5
            shift[2]+=.145*scale
        if ball:snow((center*scale+shift)/px,radius*scale/px)
        xyz=xyz*scale+shift
        if portrait:
            xyz[:,2]=np.clip(xyz[:,2],py*(rows-j//cols-1)+1,py*(rows-j//cols)-1)
            xyz[:,0]=np.clip(xyz[:,0],px*(j%cols)+1,px*(j%cols+1)-1)
        info.append([float(scale),float(span[0]*scale),float(span[2]*scale),float(poses[name][f,:,1].min()*scale) if name else 0])
        if film:
            # Keep subpixel placement and the ground projection stable.
            origin=project(np.zeros(3))
            info[-1].extend([float((origin[0]-cam_center[0])*scale+px*.5),float(py*.5-(origin[2]-cam_center[2])*scale)])
            floor=poses[name][f,:,1].min()
            info[-1].append(float(xyz[poses[name][f,:,1]<floor+.08,0].mean()-px*(j%cols)))
        allpos.append(xyz/px)
    mesh=bpy.data.meshes.new('Prints')
    mesh.from_pydata(np.concatenate(allpos).tolist(),[],np.concatenate([a.faces.astype(int)+i*len(a.pos) for i in range(len(panels))]).tolist())
    uv=mesh.uv_layers.new()
    v=a.uv[a.faces.ravel()].copy();v[:,1]=1-v[:,1]
    uv.data.foreach_set('uv',np.tile(v,(len(panels),1)).ravel())
    obj=bpy.data.objects.new('Print',mesh)
    sc.collection.objects.link(obj)
    for m in mat:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',np.tile((a.faces[:,0]>=len(a.get(0))).astype('i'),len(panels)))
    mesh.update()
    c=bpy.data.cameras.new('Contact');cam=bpy.data.objects.new('Contact',c)
    sc.collection.objects.link(cam);sc.camera=cam
    cam.location=(cols*.5,-10,rows*.5*py/px);cam.rotation_euler.x=math.pi/2
    c.type='ORTHO';c.ortho_scale=max(cols,rows*py/px)
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.render.resolution_x=cols*px;sc.render.resolution_y=rows*py;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.filepath=os.path.abspath(dest+'.png')
    bpy.ops.render.render(write_still=True)
    import json
    json.dump([px,py,cols,panels,info],open(dest+'.json','w'))

def snow(center,radius):
    # Illustration of a runtime attachment for the contact sheet only.
    # Screen-facing colour field, with a warm rim, lavender underside, and
    # sparkles in the stipple. This object never enters the exported skin.
    import bmesh
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    rng=np.random.default_rng(4091)
    for v in bm.verts:
        n=v.co
        v.co*=1+.009*sin(n[2]*18+n[0]*8)*cos(11*n[1])+.012*cos(n[1]*10-n[2])*sin(n[0]*7)+rng.normal()*.004
    me=bpy.data.meshes.new('Snow')
    bm.to_mesh(me);bm.free()
    obj=bpy.data.objects.new('Snow',me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location=center
    obj.scale=(radius,)*3
    m=bpy.data.materials.new('Apricot Ice')
    me.materials.append(m)
    m.use_nodes=True;tree=m.node_tree;tree.nodes.clear()
    def add(k):return tree.nodes.new('ShaderNode'+k)
    def link(a,b):tree.links.new(a,b)
    coord=add('TexCoord')
    v=add('VectorMath');v.operation='DOT_PRODUCT'
    link(coord.outputs['Generated'],v.inputs[0])
    v.inputs[1].default_value=(-.23,-.38,.79)
    noise=add('TexNoise')
    noise.inputs['Scale'].default_value=29
    noise.inputs['Detail'].default_value=3
    link(coord.outputs['Generated'],noise.inputs[0])
    cr=add('ValToRGB');r=cr.color_ramp
    def blend(a,b,mode):
        u=add('Math');u.operation=mode
        for i,val in enumerate([a,b]):
            if isinstance(val,float):u.inputs[i].default_value=val
            else:link(val,u.inputs[i])
        return u.outputs[0]
    link(blend(blend(v.outputs['Value'],blend(noise.outputs['Fac'],.45,'MULTIPLY'),'ADD'),.22,'ADD'),cr.inputs[0])
    stops=[(.00,(.85,.62,.8)),(.22,(.52,.46,.78)),(.36,(.65,.68,.96)),(.48,(.95,.798,.871)),(.62,(1,.90,.815)),(.92,(1,.995,.955))]
    for i,(at,col) in enumerate(stops):
        e=r.elements[i] if i<2 else r.elements.new(at)
        e.position=at;e.color=(*col,1)
    mx=add('MixRGB');link(blend(noise.outputs['Fac'],.685,'GREATER_THAN'),mx.inputs[0]);link(cr.outputs[0],mx.inputs[1]);mx.inputs[2].default_value=(1,1,1,1)
    em=add('Emission');out=add('OutputMaterial')
    link(mx.outputs[0],em.inputs[0]);link(em.outputs[0],out.inputs[0])
