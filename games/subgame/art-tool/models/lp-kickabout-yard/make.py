"""Run with node blender.mjs make.py to paint, model, export, render and check.
The input illustrations are the original artwork saved alongside this script.
Use -- ref for the original comparison views, -- fast to reuse the latest atlas.
"""
import os, sys, math
import bpy
from mathutils import Vector
from math import pi,cos,sin
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
sys.path.insert(0,root)
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Local',root,args)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def setup(color='TEXTURE'):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type=color
    sh.show_shadows=False
    sh.show_specular_highlight=False
    sh.show_cavity=False
    sh.show_object_outline=False
    sc.display.render_aa='16'
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('Inspection',bpy.data.cameras.new('Inspection'))
    sc.collection.objects.link(cam)
    sc.camera=cam

def shoot(path,w,h,target,direction,width,dist=0):
    sc=bpy.context.scene
    cam=sc.camera
    cam.data.type='PERSP' if dist else 'ORTHO'
    if dist: cam.data.lens=dist*36/width
    cam.data.ortho_scale=width
    cam.location=Vector(target)+Vector(direction).normalized()*(dist or 70)
    cam.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=w,h
    sc.render.resolution_percentage=100
    sc.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)

def inspect(name,ref):
    reset()
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(('refs/' if ref else 'out/')+name+'.glb'))
    setup('VERTEX' if ref and name=='ball' else 'TEXTURE')
    prefix='ref' if ref else 'test'
    if name=='yard':
        shoot(prefix+'A',1500,1060,(0,0,1.7),(0,-.74,1),34)
        shoot(prefix+'B',1450,830,(0,0,1),(-.36,1,.72),38)
        shoot(prefix+'Play',1330,800,(0,2.6,1),(.18,-1,.74),16,13)
        if not ref:
            shoot('show',2550,1950,(0,0,3.5),(-.224,1,.874),36.4)
            shoot('play01',1620,950,(7,-2.78,1),(-1,.192,.65),18.5,14.2)
            shoot('play02',1620,950,(-2,-5.73,1.56),(.668,1,.57),16.85,12.5)
            shoot('play03',1620,950,(-7.1,-3.49,1.74),(.91,.56,.555),15.7,12.6)
            shoot('play04',1620,950,(-9,-.3,1.46),(1,-.145,.53),14.65,12.25)
            shoot('flower',1290,920,(6.02,-6.96,2.54),(-.29,1,.39),9.25,11)
            shoot('goal',1300,940,(11.1,0,1.67),(-1,.366,.57),11.64,11)
            shoot('fish',1150,790,(-6.7,-7.24,2.6),(.28,1,.81),10.1,12)
            shoot('end',1080,720,(-10,0,1.93),(1,-.15,.4),14.8,13)
            for j,di in enumerate([(0,1,.765),(0,-1,.7),(1,0,.98),(-1,0,.98)]):
                shoot('all'+str(j),1160,820,(0,0,2.78),di,35)
    else:
        shoot(prefix+'ball',510,350,(0,0,0),(.55,-1,.42),.52)
if 'ref' in args:
    inspect('yard',True)
    inspect('ball',True)

def deliver(name):
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'),export_format='GLB',export_image_format='AUTO',export_texcoords=True,export_normals=True,export_materials='EXPORT',export_yup=True)
    # Blender supplies identical texture descriptors for the three yard materials.
    # Collapse those aliases as well, so there is just one sampler/image binding.
    if name=='yard':
        from pathlib import Path
        import json,struct
        file=Path('out/yard.glb')
        data=file.read_bytes()
        end=20+struct.unpack_from('<I',data,12)[0]
        g=json.loads(data[20:end])
        assert all(t==g['textures'][0] for t in g['textures'])
        g['textures']=g['textures'][:1]
        for t in g['materials']:
            t['pbrMetallicRoughness']['baseColorTexture']['index']=0
        hdr=json.dumps(g,separators=(',',':')).encode()
        hdr+=b' '*(-len(hdr)%4)
        file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(hdr)+len(data)-end,len(hdr),b'JSON')+hdr+data[end:])
def make(name):
    reset()
    import build
    build.init()
    if name=='ball':build.ball()
    else:build.yard()
    deliver(name)
if 'ref' not in args:
    import subprocess
    if 'fast' not in args:subprocess.run(['python3','paint.py'],check=True)
    if 'yard' not in args:
        make('ball')
        inspect('ball',False)
        shoot('ball1',680,680,(0,0,0),(.42,-1,.24),.36)
        shoot('ball2',650,650,(0,0,0),(-.8,.6,.22),.36)
        for j,di in enumerate([(0,1,0),(0,-1,0),(1,0,0),(-1,0,0)]):
            shoot('turn'+str(j),400,400,(0,0,0),di,.36)
    if 'ball' not in args:
        make('yard')
        inspect('yard',False)

    if 'yard' not in args and 'ball' not in args:
        # In-game distance check only, after each model has already been exported.
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/ball.glb'))
        game_ball=bpy.data.objects['ball']
        game_ball.location=(7.3,-.88,.16)
        shoot('scrimmage',1376,792,(8.4,-1.6,.46),(-.98,.29,.71),13.5,12.1)
        subprocess.run(['python3','layout.py'],check=True)
        subprocess.run(['python3','verify.py'],check=True)
