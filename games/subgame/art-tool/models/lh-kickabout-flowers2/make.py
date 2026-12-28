"""Build with node blender.mjs make.py
The two concept paintings and refs/flowers2.glb are the persistent art inputs.
All geometry, UVs, baked colour, skinning, tests and renders are rebuilt.
Pass ref for the original model or clay for a model-only proof.
"""
import sys,os,math,json,struct
import bpy,numpy as np
from math import pi,sin,cos,sqrt,atan2,exp,radians
from mathutils import Matrix,Vector,Quaternion
P=os.path.dirname(os.path.abspath(__file__))
os.chdir(P)
for directory in ['out','tmp']:os.makedirs(directory,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print("ARGS",args,P)
def path(s):return os.path.join(P,s)
src='refs/flowers2.glb'
dest='out/lh-kickabout-flowers2.glb'
def setup(file):
    global sc,rig,body
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=path(file),bone_heuristic='BLENDER')
    rig=bpy.data.objects['flowers2']
    body=bpy.data.objects['body']
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
def camera(scale,w,h,target=(0,0,.76),tilt=0):
    data=bpy.data.cameras.new('ortho')
    cam=bpy.data.objects.new('view',data)
    sc.collection.objects.link(cam)
    sc.camera=cam
    data.type='ORTHO'
    data.ortho_scale=scale
    cam.rotation_euler=(pi/2-tilt,0,0)
    cam.location=Vector(target)+Vector((0,-6*cos(tilt),6*sin(tilt)))
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.film_transparent=False
    sc.render.engine='BLENDER_WORKBENCH'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('paper')
    sc.world.color=(.72,.76,.77)
    s=sc.display.shading
    s.light='FLAT'
    s.color_type='TEXTURE'
    s.background_type='WORLD'
    s.show_object_outline=False
    s.show_specular_highlight=False
    sc.display.render_aa='16'
def shot(file):
    sc.render.filepath=path(file)
    bpy.ops.render.render(write_still=True)
def copy_mesh(angle,x,y=0,z=0):
    ob=bpy.data.objects.new('copy',bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get())))
    sc.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(-angle),4,'Z')@body.matrix_world
    return ob
def reference():
    setup(src)
    print([(o.name,o.type) for o in bpy.data.objects])
    print('color',body.data.color_attributes[:])
    for b in rig.data.bones: print(b.name,[round(x,4) for x in b.head_local],[round(x,4) for x in b.tail_local])
    print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    for a,x in zip([0,90,180,-90,35],[-2.10,-1.03,0,1,2.02]):copy_mesh(a,x)
    body.hide_render=True
    camera(5.44,1960,636)
    sc.display.shading.color_type='VERTEX'
    shot('tmp/reference.png')
def run(name):
    exec(compile(open(name+'.py').read(),name+'.py','exec'),globals())

if 'ref' in args:
    reference()
else:
    setup(src)
    run('form')
    run('refine')
    run('mesh')
    orient()
    joins()
    shells=orient()
    separate_ends()
    compact()
    check()
    proximity()
    install()
    if 'clay' in args:
        review(True)
    else:
        run('motion')
        scan()
        if 'test' not in args:
            rig.data.pose_position='REST'
            bpy.context.view_layer.update()
            run('paint')
            run('atlas')
            raster()
            uvcheck()
            run('package')
            run('evaluate')
            export()
            audit()
            review()
            review_anim()
            if 'contact' in args:audit_poses()
            if 'close' in args:closeup()
            field()
            run('sheet')
            finalsheet()
