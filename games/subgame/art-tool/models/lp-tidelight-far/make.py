"""Rebuild and verify the set with node blender.mjs make.py.

Useful partial builds: refs, paint, [model name] see, distance, proof, sheet, verify.
Render stages re-import the delivered GLBs and wire Base Color directly to emission.
"""
import bpy,math,sys,os
from pathlib import Path
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ['tmp','out']:
    (root/folder).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
items=['hut','isle','lighthouse','tide']
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def render(folder,path,angles,w=1500,h=1060,solo=None,quality=2,distant=False):
    clean()
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=quality
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.view_settings.view_transform='Standard'
    s.render.resolution_percentage=100
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add(location=(0,-100,0), rotation=(math.pi/2,0,0))
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'; s.camera.data.ortho_scale=max(w,h)/100
    s.camera.data.clip_end=400
    for k,f in enumerate(items):
        if solo and solo!=f:continue
        bpy.ops.import_scene.gltf(filepath=str(root/folder/(f+'.glb')))
        src=list(bpy.context.selected_objects)
        for o in src:
            m=o.active_material
            tree=m.node_tree
            link=tree.links.new
            bc=tree.nodes.get('Principled BSDF').inputs['Base Color']
            em=tree.nodes.new('ShaderNodeEmission')
            if bc.links:link(bc.links[0].from_socket,em.inputs[0])
            else:em.inputs[0].default_value=bc.default_value
            link(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
        if distant:
            s.camera.data.type='PERSP';s.camera.data.lens=34
            s.camera.location=(0,-30,0)
        for j,(a,e) in enumerate(angles):
            R=Matrix.Rotation(math.radians(e),4,'X')@Matrix.Rotation(-math.radians(a),4,'Z')
            ps=[R@o.matrix_world@v.co for o in src for v in o.data.vertices]
            x0,x1=min(p.x for p in ps),max(p.x for p in ps)
            z0,z1=min(p.z for p in ps),max(p.z for p in ps)
            if distant: x,y,cw,ch=w/2,h/2,w,h
            elif solo:
                cols=len(angles)//2
                cw,ch=w/cols,h/2
                x,y=(j%cols+.5)*cw,(j//cols+.5)*ch
            elif k==3:
                if j>=2: continue
                x,y,cw,ch=(j+.5)*w/2,h*.89,w/2,h*.21
            else:
                x,y,cw,ch=(k+.5)*w/3,(j+.5)*h*.78/len(angles),w/3,h*.78/len(angles)
            d=min((cw-14)/(x1-x0),(ch-18)/(z1-z0))*.01
            T=Matrix.Translation(((x-w*.5)*.01-d*(x1+x0)*.5,0,(h*.5-y)*.01-d*(z1+z0)*.5))
            if distant:T=Matrix.Translation((0,0,-(z1+z0)/2));d=1
            for o in src:
                c=o.copy()
                s.collection.objects.link(c)
                c.matrix_world=T@Matrix.Scale(d,4)@R@o.matrix_world
        for o in src:bpy.data.objects.remove(o,do_unlink=True)
    s.render.filepath=str(root/path)
    bpy.ops.render.render(write_still=True)
if 'refs' in args:
    render('refs','tmp/refs.png',[(22,11),(200,18)])
def build(f,shape):
    clean()
    image=bpy.data.images.load(str(root/'tmp/harbour.jpg'))
    materials={}
    for n,mat in [('soft','wax'),('hard','solid'),('hard-light','lit_shine')]:
        if n not in {face[3] for face in shape.f}:continue
        m=bpy.data.materials.new(mat);m.use_nodes=True
        m.use_backface_culling=True
        tree=m.node_tree
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=image
        tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
        materials[n]=m
    shape.finish(materials)
    bpy.ops.export_scene.gltf(filepath=str(root/'out'/(f+'.glb')),export_format='GLB',export_image_format='AUTO',export_yup=True,export_normals=True,export_texcoords=True,export_materials='EXPORT',export_apply=True,export_cameras=False,export_lights=False,export_morph=False,export_draco_mesh_compression_enable=False)
    # Blender writes one texture handle per node graph even for identical images.
    # Keep a single image, texture and sampler in the delivered binary.
    import struct,json
    target=root/'out'/(f+'.glb')
    data=target.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    gltf=json.loads(data[20:20+n])
    textures=gltf['textures']
    assert all(t==textures[0] for t in textures)
    gltf['textures']=textures[:1]
    for material in gltf['materials']:
        material['pbrMetallicRoughness']['baseColorTexture']['index']=0
    content=json.dumps(gltf,separators=(',',':')).encode('utf8')
    content+=b' '*(-len(content)%4)
    binary=data[20+n:]
    target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(content)+len(binary)+20,len(content),b'JSON')+content+binary)
def invoke(name):
    import subprocess
    subprocess.run(['python3',name+'.py'],cwd=root,check=True)
if not args or 'paint' in args:invoke('paint')
for name in items:
    if not args or name in args:
        build(name,__import__(name).model())

if 'see' in args:
    for name in items:
        if name in args:render('out','tmp/'+name+'.png',[(0,8),(90,12),(180,8),(270,12),(209,16),(333,26)],1500,1180,name)
if 'proof' in args:
    render('out','tmp/proof.png',[(20,12),(200,14)],1600,1480)
    render('out','tmp/wave.png',[(0,8),(180,10)],1600,540,'tide')

if 'distance' in args or not args:
    for name in items:
        render('out','tmp/range-'+name+'.png',[(200 if name!='tide' else 3,15)],760,520,name,6,True)
if 'sheet' in args or not args:
    angles={'hut':[(200,12),(-28,15)],'isle':[(16,12),(201,17)],'lighthouse':[(205,9),(-14,13)],'tide':[(2,11),(178,14)]}
    for name in items:
        w,h={'hut':(1240,3000),'isle':(1450,2600),'lighthouse':(880,3000),'tide':(3240,1040)}[name]
        render('out','tmp/large-'+name+'.png',angles[name],w,h,name,8)
    invoke('sheet')
    if not args:
        assert (root/'out/sheet.png').stat().st_size>0
if not args or 'verify' in args:
    import verify
    verify.audit()
