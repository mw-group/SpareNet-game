"""Run with node blender.mjs make.py. Append -- ref to render the source turnaround."""
import bpy,os,sys
from mathutils import Matrix
from math import pi
import numpy as np
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ("out","tmp"):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/kart-stub.glb'))
ob=next(o for o in s.objects if o.type=='MESH')
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
def grid(ob,ref=False):
    for obj in s.objects:obj.hide_render=True
    for i,a in enumerate([0,90,180,270,40,142,0,0]):
        new=ob.copy()
        new.modifiers.clear()
        new.parent=None
        s.collection.objects.link(new)
        new.hide_render=False
        el=[4,5,5,5,20,17,90,-90][i]
        new.matrix_world=Matrix.Translation(((i%4-1.5)*2.31,0,(.5-i//4)*2.1))@Matrix.Rotation(el*pi/180,4,'X')@Matrix.Rotation(a*pi/180,4,'Z')@Matrix.Translation((0,0,-1.01))
    bpy.ops.object.camera_add(location=(0,-12,0),rotation=(pi/2,0,0))
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=9.24
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='STUDIO' if ref else 'FLAT'
    sh.color_type='VERTEX' if ref else 'TEXTURE'
    sh.show_cavity=ref
    s.view_settings.view_transform='Standard'
    s.render.resolution_x=1760
    s.render.resolution_y=800
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.render.filepath=root+('/tmp/reference.png' if ref else '/tmp/views.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in sys.argv:
    grid(ob,True)
else:
    import bmesh,form as f
    from bake import raster
    M=bpy.data.meshes.new("Stub")
    M.from_pydata(f.verts,[],f.faces)
    M.update()
    bm=bmesh.new()
    bm.from_mesh(M)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(M)
    bm.free()
    M.update()
    for p in M.polygons:p.use_smooth=True
    ob.data=M
    for name in [m.name for m in bpy.data.materials]:
        if name=='solid':bpy.data.materials.remove(bpy.data.materials.get('solid'),do_unlink=True)
    names=['cart','body','head','armL','armR']
    ob.vertex_groups.clear()
    for i,name in enumerate(names):
        slot=ob.vertex_groups.new(name=name)
        for j,weights in enumerate(f.weights):
            if weights.get(i,0)>0:slot.add([j],float(weights[i]),'REPLACE')
    uv=M.uv_layers.new(name='Atlas')
    for j,p in enumerate(M.polygons):
        for k in p.loop_indices:
            idx=f.faces[j].index(M.loops[k].vertex_index)
            uv.data[k].uv=f.uv[j][idx]/1024
    if 'fast' not in sys.argv:raster(M,f,.25,True)
    tex=raster(M,f,1 if 'fast' in sys.argv else 2)
    img=bpy.data.images.new('Pigment',1024,1024,alpha=False,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.concatenate((np.clip(tex/255,0,1),np.ones((1024,1024,1))),-1).astype('f').ravel())
    s.view_settings.view_transform='Raw'
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.quality=98
    img.save_render(root+'/tmp/paint.jpg',scene=s)
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    img=bpy.data.images.load(root+'/tmp/paint.jpg')
    mat=bpy.data.materials.new('solid')
    mat.use_nodes=True
    nt=mat.node_tree
    tx=nt.nodes.new('ShaderNodeTexImage');tx.image=img;nt.nodes.active=tx
    nt.links.new(tx.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
    M.materials.append(mat)
    from deliver import export
    export(ob,rig)
    from verify import verify
    verify()
    grid(ob)
    if "grid" not in sys.argv:
        import pose
        pose.inspect()
