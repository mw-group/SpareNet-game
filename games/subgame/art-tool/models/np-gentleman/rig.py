import bpy,math,numpy as np
from mathutils import Matrix
import motion as m,form
def build(scene,body):
    data=bpy.data.armatures.new('Guest')
    rig=bpy.data.objects.new('Guest',data)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(parent,base,end) in m.bones.items():
        bone=data.edit_bones.new(key)
        bone.head=base;bone.tail=end
        if parent:bone.parent=data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    body.parent=rig
    deformer=body.modifiers.new('Skin','ARMATURE');deformer.object=rig
    for b in m.bones:
        vg=body.vertex_groups.new(name=b)
        for i,w in enumerate(form.W):
            if b in w:vg.add([i],float(w[b]),'REPLACE')
    scene.render.fps=30;scene.render.fps_base=1
    scene.frame_start=0;scene.frame_end=120
    ad=rig.animation_data_create()
    acts={}
    for clip,count in m.clips.items():
        a=bpy.data.actions.new(clip);ad.action=a;a.use_fake_user=True
        acts[clip]=a
        for frame in range(count+1):
            M=m.matrices(clip,frame)
            for key,(parent,_,_) in m.bones.items():
                p=rig.pose.bones[key];B=data.bones[key].matrix_local
                local=Matrix(M[key])
                if parent:local=Matrix(M[parent]).inverted()@local
                basis=B.inverted()@local@B
                q=basis.to_quaternion();q.normalize()
                if frame and p.rotation_quaternion.dot(q)<0:q.negate()
                p.rotation_quaternion=q
                p.location=basis.to_translation()
                p.keyframe_insert('rotation_quaternion',frame=frame,group=key)
                p.keyframe_insert('location',frame=frame,group=key)
    for clip,count in m.clips.items():
        ad.action=acts[clip]
        for f in [count//2,count]:
            scene.frame_set(f)
            for k,b in rig.pose.bones.items():
                d=b.matrix@data.bones[k].matrix_local.inverted()
                assert abs(np.array(d)-m.matrices(clip,f)[k]).max()<.00001
    ad.action=acts['stand'];scene.frame_set(0)
    return rig
def export(path,body,rig):
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True);body.select_set(True)
    bpy.context.view_layer.objects.active=rig
    opts=dict(filepath=str(path),export_format='GLB',use_selection=True,
       export_normals=True,export_texcoords=True,export_image_format='AUTO',export_jpeg_quality=97,
       export_yup=True,export_apply=False,export_skins=True,export_morph=False,export_animations=True,
       export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_step=1,
       export_optimize_animation_size=False,export_frame_range=False,
       export_cameras=False,export_lights=False,export_draco_mesh_compression_enable=False,
       export_materials='EXPORT',export_all_influences=False,export_def_bones=False,
       export_anim_single_armature=True,export_reset_pose_bones=True)
    valid=set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    print('unused',set(opts)-valid)
    result=bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items() if k in valid})
    print('glTF',result)
