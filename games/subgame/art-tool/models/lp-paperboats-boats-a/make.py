"""Pond racers. Run node blender.mjs make.py for the full build.
Optional stages: refs, clay, paint, study, angles, export, sheet, distance, verify.
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
import hull,paint,plate,check
(ROOT/'out').mkdir(exist_ok=True)
(ROOT/'tmp').mkdir(exist_ok=True)
if not args: args=['refs','paint','study','angles','export','sheet','distance','verify']
print('Build stages',args)
names=['boat%d-%d'%(i,j) for i in range(2) for j in range(3)]

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def cam(w,h,span,filename,eye=(0,-1,0),target=(0,0,0),sample=3):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.samples=sample; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Pearl')
    sc.world.color=(.86,.86,.82)
    cd=bpy.data.cameras.new('plate'); ob=bpy.data.objects.new('plate',cd); sc.collection.objects.link(ob)
    ob.location=Vector(target)+Vector(eye).normalized()*16
    ob.rotation_euler=Vector(eye).to_track_quat('Z','Y').to_euler()
    cd.type='ORTHO'; cd.ortho_scale=span
    sc.camera=ob; sc.render.filepath=str(ROOT/filename)
    sc.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
    
def emission(mat,attrib=None,im=None):
    nt=mat.node_tree; nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0],output.inputs[0])
    if im:
        node=nt.nodes.new('ShaderNodeTexImage'); node.image=im
    else:
        node=nt.nodes.new('ShaderNodeVertexColor'); node.layer_name=attrib
    nt.links.new(node.outputs['Color'],em.inputs[0])

def refs():
    clear()
    for i,n in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'refs'/(n+'.glb')))
        ob=bpy.context.selected_objects[0]
        emission(ob.data.materials[0],ob.data.color_attributes[0].name)
        for j,ang in enumerate(((0.44,0,1.0),(.55,0,-2.55))):
            q=ob if j==0 else ob.copy()
            if j: bpy.context.scene.collection.objects.link(q)
            pose(q,math.degrees(ang[2]),math.degrees(ang[0]),-4.55+(i//3*2+j)*3.03,1.44-i%3*2.32)
    cam(1664,930,12.35,'tmp/refs.png',sample=4)




def pose(ob,az,el,x,z):
    mat=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
    ob.matrix_world=Matrix.Translation((x,0,z))@mat

def study(raw=False):
    clear()
    if not raw: im=bpy.data.images.load(str(ROOT/'tmp/pond.jpg'))
    for j in range(3):
        ob=hull.mesh(j%2,j)
        mat=bpy.data.materials.new('solid')
        ob.data.materials.append(mat)
        if raw:
            nt=mat.node_tree;nt.nodes.clear()
            out=nt.nodes.new('ShaderNodeOutputMaterial')
            em=nt.nodes.new('ShaderNodeEmission')
            geom=nt.nodes.new('ShaderNodeNewGeometry')
            dot=nt.nodes.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.27,-.25,.4)
            nt.links.new(geom.outputs['Normal'],dot.inputs[0])
            add=nt.nodes.new('ShaderNodeMath'); add.operation='ADD';add.inputs[1].default_value=.36
            nt.links.new(dot.outputs['Value'],add.inputs[0])
            nt.links.new(add.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
        else:emission(mat,im=im)
        col=[(59,22),(142,35),(90,1)]
        for k,(az,el) in enumerate(col):
            t=ob if k==0 else ob.copy()
            if k:bpy.context.scene.collection.objects.link(t)
            pose(t,az,el,(k-1)*2.87,1.46-2.27*j)
    cam(1920,1470,8.74,'tmp/'+('clay' if raw else 'review')+'.png',sample=5)
if 'refs' in args:refs()
if 'clay' in args:study(True)
if 'paint' in args:
    clear()
    paint.build(ROOT/'tmp/pond.jpg')
if 'study' in args:study()

def angles():
    clear()
    im=bpy.data.images.load(str(ROOT/'tmp/pond.jpg'))
    for j in range(3):
        ob=hull.mesh(1-j%2,j)
        mat=bpy.data.materials.new('solid')
        ob.data.materials.append(mat)
        emission(mat,im=im)
        for k,(az,el) in enumerate([(0,16),(180,26),(-118,26),(-90,6)]):
            t=ob if k==0 else ob.copy()
            if k:bpy.context.scene.collection.objects.link(t)
            pose(t,az,el,[-3.68,-2.04,.38,3.48][k],1.53-2.45*j)
    cam(1920,1392,10.4,'tmp/angles.png',sample=8)
if 'angles' in args:angles()

def deliver_boat(i):
    clear()
    im=bpy.data.images.load(str(ROOT/'tmp/pond.jpg'))
    ob=hull.mesh(i//3,i%3)
    mat=bpy.data.materials.new('solid')
    nt=mat.node_tree
    nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    unlit=nt.nodes.new('ShaderNodeBackground')
    texture=nt.nodes.new('ShaderNodeTexImage'); texture.image=im
    nt.links.new(texture.outputs[0],unlit.inputs[0]); nt.links.new(unlit.outputs[0],output.inputs[0])
    ob.data.materials.append(mat)
    for f in ob.data.polygons:f.use_smooth=True
    ob.data.set_sharp_from_angle(angle=math.radians(40))
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'out'/(names[i]+'.glb')),export_format='GLB',
        export_draco_mesh_compression_enable=False,export_yup=True,export_normals=True,export_texcoords=True,
        export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=98,export_animations=False,
        export_cameras=False,export_lights=False,export_morph=False,export_skins=False)

if 'export' in args:
    for i in range(6):deliver_boat(i)

if 'sheet' in args:plate.contact(ROOT,names)
if 'distance' in args:plate.distance(ROOT,names)
if 'verify' in args:check.run()
