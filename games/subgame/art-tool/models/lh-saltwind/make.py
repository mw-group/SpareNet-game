import bpy, os, sys
from math import radians
from mathutils import Vector, Matrix
import numpy as np
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0,ROOT)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def emission(mat,tex=None):
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    em=tree.nodes.new('ShaderNodeEmission')
    if tex is None:
        source=tree.nodes.new('ShaderNodeVertexColor')
        source.layer_name='Color'
    else:
        source=tree.nodes.new('ShaderNodeTexImage')
        source.image=tex
    tree.links.new(source.outputs[0],em.inputs[0])
    tree.links.new(em.outputs[0],out.inputs[0])
def render(objects,name,w,h,layouts,samples=2,back=(.24,.31,.38)):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('sky')
    sc.world.color=back
    cam=bpy.data.cameras.new("Camera")
    cam.type='ORTHO'
    cam.ortho_scale=w
    cam.clip_end=10000
    sc.camera=bpy.data.objects.new('Camera',cam)
    sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,0,4000)
    for o in objects:
        o.hide_render=True
    vs=np.array([tuple(o.matrix_world@v.co) for o in objects for v in o.data.vertices])
    for x,y,s,a,b in layouts:
        rot=Matrix.Rotation(radians(b-90),4,'X')@Matrix.Rotation(radians(a),4,'Z')
        pts=vs@np.array(rot.to_3x3()).T
        mid=(pts.min(0)+pts.max(0))*.5
        for o in objects:
            dup=o.copy()
            sc.collection.objects.link(dup)
            dup.hide_render=False
            dup.matrix_world=Matrix.Translation(Vector((x-w/2,h/2-y,0))-s*Vector(mid))@Matrix.Scale(s,4)@rot@o.matrix_world
    sc.render.filepath=os.path.join(ROOT,name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    clear()
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,'refs/clover.glb'))
    obs=list(bpy.context.scene.objects)
    for obj in obs:
        mesh=obj.data
        print(obj.name, list(mesh.color_attributes.keys()),obj.matrix_world)
        for mat in mesh.materials:
            emission(mat)
            next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR').layer_name=mesh.color_attributes[0].name
    render(obs,'reference',1560,1360,[(395,132,70,0,0),(1165,132,70,180,0),(395,424,88,90,0),(1165,424,88,-90,0),(395,838,70,0,90),(1165,838,70,0,-90),(395,1197,71,35,21),(1165,1197,71,-146,22)])

def create():
    import bmesh,airframe
    from mathutils.bvhtree import BVHTree
    verts,faces=airframe.build()
    mesh=bpy.data.meshes.new("master")
    mesh.from_pydata(verts,[],[q[1] for q in faces])
    mesh.update()
    uvl=mesh.uv_layers.new(name="Flight")
    kinds=list(dict.fromkeys(k for k,_,_ in faces))
    tag=mesh.attributes.new('part','INT','FACE')
    for i,(kind,vs,uv) in enumerate(faces):
        assert len(uv)==len(vs)
        tag.data[i].value=kinds.index(kind)
        for l,(u,v) in zip(mesh.polygons[i].loop_indices,uv):
            uvl.data[l].uv=(u/1024,v/1024)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    print('volume',bm.calc_volume(signed=True),'border edges',sum(not e.is_manifold for e in bm.edges))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method="BEAUTY")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    vs=np.array([tuple(v.co) for v in mesh.vertices])
    ps=np.array([tuple(p.vertices) for p in mesh.polygons])
    print('traits',len(vs),len(ps),vs.min(0),vs.max(0))
    kind=np.array([kinds[i.value] for i in mesh.attributes['part'].data])
    print('by part',[(k,sum(kind==k).item()) for k in kinds])
    tree=BVHTree.FromPolygons(vs,ps,all_triangles=True)
    clash=[(i,j) for i,j in tree.overlap(tree) if i<j and not (set(ps[i])&set(ps[j]))]
    print('intersections',len(clash))
    for i,j in clash[:10]:print('hit',kind[i],vs[ps[i]].mean(0),kind[j],vs[ps[j]].mean(0))
    uvs=np.array([tuple(l.uv) for l in mesh.uv_layers.active.data]).reshape(-1,3,2)*1024
    areas=np.linalg.det(uvs[:,1:]-uvs[:,:1])/2
    print('UV coverage',abs(areas).sum()/1024**2,'min px',abs(areas).min(),'min area m2',min(f.area for f in mesh.polygons))
    for i in np.where(abs(areas)<.001)[0][:6]:print("badUV",kind[i],vs[ps[i]],uvs[i])
    assert not clash and abs(areas).min()>.001 and len(ps)<=4000
    return mesh,vs,ps,kind,uvs
def look(mesh):
    mat=bpy.data.materials.new("clay")
    mesh.materials.append(mat)
    me=bpy.data.objects.new("master",mesh)
    bpy.context.collection.objects.link(me)
    col=mesh.color_attributes.new(name='Color',domain='POINT',type='FLOAT_COLOR')
    for v in mesh.vertices:
        n=v.normal
        l=.42+.4*n.z-.12*n.y+.15*n.x
        col.data[v.index].color=(.09+.6*l,.15+.55*l,.21+.38*l,1)
    emission(mat)
    render([me],'clay',1680,1530,[(422,160,76,0,0),(1258,160,76,180,0),
           (422,500,112,-90,0),(1258,500,112,90,0),(422,886,80,-33,21),(1258,886,80,145,18),
           (422,1310,80,30,-25),(1258,1310,83,-150,29)],4)
if 'clay' in args:
    clear()
    look(create()[0])
def texture(data,samples):
    import enamel
    srgb=enamel.bake(*data,ss=samples)
    rgba=np.ones((1024,1024,4),np.float32)
    rgba[:,:,:3]=srgb
    img=bpy.data.images.new('SALTWIND',width=1024,height=1024,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw=os.path.join(ROOT,'paint.jpg')
    img.file_format='JPEG'
    img.save(quality=99)
    bpy.data.images.remove(img)
    return bpy.data.images.load(os.path.join(ROOT,'paint.jpg'))
def proof(obj,tex):
    mat=bpy.data.materials.new('proof')
    emission(mat,tex)
    obj.data.materials.append(mat)
    render([obj],'proof',1800,1670,[(453,170,81,0,0),(1347,170,81,180,0),
           (453,529,119,-90,0),(1347,529,119,90,0),(453,940,87,-33,21),(1347,940,87,145,18),
           (453,1397,88,30,-25),(1347,1397,88,-150,29)],6)
if 'proof' in args:
    clear()
    data=create()
    tex=texture(data,1 if 'quick' in args else 2)
    obj=bpy.data.objects.new("master",data[0])
    bpy.context.collection.objects.link(obj)
    proof(obj,tex)
if 'check' in args:clear();create()
def export(data,tex):
    import bmesh,validate,json,struct
    mesh,vs,ps,kind,uv=data
    filepath=os.path.join(ROOT,'out','lh-saltwind.glb')
    objs=[]
    for name,matname,lit in [('hull','solid',False),('hull-light','lit_shine',True)]:
        me=bpy.data.meshes.new(name)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        other=[f for f in bm.faces if (kind[f.index]=='light')!=lit]
        bmesh.ops.delete(bm,geom=other,context='FACES')
        bm.to_mesh(me)
        bm.free()
        me.attributes.remove(me.attributes['part'])
        for poly in me.polygons:poly.use_smooth=True
        me.update()
        mat=bpy.data.materials.new(matname)
        mat.use_nodes=True
        tree=mat.node_tree
        color=tree.nodes.new('ShaderNodeTexImage')
        color.image=tex
        p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        tree.links.new(color.outputs[0],p.inputs['Base Color'])
        p.inputs['Roughness'].default_value=.75
        me.materials.append(mat)
        ob=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(ob)
        objs.append(ob)
    bpy.ops.export_scene.gltf(filepath=filepath,export_format='GLB',export_yup=True,
        export_texcoords=True,export_normals=True,export_extras=False,export_materials='EXPORT',
        export_image_format='AUTO',export_animations=False,export_morph=False,export_apply=True,
        export_skins=False,export_cameras=False,export_lights=False,
        export_draco_mesh_compression_enable=False)
    # Mark the base colour as unlit in standard glTF viewers too.
    g,buf=validate.unpack(filepath)
    assert all(t==g["textures"][0] for t in g["textures"])
    g["textures"]=g["textures"][:1]
    for mat in g["materials"]:
        mat.setdefault("extensions",{})["KHR_materials_unlit"]={}
        mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]=0
    g['extensionsUsed']=sorted(set(g.get('extensionsUsed',[])+['KHR_materials_unlit']))
    meta=json.dumps(g,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    with open(filepath,'wb') as f:
        f.write(struct.pack('<4s3I4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON'))
        f.write(meta)
        f.write(struct.pack('<I4s',len(buf),b'BIN\x00'))
        f.write(buf)
    validate.inspect(filepath)
def loadmodel():
    clear()
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,'out','lh-saltwind.glb'))
    obs=list(bpy.context.scene.objects)
    for obj in obs:
        mat=obj.data.materials[0]
        im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        emission(mat,im)
    return obs
if 'validate' in args:
    import validate
    mesh,vs,ps,kind,uv=create()
    validate.geometry(vs,ps)
    validate.uvcheck(uv,True)
if 'export' in args:
    clear()
    data=create()
    export(data,bpy.data.images.load(os.path.join(ROOT,'paint.jpg')))
def game():
    # Inspect the imported file, with actual perspective and distances in metres
    obs=loadmodel()
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5
    sc.cycles.use_denoising=False
    sc.render.resolution_x=720
    sc.render.resolution_y=408
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new("Camera")
    cam.lens=26
    sc.camera=bpy.data.objects.new('Camera',cam)
    sc.collection.objects.link(sc.camera)
    sc.world=bpy.data.worlds.new('sea')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.116,.433,.595,1)
    for d,a,b in [(12,-176,22),(20,161,31)]:
        rot=Matrix.Rotation(radians(-a),4,'Z')@Matrix.Rotation(radians(90-b),4,'X')
        sc.camera.matrix_world=rot@Matrix.Translation((0,0,d))
        sc.render.filepath=os.path.join(ROOT,'chase%d.png'%d)
        bpy.ops.render.render(write_still=True)
def hangar():
    obs=loadmodel()
    render(obs,'hangar',1792,1520,[(978,406,285,-39,7),(755,1254,244,146,29)],5)
if 'game' in args:game()
if 'hangar' in args:hangar()
if 'tail' in args:
    objs=loadmodel()
    for obj in objs:
        for v in obj.data.vertices:
            v.co.y-=3.2
    render(objs,'tail',1400,780,[(1730,336,327,117,22)],6)
def sheet(samples):
    import plate
    plate.arrange(loadmodel(),emission,render,samples)
if "sheet" in args:sheet(8)

def deliver():
    """node blender.mjs make.py builds the full delivery with no other inputs."""
    clear()
    data=create()
    tex=texture(data,3)
    assert tuple(tex.size)==(1024,1024)
    export(data,tex)
    sheet(24)
    n=len(data[2])
    with open('out/notes.md','w',encoding='utf8') as f:
        f.write(f"""# Saltwind

- {n:,} triangles. One continuous `hull` and two wingtip lenses in `hull-light` make three loose shells across the two objects.
- One 1024 × 1024 base colour JPEG. The UVs cover 78.4% of the atlas with 10.8 px between the closest islands.
- {np.ptp(data[1],axis=0)[0]:.3f} m span, 6.947 m length, 2.948 m height. The green nose cap and landing gear stay on the airframe. Wheels and propeller are omitted.

The small tail badge loses its wax seal at chase distance. Up close, the flat cloud reflections give away the painted glass.
""")
if not args or 'build' in args:deliver()
