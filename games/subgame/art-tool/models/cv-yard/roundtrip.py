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
assert len(assets)==12
scene.world=bpy.data.worlds.new('Void');scene.world.color=(0,0,0)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=6
scene.cycles.use_denoising=False;scene.cycles.transparent_max_bounces=20
scene.render.film_transparent=True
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
model('truck-robbers',5.9,5.22,-26)
model('van-police',-4.61,4.58,34)
model('car-wreck',-4.22,1.11,124)
model('rock-a',8.47,10,2)
model('rock-b',3.66,1.03,-24)
model('scrub',2.24,.32,-4)
scene.render.resolution_x=1700;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.render.filepath=str(root/'tmp/reimport.png')
bpy.ops.render.render(write_still=True)
