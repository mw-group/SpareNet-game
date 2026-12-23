# symmetric rest hierarchy
arm=bpy.data.armatures.new('Rin')
rig=bpy.data.objects.new('Rin',arm);sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,h,t,parent=None):
    b=arm.edit_bones.new(name)
    b.head=Vector(h)*.001;b.tail=Vector(t)*.001
    if parent:b.parent=arm.edit_bones[parent]
    b.align_roll(Vector((0,0,1)) if abs(b.vector.normalized().z)<.9 else Vector((0,1,0)))
    return b
bone('root',(0,0,0),(0,0,140))
bone('hips',(0,0,954),(0,0,1080),'root')
bone('spine',(0,0,1080),(0,0,1225),'hips')
bone('chest',(0,0,1225),(0,0,1430),'spine')
bone('neck',(0,0,1430),(0,0,1518),'chest')
bone('head',(0,0,1518),(0,0,1685),'neck')
for s in [1,-1]:
    a=side(s)
    bone('collar'+a,(s*30,0,1402),(s*198,0,1355),'chest')
    bone('arm'+a,(s*198,0,1355),(s*465,-24,1362),'collar'+a)
    bone('fore'+a,(s*465,-24,1362),(s*699,0,1362),'arm'+a)
    bone('hand'+a,(s*699,0,1362),(s*790,0,1359),'fore'+a)
    bone('fingers'+a,(s*790,0,1359),(s*868,0,1348),'hand'+a)
    bone('thigh'+a,(s*97,-19,953),(s*100,23,516),'hips')
    bone('shin'+a,(s*100,23,516),(s*102,0,99),'thigh'+a)
    bone('foot'+a,(s*102,0,99),(s*102,-119,36),'shin'+a)
    bone('toes'+a,(s*102,-119,36),(s*102,-180,29),'foot'+a)
    bone('hair'+a,(s*75,-27,1616),(s*85,-40,1470),'head')
    bone('coat'+a,(s*78,-108,1307),(s*81,-109,1211),'chest')
bpy.ops.object.mode_set(mode='OBJECT')
groups={b.name:obj.vertex_groups.new(name=b.name) for b in arm.bones}
for i,wt in enumerate(W):
    for name,factor in wt.items():groups[name].add([i],factor,'REPLACE')
mod=obj.modifiers.new('Rin','ARMATURE');mod.object=rig;obj.parent=rig
sc.render.fps=24;sc.frame_start=0;sc.frame_end=48
def rotq(i,a):return Quaternion(Vector(i),math.radians(a))
def RX(a):return rotq((1,0,0),a)
def RY(a):return rotq((0,1,0),a)
def RZ(a):return rotq((0,0,1),a)
def pose(test='idle',phase=0):
    q=defaultdict(Quaternion)
    loc=Vector((0,0,0))
    # compose the joint rotations in character space, then convert to bone axes
    breath=.5-.5*cos(phase*2*pi)
    if test!='rest':
        for s in (1,-1):
            a=side(s)
            q['collar'+a]=RY((4-1.9*breath)*s)
            q['arm'+a]=RY(s*(71+1.3*breath))@RZ(s*7)
            q['fore'+a]=RZ(-s*(14+1.1*breath))
            q['hand'+a]=RY(s*3)
            q['fingers'+a]=RY(s*12)
            q['coat'+a]=RX(-2+2*breath)
            q['hair'+a]=RX(-1.4*breath)@RY(-s*breath)
    if test=='idle':
        q['spine']=RX(1.15*breath);q['chest']=RX(1.7*breath);q['neck']=RX(-2*breath)
        q['head']=RZ(-5+breath*2)@RY(-2)@RX(-1+breath)
        loc.z=0
    if test in ('squat','tuck','kick','reach','fold','cross','twist','bend','shift'):
        if test=='twist':
            q['spine']=RZ(23);q['chest']=RZ(27);q['neck']=RZ(-11)
        if test=='bend':
            q['spine']=RY(-18);q['chest']=RY(-17);q["neck"]=RY(0);q["armR"]=RY(-30)@RZ(11);q["armL"]=RY(53)
        if test=='squat':
            q['spine']=RX(18);q['chest']=RX(10);q['neck']=RX(-7)
            for s in (1,-1):
                a=side(s)
                q['thigh'+a]=RZ(s*38)@RX(-100)
                q['shin'+a]=RX(124)
                q['foot'+a]=RX(-24)
                q['arm'+a]=RX(-19)@RY(14*s)@RZ(-64*s)
                q['fore'+a]=RZ(-25*s)
            loc.y=.16
            loc.z=-.854+(q['thighL']@Vector((.003,.042,-.437))).z*(-1)-(q['thighL']@q['shinL']@Vector((.002,-.023,-.417))).z
        if test in ('tuck','kick'):
            rot=-118 if test=='tuck' else -90
            q['thighL']=RZ(13 if test=='tuck' else 3)@RX(rot)
            q['shinL']=RX(119 if test=='tuck' else 4)
            q['footL']=RX(12)
            q['armL']=RY(40)@RZ(13)
            q['armR']=RY(-49)@RZ(31)
            q['foreR']=RZ(53)
        if test=='shift':
            loc.x=.12;loc.z=-.0084
            for a in ('L','R'):q['thigh'+a]=RY(8.1);q['foot'+a]=RY(-8.1)
            q['spine']=RY(-12);q['chest']=RY(-6);q['armR']=RY(-59)
        if test=='reach':
            q['collarR']=RY(17);q['armR']=RY(65);q['foreR']=RZ(2);q['handR']=RY(0);q['fingersR']=RY(0)
        if test=='fold':
            q['armR']=RY(-66)@RZ(26)
            q['foreR']=RZ(140);q['handR']=RY(0)
        if test=='cross':
            for s in (1,-1):
                a=side(s)
                q['collar'+a]=RZ(-s*21)
                q['arm'+a]=RX(11 if s>0 else 31)@RZ(-s*65)
                q['fore'+a]=RZ(-s*87)@RY(-s*8)
                q['hand'+a]=RZ(-s*10)
    for pb in rig.pose.bones:
        br=pb.bone.matrix_local.to_quaternion()
        pb.rotation_mode='QUATERNION';pb.rotation_quaternion=br.inverted()@q[pb.name]@br
        pb.location=br.inverted()@loc if pb.name=='hips' else Vector((0,0,0))
    bpy.context.view_layer.update()
runpart('hips.py')
for f in range(0,49,4):
    sc.frame_set(f);pose('idle',f/48)
    for pb in rig.pose.bones:
        if pb.name!='root':pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name=='hips':pb.keyframe_insert('location',frame=f)
act=rig.animation_data.action;act.name='idle'
sc.frame_set(0)
