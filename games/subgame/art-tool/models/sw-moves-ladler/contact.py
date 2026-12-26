"""Blender Cycles texture emission proof of the exported skin."""
import bpy
from pathlib import Path
import numpy as np
def render():
    data=np.load('tmp/atlas.npz')
    xyz=data['xyz'];W,H=int(data['width']),int(data['height'])
    sc=bpy.context.scene
    img=bpy.data.images.load(str(Path('tmp/source.jpg').resolve()))
    mat=bpy.data.materials.new('Proof');mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    src=nodes.new('ShaderNodeTexImage');src.image=img
    emit=nodes.new('ShaderNodeEmission')
    links.new(src.outputs[0],emit.inputs[0])
    links.new(emit.outputs[0],nodes.get('Material Output').inputs['Surface'])
    xyz[:,:,1]=H-xyz[:,:,1];xyz[:,:,2]*=85
    T=data['tri']
    triangles=(T[None,:]+np.arange(len(xyz))[:,None,None]*xyz.shape[1]).reshape(-1,3)
    uv=np.tile(data['uv'],(len(xyz),1,1)).reshape(-1,2)*[1/1024,-1/1024]+[0,1]
    me=bpy.data.meshes.new('Contact prints')
    me.vertices.add(xyz.size//3)
    me.vertices.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
    me.loops.add(triangles.size)
    me.loops.foreach_set('vertex_index',triangles.astype('i').ravel())
    me.polygons.add(len(triangles))
    me.polygons.foreach_set('loop_start',np.arange(0,triangles.size,3,dtype='i'))
    me.update(calc_edges=True)
    layer=me.uv_layers.new()
    layer.data.foreach_set('uv',uv.astype('f').ravel())
    ob=bpy.data.objects.new('Frames',me)
    sc.collection.objects.link(ob);ob.data.materials.append(mat)
    cam=bpy.data.objects.new('Proof only',bpy.data.cameras.new('Camera'))
    sc.collection.objects.link(cam);cam.data.type='ORTHO'
    cam.data.ortho_scale=H;cam.data.clip_end=3000
    cam.location=(W/2,H/2,1100)
    sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=3;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=W*2;sc.render.resolution_y=H*2;sc.render.resolution_percentage=100
    sc.render.filepath=str(Path('tmp/exposures.png').resolve())
    bpy.ops.render.render(write_still=True)
