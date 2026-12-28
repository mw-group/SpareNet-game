"""Rebuild via node blender.mjs make.py. Optional flags:
ref renders the original GLB. fast uses the cached atlas and renders the inspection angles.
view just renders the exported model. sheet creates the final views instead of inspections.
"""
import os,sys,bpy
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def preview(src,views,samples=2):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
    for obj in scene.objects:
        if obj.type!='MESH':continue
        for mat in obj.data.materials:
            nt=mat.node_tree
            img=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
            if not img:
                img=nt.nodes.new("ShaderNodeVertexColor")
                img.layer_name=obj.data.color_attributes[0].name
            em=nt.nodes.new("ShaderNodeEmission")
            nt.links.new(img.outputs[0],em.inputs[0])
            nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('Backdrop')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.455,.761,.78,1.0)
    scene.render.film_transparent='sheet' in args or not args
    scene.render.image_settings.color_mode='RGBA'
    camera=bpy.data.cameras.new("eye")
    cam=bpy.data.objects.new("eye",camera)
    scene.collection.objects.link(cam)
    scene.camera=cam
    for name,eye,look,lens,w,h in views:
        cam.location=eye
        cam.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        camera.type='ORTHO' if lens<0 else 'PERSP'
        if lens<0:camera.ortho_scale=-lens
        else:camera.lens=lens
        camera.clip_start=.02
        scene.render.resolution_x=w
        scene.render.resolution_y=h
        scene.render.resolution_percentage=100
        scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
if 'ref' in args:
    preview('refs/hall3.glb',[
        ('ref1',(0,6,1.55),(0,-7,.52),19,1120,630),
        ('ref2',(0,-14,1.25),(0,-20,1.2),21,1000,560),
        ('ref3',(0,-3,1.8),(0,6,1.5),18,1000,560),
        ('ref4',(-24,10,17),(0,-7,0),32,1200,740)])
else:
    import subprocess,shutil
    py=shutil.which('python3') or '/opt/homebrew/bin/python3'
    os.makedirs('tmp',exist_ok=True)
    os.makedirs('out',exist_ok=True)
    if 'fast' not in args and 'view' not in args:
        subprocess.run([py,'paint.py'],check=True)
    if 'view' not in args:
        import buildhall
        buildhall.build()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
    if 'sheet' in args or not args:
        preview('out/hall3.glb',[
           ('hero',(0,5.52,1.21),(0,-7,1.626),19,2400,1350),
           ('rack',(-.29,3.348,1.32),(1.35,1.57,.334),40,1200,792),
           ('gate',(1.24,-13.6,1.33),(-.10,-17.87,.789),36,1200,792),
           ('vista',(-38,-29,16),(0,-7.25,.84),-34.4,2400,828)
        ],20)
        subprocess.run([py,'sheet.py'],check=True)
        subprocess.run([py,'verify.py'],check=True)
    else:preview('out/hall3.glb',[
        ('player',(0,5.58,1.35),(0,-7,1.26),19,1320,770),
        ('cabinet',(-.07,3.20,1.14),(1.35,1.6,.367),39,900,610),
        ('setter',(.45,-14.74,.93),(0,-17.55,.87),31,900,606),
        ('back',(-.88,-23.4,1.67),(0,-17,1.83),20,1030,658),
        ('long',(2.012,-16.12,1.18),(.45,.15,1.36),24,1100,616),
        ('side',(8,-3.56,1.42),(0,-3.25,1.55),29,940,510),
        ('reverse',(-9,-16.67,1.85),(0,-12.6,1.44),30,940,510),
        ('aerial',(-22,-36,17),(0,-8,.6),31,1080,690),
        ('topcab',(2.48,.31,1.33),(1.35,1.58,.432),38,920,655),
        ('basket',(-1.57,-.51,2.92),(-1.7,-1.9,2.964),43,770,520),
        ('first',(1.34,.753,1.27),(-2.44,-2.9,2.06),27,940,700)],5)
