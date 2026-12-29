# Scene for unlit motion rushes. Pose with Blender, freeze evaluated modifier, batch orthographic renders.
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=3
sc.cycles.use_denoising=False
sc.cycles.max_bounces=1
sc.cycles.transparent_max_bounces=6
sc.view_settings.view_transform='Standard'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.render.filter_size=1.15
cam=bpy.data.cameras.new('Orthogonal')
cam.type='ORTHO'
eye=bpy.data.objects.new('Proof',cam)
sc.collection.objects.link(eye);sc.camera=eye
eye.location=(0,-25,0);eye.rotation_euler=(pi/2,0,0)
for o in list(sc.objects):
    if o!=eye:o.hide_render=True
# Keep the imported PBR nodes intact. Blender stores glTF occlusion in an
# export-only node group, so include R of the ORM explicitly for beauty passes.
exposures=[]
for obj in (body,rifle):
    for m in obj.data.materials:
        nt=m.node_tree
        bsdf=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        tex=bsdf.inputs['Base Color'].links[0].from_node
        output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        assert tex.type=='TEX_IMAGE' and list(tex.image.size)==[4096,4096]
        assert all(bsdf.inputs[t].is_linked for t in ('Normal','Roughness','Metallic'))
        channels=bsdf.inputs['Roughness'].links[0].from_node
        assert channels.type in ('SEPARATE_COLOR','SEPRGB')
        ao=nt.nodes.new('ShaderNodeMixRGB')
        ao.blend_type='MULTIPLY'
        ao.inputs[0].default_value=.66
        nt.links.new(tex.outputs[0],ao.inputs[1])
        nt.links.new(channels.outputs[0],ao.inputs[2])
        nt.links.new(ao.outputs[0],bsdf.inputs['Base Color'])
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tex.outputs[0],em.inputs[0])
        if m.name=='Shield':
            tr=nt.nodes.new('ShaderNodeBsdfTransparent')
            mx=nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(tex.outputs[1],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2])
            em=mx
        exposures.append((nt,output,em,bsdf))
world=bpy.data.worlds.new('Sky')
sc.world=world
world.color=(.34,.399,.53)
panels=[]
def softbox(loc,color,watts,size):
    lamp=bpy.data.lights.new('Softbox','AREA')
    lamp.shape='DISK'
    # Large, distant soft boxes keep the falloff consistent across a batch.
    lamp.energy=watts*36;lamp.size=size*6;lamp.color=color
    obj=bpy.data.objects.new('Panel',lamp);sc.collection.objects.link(obj)
    obj.location=V(loc)*6;obj.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
    panels.append(obj)
softbox((-4.5,-5,5.3),(1,.875,.73),1250,5.2)
softbox((4,-5,2.5),(.65,.81,1),750,4.5)
softbox((2,2.5,3.8),(1,.79,.58),965,3.5)
def light(on=False,spp=4):
    for nt,output,em,bsdf in exposures:
        nt.links.new((bsdf if on else em).outputs[0],output.inputs[0])
    for obj in panels:obj.hide_render=not on
    sc.cycles.samples=spp
    sc.cycles.use_denoising=on and spp>=12
    sc.cycles.max_bounces=3 if on else 1
    sc.view_settings.view_transform='AgX' if on else 'Standard'
    sc.view_settings.look='AgX - Medium High Contrast' if on else 'None'
light()
def plain(name,shade):
    m=bpy.data.materials.new(name)
    nt=m.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*shade,1)
    base=nt.nodes.get('Principled BSDF')
    base.inputs['Base Color'].default_value=(*shade,1)
    base.inputs['Roughness'].default_value=.58
    base.inputs['Metallic'].default_value=.5 if name in ['Edge','Alloy'] else .08
    exposures.append((nt,nt.nodes.get('Material Output'),em,base))
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return m
dark=plain('Blued',(.023,.027,.034));steel=plain('Edge',(.1,.105,.11))
ochre=plain('Enamel',(.51,.214,.047)); alloy=plain('Alloy',(.253,.256,.242))
def proxy(kind):
    # unexported silhouettes at the hand sockets
    if kind=='pistol':
        shapes=[((0,-.043,.077),(.034,.20,.044),0,0),((0,-.036,.048),(.03,.166,.022),0,1),((0,.013,-.003),(.035,.051,.118),.23,0),((0,-.044,.018),(.012,.008,.046),0,0),((0,-.022,-.003),(.012,.051,.008),0,0)]
    elif kind=='knife':shapes=[((0,0,0),(.034,.036,.135),0,0),((0,0,.066),(.04,.09,.015),0,0)]
    elif kind=='tool':shapes=[((0,0,0),(.036,.041,.15),0,0),((0,-.031,.08),(.085,.168,.094),0,2),((0,-.101,.08),(.09,.046,.096),0,0),
        ((0,-.142,.08),(.050,.042,.050),0,1),((0,-.176,.08),(.033,.034,.033),0,3),
        ((0,-.224,.08),(.014,.066,.014),0,1),((0,.001,-.066),(.068,.093,.047),0,2),
        ((0,.001,-.083),(.074,.103,.023),0,0),((0,.054,.08),(.079,.015,.085),0,1)]
    else:shapes=[((0,0,0),(.061,.06,.09),0,0)]
    verts=[];faces=[];indices=[]
    for pos,dims,a,m in shapes:
        l=len(verts)
        for i in range(8):verts.append(V(pos)+Q(X,a)@V([dims[k]*(((i>>k)&1)-.5) for k in range(3)]))
        for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
            faces.append([l+i for i in face]);indices.append(m)
    if kind=='knife':
        # A narrow spine and two ground bevels let the blade edge read from either side.
        base=len(verts)
        for x in [-.006,.006]:
            verts.extend([(x,y,z) for y,z in [(-.022,.07),(.022,.07),(.018,.21),(-.017,.265),(-.022,.186)]])
        faces.extend([(base,base+1,base+2,base+3,base+4),(base+5,base+6,base+7,base+8,base+9)])
        indices.extend([1,1])
        for i in range(5):
            k=base+(i+1)%5
            faces.append((base+i,k,k+5,base+i+5));indices.append(3)
    mesh=bpy.data.meshes.new(kind);mesh.from_pydata(verts,[],faces);mesh.materials.append(dark);mesh.materials.append(steel);mesh.materials.append(ochre);mesh.materials.append(alloy)
    for i,m in enumerate(indices):mesh.polygons[i].material_index=m
    return mesh
props={n:proxy(n) for n in ['pistol','knife','tool','throw']}
props['rifle']=rifle.data
def rush(path,takes,cols=4,cw=380,ch=640,sz=1.99,angle=0,camtilt=4,mid=.91,dynamic=False,debug=False):
    rows=math.ceil(len(takes)/cols)
    objs=[];meshes=[];meta=[];feet={}
    for i,(name,t,az,*opt) in enumerate(takes):
        p=makepose(name,t)
        p.apply()
        if debug:print(name,t,{n:round(1000*v,2) for n,v in p.err.items() if v>.0005},'socket',p.socket(-1)[0].to_tuple(3))
        data=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        meshes.append(data)
        group=[(data,M.Identity(4))]
        if p.prop:group.append((props[p.prop],tf(*p.socket(-1))))
        mat=(rx(opt[0] if opt else camtilt)@rz(az)).to_matrix().to_4x4()
        vv=np.ones((len(data.vertices),4))
        points=np.empty(len(data.vertices)*3,dtype=np.float32)
        data.vertices.foreach_get('co',points)
        vv[:,:3]=points.reshape(-1,3)
        # Save projected ground positions and height for contact shadows on the sheet.
        incline=rad(opt[0] if opt else camtilt)
        lower=vv[vv[:,2]<.30,:3]@np.array(rz(az).to_matrix()).T
        lower[:,1]*=sin(incline)
        feet[str(i)]=lower.astype('f')
        vv=vv@np.array(mat).T
        by=vv[:,2].min()
        if p.prop:
            vv=np.vstack((vv,np.array([(*(mat@group[1][1]@v.co),1) for v in group[1][0].vertices])))
        lo,hi=vv.min(0),vv.max(0)
        scale=ch/sz if not dynamic else min(ch/sz,(cw-32)/(hi[0]-lo[0]),(ch*.90)/(hi[2]-lo[2]))
        cx=(lo[0]+hi[0])/2

        cy=(by+ch*.415/scale if dynamic else mid)
        if dynamic and hi[2]-cy>(ch*.46)/scale:cy=hi[2]-(ch*.46)/scale
        meta.append(dict(base=ch/2+(cy-by)*scale,width=(hi[0]-lo[0])*scale,lo=list(lo),hi=list(hi),scale=scale,center=[cx,cy]))
        offset=V(((i%cols+.5-cols/2)*cw-cx*scale,0,(rows/2-i//cols-.5)*ch-cy*scale))
        for mesh,local in group:
            item=bpy.data.objects.new('Print',mesh);sc.collection.objects.link(item)
            item.matrix_world=M.Translation(offset/ch*sz)@M.Scale(scale/ch*sz,4)@mat@local
            objs.append(item)
    sc.render.resolution_x=cols*cw;sc.render.resolution_y=rows*ch
    cam.ortho_scale=max(cols*cw,rows*ch)*sz/ch
    sc.render.filepath=str(D/(path+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in objs:bpy.data.objects.remove(o,do_unlink=True)
    for mesh in meshes:bpy.data.meshes.remove(mesh)
    Path(path+'.json').write_text(json.dumps(meta))
    np.savez_compressed(path+'-ground.npz',**feet)
if mode=='look':
    light(True,12)
    rush('tmp/start-lit',[('stand-1',.02,i,1) for i in (0,90,180,46)],cw=540,ch=870,sz=1.976,dynamic=True)
    light()
    rush('tmp/start-flat',[('stand-1',.02,i,1) for i in (0,90,180,-50)],cw=540,ch=870,sz=1.976,dynamic=True)
if mode=='test':
    rush('tmp/check',[(a,0,i) for a in ['idle','rifle-hold','pistol-hold','carry-low','stand-1','stand-2'] for i in [0,90,180,-53]],cw=384,ch=530,sz=2.1,dynamic=True,debug=True)
if mode=='gait':
    rush('tmp/gait',[(a,(i/8+.125)%1,ang) for a,ang in [('walk-f',83),('run-f',83),('run-r',15),('walk-l',0),('crouch-f',60),('crouch-r',-10),('ladder',53),('jump',-35)] for i in range(8)],cols=8,cw=256,ch=330,sz=2.05,dynamic=True,debug=True)
if mode=='detail':
    for a in ('rifle-hold','pistol-hold','stand-1'):
        rush('tmp/detail-'+a,[(a,0,i) for i in (-62,60,5)],cols=3,cw=864,ch=708,sz=1.07,mid=1.35,camtilt=6)
if mode=='actions':
    rush('tmp/actions',[(a,t,ang) for a,ang in [('rifle-reload',56),('pistol-reload',-50),('knife-cut',39),('draw',74),('throw',62),('work',86),('lost',38),('glad',-32)] for t in [0,.20,.32,.42,.56,.73,.87,1]],cols=8,cw=232,ch=338,sz=2.01,dynamic=True,debug=True)
if mode=='falls':
    rush('tmp/falls',[(a,t,ang,10 if t<.8 else 23) for a,ang in [('out-front',91),('out-back',-83),('out-side',10),('out-crouch',-15)] for t in [0,.24,.37,.45,.53,.62,.69,.94]],cols=8,cw=323,ch=343,sz=2.12,dynamic=True)
if mode=='scan':
    for name,(n,loop,vel) in spec.items():
        poses=[makepose(name,min(i/n,1) if n else 0) for i in range(math.ceil(n)+1)]
        def drift(q1,q2):
            return math.degrees(2*math.acos(min(1,abs(q1.normalized().dot(q2.normalized())))))
        local=[p.locals() for p in poses]
        peaks=sorted(((max((drift(a[nm],b[nm]),i) for i,(a,b) in enumerate(zip(local,local[1:]))),nm) for nm in local[0]),reverse=True) if n else []
        vals=[(round(deg,1),nm,k) for (deg,k),nm in peaks if deg>24]
        vv=np.array([skin(p)[:,2].min() for p in poses])
        err=max((dx,key) for p in poses for key,dx in p.err.items()) if poses[0].err else (0,'')
        print(name,'delta',vals[:5],'ground cm',round(float(min(vv)*100),2),round(float(max(vv)*100),2),'reach mm',round(err[0]*1e3,1),err[1])
if mode=='wrist':
    for ix,k in enumerate((0,.78,1.15)):
        wrist_fit=k
        for a in ('rifle-hold','stand-1','stand-2','pistol-hold','carry-low'):
            p=makepose(a,0)
            print(a,k,*(round(math.degrees((p.p['fingers1'+tag]-p.p['hand'+tag]).angle(p.p['hand'+tag]-p.p['arm2'+tag])),2) for tag in ('.R','.L')),p.err)
        light(False,6)
        rush('tmp/grip'+str(ix),[(a,0,ang) for a,ang in [('rifle-hold',86),('rifle-hold',-80),('stand-1',74),('stand-1',-12)]],cols=4,cw=930,ch=662,sz=1,mid=1.366,camtilt=4)
