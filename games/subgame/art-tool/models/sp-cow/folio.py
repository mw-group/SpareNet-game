# Render only. The preview snowball is a prop at hold.R and has no part in export.
import bpy
import numpy as np
from rig import *
import subprocess,os
def prop():
    from paint import grain,g,lerp,ss,col,unit
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=.086)
    ball=bpy.context.object
    m=bpy.data.materials.new('preview snow');m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial');em=t.nodes.new('ShaderNodeEmission')
    c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='snow'
    t.links.new(c.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
    me=ball.data
    me.materials.append(m)
    p=unit(np.array([v.co[:] for v in me.vertices]))
    x,y,z=p.T
    a=grain(8*x,8*y,8*z)
    noise=grain(23*x,23*y,23*z)
    lum=-.4*x-.46*y+.78*z+.29*a
    rgb=lerp([149,132,210],[255,213,190],ss(-1,.12,lum))
    rgb=lerp(rgb,[255,251,222],ss(-.22,.71,lum))+col(noise)*30+col(a)*15
    rgb=lerp(rgb,[255,255,255],ss(.21,.42,noise))
    attr=me.color_attributes.new(name='snow',type='FLOAT_COLOR',domain='POINT')
    color=np.column_stack([(np.clip(rgb/255,0,1)**2.2),np.ones(len(rgb))])
    attr.data.foreach_set('color',color.astype('f').ravel())
    for vert in me.vertices:vert.co*=1+.035*a[vert.index]
    return ball
def render(framed):
    scene=bpy.context.scene
    scene.cycles.samples=5
    ball=prop()
    for i,(k,f,a,b) in enumerate([('idle',4,0,3),('idle',4,-90,2),('idle',4,180,4),('aim',0,-33,4),
                   ('knead',23,-19,20),('throw',7,-24,7),('fall-back',7,33,9),('fall-front',11,64,15),
                   ('dizzy',14,-35,9),('run',0,-52,5),('glad',52,-15,7),('sad',27,-36,9)]):
        ball.hide_render=k not in ('knead','throw','aim')
        ball.location=pose(k,f)[names.index('hold.R'),:3,3]
        framed('folio%02d'%i,k,f,a,b,1176,1200)
    bpy.data.objects.remove(ball,do_unlink=True)
    subprocess.run(['python3','layout.py'],check=True)
