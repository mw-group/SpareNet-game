"""Import the written assets with Blender's glTF reader and check game-height sightlines."""
import bpy,sys,os,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
assets={}
expected=json.load(open('tmp/board.json'))[2]
shared={}
for path in sorted((root/'out').glob('*.glb')):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(path),import_shading='NORMALS')
    ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
    assets[path.stem]=ob
    n,_,dims,limit=expected[path.stem]
    assert len(ob.data.polygons)==n and max(abs(a-b) for a,b in zip(ob.dimensions,dims))<.0001
    assert ob.data.uv_layers and not ob.data.color_attributes
    print('Imported',ob.name,len(ob.data.polygons),list(ob.dimensions))
    ob.hide_render=True
    for mat in ob.data.materials:
        if mat is None:continue
        for node in mat.node_tree.nodes:
            if node.type!='TEX_IMAGE':continue
            img=node.image
            key=img.name.split('.')[0]
            assert tuple(img.size)==(4096,4096)
            if key in shared and shared[key]!=img:
                node.image=shared[key]
                if not img.users:bpy.data.images.remove(img)
            else:shared[key]=img

assert len(assets)==12
scene.world=bpy.data.worlds.new('Void');scene.world.color=(.32,.42,.61)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.cycles.max_bounces=2
scene.cycles.use_denoising=True;scene.cycles.transparent_max_bounces=20
scene.render.film_transparent=False
bpy.ops.mesh.primitive_plane_add(size=120,location=(0,2,-.001))
floor=bpy.context.object
mat=bpy.data.materials.new('Ground');mat.diffuse_color=(.18,.127,.086,1);mat.roughness=.88
floor.data.materials.append(mat)
for vec,col,power,r in [((-5,-3,4),(1,.68,.43),4,.16),((1,2,1),(.69,.78,1),1.2,.34)]:
    light=bpy.data.lights.new('Sky','SUN');light.color=col;light.angle=r;light.energy=power
    ob=bpy.data.objects.new('Late sun',light);scene.collection.objects.link(ob)
    ob.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler()

scene.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('Walkthrough',bpy.data.cameras.new('Lens'));scene.collection.objects.link(cam)
cam.location=(0,-4.5,1.65);cam.rotation_euler=(Vector((0,6,1.69))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=27
scene.camera=cam
def model(n,x,y,r):
    ob=assets[n].copy();scene.collection.objects.link(ob);ob.location=(x,y,0);ob.rotation_euler[2]=math.radians(r);ob.hide_render=False
model('gate',0,7,0)
model('booth',3.5,6.6,-6)
for i in range(3):model('fence',-4-i*3,7,0)
model('lamp',-2.94,6.8,8)
model('lamp-work',1.95,2.72,-26)
model('barrier-arm',-1.12,5.48,0)
model('truck-robbers',5.9,5.22,-34)
model('van-police',-4.61,4.58,34)
model('car-wreck',-5.41,.04,114)
model('rock-a',8.47,10,2)
model('rock-b',3.66,1.03,-24)
model('scrub',2.24,.32,-4)
scene.render.resolution_x=1760;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.filepath=str(root/'tmp/reimport.png')
bpy.ops.render.render(write_still=True)
# Close-up audit in world space for the material transitions and mounting details
for ob in scene.objects:
    if ob.type=='MESH' and ob!=floor:ob.hide_render=True
scene.render.resolution_x=720;scene.render.resolution_y=504
scene.cycles.samples=5
for nm,p,q in [
 ('van-police',(1.73,-2.54,1.26),(.82,-1.24,1.14)),
 ('truck-robbers',(.65,-3.71,1.0),(0,-2.55,.79)),
 ('car-wreck',(1.32,-2.78,.72),(.42,-1.85,.51)),
 ('gate',(-.71,-.94,1.57),(-.19,0,1.26)),
 ('booth',(-1.02,-1.81,1.48),(-.43,-.82,1.31)),
 ('lamp-work',(.24,-.74,1.55),(0,0,1.41))]:
    obj=assets[nm];obj.hide_render=False
    cam.location=p;cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=32
    scene.render.filepath=str(root/('tmp/eye-'+nm+'.png'))
    bpy.ops.render.render(write_still=True)
    obj.hide_render=True
