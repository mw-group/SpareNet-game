"""Unlit, supersampled orthos for the top plate. Import the published actions."""
import bpy,os
from mathutils import Matrix,Vector
from motion import *
def shots():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-moves-guide.glb'))
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=5;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=16
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        nodes=mat.node_tree.nodes;links=mat.node_tree.links
        tex=next((x for x in nodes if x.type=='TEX_IMAGE'),None)
        if not tex:continue
        light=nodes.new('ShaderNodeEmission');links.new(tex.outputs[0],light.inputs[0])
        if 'hair_cut' in mat.name:
            gt=nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.5
            links.new(tex.outputs[1],gt.inputs[0]);mix=nodes.new('ShaderNodeMixShader')
            links.new(gt.outputs[0],mix.inputs[0]);links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
            links.new(light.outputs[0],mix.inputs[2]);light=mix
        links.new(light.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    camera=bpy.data.objects.new('Display',bpy.data.cameras.new('Display'))
    sc.collection.objects.link(camera);sc.camera=camera
    arm=bpy.data.objects['sw-guide']
    anim=arm.animation_data;anim.use_nla=False
    print('Imported actions',list(bpy.data.actions),flush=True)
    for j,(name,frame,a,x,w) in enumerate([('look',13,0,109,1770),('idle',51,90,0,1030),('look',13,180,109,1770),('idle',51,-34,238,1640),('talk3',146,0,0,760)]):
        act=bpy.data.actions[name];anim.action=act
        for slot in act.slots:
            if 'sw-guide' in slot.name_display:anim.action_slot=slot
        sc.frame_set(frame);bpy.context.view_layer.update()
        H=rot(Z,-a)@rot(X,90)
        center=v(x,0,855)*.001
        cam=camera.data
        camera.rotation_euler=Matrix(H.tolist()).to_euler()
        cam.type='ORTHO';cam.ortho_scale=1.86
        h=1860
        if j==4:
            cam.type='PERSP';cam.sensor_fit='VERTICAL';cam.lens=cam.sensor_height*1.1/.303
            center=key(name,frame/30).transform('head',v(0,-35,1581))*.001
            h=990
        camera.location=center+H[:,2]*(1.1 if j==4 else 5.)
        sc.render.resolution_x=w//2*2 if j==4 else round(w*.54)
        sc.render.resolution_y=h if j==4 else round(h*.54)
        sc.render.filepath=os.path.abspath('tmp/hero%d.png'%j)
        bpy.ops.render.render(write_still=True)
