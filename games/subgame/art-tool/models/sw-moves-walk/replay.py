"""Re-import the game file at the target rate and check it in Blender.
Optional -- import also takes game-distance stills with an emission shader.
"""
from steps import *
import bpy,os
from mathutils import Vector
def reimport(path,render=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['sw-human']
    print('skeleton',len(arm.data.bones),'actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==len(period)
    assert set(arm.data.bones.keys())==set(bones)
    assert all(abs(a.frame_range[1]-period[a.name.split('_')[0]])<.0001 for a in bpy.data.actions)
    if not render:return
    sc.view_settings.view_transform='Standard'
    arm.animation_data.use_nla=False
    for mat in bpy.data.materials:
        nt=mat.node_tree
        if nt is None:continue
        tex=next((node for node in nt.nodes if node.type=='TEX_IMAGE'),None)
        if tex is None:continue
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tex.outputs['Color'],em.inputs['Color'])
        nt.links.new(em.outputs[0],next(node for node in nt.nodes if node.type=='OUTPUT_MATERIAL').inputs['Surface'])
    data=bpy.data.cameras.new('study')
    cam=bpy.data.objects.new('study',data)
    bpy.context.collection.objects.link(cam)
    sc.camera=cam
    data.lens=55
    sc.world=bpy.data.worlds.new('review')
    sc.world.color=(.016,.026,.042)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=4
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_percentage=100
    sc.render.resolution_x=400
    sc.render.resolution_y=335
    sc.render.image_settings.file_format='PNG'
    for i,(n,t,az) in enumerate([('ready',0,0),('idle',46,180),('walk',17,-90),('jog',5,0),('run',5.8,0),('run',8.4,90),('strafeL',21,0),('strafeR',10.5,0),('back',15,0),('guard',20,-45),('guard-walk',8,0),('run',15.75,36)]):
        a=next(a for a in bpy.data.actions if a.name.split('_')[0]==n)
        arm.animation_data.action=a
        arm.animation_data.action_slot=a.slots[0]
        sc.frame_set(int(t),subframe=t-int(t))
        to=Vector((0,0,.88))
        cam.location=to+Vector(yaw(az)@pitch(-10)@Y)*5
        cam.rotation_euler=(to-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/game%02d.png'%i)
        bpy.ops.render.render(write_still=True)
