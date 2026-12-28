import bpy,numpy as np
def lineup(path,loadfile,action,freeze,setup,draw):
    arm=loadfile(path)
    obs=[bpy.data.objects[k] for k in ('body','glow')]
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
    for i,(dist,t,dx,ang) in enumerate([(2,22,-1.27,3),(5,8,-.16,-10),(10,17,.48,0),(15,20,.85,0),(15,27,1.12,-8),(15,31,1.39,10),(15,23,1.63,0)]):
        action(arm,'idle' if not i else 'walk',t)
        freeze(obs,dx,ang,2/dist,1-2/dist)
    for ob in obs:ob.hide_render=True
    s=setup(1230,720,3.70,(0,0,1.015))
    s.world.color=(.005,.008,.016);s.display.shading.color_type='TEXTURE'
    draw(s,'tmp/game')
