"""Check a fresh Blender import of the GLB, then render at gameplay distance."""
import bpy,os,numpy as np
from mathutils import Vector
from rig import names,acts,frames
from export import compare
def verify():
    compare()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sp-cow.glb'),bone_heuristic='BLENDER')
    arm=next(ob for ob in scene.objects if ob.type=='ARMATURE')
    assert {b.name for b in arm.data.bones}==set(names)
    assert {a.name:round(a.frame_range[1]-a.frame_range[0]) for a in bpy.data.actions}=={k:frames(a)-1 for k,a in acts.items()}
    print('GLB REIMPORT',[(ob.name,ob.type) for ob in scene.objects])
    print('objects',[(o.name, len(o.data.vertices),o.hide_render,o.hide_get(),o.parent,o.users_collection[:]) for o in scene.objects if o.type=='MESH'])
    m=[ob for ob in scene.objects if ob.type=='MESH' and ob.find_armature()==arm]
    assert sorted(ob.name for ob in m)==['body','team']
    for ob in m:
        assert ob.find_armature()==arm and not ob.data.color_attributes and not ob.data.shape_keys
        assert len(ob.data.uv_layers)==1
        mat=ob.data.materials[0];t=mat.node_tree
        tex=next(n for n in t.nodes if n.type=='TEX_IMAGE')
        assert tuple(tex.image.size)==(1024,1024)
        out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
        em=t.nodes.new('ShaderNodeEmission')
        plug=tex.outputs[0]
        if ob.name=='team':
            mult=t.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(.012,.42,.46,1)
            t.links.new(plug,mult.inputs[1]);plug=mult.outputs[0]
        t.links.new(plug,em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
    scene.render.engine='CYCLES'
    scene.cycles.samples=4;scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('Test',bpy.data.cameras.new('Test'));bpy.context.collection.objects.link(cam)
    scene.camera=cam;cam.data.lens=45
    for name,dist,d,act,f,size in [('game',6,(.21,.86,.6),'run',11,640),('menu',2,(.33,-1,.08),'idle',4,820)]:
        target=Vector((0,0,.7))
        cam.location=target+Vector(d).normalized()*dist
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        ad=arm.animation_data
        for tr in ad.nla_tracks:tr.mute=True
        ad.action=bpy.data.actions[act];ad.action_slot=ad.action.slots[0]
        scene.frame_set(f)
        scene.render.resolution_x=size;scene.render.resolution_y=size
        scene.render.filepath=os.path.abspath('tmp/reopen-'+name+'.png')
        bpy.ops.render.render(write_still=True)
    print('Round trip passed')
