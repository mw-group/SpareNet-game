def pose(name,time):
 rig.data.pose_position='POSE'
 for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
 act=next(a for a in bpy.data.actions if a.name==name)
 rig.animation_data_create();rig.animation_data.action=act
 rig.animation_data.action_slot=act.slots[0]
 fr=sum(act.frame_range)*time
 sc.frame_set(floor(fr),subframe=fr%1)
 bpy.context.view_layer.update()
