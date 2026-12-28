# Rebuild in Blender 5.1 with node blender.mjs make.py
# The original GLB supplies the rig and actions. concept.png supplies painted details.
# -- ref renders the original. -- preview renders six views plus a portrait.
# -- movescan checks deformation. -- actions makes a second contact sheet.
import sys, os, bpy, math, json, struct, numpy as np
from mathutils import Vector, Matrix
from math import pi,sin,cos,radians
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
path=os.path.abspath
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
scene=bpy.context.scene
scene.render.fps=24
src="refs/bakery3.glb"
target="out/lh-kickabout-bakery3.glb"
bpy.ops.import_scene.gltf(filepath=path(src),bone_heuristic='BLENDER')
body=bpy.data.objects['body']
arm=next(o for o in scene.objects if o.type=='ARMATURE')
arm.data.pose_position='REST'
bpy.context.view_layer.update()
def viewsetup(tex='VERTEX'):
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    sh=scene.display.shading
    sh.light='FLAT'
    sh.color_type=tex
    sh.show_specular_highlight=False
    sh.show_object_outline=False
    sh.show_cavity=False
    sh.show_shadows=False
    scene.display.render_aa='16'
    data=bpy.data.cameras.new('View')
    data.type='ORTHO'
    c=bpy.data.objects.new('View',data)
    scene.collection.objects.link(c)
    scene.camera=c
    return c
def view(c,az,el,center,h,w,px,name):
    scene.render.resolution_x=w
    scene.render.resolution_y=px
    a=radians(az)
    e=radians(el)
    direction=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    c.location=Vector(center)+direction*6
    c.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    c.data.ortho_scale=h*max(w/px,1)
    scene.render.filepath=path('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    print(arm,arm.matrix_world,body.matrix_world,body.dimensions,body.bound_box[:],body.data.color_attributes[:])
    for b in arm.data.bones: print(b.name,list(round(t,5) for t in b.head_local),list(round(t,5) for t in b.tail_local))
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    c=viewsetup()
    for i,a in enumerate([0,90,180,-90,38]):
        view(c,a,0 if i<4 else 28,(0,0,body.dimensions.z/2),body.dimensions.z*1.09,410,640,'ref%d'%i)
def pose(action,frame):
    arm.data.pose_position='POSE'
    arm.animation_data.use_nla=False
    arm.animation_data.action=bpy.data.actions[action]
    if arm.animation_data.action.slots:arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    scene.frame_set(frame)
    bpy.context.view_layer.update()
if 'moves' in args:
    for action in bpy.data.actions:
        name=action.name
        print(name)
        for k in range(1,int(action.frame_range[1])+1,2):
            pose(name,k)
            def rel(b):
                mat=arm.pose.bones[b].matrix
                m=arm.pose.bones['hips'].matrix.inverted()@mat@arm.data.bones[b].matrix_local.inverted()@arm.data.bones['hips'].matrix_local
                x,y,z=m.to_euler()
                return tuple(round(math.degrees(t)) for t in (x,y,z))
            print(k,*(rel(b) for b in ['legL','legR','shinL','shinR']))
def readscript(f):exec(compile(open(f+'.py').read(),f+'.py','exec'),globals())
if not set(args)&{'moves','ref'}:
    readscript('sculpt')
    readscript('mesh')
    if 'clay' not in args:readscript('atlas')
    if not set(args)&{'test','clay'}:
        readscript('paint')
        c=viewsetup('TEXTURE')
        if 'preview' in args:
            for i,a in enumerate([0,90,180,-38,-90,29]):
                view(c,a,0 if i<5 else 34,(0,0,.864),1.86,530,900,'model%d'%i)
            view(c,16,4,(0,-.03,1.406),.74,720,800,'close')
        readscript('motion')
        if not set(args)&{'preview','actions','movescan','bend','cross','detail','twist'} or 'deliver' in args:
            readscript('deliver')
            readscript('sheet')
