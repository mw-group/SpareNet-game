"""Flat colour turntable. Use the exact sRGB base colour through emission."""
import numpy as np
import os,bpy
from mathutils import Vector
from math import radians,cos,sin
scene=bpy.context.scene
def setup():
    r=scene.render
    r.engine='CYCLES';scene.cycles.samples=2;scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
    scene.cycles.filter_width=1.13
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA'
    r.resolution_percentage=100
    camera=bpy.data.objects.new('proof',bpy.data.cameras.new('ortho'))
    scene.collection.objects.link(camera);scene.camera=camera
    mat=bpy.data.objects['body'].data.materials[0]
    nodes=mat.node_tree.nodes
    emit=nodes.new('ShaderNodeEmission')
    tex=next(n for n in nodes if n.type=='TEX_IMAGE')
    mat.node_tree.links.new(tex.outputs[0],emit.inputs[0])
    mat.node_tree.links.new(emit.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def render(name,angle=0,elev=0,scale=1.67,ctr=(0,-.16,.75),w=420,h=880,dist=None):
    cam=scene.camera;cam.data.type='ORTHO'
    cam.data.ortho_scale=scale*max(w/h,1)
    a,b=radians(angle),radians(elev)
    offset=Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    if dist:
        cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height*dist/scale
    cam.location=Vector(ctr)+offset*(dist or 4)
    cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    r=scene.render;r.resolution_x=w;r.resolution_y=h
    r.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
def study(objects):
    setup()
    for i,a in enumerate([0,90,180,-42,-90,135]):
        render('view'+str(i),a,0 if i<3 else 6,w=492,h=950)
    render('face',-22,5,.53,(0,-.18,1.286),820,760)
