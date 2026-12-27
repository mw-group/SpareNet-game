"""Proofs and plates made with a clean import of the binary game files."""
import bpy,math,os
from mathutils import Vector,Matrix
from math import radians,pi,cos,sin
from pathlib import Path
import numpy as np

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global scene,cam
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=4
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.render.filter_size=1.1
    scene.cycles.filter_width=1.23
    cam=bpy.data.objects.new('lens',bpy.data.cameras.new('lens'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.clip_end=1000

def emission(name,image=None,value=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    n=nt.nodes.new('ShaderNodeEmission')
    if image is not None:
        im=nt.nodes.new('ShaderNodeTexImage')
        im.image=image
        nt.links.new(im.outputs['Color'],n.inputs[0])
    else:
        n.inputs[0].default_value=(*[((v/255+.055)/1.055)**2.4 for v in value],1)
    nt.links.new(n.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    return mat

def load(names):
    clear()
    meshes={}
    mat=None
    for name in names:
        for extra in ['','-far']:
            k=name+extra
            bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-'+k+'.glb'),import_pack_images=False)
            obj=bpy.context.selected_objects[0]
            if mat is None: mat=emission('pigment',next(n.image for n in obj.active_material.node_tree.nodes if n.type=='TEX_IMAGE'))
            obj.data.materials.clear()
            obj.data.materials.append(mat)
            meshes[k]=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
    return meshes

def stamp(mesh,mat):
    obj=bpy.data.objects.new('study',mesh)
    scene.collection.objects.link(obj)
    obj.matrix_world=mat
    return obj

def flush():
    for o in list(scene.objects):
        if o.type=='MESH': bpy.data.objects.remove(o,do_unlink=True)

def render(w,h,out,spp=4):
    scene.cycles.samples=spp
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('tmp/'+out+'.png')
    bpy.ops.render.render(write_still=True)
    flush()

def turn(yaw,el):
    return Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(radians(yaw),4,'Z')

def card(mesh,angles,x,z,w,h,scale=None):
    rot=turn(*angles)
    vertices=np.array([list(rot@v.co) for v in mesh.vertices])
    size=np.ptp(vertices,axis=0)
    center=(vertices.max(axis=0)+vertices.min(axis=0))/2
    s=min(w/size[0],h/size[2]) if scale is None else scale
    stamp(mesh,Matrix.Translation(Vector((x,0,z))-Vector(center)*s)@Matrix.Scale(s,4)@rot)
    return s

def ortho(w,h):
    cam.location=(w*.5,-3*max(w,h),h*.5)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)
    cam.data.clip_end=10*max(w,h)
    cam.data.clip_start=.1

def proof(models,names):
    w=1920;h=len(names)*245
    ortho(w,h)
    for i,k in enumerate(names):
        for j,angle in enumerate([(0,0),(180,0),(90,0),(-90,0),(30,30),(0,90),(160,22),(30,30)]):
            card(models[k+('-far' if j==7 else '')],angle,120+j*240,h-(i+.5)*245,214,221)
    render(w,h,'proof',3)


def catalogue(models):
    import json
    rows=[
        (494,['ironsteps','irongallery']),
        (334,['bareboards','strawmat','felt']),
        (290,['pad-a','pad-b','pad-c']),
        (386,['hatch','hatchleaf','flower'])]
    shots={
        'ironsteps':[(36,24),(139,12)],'irongallery':[(22,16),(143,12)],
        'bareboards':[(26,29),(145,17)],'strawmat':[(33,38),(147,21)],'felt':[(22,47),(145,27)],
        'pad-a':[(24,11),(148,18)],'pad-b':[(20,11),(154,19)],'pad-c':[(34,11),(142,19)],
        'hatch':[(21,12),(155,7)],'hatchleaf':[(13,10),(156,8)],'flower':[(9,10),(155,9)]}
    spec=[]
    top=0
    for scale in [1,.81]:
        for h,names in rows:
            height=round(h*scale)
            if scale!=1:height-=20
            spec.append([top,height,names,scale])
            top+=height
    w=1600;h=top
    ortho(w,h)
    for y,height,names,scale in spec:
        bw=(w-44)/len(names)
        cap=53 if scale==1 else 45
        for i,k in enumerate(names):
            m=models[k+('-far' if scale!=1 else '')]
            bh=height-cap-19
            for side,angle in enumerate(shots[k]):
                x=22+bw*(i+.255+side*.49)
                z=h-y-(height-cap)/2-9
                card(m,angle,x,z,(bw*.46-4)*(scale**.8),bh*.97)
    render(w,h,'catalogue',9)
    with open('tmp/plan.json','w') as f:json.dump(spec,f)
    # Switch distance in perspective at a 50 degree horizontal field of view.
    w,h=1600,620
    cam.data.type='PERSP';cam.data.lens=38.6
    cam.location=(0,-45,0);cam.rotation_euler=(pi/2,0,0)
    for j,k in enumerate(shots):
        for far in range(2):
            m=models[k+('-far' if far else '')]
            rot=turn(*shots[k][0])
            pts=np.array([list(rot@v.co) for v in m.vertices])
            center=(pts.min(0)+pts.max(0))*.5
            delta=Vector(((j%4-1.5)*9.8,0,5.3-5.1*(j//4)))-Vector(center)
            delta.x+=(-2.35 if far==0 else 2.35)
            stamp(m,Matrix.Translation(delta)@rot)
    render(w,h,'distance',12)

