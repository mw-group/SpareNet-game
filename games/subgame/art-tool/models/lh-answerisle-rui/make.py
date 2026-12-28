"""Rebuild with node blender.mjs make.py from this directory.
Use -- ref for the source turntable, -- quick to preview the paint, -- audit strict
to inspect skinning, or -- sheet to rerender the exported model.
"""
import bpy, sys, os
from mathutils import Vector
from math import sin,cos,radians
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ('out','tmp'):
    os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('arguments',args)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
def load(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER',guess_original_bind_pose=False)
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    body=next(o for o in sc.objects if o.type=='MESH')
    print(rig,body,rig.matrix_world,body.matrix_world)
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    return rig,body
def camera():
    c=bpy.data.cameras.new('view')
    cam=bpy.data.objects.new('view',c)
    sc.collection.objects.link(cam)
    sc.camera=cam
    c.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='VERTEX'
    sc.display.shading.show_object_outline=False
    sc.display.shading.show_specular_highlight=False
    sc.display.render_aa='8'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
def render(fn,az=0,el=0,w=600,h=840,size=2,focus=(0,0,.88)):
    a,e=radians(az),radians(el)
    d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam=sc.camera
    cam.location=Vector(focus)+d*8
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size*max(1,w/h)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.filepath=os.path.abspath(fn+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    rig,body=load('refs/rui.glb')
    for b in rig.data.bones: print(b.name,b.head_local,b.tail_local)
    print(body.data.color_attributes[:],[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    camera()
    for i,a in enumerate((0,90,180,-90,40)):
        render('tmp/ref%d'%i,a,5 if i==4 else 0,480,680)
elif 'sheet' in args:
    import sheet
    sheet.make(globals())
else:
    import build
    build.run(globals())
