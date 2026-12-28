"""Build and verify the cottage from the reference, material swatches and UV layout.
Run with node blender.mjs make.py. Optional arguments after -- include ref (source
turnaround), fast (preview only), detail (extra close-ups), sheet (existing GLB).
"""
import bpy, os, sys
from mathutils import Vector
from math import sin,cos,pi
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
def load(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    print([(o.name,o.type,o.dimensions[:]) for o in scene.objects])
def views(path, angles,w=600,h=520,cols=2,span=8.4,ref=False,target=(0,-.25,1.64)):
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='VERTEX' if ref else 'TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_object_outline=False
    scene.display.render_aa='8'
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w;scene.render.resolution_y=h
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    parts=[]
    for i,(a,e) in enumerate(angles):
        a*=pi/180;e*=pi/180
        d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
        cam.location=Vector(target)+d*20
        cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        file=os.path.abspath('tmp/r%d.png'%i)
        scene.render.filepath=file
        bpy.ops.render.render(write_still=True)
        parts.append(file)
    bpy.data.objects.remove(cam,do_unlink=True)
    import numpy as np
    pixels=np.empty((len(parts)//cols*h,w*cols,4),'f')
    for i,f in enumerate(parts):
        im=bpy.data.images.load(f,check_existing=False)
        arr=np.empty(w*h*4,'f');im.pixels.foreach_get(arr)
        arr=arr.reshape((h,w,4))
        j=len(parts)//cols-1-i//cols;k=i%cols
        pixels[j*h:(j+1)*h,k*w:(k+1)*w,:3]=arr[:,:,:3]*arr[:,:,3:]+(1-arr[:,:,3:])*[.89,.913,.9]
        bpy.data.images.remove(im)
    pixels[:,:,3]=1
    out=bpy.data.images.new('sheet',pixels.shape[1],pixels.shape[0])
    out.pixels.foreach_set(pixels.ravel())
    out.filepath_raw=os.path.abspath(path);out.file_format='PNG';out.save()
if 'sheet' in sys.argv:
    load('out/lh-answerisle-guest.glb')
    import sheet
    sheet.sheet()
elif 'ref' in sys.argv:
    load('refs/guest.glb')
    views('tmp/ref.png',[(0,6),(90,6),(180,6),(-90,6),(38,25),(-144,43)],560,382,2,8,True)
else:
    load('refs/guest.glb')
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    for me in list(bpy.data.meshes):bpy.data.meshes.remove(me)
    import cottage
    mesh=cottage.build()
    import paint
    im=paint.generate('fast' in sys.argv)
    for i,(name,mat) in enumerate([('hard','solid'),('hard-light','lit_shine')]):
        me=mesh.copy();me.name=name
        import bmesh
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=i],context='FACES')
        for f in bm.faces:f.material_index=0;f.smooth=True
        bm.normal_update()
        for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle()<1.02
        bm.to_mesh(me);bm.free()
        m=bpy.data.materials.get(mat) or bpy.data.materials.new(mat)
        if not m.node_tree:m.use_nodes=True
        m.node_tree.nodes.clear()
        nt=m.node_tree;out=nt.nodes.new('ShaderNodeOutputMaterial')
        sh=nt.nodes.new('ShaderNodeBsdfPrincipled')
        tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
        nt.links.new(tx.outputs[0],sh.inputs['Base Color'])
        nt.links.new(sh.outputs[0],out.inputs['Surface'])
        nt.nodes.active=tx
        me.materials.append(m)
        obj=bpy.data.objects.new(name,me)
        scene.collection.objects.link(obj)
        print(name,len(me.polygons))
    views('tmp/look.png',[(0,4),(90,5),(180,6),(-90,6),(35,19),(-142,38)],780,526,2,7.94)

    if 'detail' in sys.argv:
        views('tmp/front.png',[(0,1),(27,11),(-45,6),(3,-10)],800,590,2,4.79,False,(0,-1.75,1.13))
        views('tmp/details.png',[(0,5),(58,5),(99,15),(-36,29)],730,550,2,2.7,False,(1.7,-1.66,1.0))
        views('tmp/upper.png',[(0,5),(18,5),(79,15),(134,29)],730,550,2,3.43,False,(1.88,-1.66,2.46))
    if 'fast' not in sys.argv:
        target='out/lh-answerisle-guest.glb'
        bpy.ops.export_scene.gltf(filepath=os.path.abspath(target),export_format='GLB',
            export_texcoords=True,export_normals=True,export_materials='EXPORT',
            export_image_format='AUTO',export_yup=True,export_apply=True,export_animations=True,
            export_animation_mode='ACTIONS',export_force_sampling=True,export_cameras=False,
            export_lights=False,export_morph=False,export_vertex_color='NONE')
        import verify
        verify.merge_texture_slots(target)
        verify.check(target)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        load(target)
        import sheet
        sheet.sheet()
