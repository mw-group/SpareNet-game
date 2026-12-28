"""Build with node blender.mjs make.py
Optional passes use the same launcher with ref, look or verify as the argument.
The concept projection is read from concept.png in this folder.
"""
import bpy, sys, os, math, struct, json
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
input_path='out/lh-paperboats-crew2.glb' if 'verify' in args else 'refs/crew2.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(input_path))
sc=bpy.context.scene
rig=sc.objects['crew2']
old=sc.objects['soft']
rig.data.pose_position='REST'
for o in sc.objects:
    if o.type=='MESH' and o!=old:o.hide_render=True
def setup():
    sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    c=bpy.data.cameras.new('cam')
    c.type='ORTHO'
    cam=bpy.data.objects.new('cam',c)
    sc.collection.objects.link(cam)
    sc.camera=cam
def render(path,angle,tilt,span,w,h,center=(0,-.38,.39)):
    cam=sc.camera
    d=Vector((sin(math.radians(angle))*cos(math.radians(tilt)),-cos(math.radians(angle))*cos(math.radians(tilt)),sin(math.radians(tilt))))
    cam.location=Vector(center)+d*5
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
def emit(m):
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    e=t.nodes.new("ShaderNodeEmission")
    t.links.new(e.outputs[0],t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return t,e
if 'verify' in args:
    setup()
    print('Re-imported',len(old.data.polygons),old.data.materials[0].name)
    print('Bones',list(rig.data.bones.keys()))
    print('Actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    render('reimport',30,12,2.58,1500,720)
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    for n,f,az,el in [('row',11,156,42),('glanceL',15,-41,14),('cheer',8,0,6),('hit',7,29,18)]:
        a=bpy.data.actions[n]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        sc.frame_set(f)
        render('reimport_'+n,az,el,3.1,1100,565)
elif 'ref' in args:
    setup()
    t,e=emit(old.data.materials[0])
    v=t.nodes.new('ShaderNodeVertexColor')
    v.layer_name=old.data.color_attributes[0].name
    t.links.new(v.outputs[0],e.inputs[0])
    for i,(a,b) in enumerate([(0,0),(90,0),(180,5),(-90,0),(39,20),(160,73)]):
        render('ref'+str(i),a,b,2.86 if i not in (1,3) else 1.18,1160 if i not in (1,3) else 480,440)
else:
    exec(open('build.py').read())
