"""Independent Blender glTF round trip. Optional extra material review."""
import os,bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from inspectref import load
bpy.ops.wm.read_factory_settings(use_empty=True)
path=os.path.abspath('out/cv-map-south.glb')
j,read=load(path)
verts=[];polys=[];labels=[]
for room in j['meshes']:
 for p in room['primitives']:
  v=read(p['attributes']['POSITION'])
  ix=read(p['indices']).reshape(-1,3).astype('i')
  polys.extend((ix+len(verts)).tolist());verts.extend(v.tolist());labels.extend([room['name']]*len(ix))
from crosscheck import check_crossings
check_crossings(verts,polys,labels)
bpy.ops.import_scene.gltf(filepath=path)
sc=bpy.context.scene
assert len(sc.objects)==4 and all(obj.type=='MESH' for obj in sc.objects)
assert {o.name for o in sc.objects}=={'room-tunnel','room-turbine','room-canal','room-dock'}
assert len(bpy.data.materials)==10
for obj in sc.objects:
 print('Object',obj.name,len(obj.data.polygons),obj.dimensions[:],flush=True)
 assert len(obj.data.color_attributes)==1 and len(obj.data.uv_layers)==1
for m in bpy.data.materials:
 assert any(n.type=='NORMAL_MAP' for n in m.node_tree.nodes),m.name
 assert all(tuple(n.image.size)==(2048,2048) for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
print('Imported all channels')
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.max_bounces=2
sc.cycles.use_denoising=True;sc.cycles.device='CPU'
sc.render.resolution_percentage=100;sc.render.resolution_x=800;sc.render.resolution_y=450
sc.world=bpy.data.worlds.new('Canyon');sc.world.color=(.44,.51,.62)
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('QA');o=bpy.data.objects.new('QA',cam)
sc.collection.objects.link(o);sc.camera=o
cam.clip_start=.045;cam.lens=23
def bc(x,h,z):return Vector((x,-z,h))
def light(pos,power,col):
 l=bpy.data.lights.new('Temporary','POINT');li=bpy.data.objects.new('Temporary',l)
 sc.collection.objects.link(li);li.location=bc(*pos);l.energy=power;l.color=col;l.shadow_soft_size=.58
for pos,pow,col in [((-4.56,2.49,19.72),295,(.83,1,.82)),((-6.5,2.,18.48),190,(1,.55,.24)),((-22.75,.14,18.9),340,(1,.61,.3)),((-19.11,1.16,17.45),400,(.47,.88,.8)),((1.89,3.82,17.03),470,(1,.69,.35)),((4.4,2.19,15.73),300,(.7,.85,1))]:light(pos,pow,col)
for ix,(loc,aim) in enumerate([((-4.4,1.65,18.77),(-5.5,1.41,21)),((-23.98,-.85,17.81),(-20.6,-.81,19.76)),((4.44,1.65,15.73),(2.44,1.71,18.62))]):
 o.location=bc(*loc);o.rotation_euler=(bc(*aim)-o.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=os.path.abspath('tmp/pbr%i.png'%ix)
 bpy.ops.render.render(write_still=True)
