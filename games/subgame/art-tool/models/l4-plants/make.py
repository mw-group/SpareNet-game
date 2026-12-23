"""Rebuild using node blender.mjs make.py or pass 'turn' to inspect the models."""
import bpy,sys,math
from pathlib import Path
from mathutils import Euler
import numpy as np
from math import pi,radians
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from shapes import *
from paint import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=root/'out'; tmp=root/'tmp'
for d in [out,tmp]: d.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.view_settings.view_transform='Standard'
sc.display.shading.light='FLAT'
sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_specular_highlight=False
sc.display.shading.show_shadows=False
sc.display.shading.show_cavity=False
sc.display.shading.show_object_outline=False
sc.display.shading.show_backface_culling=False
sc.display.render_aa='8'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100

def material(a):
    path=tmp/'pass.jpg'
    write(a,path,True)
    im=bpy.data.images.load(str(path))
    m=bpy.data.materials.new('set')
    if not m.use_nodes: m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    m.node_tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
    m.node_tree.nodes.active=tex
    return m

def build(g,mat):
    p=np.array(g.p)
    print(g.name,len(g.p),len(g.f),p.min(axis=0),p.max(axis=0))
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(g.p,[],g.f)
    mesh.update()
    uv=mesh.uv_layers.new()
    for poly,row in zip(mesh.polygons,g.uv):
        poly.use_smooth=True
        for i,(u,v) in zip(poly.loop_indices,row):
            uv.data[i].uv=(u/512,1-v/512)
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(g.name,mesh)
    sc.collection.objects.link(obj)
    return obj

cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO'
cam.location=(0,-30,0);cam.rotation_euler=(pi/2,0,0)
def render(name,wide,high,width,models):
    for o in objs.values(): o.hide_render=True
    tmpobjs=[]
    for ob,angle,el,x,z in models:
        cp=bpy.data.objects.new('View',ob.data)
        sc.collection.objects.link(cp)
        cp.rotation_mode='ZXY'
        cp.rotation_euler=Euler((radians(el),0,radians(-angle)),'ZXY')
        cp.location=(x,0,z)
        tmpobjs.append(cp)
    sc.render.resolution_x=wide;sc.render.resolution_y=high
    cam.data.ortho_scale=width
    sc.render.filepath=str(tmp/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in tmpobjs: bpy.data.objects.remove(o,do_unlink=True)
    for o in objs.values(): o.hide_render=False

forms=[fir(),far(),drift(),tuft()]
atlas_map=colour_base()
far_bake(atlas_map,*forms[:2])
ground(atlas_map,*forms[2:])
mat=material(finish(atlas_map))
objs={f.name:build(f,mat) for f in forms}
tree=objs['m4-fir']
render('turn',1800,750,17.1,[(tree,i*72,6,(i-2)*3.37,-3.) for i in range(5)])
render('study',1600,860,13.6,[(tree,i,el,(k-1.5)*3.32,-3.) for k,(i,el) in enumerate([(28,16),(90,0),(180,-7),(270,0)])])

far_tree=objs['m4-fir-far']
render('check_lod',1536,472,25.6,[(ob,i,4,(k*2+j-3.5)*3.18,-3) for k,i in enumerate((0,90,155,252)) for j,ob in enumerate([tree,far_tree])])
render('distant',456,114,27.0,[(ob,i,1,(k*2+j-3.5)*3.3,-3) for k,i in enumerate((0,65,180,248)) for j,ob in enumerate([tree,far_tree])])

barrow=objs['m4-drift']; grass=objs['m4-tuft']
render('drifts',1496,1120,8.9,[(barrow,i,el,(k%2-.5)*4.36,(1-k//2)*2.09-.15) for k,(i,el) in enumerate([(0,13),(180,13),(29,23),(211,20),(90,19),(275,21)])])
render('tufts',1610,824,3.05,[(grass,i,el,(k%4-1.5)*.741,(.5-k//4)*.73-.194) for k,(i,el) in enumerate([(0,13),(90,15),(180,13),(270,13),(34,21),(142,20),(210,18),(287,23)])])

def distance_proof():
    # Match a 1080-line screen with a vertical field of view of 55 degrees,
    # cropping the centre of the frame to the four comparisons.
    cam.location=(0,-60,1.65)
    cam.rotation_euler=(pi/2+math.atan(1.43/60),0,0)
    cam.data.type='PERSP'
    cam.data.clip_end=180
    cam.data.lens=36*(540/math.tan(radians(27.5)))/512
    render('pass_60m',512,145,28,[(ob,i,0,(k*2+j-3.5)*3.52,0)
        for k,i in enumerate((0,81,172,252)) for j,ob in enumerate((tree,far_tree))])
    cam.data.type='ORTHO'
    cam.location=(0,-30,0)
    cam.rotation_euler=(pi/2,0,0)
distance_proof()

def export_all():
    import struct,json
    shared=(tmp/'pass.jpg').read_bytes()
    for name,ob in objs.items():
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        dest=out/(name+'.glb')
        bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',
            use_selection=True, export_animations=False,export_cameras=False,
            export_apply=True,export_yup=True,export_image_format='AUTO',
            export_texcoords=True,export_normals=True,export_materials='EXPORT')
        data=dest.read_bytes()
        end=20+struct.unpack_from('<I',data,12)[0]
        doc=json.loads(data[20:end])
        # Use one portable mesh name even when Blender appends a datablock suffix.
        doc['meshes'][0]['name']='hard'
        doc['nodes'][0]['name']='hard'
        doc['images'][0]['name']='pass'
        doc['materials']=[{'name':'set','doubleSided':True,'pbrMetallicRoughness':{
                'baseColorTexture':{'index':0},'metallicFactor':0.0,'roughnessFactor':1.0}}]
        doc.pop('extensionsUsed',None)
        doc.pop('extensionsRequired',None)
        image=doc['images'][0]
        view=doc['bufferViews'][image['bufferView']]
        start=end+8+view.get('byteOffset',0)
        assert image['mimeType']=='image/jpeg'
        assert data[start:start+view['byteLength']]==shared
        raw=json.dumps(doc,separators=(',',':')).encode('utf8')
        raw+=b' '*((-len(raw))%4)
        dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(raw)+len(data)-end,len(raw),b'JSON')+raw+data[end:])
if 'turn' not in args:
    export_all()
    import sheet
    sheet.proof(sc,cam,objs,tmp,out/'sheet.png')
    import check
    results=check.check()
    rows='\n'.join('| '+label+' | '+str(count)+' | '+str(parts)+' |' for label,count,parts in results)
    (out/'notes.md').write_text("""# The High Pass

| Model | Triangles | Loose shells |
| --- | ---: | ---: |
"""+rows+"""

All four files embed the same 512 × 512 JPEG. The UV islands have at least 10 pixels of separation. Each mesh is named `hard` and uses the opaque, double-sided `set` material.

Shell counts join matching positions at UV seams. The tuft has one snow cushion and six grass sheets. The far fir is closed. The buried bases on the other three models are open.

The 36-triangle fir loses some of the crown curl and fills in the gaps between boughs. I can still see the change in the 60 m Blender comparison (55° vertical field of view, 1080p). Some grass tips look thin edge-on.

Rebuild from the project folder with `node blender.mjs make.py`. The script uses `boughs.jpg` as the source for the painted foliage and checks the exported files.
""",encoding='utf8')
