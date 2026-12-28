"""Build the player, texture, GLB, verification notes and all renders.

Run node blender.mjs make.py in this directory.
The inputs are refs/fish0.glb and the concept painting in concept.png.
Optional stages after -- include ref, geo, uv, audit, paint, export, sheet, game,
poses, check, close and verify. Use paint export together for the model.
"""
import os, sys, bpy, math, numpy as np
from mathutils import Vector, Matrix
from math import sin,cos,pi,sqrt
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0,here)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--'] or ['paint','export','sheet','game','audit','poses','check','verify','close']
for folder in ['out','tmp']:os.makedirs(folder,exist_ok=True)
print('ARGS',args)
def reset(src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
    global sc,arm,body
    sc=bpy.context.scene
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    body=next(o for o in sc.objects if o.type=='MESH')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
def workbench(color='TEXTURE'):
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type=color
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_cavity=False
    sc.display.shading.show_shadows=False
    sc.display.shading.show_object_outline=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    sc.collection.objects.link(cam)
    cam.data.type='ORTHO'
    sc.camera=cam
    return cam
def reference():
    import bmesh
    print(arm.name,body.name,body.matrix_world,arm.matrix_world)
    for b in arm.data.bones: print(b.name,*(tuple(round(c,5) for c in v) for v in [b.head_local,b.tail_local]))
    print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    print(body.data.color_attributes.active_color)
    bm=bmesh.new()
    bm.from_mesh(body.data)
    vis=set()
    for v in bm.verts:
        if v in vis: continue
        stack=[v]; vv=[]
        while stack:
            a=stack.pop()
            if a in vis: continue
            vis.add(a)
            vv.append(a.co[:])
            stack.extend([e.other_vert(a) for e in a.link_edges])
        if len(vv)>45:print(len(vv),np.min(vv,axis=0).round(3),np.max(vv,axis=0).round(3))
    cam=workbench('VERTEX')
    cam.location=(0,-7,.85)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.ortho_scale=5.35
    sc.render.resolution_x=1800
    sc.render.resolution_y=660
    for ang,x in zip([0,-pi/2,pi,pi/2,-.68],[-2.03,-1.04,-.04,.94,1.84]):
        o=bpy.data.objects.new('v',body.data)
        sc.collection.objects.link(o)
        o.location.x=x
        o.rotation_euler.z=ang
    body.hide_render=True
    sc.render.filepath=os.path.abspath('tmp/ref.png')
    bpy.ops.render.render(write_still=True)
reset('refs/fish0.glb')
if 'ref' in args:
    reference()
else:
    import sculpt
    attrs=sculpt.create(body)
    if "audit" in args: sculpt.audit(body,sc,arm,True)
    if 'geo' in args:
        cam=workbench('SINGLE')
        sc.display.shading.light='STUDIO'
        sc.display.shading.show_cavity=True
        sc.display.shading.cavity_type='BOTH'
        cam.location=(0,-7,.85)
        cam.rotation_euler=(pi/2,0,0)
        cam.data.ortho_scale=4.58
        sc.render.resolution_x=1930
        sc.render.resolution_y=780
        for ang,x in zip([0,-pi/2,pi,.68],[-1.6,-.67,.30,1.55]):
            o=bpy.data.objects.new('v',body.data)
            sc.collection.objects.link(o)
            o.location.x=x
            o.rotation_euler.z=ang
        body.hide_render=True
        sc.render.filepath=os.path.abspath('tmp/geo.png')
        bpy.ops.render.render(write_still=True)
    if 'uv' in args or 'paint' in args or 'verify' in args:
        sculpt.unwrap(body)
        gutter,charts=sculpt.gutters(body.data)
        import paint
        paint.bake(body,attrs,'paint' in args)
        if 'paint' in args:
            if 'export' in args:
                import package
                package.build(body,arm,'out/lh-kickabout-fish0.glb')
            cam=workbench()
            cam.location=(0,-7,.85)
            cam.rotation_euler=(pi/2,0,0)
            cam.data.ortho_scale=4.58
            sc.render.resolution_x=2048
            sc.render.resolution_y=824
            for ang,x in zip([0,-pi/2,pi,-.68],[-1.6,-.67,.30,1.55]):
                o=bpy.data.objects.new('v',body.data)
                sc.collection.objects.link(o)
                o.location.x=x
                o.rotation_euler.z=ang
            body.hide_render=True
            sc.render.filepath=os.path.abspath('tmp/preview.png')
            bpy.ops.render.render(write_still=True)
for mode in ['poses','check','sheet','game','pick','close']:
    if mode in args:
        reset('out/lh-kickabout-fish0.glb')
        import review
        name={'poses':'preview','close':'closeup'}.get(mode,mode)
        getattr(review,name)(sc,arm,body,workbench())

if 'verify' in args:
    import package
    package.verify('out/lh-kickabout-fish0.glb',gutter,charts)
