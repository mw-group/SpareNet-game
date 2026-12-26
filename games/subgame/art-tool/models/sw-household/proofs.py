def sheet(show):
    for k,az,el in [(0,0,0),(1,90,0),(2,180,0),(3,-37,11)]:
        show('stand',k,ang=az,el=el,width=9.3,sz=1040)
    show('idle',18,ang=28,el=-5.9833,persp=11.8,aim=(0,0,3.03),width=9.9,sz=1500)
    show('idle',59,ang=148,el=13,sz=730,width=9.5)
    show('one',cuts=('F1',),ang=-13,el=-10,sz=760,width=9.1)
    show('three',cuts=('F1','F2','M1'),ang=-13,el=-10,sz=760,width=9.1)
    show('count',15,ang=0,el=48,sz=900,width=3.35,aim=(0,.66,2.24))
    show('count',124,ang=14,el=2,sz=720,width=8.4)
    show('stamp',ang=-37,el=-2,width=9.5)
    show('rear',ang=65,el=6,width=10,aim=(0,-.26,3.3))
    show('front',ang=-48,el=9,width=10.5)
    show('left',ang=24,el=2,width=10.5)
    show('right',ang=-24,el=2,width=10.5)
    show('down',ang=12,el=5,width=10.7,aim=(0,-.81,2.94))
    show('reach',ang=26,el=0,width=10.0,aim=(0,-.6,3.1),sz=1080)
    show('inside',ang=-16,el=42,width=7.8,aim=(0,.0,2.06),sz=1024)
    show('fallen',ang=20,el=60,width=15.6,aim=(0,2.7,.56),sz=1280)
    for t in [0,5,10,14,19,24,29,34,38,43]:
        show('walk',t,ang=74,el=0,width=8.8,sz=420)

def roundtrip(render):
    import os,bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-household.glb'))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    print('REIMPORT',arm.name,len(arm.data.bones),[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    for o in sc.objects:
        if o.type=='MESH' and o.name.startswith('stub'):o.hide_render=True
    arm.animation_data_create()
    for tr in arm.animation_data.nla_tracks:tr.mute=True
    return arm
