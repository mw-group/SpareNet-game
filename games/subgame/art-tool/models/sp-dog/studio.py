"""Reopen the product and make orthographic unlit plates for print."""
from math import radians,sin,cos
import numpy as np
from pathlib import Path
from mathutils import Vector
import bpy
shots=[(None,0,0,1),(None,0,90,1),(None,0,180,1),(None,0,-38,6),
       ('knead',18,-24,10),('throw',7,-32,9),('fall-back',10,29,16),('fall-front',10,51,10),
       ('dizzy',11,-18,9),('run',0,-55,8),('glad',6,13,7),('sad',11,-11,4)]
def render(base):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(base/'out/sp-dog.glb'))
    rig=next(ob for ob in sc.objects if ob.type=='ARMATURE')
    objects=[o for o in sc.objects if o.type=='MESH' and o.name in ['body','team']]
    print('Reopened',[(o.name,len(o.data.polygons)) for o in objects],rig.name)
    for ob in objects:
        mat=ob.data.materials[0]
        nt=mat.node_tree
        tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
        output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        emission=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(emission.outputs[0],output.inputs['Surface'])
        if mat.name=='team':
            tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
            nt.links.new(tex.outputs[0],tint.inputs[1]);nt.links.new(tint.outputs[0],emission.inputs['Color'])
        else:nt.links.new(tex.outputs[0],emission.inputs['Color'])
        if hasattr(mat,'use_backface_culling'):mat.use_backface_culling=True
    rig.animation_data.use_nla=False
    rig.animation_data.action=None
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=4
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=sc.render.resolution_y=1010
    cam=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Review camera'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    print('Imported actions',[(act.name,len(act.slots)) for act in bpy.data.actions])
    for i,(action,frame,yaw,pitch) in enumerate(shots):
        rig.data.pose_position='POSE' if action else 'REST'
        if action:
            act=bpy.data.actions.get(action)
            rig.animation_data.action=act
            rig.animation_data.action_slot=act.slots[0]
        sc.frame_set(frame);bpy.context.view_layer.update()
        col=[.945,.025,.049,1] if i<8 else [.018,.357,.338,1]
        tint.inputs[2].default_value=col
        yaw,pitch=radians(yaw),radians(pitch)
        dir=Vector([sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)])
        q=(-dir).to_track_quat('-Z','Y')
        cam.rotation_euler=q.to_euler()
        dg=bpy.context.evaluated_depsgraph_get()
        xyz=np.array([tuple(ob.matrix_world@v.co) for ob in objects for v in ob.evaluated_get(dg).data.vertices])
        a=xyz@np.array(q.to_matrix())
        center=(a.min(axis=0)+a.max(axis=0))*.5
        cam.location=q@Vector(center)+dir*5
        cam.data.ortho_scale=max(np.ptp(a[:,:2],axis=0))*1.055
        print('shot',i,action,frame,cam.data.ortho_scale)
        sc.render.filepath=str(base/('tmp/plate%02d.png'%i))
        bpy.ops.render.render(write_still=True)
