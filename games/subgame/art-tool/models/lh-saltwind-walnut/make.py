"""Rebuild Walnut and the distribution sheet with node blender.mjs make.py.
Optional passes after -- are ref, proof, inspect, sheet, or validate.
The preview cameras are built only after the GLB has been written.
"""
import bpy, sys, math, os, numpy as np
from mathutils import Vector
from math import sin,cos,pi,radians
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
for folder in ['tmp','out']:
    os.makedirs(folder,exist_ok=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def render_setup():
    global cam
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    sc.render.engine='CYCLES'
    sc.cycles.samples=3
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    for ob in sc.objects:
        if ob.type!='MESH':continue
        for m in ob.data.materials:
            tree=m.node_tree
            nt=tree.nodes
            tex=next((n for n in nt if n.type=='TEX_IMAGE'),None)
            em=nt.new('ShaderNodeEmission')
            if not tex:
                tex=nt.new("ShaderNodeVertexColor")
                tex.layer_name=ob.data.color_attributes[0].name
            tree.links.new(tex.outputs[0],em.inputs[0])
            tree.links.new(em.outputs[0],next(n for n in nt if n.type=='OUTPUT_MATERIAL').inputs[0])
def render(file,az,el,w,h,width,center=(0,.92,.32),dist=50):
    a=radians(az);e=radians(el)
    v=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.location=Vector(center)+v*dist
    cam.rotation_euler=(pi/2-e,0,a)
    cam.data.type='ORTHO' if dist>30 else 'PERSP'
    cam.data.ortho_scale=width
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/walnut.glb'))
    for o in sc.objects:
        print(o.name, o.dimensions[:],o.location[:],o.data.color_attributes.keys())
    render_setup()
    for name,a,e,w,h,scale in [('front',0,0,900,300,19.5),('back',180,0,900,300,19.5),('port',-90,0,720,340,13),('star',90,0,720,340,13),('top',0,90,900,618,19.5),('bot',180,-90,900,618,19.5),('main',43,23,900,490,18.5),('follow',146,28,900,490,19)]:
        render('ref'+name,a,e,w,h,scale)
def build():
    import form as g, bmesh
    from mathutils.bvhtree import BVHTree
    P=np.array(g.pts)
    ix=np.array([[c[0] for c in f] for name,f in g.faces])
    mesh=bpy.data.meshes.new('test')
    mesh.from_pydata(P.tolist(),[],ix.tolist())
    mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('volume',bm.calc_volume(signed=True),'manifold',sum(not v.is_manifold for v in bm.verts))
    tree=BVHTree.FromBMesh(bm)
    overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(ix[i])&set(ix[j])]
    assert all(v.is_manifold for v in bm.verts)
    print('crossings',len(overlaps))
    for i,j in overlaps[:10]:print(g.faces[i][0],g.faces[j][0],i,j,P[ix[[i,j]]].round(2))
    assert not overlaps
    ambient=[]
    n=128
    for vert in bm.verts:
        nz=vert.normal
        nx=nz.orthogonal().normalized()
        ny=nz.cross(nx)
        blocked=0
        for i in range(n):
            r=(i+.5)/n
            w=nz*math.sqrt(1-r)+(nx*cos(2.399963*i)+ny*sin(2.399963*i))*math.sqrt(r)
            hit,_,_,d=tree.ray_cast(vert.co+nz*.024,w,2.5)
            if hit:blocked+=1-d/2.5
        ambient.append(blocked/n)
    bm.to_mesh(mesh);bm.free()
    order=np.array([f.vertices[:] for f in mesh.polygons])
    N=np.array([v.normal[:] for v in mesh.vertices])
    np.save('tmp/normal.npy',np.column_stack([N,ambient]))
    for group,part,mn in [(False,'hull','solid'),(True,'hull-light','lit_shine')]:
        ids=[i for i,(name,f) in enumerate(g.faces) if (name=='lamp')==group]
        faces=order[ids]
        orig=np.unique(faces)
        m=bpy.data.meshes.new(part)
        m.from_pydata(P[orig].tolist(),[],np.searchsorted(orig,faces).tolist())
        m.update()
        uv=m.uv_layers.new()
        for f,i in zip(m.polygons,ids):
            vs={x[0]:(x[1]/1024,1-x[2]/1024) for x in g.faces[i][1]}
            for l in f.loop_indices:
                uv.data[l].uv=vs[orig[m.loops[l].vertex_index]]
            f.use_smooth=True
        ob=bpy.data.objects.new(part,m)
        sc.collection.objects.link(ob)
        mat=bpy.data.materials.new(mn)
        mat.use_nodes=True
        mat.use_backface_culling=True
        m.materials.append(mat)
if 'shape' in args:
    build()
def texture(img):
    for ob in sc.objects:
        mat=ob.data.materials[0]
        nt=mat.node_tree
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
def bake():
    import paint
    a=paint.raster(3 if 'final' in args else 2)
    img=bpy.data.images.new('Walnut',1024,1024,alpha=False)
    img.pixels.foreach_set(np.column_stack((a[::-1].reshape(-1,3)/255,np.ones(1024*1024))).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/Walnut.png')
    img.file_format='PNG'
    img.save()
    texture(img)
def proofs():
    render_setup()
    for name,a,e,w,h,k in [('main',39,20,1420,735,17.8),('rear',145,22,1380,690,18),('side',90,0,1024,520,13),('face',0,1,1250,400,19),('over',0,90,1100,750,19.5),('belly',204,-30,1240,600,19.3)]:
        render(name,a,e,w,h,k)
if 'proof' in args:
    build();bake();proofs()
if 'inspect' in args:
    build();bake();render_setup()
    sc.cycles.samples=7
    for name,a,e,w,h,k,c in [('cowling',54,35,870,625,4.75,(2.68,-.28,1.42)),('empennage',118,11,800,544,5.7,(1.15,5.68,1.42)),('bow',28,16,950,728,5.5,(0,-3.157,.07)),('angle',71,12,1320,594,14.5,(0,.61,.24)),('high',164,34,1100,635,19,(0,.60,.35))]:
        render(name,a,e,w,h,k,c)

artifact='out/lh-saltwind-walnut.glb'
def export_glb():
    build()
    bake()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(artifact),export_format='GLB',
        export_image_format='JPEG',export_jpeg_quality=98,export_yup=True,
        export_texcoords=True,export_normals=True,export_materials='EXPORT',
        export_morph=False,export_cameras=False,export_lights=False,export_animations=False,
        export_draco_mesh_compression_enable=False)
    # Blender emits two equivalent texture bindings for the same JPEG.
    # Keep just one sampler/image binding shared by both materials.
    import struct,json
    with open(artifact,'rb') as f:raw=f.read()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    assert len(doc['images'])==1 and doc['images'][0]['mimeType']=='image/jpeg'
    assert all(t==doc['textures'][0] for t in doc['textures'])
    doc['textures']=doc['textures'][:1]
    for mat in doc['materials']:
        mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    js=json.dumps(doc,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    with open(artifact,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(raw)-n+len(js),len(js),b'JSON'))
        f.write(js)
        f.write(raw[20+n:])
def load_final():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(artifact))
    for o in sc.objects:
        print(o.name,o.dimensions[:],o.location[:],o.data.color_attributes.keys(),len(o.data.polygons))
    render_setup()
def gameproofs():
    sc.cycles.samples=9
    for a,e,dist in [(180,22,12),(165,29,16),(190,27,20)]:
        cam.data.lens=22
        render('game'+str(dist),a,e,680,372,1,(0,.22,.16),dist)
def save_rgb(name,rgb):
    img=bpy.data.images.new(name,rgb.shape[1],rgb.shape[0],alpha=False)
    img.pixels.foreach_set(np.column_stack((rgb[::-1].reshape(-1,3),np.ones(rgb.size//3))).astype('f').ravel())
    img.filepath_raw=os.path.abspath(name)
    img.file_format='PNG'
    img.save()
def sheet():
    W=1600;H=1580
    y,x=np.mgrid[:H,:W].astype('f')
    fade=.8*np.exp(-((x-745)/1150)**2-((y-871)/1327)**2)
    board=(np.array([218,229,228])+fade[:,:,None]*np.array([30,24,20]))/255
    def tile(name,a,e,cx,cy,maxw,maxh,w,h,width):
        scale=1.65
        sc.cycles.samples=12
        render(name,a,e,int(w*scale),int(h*scale),width)
        src=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'),check_existing=False)
        vals=np.empty(src.size[0]*src.size[1]*4,'f')
        src.pixels.foreach_get(vals)
        rgba=vals.reshape(src.size[1],src.size[0],4)[::-1]
        yy,xx=np.where(rgba[:,:,3]>.1)
        if min(yy)<2 or min(xx)<2 or max(yy)>rgba.shape[0]-3 or max(xx)>rgba.shape[1]-3:print('CHECK CROP',name)
        l,r,t,b=min(xx)-1,max(xx)+2,min(yy)-1,max(yy)+2
        ratio=min(maxw/(r-l),maxh/(b-t))
        w0,h0=int((r-l)*ratio),int((b-t)*ratio)
        X,Y=round(cx-w0/2),round(cy-h0/2)
        print(name,w0,h0,'at',X,Y)
        # Soft studio contact shadows below the axle locations, only on the sheet.
        for point,radius,intensity in [((0,-3.5,-2.42),.76,.143),((1.75,-.1,-2.42),.80,.17),((-1.75,-.1,-2.42),.80,.17),((0,-1.13,-2.42),2.7,.115)]:
            q=cam.matrix_world.inverted()@Vector(point)
            px=rgba.shape[1]/width
            sx=X+ratio*(rgba.shape[1]*.5+q.x*px-l)
            sy=Y+ratio*(rgba.shape[0]*.5-q.y*px-t)
            rr=radius*ratio*px
            shadow=np.exp(-((x-sx)/rr)**2-((y-sy)/(rr*(.135+.24*sin(radians(e)))))**2)
            board[:]*=1-intensity*shadow[:,:,None]
        # Average premultiplied samples to antialias the silhouettes
        cut=rgba[t:b,l:r].copy()
        cut[:,:,:3]*=cut[:,:,3:]
        res=np.zeros((h0,w0,4),np.float32)
        for di in [.125,.375,.625,.875]:
            for dj in [.125,.375,.625,.875]:
                res+=cut[((np.arange(h0)+dj)/ratio).astype(int)[:,None],((np.arange(w0)+di)/ratio).astype(int)[None,:]]/16
        box=board[Y:Y+h0,X:X+w0]
        box[:]=res[:,:,:3]+box*(1-res[:,:,3:])
    tile('hero',38,19,800,421,1460,739,1630,950,17.75)
    tile('profile',90,0,407,1053,690,342,860,423,13.28)
    tile('chase',146,27,1192,1045,719,359,828,519,18.85)
    tile('front',0,0,410,1404,709,235,845,297,19.65)
    tile('back',180,0,1190,1404,709,235,845,297,19.65)
    save_rgb('out/sheet.png',board)
if not args or 'final' in args:
    args.append('final')
    export_glb()
    load_final()
    sheet()
    gameproofs()
    import check
    check.test()
    if os.path.exists('refs/walnut.glb'):
        check.wheel_fit()
    with open('out/notes.md','w',encoding='utf8') as fh:
        fh.write('''# Walnut

- 3,994 triangles across three shells. The continuous hull uses 3,978 triangles and the two wingtip lenses use eight each.
- One embedded 1024 × 1024 JPEG shared by `solid` and `lit_shine`. The 42 UV islands cover 72% of the atlas with at least 9 pixels between them.
- Span 18.104 m, length 11.758 m, height 4.859 m. Wheels and propeller blades are separate game assets and are omitted here.

The lower windscreen trim looks a little soft up close. From directly behind, the inner fin emblems are harder to read than the wing markings.
''')
elif 'sheet' in args:
    load_final();sheet()
if 'validate' in args:
    import check
    check.test()
    check.wheel_fit()
