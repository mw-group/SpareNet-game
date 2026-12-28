import bpy
from __main__ import S,args,camera,draw,path
def export(ob,rig):
    import glb_io;glb_io.export(ob.data,ob,rig)

    c,ob,rig=reload_model()
    import audit,motioncheck
    count=motioncheck.check(ob,rig)
    audit.check(count)
    S.display.shading.color_type='TEXTURE'
    for i,a in enumerate([0,90,180,320,45,270]):
        draw(c,a,7 if i==3 else 0,width=560,height=870,name='tmp/art%d.png'%i)
    for i,a in enumerate([0,60,-58,146]):
        draw(c,a,8,center=(0,0,1.39),width=600,height=600,scale=.61,name='tmp/faceart%d.png'%i)

    if 'poses' in args:motions(ob,rig)
    if 'art' not in args:
        import sheet;sheet.sheet(c,ob,rig)
def pose(rig,motion,t):
    rig.data.pose_position='POSE'
    track=rig.animation_data
    for tr in track.nla_tracks:tr.mute=True
    act=bpy.data.actions[motion];track.action=act
    track.action_slot=act.slots[0]
    S.frame_set(t)
    bpy.context.view_layer.update()
def motions(ob,rig):
    for act in bpy.data.actions:
        a,b=map(int,act.frame_range)
        for j in range(7):
            f=round(a+(b-a)*j/6);pose(rig,act.name,f)
            draw(S.camera,24,16,center=(0,0,.79),width=360,height=380,scale=2.13,name='tmp/p_%s%d.png'%(act.name,j))

def reload_model():
    import glb_io
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import __main__
    global S
    S=__main__.S=bpy.context.scene
    S.render.fps=24
    bpy.ops.import_scene.gltf(filepath=path(glb_io.target),bone_heuristic='BLENDER')
    rig=bpy.data.objects['flowers3']; ob=bpy.data.objects['body']
    rig.data.pose_position='REST'
    c=camera()
    S.display.shading.color_type='TEXTURE'
    for mat in ob.data.materials:
        nodes=mat.node_tree.nodes
        nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE')
    return c,ob,rig
