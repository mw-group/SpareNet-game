"""Billiard cloth set. Run with node blender.mjs make.py"""
import bpy, os, sys
from pathlib import Path
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
os.chdir(ROOT)
(ROOT/'tmp').mkdir(exist_ok=True)
(ROOT/'out').mkdir(exist_ok=True)
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ARGS=[a for a in ARGS if a!='--']
colors=['blue','green','sand','wine']
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform="Standard"
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    scene.render.filter_size=1.2
    return scene

def unlit(ob):
    mat=ob.data.materials[0]
    nt=mat.node_tree
    img=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    emit=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(img.outputs['Color'],emit.inputs['Color'])
    nt.links.new(emit.outputs[0],output.inputs[0])

def camera(scene,look,span,w,h,position=(0,0,0),lens=None):
    if not scene.camera:
        cd=bpy.data.cameras.new('Proof')
        cam=bpy.data.objects.new('Proof',cd)
        scene.collection.objects.link(cam)
        scene.camera=cam
    cam=scene.camera
    cam.location=Vector(position)+Vector(look)
    cam.rotation_euler=(-Vector(look)).to_track_quat('-Z','Y').to_euler()
    if look[0]==0 and look[1]==0 and look[2]>0: cam.rotation_euler=(0,0,0)
    cam.data.type='PERSP' if lens else 'ORTHO'
    if lens: cam.data.lens=lens
    cam.data.ortho_scale=span
    cam.data.clip_start=.005
    scene.render.resolution_x=w
    scene.render.resolution_y=h

def snap(scene,name):
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)

def get(folder,c):
    bpy.ops.import_scene.gltf(filepath=str(ROOT/folder/f'felt-{c}.glb'))
    return bpy.context.selected_objects[0]

def refs():
    scene=clear()
    for i,c in enumerate(colors):
        ob=get('refs',c)
        unlit(ob)
        ob.location=(3*(i%2)-1.5, .87-1.74*(i//2),0)
    camera(scene,(0,0,5),6.1,1600,915)
    snap(scene,'tmp/reftop.png')
    scene=clear()
    ob=get('refs','green')
    unlit(ob)
    for v,name,h in [((2,-3,1.75),'angle',740),((-1,2,-1),'under',700),((0,-4,.2),'face',160)]:
        camera(scene,v,3.1,1200,h)
        snap(scene,'tmp/ref'+name+'.png')

def build(redye=True):
    from tailoring import Pattern
    from nap import loom
    scene=clear()
    filename=str(ROOT/'tmp'/'Baize.jpg')
    if redye: loom(colors,filename)
    ob=Pattern().object()
    uv=ob.data.uv_layers.active
    coords=np.empty(len(uv.data)*2,'f')
    uv.data.foreach_get('uv',coords)
    image=bpy.data.images.load(filename)
    mat=bpy.data.materials.new('Baize')
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-500,160)
    nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    ob.data.materials.append(mat)
    for i,c in enumerate(colors):
        mat.name=f'felt-{c}_shine'
        uv.data.foreach_set('uv',(coords.reshape(-1,2)+np.array([i%2*.5,i//2*.5],'f')).ravel())
        ob.data.update()
        bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'out'/f'felt-{c}.glb'),export_format='GLB',export_yup=True,
            export_apply=True,use_selection=True,export_image_format='AUTO',export_normals=True,export_texcoords=True,
            export_cameras=False,export_lights=False,export_animations=False,export_morph=False)
def tests(c='green'):
    scene=clear()
    ob=get('out',c)
    unlit(ob)
    scene.cycles.samples=6
    for v,name,span,w,h,focus,lens in [
         ((2,-3.4,2.4),'general',3.12,1550,950,(0,0,0),None),
         ((.0,0,5),'top',2.84,1600,860,(0,0,0),None),
         ((-.03,-.215,.209),'corner',0.,1040,720,(1.208,.582,.004),30),
         ((.01,-.198,.261),'side',0.,1040,630,(0,.587,.008),24),
         ((-.5,1,-.62),'under',3.1,1000,600,(0,0,0),None),
         ((0,-8,.95),'far',0.,880,250,(0,0,0),42)]:
        camera(scene,v,span,w,h,focus,lens)
        snap(scene,'tmp/'+c+name+'.png')
if __name__=='__main__':
    print('Run',ROOT,ARGS)
    if not ARGS:
        from look import sheet,viewstrip
        from verify import verify
        refs()
        build()
        tests()
        for c in colors: viewstrip(c)
        sheet(colors)
        verify(colors)
    elif "verify" in ARGS:
        from verify import verify
        verify(colors)
    elif "sheet" in ARGS:
        from look import sheet
        sheet(colors)
    elif "views" in ARGS:
        from look import viewstrip
        for c in colors: viewstrip(c)
    elif "refs" in ARGS: refs()
    elif 'clay' in ARGS:
        from proof import relief
        relief()
    elif 'draft' in ARGS or 'test' in ARGS:
        if 'draft' in ARGS: build()
        tests(next((c for c in colors if c in ARGS),'green'))
    else: raise ValueError('Use refs, clay, draft, test, sheet, views or verify, or no arguments for the full build.')
