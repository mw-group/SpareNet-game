"""Run 'node blender.mjs make.py' to rebuild the atlas, props, sheet and audit.
Optional passes: refs, inspect, sheet, or test followed by one or more short names.
All generated intermediates stay in tmp/.
"""
import bpy, os,sys,math,json
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
Path("tmp").mkdir(exist_ok=True)
Path("out").mkdir(exist_ok=True)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'all'
names=[p.stem for p in sorted(Path('refs').glob('*.glb'))]
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def render(folder,views,file,w,h,cols=0,game=False):
    clean()
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=12 if file=="pair" else 5
    sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    n=2 if file=="pair" else len(views)
    grounds=[]
    nx=cols or n
    ny=(len(names)*n+nx-1)//nx
    sc.render.resolution_x=w*nx
    sc.render.resolution_y=h*ny
    sc.render.resolution_percentage=100
    bpy.ops.object.camera_add(location=(0,0,20))
    cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w*nx,h*ny)/w
    sc.camera=cam
    for i,name in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=str(root/folder/(name+'.glb')))
        objs=list(bpy.context.selected_objects)
        for ob in objs:
            ob.data.transform(ob.matrix_world)
            ob.matrix_world=Matrix.Identity(4)
            mat=ob.data.materials[0]
            nt=mat.node_tree
            em=nt.nodes.new('ShaderNodeEmission')
            if folder=='refs':
                tex=nt.nodes.new('ShaderNodeVertexColor')
                tex.layer_name=ob.data.color_attributes[0].name
            else:
                tex=next(t for t in nt.nodes if t.type=='TEX_IMAGE')
            nt.links.new(tex.outputs[0],em.inputs[0])
            nt.links.new(em.outputs[0],next(t for t in nt.nodes if t.type=='OUTPUT_MATERIAL').inputs[0])
        for j,(az,el) in enumerate(views[name] if file=="pair" else views):
            m=Matrix.Rotation(math.radians(el-90),4,'X')@Matrix.Rotation(math.radians(-az),4,'Z')
            pts=[m@v.co for ob in objs for v in ob.data.vertices]
            mid=Vector([(max(a)+min(a))/2 for a in zip(*pts)])
            size=[max(a)-min(a) for a in zip(*pts)]
            s=min(.875/size[0],h/w*.84/size[1]) if not game else 1/3.7
            if file=='pair':
                s=min(.902/size[0],h/w*.874/size[1])*(1 if not j else .939)
                feet=[s*(m@v.co-mid) for ob in objs for v in ob.data.vertices if v.co.z<.006]
                grounds.append([name,[(.5+p.x,.5-p.y*w/h) for p in feet],s])
            k=i*n+j
            xy=Vector((k%nx-(nx-1)/2,((ny-1)/2-k//nx)*h/w,0))
            for ob in objs:
                copy=ob.copy()
                sc.collection.objects.link(copy)
                copy.matrix_world=Matrix.Translation(xy-s*mid)@Matrix.Scale(s,4)@m
        for ob in objs:bpy.data.objects.remove(ob,do_unlink=True)
    if grounds:Path('tmp/feet.json').write_text(json.dumps(grounds))
    sc.render.filepath=str(root/'tmp'/(file+'.png'))
    bpy.ops.render.render(write_still=True)
if mode=='refs':
    render('refs',[(0,8),(43,32),(155,24),(-70,50)],'refs',365,290)
def share_sampler(path):
    # Blender writes one texture entry per node tree, even for the same image.
    # Coalesce equal entries without modifying a byte of the binary chunk.
    import struct
    data=path.read_bytes()
    stop=20+struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:stop])
    slots=doc['textures']
    if len(slots)==1:return
    assert all(slot==slots[0] for slot in slots)
    doc['textures']=slots[:1]
    for m in doc['materials']:
        m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    content=json.dumps(doc,separators=(',',':')).encode()
    content+=b' '*(-len(content)%4)
    rest=struct.pack('<I4s',len(content),b'JSON')+content+data[stop:]
    path.write_bytes(data[:8]+struct.pack('<I',12+len(rest))+rest)

def build(name):
    import shapes, numpy as np
    from read import read
    from mathutils.bvhtree import BVHTree
    clean()
    shapes.start()
    parts=getattr(shapes,name[2:])()
    refs=list(read(Path('refs')/(name+'.glb')))
    assert len(parts)==len(refs)
    img=bpy.data.images.load(str(root/'tmp'/'orchard.jpg'))
    img.name='orchard'
    ref=np.vstack([a['p'] for _,_,a,_ in refs])
    pts=np.vstack([np.array(v) for v,_ in parts])
    scale=np.ptp(ref,axis=0)/np.ptp(pts,axis=0)
    offset=ref.min(0)-scale*pts.min(0)
    print('MODEL',name,scale,offset,flush=True)
    for (verts,faces),(obj,mat,_,_) in zip(parts,refs):
        mesh=bpy.data.meshes.new(obj)
        mesh.from_pydata([np.array(v)*scale+offset for v in verts],[],[f for f,t in faces])
        mesh.update()
        uv=mesh.uv_layers.new(name='UVMap')
        for poly,(f,coord) in zip(mesh.polygons,faces):
            for i,st in zip(poly.loop_indices,coord):uv.data[i].uv=st
            poly.use_smooth=True
        m=bpy.data.materials.new(mat)
        m.use_nodes=True
        m.use_backface_culling=True
        nodes=m.node_tree.nodes
        bsdf=nodes.get('Principled BSDF')
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=img
        m.node_tree.links.new(tex.outputs[0],bsdf.inputs[0])
        mesh.materials.append(m)
        ob=bpy.data.objects.new(obj,mesh)
        bpy.context.collection.objects.link(ob)
        mesh.calc_loop_triangles()
        print('TOPO',name,obj,len(mesh.loop_triangles),'triangles',len(verts),'vertices')
        tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)
        ts=mesh.loop_triangles
        problems=[(ts[i].polygon_index,ts[j].polygon_index) for i,j in tree.overlap(tree) if i<j and not set(ts[i].vertices[:])&set(ts[j].vertices[:])]
        if problems:print('CLASH',len(problems),problems[:12],[list(np.round(mesh.polygons[k].center,3)) for k in problems[0]])
        # Run after triangulation. Report intersections and local degeneracies.
        import bmesh
        bm=bmesh.new()
        bm.from_mesh(mesh)
        print('QUALITY edges',len(bm.edges),'border',sum(e.is_boundary for e in bm.edges),'orientation', sum(e.is_manifold and not e.is_contiguous for e in bm.edges),'minimum', min(e.calc_length() for e in bm.edges),'volume',bm.calc_volume(signed=True),'minarea',min(t.area for t in ts))
        bad=[e for e in bm.edges if e.is_manifold and not e.is_contiguous]
        if bad: print('WIND',[[f.index for f in e.link_faces] for e in bad][:12])
        if problems:
            for i,j in problems[:6]:
                for id in [i,j]:print('hit',id,[[round(float(p),4) for p in mesh.vertices[k].co] for k in mesh.polygons[id].vertices])
        assert not problems and not bad, 'Intersecting faces or inconsistent winding'
        bm.free()
    bpy.ops.export_scene.gltf(filepath=str(root/'out'/(name+'.glb')),export_format='GLB',export_image_format='AUTO',export_texcoords=True,export_normals=True,export_yup=True,export_cameras=False,export_lights=False,export_morph=False,export_apply=True)
    share_sampler(root/'out'/(name+'.glb'))
if mode!='refs':
    import subprocess
    if not (root/'tmp/orchard.jpg').exists() or mode in ['paint','all']:subprocess.run(['python3','paint.py'],check=True)
    if len(args)>1:names=['x-'+n for n in args[1:]]
    if mode not in ['view','sheet']:
        for n in names:build(n)
    if mode in ['test','paint','view']:
        render('out',[(0,4),(36,28),(-87,11),(175,18),(-29,48)],'proof',380,344)
if mode=='inspect':
    render('out',[(0,3),(33,26),(-90,4),(90,8),(177,18),(-37,46)],'turn',370,326)
    render('out',[(25,38),(-140,40)],'distance',218,184,cols=4,game=True)

if mode in ['sheet','all']:
    views={'x-scarecrow':[(-7,10),(155,27)],'x-signpost':[(14,15),(-142,24)],
           'x-pond':[(-17,43),(145,32)],'x-pinwheels':[(-9,13),(152,23)],
           'x-swing':[(22,16),(-144,24)],'x-telescope':[(49,20),(-118,19)]}
    names=list(views)
    render('out',views,'pair',800,800,cols=4)
    subprocess.run(['python3','sheet.py'],check=True)
    subprocess.run(['python3','check.py'],check=True)
