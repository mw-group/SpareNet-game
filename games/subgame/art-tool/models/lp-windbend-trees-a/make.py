"""Run node blender.mjs make.py from this directory to rebuild the set.
The optional refs, inspect, sheet and views modes run individual reviews.
"""
import bpy, sys, os, math, json, struct, mathutils
from pathlib import Path
import numpy as np
from math import pi, sin, cos
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
out=ROOT/'out'
tmp=ROOT/'tmp'
tmp.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
names=['bamboo','cedar','cedar2','fir','fir2','maple','pine','moss']
limits=[290,190,160,160,130,160,210,180]
def glb(f):
    b=Path(f).read_bytes()
    n,=struct.unpack_from('<I',b,12)
    return json.loads(b[20:20+n]),b[28+n:]
def box(name):
    j,_=glb('refs/'+name+'.glb')
    a=j['accessors'][0]
    return np.array([[x,-z,y] for x,y,z in [a['min'],a['max']]]).T
def bounds(name):
    b=box(name)
    return b.min(axis=1),b.max(axis=1)
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=4
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.file_format='PNG'
    s.render.filter_size=1
    return s
def ortho(s,w,h,scale,path):
    camera=bpy.data.cameras.new('Proof')
    ob=bpy.data.objects.new('Proof',camera)
    s.collection.objects.link(ob)
    camera.type='ORTHO'
    camera.ortho_scale=scale
    ob.location=(0,-40,0)
    ob.rotation_euler=(pi/2,0,0)
    s.camera=ob
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
def showmat(ob,ref):
    m=ob.data.materials[0]
    nodes=m.node_tree.nodes
    links=m.node_tree.links
    output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    emi=nodes.new('ShaderNodeEmission')
    if ref:
        tex=nodes.new('ShaderNodeVertexColor')
        tex.layer_name=ob.data.color_attributes[0].name
    else:tex=next(n for n in nodes if n.type=='TEX_IMAGE')
    links.new(tex.outputs[0],emi.inputs[0])
    links.new(emi.outputs[0],output.inputs[0])
def study(ref=True,views=[(0,0),(90,2),(155,16)],path='tmp/references.png',tile=220,h=340):
    s=clear()
    s.world=bpy.data.worlds.new('Grey')
    s.world.node_tree.nodes.get("Background").inputs[0].default_value=(.72,.8,.88,1)
    s.render.film_transparent=False
    for i,name in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=str((ROOT/('refs' if ref else 'out'))/(name+'.glb')))
        ob=bpy.context.selected_objects[0]
        showmat(ob,ref)
        lo,hi=bounds(name)
        mid=(hi+lo)/2
        for k,(angle,pitch) in enumerate(views):
            dup=ob if k==0 else ob.copy()
            if k:s.collection.objects.link(dup)
            rot=mathutils.Euler((math.radians(pitch),0,-math.radians(angle)),"ZXY").to_matrix()
            a=np.array(rot)
            dim=np.ptp(np.array([v.co[:] for v in ob.data.vertices])@a.T,axis=0)
            sc=.92*min(h/dim[2],tile/dim[0])
            dup.scale=(sc/120,)*3
            dup.rotation_mode="XYZ"
            dup.rotation_euler=rot.to_euler()
            dup.location=(np.array([(i-(len(names)-1)/2)*tile,0,((len(views)-1)/2-k)*h])-sc*a@mid)/120
    ortho(s,tile*len(names),h*len(views),max(tile*len(names),h*len(views))/120,path)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'build'
if mode=='refs':study()
def make_texture(s):
    from paint import atlas
    a=atlas()[::-1]/255
    pix=np.ones((1024,1024,4),dtype=np.float32)
    pix[:,:,:3]=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
    img=bpy.data.images.new('Windbend',1024,1024,alpha=False,float_buffer=True)
    img.pixels.foreach_set(pix.ravel())
    img.update()
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.quality=98
    img.save_render(str(tmp/'palette.jpg'),scene=s)
    bpy.data.images.remove(img)
def check(o):
    import bmesh
    from mathutils.bvhtree import BVHTree
    bm=bmesh.new()
    bm.from_mesh(o.data)
    tree=BVHTree.FromBMesh(bm,epsilon=.0001)
    bm.faces.ensure_lookup_table()
    err=[]
    for i,j in tree.overlap(tree):
        if i>=j or set(bm.faces[i].verts)&set(bm.faces[j].verts):continue
        err.append((i,j))
    print('triangles',len(bm.faces),'nonmanifold',sum(not e.is_contiguous for e in bm.edges),'overlap',err[:20],'min edge',min(e.calc_length() for e in bm.edges),'volume',bm.calc_volume(signed=True))
    bm.free()
def build(models):
    import forms
    s=clear()
    make_texture(s)
    mat=bpy.data.materials.new('solid')
    mat.use_backface_culling=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=1
    img=mat.node_tree.nodes.new('ShaderNodeTexImage')
    img.image=bpy.data.images.load(str(tmp/'palette.jpg'))
    mat.node_tree.links.new(img.outputs[0],bs.inputs[0])
    for name in models:
        model=(forms.conifer(name) if name in names[1:5] else getattr(forms,name)()).fit(*bounds(name))
        me=bpy.data.meshes.new('hard')
        me.from_pydata(model.p,[],model.f)
        me.update()
        ob=bpy.data.objects.new('hard',me)
        s.collection.objects.link(ob)
        ob.data.materials.append(mat)
        uv=me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.array(model.uv,dtype=np.float32).ravel())
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        print(name,end=' ')
        check(ob)
        assert len(model.f)<=limits[names.index(name)]
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True,
            export_image_format='AUTO',export_normals=True,export_texcoords=True,export_yup=True,export_apply=True)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(me)
if mode=='build':
    study()
if mode in ('build','proof'):
    build(names)
    study(False,[(0,0),(90,0),(180,0),(-90,0),(34,13)],'tmp/proof.png',232,340)
    study(False,[(12,0),(-67,0),(170,1)],'tmp/small.png',92,110)
if mode in ('build','views','sheet'):
    import display
    if mode!='sheet':display.distance(clear,showmat)
    display.sheet(clear,ortho,showmat)
if mode in ('build','inspect'):
    from inspect_mesh import report
    report(names,limits)
