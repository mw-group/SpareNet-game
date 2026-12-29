# Shared 40-joint rig. Stock A stance. Attachment +Y axes along the bone, muzzle forward.
sc.render.fps=24
sc.frame_start=1;sc.frame_end=49
def active(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    sc.view_layers[0].objects.active=ob
def build_rig():
    arm=bpy.data.armatures.new('Station')
    rig=bpy.data.objects.new('Station',arm)
    sc.collection.objects.link(rig)
    active(rig)
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name,parent,p,q):
        u=arm.edit_bones.new(name)
        u.head=world(p)
        u.tail=world(q)
        if parent:u.parent=arm.edit_bones[parent]
    bone('root',None,(0,770,1004),(0,770,933))
    bone('hips','root',(0,770,518),(0,770,455))
    bone('spine','hips',(0,770,455),(0,770,398))
    bone('chest','spine',(0,770,398),(0,766,320))
    bone('chest2','chest',(0,766,320),(0,768,220))
    bone('neck','chest2',(0,768,220),(0,766,145))
    bone('head','neck',(0,766,145),(0,765,56))
    bone('jaw','head',(0,756,140),(0,718,175))
    for d in [1,-1]:
        a=side(d)
        def paired(child,parent,p,q):
            bone(child+a,parent if parent in ['chest2','hips'] else parent+a,(d*p[0],*p[1:]),(d*q[0],*q[1:]))
        paired('clavicle','chest2',(17,770,231),(97,770,254))
        paired('arm1','clavicle',(97,770,254),(140,782,362))
        paired('arm2','arm1',(140,782,362),(195,737,488))
        paired('hand','arm2',(195,737,488),(201,730,541))
        paired('thumb1','hand',(187,715,515),(173,697,535))
        paired('thumb2','thumb1',(173,697,535),(178,694,554))
        paired('index1','hand',(204,710,539),(200,710,562))
        paired('index2','index1',(200,710,562),(187,706,582))
        paired('fingers1','hand',(200,737,544),(196,736,566))
        paired('fingers2','fingers1',(196,736,566),(183,733,585))
        paired('leg1','hips',(53,769,507),(68,763,706))
        paired('leg2','leg1',(68,763,706),(88,786,921))
        paired('foot','leg2',(88,786,921),(95,719,978))
        paired('toe','foot',(95,719,978),(102,672,982))
    for d in [-1,1]:
        bone('hold'+side(d),'hand'+side(d),(181*d,725,536),(181*d,674,536))
    bone('back','chest2',(0,844,289),(0,844,355))
    bone('belt','hips',(0,681,427),(0,647,427))
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in arm.bones:body.vertex_groups.new(name=b.name)
    for i,w in enumerate(weights):
        for key,value in w.items():
            if value>0:body.vertex_groups[key].add([i],value,'REPLACE')
    body.parent=rig
    return rig
rig=build_rig()
def breathe():
    # Small thoracic lift with a delayed return. Hands hang relaxed, feet locked.
    sc.frame_set(1)
    for i in range(25):
        t=i/24
        breath=(1-math.cos(2*pi*t+.17*sin(2*pi*t)))*.5
        for name,angle in [('spine',.36),('chest',.56),('chest2',-.32),('neck',-.47),('head',-.13),('clavicle.L',.38),('clavicle.R',.38)]:
            b=rig.pose.bones[name]
            b.rotation_mode='QUATERNION'
            ori=b.bone.matrix_local.to_3x3()
            axis=Vector((1,0,0)) if not name.startswith('clavicle') else Vector((0,-1 if name.endswith('L') else 1,0))
            b.rotation_quaternion=(ori.inverted()@Matrix.Rotation(rad(angle*breath),3,axis)@ori).to_quaternion()
            b.keyframe_insert('rotation_quaternion',frame=1+i*2)
            if name=='chest':
                b.location=ori.inverted()@Vector((0,-.0014*breath,.0036*breath))
                b.keyframe_insert('location',frame=1+i*2)
    rig.animation_data.action.name='idle'
    sc.frame_set(1)
breathe()
def bind(ob):
    ob.modifiers.new('Station','ARMATURE').object=rig
    ob.parent=rig
bind(body)
