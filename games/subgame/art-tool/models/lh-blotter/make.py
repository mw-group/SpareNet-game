"""Run with node blender.mjs make.py to rebuild, verify and render the delivery.
Optional arguments after -- are ref (reference views only), draft (clay colours),
check (cage deformation), or fast (2x rather than 3x texture sampling).
"""
import bpy, os, sys
from math import sin,cos,pi,radians
from mathutils import Vector
import numpy as np
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,ROOT)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
ref='refs/kart-bolt.glb'
def imp(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    arm.animation_data_clear()
    for pb in arm.pose.bones:pb.matrix_basis.identity()
    sc.frame_set(0)
    return arm
def views(prefix,angles,size=480,scale=2.45,center=(0,0,.77),mode='VERTEX',distance=None):
    cam=bpy.data.objects.new('View',bpy.data.cameras.new('View'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=scale
    sc.render.resolution_percentage=100
    sc.render.resolution_x=sc.render.resolution_y=size
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type=mode
    sc.display.render_aa='8'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    for i,(a,e) in enumerate(angles):
        a,e=radians(a),radians(e)
        v=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
        if distance:
            cam.data.type='PERSP'
            cam.data.lens=32
        cam.location=Vector(center)+v*(distance[i] if distance else 6)
        cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath(f'tmp/{prefix}{i}.png')
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)
if 'ref' in args:
    arm=imp(ref)
    for b in arm.data.bones:print(b.name,tuple(b.head_local),tuple(b.tail_local))
    for ob in sc.objects:
        if ob.type=='MESH':
            print(ob.name, ob.bound_box[:],len(ob.data.vertices),list(ob.data.color_attributes))
            print([tuple(c) for c in ob.bound_box])
    for a in bpy.data.actions:print(a.name,a.frame_range[:])
    views('ref',[(0,5),(90,4),(180,5),(270,4),(31,24),(148,22),(0,90),(0,-90)],scale=2.8)
if 'ref' not in args:
    from assemble import *
    arm=imp(ref)
    for ob in list(sc.objects):
        if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    tris,normals=cage()
    assert not intersections(tris,V)
    if 'draft' in args:
        draft=proxy(arm,tris,normals)
        views('draft',[(0,7),(90,5),(180,7),(-90,6),(35,24),(145,22),(0,74),(0,-22)],640,2.13,(0,0,.946))
    if 'check' in args:testanim(arm,tris)
    if 'pose' in args:
        ob=proxy(arm,tris,normals)
        for b in arm.data.bones:
            vg=ob.vertex_groups.new(name=b.name)
            for i,w in enumerate(W):
                if b.name in w:vg.add([i],w[b.name],'REPLACE')
        ob.modifiers.new('Rig','ARMATURE').object=arm
        for i,(n,f) in enumerate([('cheer',1),('cheer',7),('air',1),('hit',5),('lean',1),('lean',31)]):
            animate(arm,n,f)
            views(f'pose{i}',[(3,5),(92,3)],440,2.12,(0,.04,1.02))
    if not any(x in args for x in ['check','draft','pose']):
        from bake import raster
        from export_model import build_glb
        target='out/lh-blotter.glb'
        uv=raster(tris,normals,2 if 'fast' in args else 3)
        build_glb(ref,target,tris,normals,uv,'tmp/enamel.jpg')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        arm=imp(target)
        views('look',[(0,4),(90,4),(180,4),(-90,6),(35,19),(145,20),(0,79),(176,26)],828,2.1,(0,-.01,.96),'TEXTURE')
        from verify import verify,notes
        from sheet import make_frames,compose
        report=verify(ref,target)
        testanim(arm,tris)
        notes(report)
        arm.animation_data_clear()
        for pb in arm.pose.bones:pb.matrix_basis.identity()
        sc.frame_set(0)
        make_frames(arm,views)
        compose(len(tris))
