"""Rebuild from the paint sources with node blender.mjs make.py
Optional arguments: -- fast, -- proof, -- sheet, -- export
"""
import os, sys, time, pathlib, struct, json, math
from math import cos,sin,radians
import numpy as np
import bpy
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import pan,bake
T0=time.monotonic()
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for d in ['tmp','out']: os.makedirs(d,exist_ok=True)
names=['sw-highpan','sw-highpan-far']
atlas=root/'tmp/atlas.jpg'

def read_pixels(p,alpha=False):
    im=bpy.data.images.load(str(root/p),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return (a.reshape(h,w,4)[::-1,:,:4 if alpha else 3]*255).copy()

def save_pixels(p,data):
    h,w,c=data.shape
    im=bpy.data.images.new('bake',w,h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    arr=np.ones((h,w,4),dtype='f')
    arr[:,:,:3]=data[::-1,:,:3]/255.
    im.pixels.foreach_set(arr.ravel())
    im.file_format='JPEG' if str(p).endswith('jpg') else 'PNG'
    im.filepath_raw=str(root/p)
    im.save(quality=97)
    bpy.data.images.remove(im)

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material():
    mat=bpy.data.materials.new('set')
    if not mat.node_tree: mat.use_nodes=True
    graph=mat.node_tree
    node=graph.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(str(atlas))
    graph.links.new(node.outputs['Color'],graph.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat

def pack(path):
    # Set the unlit flag explicitly. The same byte-exact JPEG is required
    # for both files. Do not change any of Blender's geometry buffers.
    b=path.read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+n])
    buf=b[28+n:]
    view=doc['bufferViews'][doc['images'][0]['bufferView']]
    offset=view.get('byteOffset',0)
    assert buf[offset:offset+view['byteLength']]==atlas.read_bytes()
    mat=doc['materials'][0]
    mat['extensions']={'KHR_materials_unlit':{}}
    mat['doubleSided']=False
    doc['extensionsUsed']=['KHR_materials_unlit']
    doc['meshes'][0]['name']='hard'
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*((-len(js))%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,len(js)+len(buf)+28,len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf)

def send(far):
    clean()
    model=pan.Model().build(far)
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(model.xyz,[],model.tris)
    mesh.update()
    uv=mesh.uv_layers.new(name='paint')
    for loop,(s,t) in zip(uv.data,model.st):loop.uv=(s/1024.,1.-t/1024.)
    for p,part in zip(mesh.polygons,model.labels):
        p.use_smooth=part in ('pan','lip','boss','chain','eye','leg')
    assert not mesh.validate()
    ob=bpy.data.objects.new('hard',mesh)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    mesh.materials.append(material())
    path=root/'out'/(names[far]+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
        export_yup=True,export_normals=True,export_texcoords=True,export_apply=True,
        export_materials='EXPORT',export_image_format='AUTO',export_animations=False,
        export_cameras=False,export_lights=False,export_morph=False)
    pack(path)
    print(path.name,len(mesh.polygons),'triangles',len(mesh.vertices),'welded vertices')

def setup(far):
    clean()
    bpy.ops.import_scene.gltf(filepath=str(root/'out'/(names[far]+'.glb')))
    obj=next(ob for ob in bpy.context.scene.objects if ob.type=='MESH')
    mat=obj.data.materials[0]
    graph=mat.node_tree
    image=next(n.image for n in graph.nodes if n.type=='TEX_IMAGE')
    graph.nodes.clear()
    tex=graph.nodes.new('ShaderNodeTexImage')
    tex.image=image
    emit=graph.nodes.new('ShaderNodeEmission')
    output=graph.nodes.new('ShaderNodeOutputMaterial')
    graph.links.new(tex.outputs['Color'],emit.inputs['Color'])
    graph.links.new(emit.outputs[0],output.inputs['Surface'])
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.dither_intensity=0.
    scene.camera=bpy.data.objects.new('Inspection camera',bpy.data.cameras.new('Review'))
    scene.collection.objects.link(scene.camera)
    scene.camera.data.clip_end=4000.
    return scene

def shoot(scene,file,W,H,az,el,ortho=0,dist=0,height=-152,fov=88,z=24,yaw=0):
    cam=scene.camera; d=cam.data
    d.sensor_fit='HORIZONTAL'
    n=Vector((cos(radians(az)),sin(radians(az)),0))
    look=Vector((cos(radians(az+yaw)),sin(radians(az+yaw)),0))
    direction=-look*math.cos(radians(el))+Vector((0,0,math.sin(radians(el))))
    if ortho:
        d.type='ORTHO';d.ortho_scale=ortho
        cam.location=Vector((0,0,z))-direction*580
    else:
        d.type='PERSP'; d.lens=18/math.tan(radians(fov)*.5)
        cam.location=n*dist+Vector((0,0,height))
    cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_percentage=100
    scene.render.resolution_x=W
    scene.render.resolution_y=H
    scene.render.filepath=str(root/'tmp'/(file+'.png'))
    bpy.ops.render.render(write_still=True)
    print('rendered',file,round(time.monotonic()-T0,2),flush=True)

def review():
    scene=setup(0)
    for file,az,el in [('front',-90,2),('back',90,4),('left',180,6),('right',0,6),('three',-127,29),('down',-82,72)]:
        shoot(scene,file,920,400 if el<10 else (710 if el<40 else 880),az,el,327,z=38 if el<10 else (45 if el<40 else 20))
    shoot(scene,'approach',1280,760,-89,35,dist=190)
    shoot(scene,'passing',1280,760,-89,25,dist=90,height=26-240*math.tan(radians(25)))
    scene=setup(1)
    shoot(scene,'distant',840,410,-75,6,330,z=38)
    shoot(scene,'farbelow',840,720,70,37,330,z=39)

if 'sheet' not in opts and 'proof' not in opts:
    clean()
    if 'fast' not in opts:
        save_pixels(atlas,bake.bake(read_pixels('art/body.jpg'),read_pixels('art/trim.jpg')))
    for level in range(2): send(level)
if 'export' not in opts:
    if 'sheet' not in opts: review()
    if 'proof' not in opts:
        import page
        page.compose(root,setup,shoot,save_pixels,read_pixels,clean)
        (root/'out/notes.md').write_text("""# The High Pan

| File | Triangles | Loose shells |
| --- | ---: | ---: |
| sw-highpan.glb | 420 | 17 |
| sw-highpan-far.glb | 118 | 4 |

Both use the same embedded 1024 × 1024 JPEG. The pan, lip and boss form one surface. The eye, three chains and twelve pieces of the city are separate. The lowest point of the iron eye is at height zero.

The chain ends are the compromise I notice most. The middle link of each near chain has a real opening. Paint describes the other links, which look blockier edge-on. The far model uses paint for the boss and omits the hanging eye and city.

The sheet uses the reimported GLBs. Both ground views retain 40% contrast. The second camera is 112 m below the rim, placing the opposite edge at 25°.
""",encoding='utf8')
print('Complete',time.monotonic()-T0)
