"""Run with node blender.mjs make.py for the complete asset and the unlit sheet.
Optional diagnostic modes after -- include ref, clay, paint, poses and sweep.
"""
import bpy,os,sys,math
from math import *
import numpy as np
from mathutils import Matrix, Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def load(file):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    body=next(o for o in scene.objects if o.type=='MESH')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    return arm,body
def stage(vertex=False):
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX' if vertex else 'TEXTURE'
    sh.show_specular_highlight=sh.show_cavity=sh.show_shadows=sh.show_object_outline=False
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('Background')
    scene.world.color=(.79,.79,.77)
    sh.background_type='WORLD'
    scene.render.resolution_percentage=100
    scene.display.render_aa='16'
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    scene.collection.objects.link(cam)
    cam.data.type='ORTHO'
    scene.camera=cam
    return cam
def shoot(name,w,h,span,z):
    cam=scene.camera
    cam.location=(0,-10,z)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.ortho_scale=span
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath(name)
    bpy.ops.render.render(write_still=True)
def place(body,x,az,el=0,z=0):
    ob=bpy.data.objects.new('view',body.data)
    scene.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation((x,0,z+.89))@Matrix.Rotation(radians(-el),4,'X')@Matrix.Rotation(radians(az),4,'Z')@Matrix.Translation((0,0,-.89))
    return ob
if 'ref' in args:
    arm,body=load('refs/maro.glb')
    print(body.matrix_world,arm.matrix_world)
    print([(act.name,act.frame_range[:]) for act in bpy.data.actions])
    for b in arm.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
    print(list(body.data.color_attributes))
    stage(True)
    body.hide_render=True
    for x,a in zip([-2.4,-1.06,0,1.34,2.65],[0,90,-90,180,37]):place(body,x,a,18 if a==37 else 0)
    shoot('tmp/reference.png',1980,640,6.32,.89)
if 'ref' not in args:
    import sculpt as sc
    arm,body=load('refs/maro.glb')
    neck=sc.head(sc.hat())
    sc.coat(neck)
    me,weights=sc.mesh()
    import verify
    assert verify.clashes(me)==0
    mat=body.data.materials[0]
    body.data=me
    for b in arm.data.bones:body.vertex_groups.new(name=b.name)
    me.materials.append(mat)
    for k,w in enumerate(weights):
        for name,f in w.items():
            if f>0:body.vertex_groups[name].add([k],f,'REPLACE')
    if 'clay' not in args:
        import tailor
        tailor.fit(scene,arm,body)
    if not args or any(k in args for k in ['paint','export','reuse','poses','wave']):
        import paint
        img=paint.paint(me) if 'reuse' not in args else bpy.data.images.load(os.path.abspath('tmp/wax.jpg'))
        tree=mat.node_tree
        tree.nodes.clear()
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=img
        out=tree.nodes.new('ShaderNodeOutputMaterial')
        emit=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(tex.outputs[0],emit.inputs[0])
        tree.links.new(emit.outputs[0],out.inputs[0])
        tree.nodes.active=tex
        if args:
            stage()
            body.hide_render=True
            for i,a in enumerate([0,90,180,-39]):place(body,(i-1.5)*1.19,a)
            shoot('tmp/look.png',2000,840,4.8,.89)
    if 'clay' in args:
        stage()
        sh=scene.display.shading
        sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True
        sh.cavity_type='BOTH'
        sh.single_color=(.67,.45,.31)
        body.hide_render=True
        for i,a in enumerate([0,-59,-103,165]):place(body,(i-1.5)*1.13,a)
        shoot('tmp/clay.png',2000,890,4.6,.89)
    if 'test' in args:
        import actions
        actions.test(scene,arm,body)
    if 'poses' in args:
        import actions
        if scene.camera is None:
            stage()
            sh=scene.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='BOTH'
        body.hide_render=True
        for ob in list(scene.objects):
            if ob.name.startswith('view'):ob.hide_render=True
        for i,(name,t,a) in enumerate([('cheer',.48,0),('wave',.32,0),('fish',.5,-48),('sit',0,-73),('sit',.4,12),('walk',.25,42),('pick',.49,12),('reel',.48,80)]):
            m=actions.sample(scene,arm,body,name,t)
            ob=place(body,(i%4-1.5)*1.37,a,5,-1.92*(i//4));ob.data=m
        shoot('tmp/poses.png',1700,1260,5.55,-.05)
    if 'inspect' in args or not args:
        verify.inspect(me)
        verify.close_faces(me)
    if 'sweep' in args:
        import actions
        actions.sweep(scene,arm,body)
    if not args or 'export' in args or 'audit' in args:
        import deliver,validate
        if not args or 'export' in args:deliver.export(body)
        deliver.compare(validate.audit())
    if not args or 'sheet' in args:
        import deliver,presentation
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        arm,body=load(str(deliver.DST))
        print('Read back',body.name,len(body.data.polygons),'triangles',len(arm.data.bones),'bones',len(bpy.data.actions),'actions')
        mat=body.data.materials[0]
        mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        cam=stage()
        presentation.gameplay(scene,arm,body,cam)
        presentation.sheet(scene,arm,body,cam)
    if 'wave' in args:
        import actions
        for ob in list(scene.objects):
            ob.hide_render=True
        for i,a in enumerate([0,-38,-104,146]):
            m=actions.sample(scene,arm,body,'wave',.25)
            ob=place(body,(i-1.5)*1.24,a);ob.data=m
        shoot('tmp/wave.png',1800,720,5,.89)
