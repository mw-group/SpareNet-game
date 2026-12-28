"""Rebuild with node blender.mjs make.py. Optional render modes follow --.
ref renders the original. motion, game, and turn render the diagnostic views.
The default mode produces all three deliverables.
"""
import bpy,sys,os,math,mathutils,numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not opts:opts=['final']
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
def loadfile(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    rig=next(i for i in s.objects if i.type=='ARMATURE')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    return rig
rig=loadfile('out/lh-tallow.glb' if 'verify' in opts else 'refs/walker0.glb')
def views(path,objs,angles,w=1600,h=620,scale=2.22,vertex=False,mid=1):
    s.render.engine='BLENDER_WORKBENCH'
    st=s.display.shading
    st.light='FLAT'
    st.color_type='VERTEX' if vertex else 'TEXTURE'
    st.show_specular_highlight=False
    st.show_cavity=False
    st.show_object_outline=False
    st.show_shadows=False
    s.display.render_aa='16'
    s.view_settings.view_transform='Standard'
    s.render.resolution_percentage=100
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.image_settings.file_format='PNG'
    s.render.film_transparent=False
    s.world=bpy.data.worlds.new('Ground')
    s.world.color=(0.047,0.064,0.085)
    s.render.filepath=os.path.abspath(path)
    bpy.ops.object.camera_add(location=(0,-8,mid),rotation=(pi/2,0,0))
    cam=s.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=scale*w/h
    copies=[]
    for o in objs:
        for i,angle in enumerate(angles):
            clone=bpy.data.objects.new('View',o.data)
            s.collection.objects.link(clone)
            clone.location.x=(i-(len(angles)-1)*.5)*scale*w/h/len(angles)
            clone.rotation_euler.z=radians(angle)
            copies.append(clone)
        o.hide_render=True
    bpy.ops.render.render(write_still=True)
    for o in objs:o.hide_render=False
    for c in copies+[cam]:bpy.data.objects.remove(c,do_unlink=True)
if 'verify' in opts:
    print('reimported',rig.name,len(rig.data.bones))
    print('motions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    meshes=[s.objects['body'],s.objects['glow']]
    for ob in meshes:
        mat=ob.data.materials[0]
        tile=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        print(ob.name,mat.name,len(ob.data.polygons),tile.image.size[:])
        mat.node_tree.nodes.active=tile
    views('verify.png',meshes,[0,56,-80],1500,750,2.12)
elif 'ref' in opts:
    print(os.getcwd())
    for b in rig.data.bones:print(b.name,tuple(round(c,4) for c in b.head_local),tuple(round(c,4) for c in b.tail_local))
    for a in bpy.data.actions:print(a.name,a.frame_range[:])
    for o in s.objects:
        if o.type=='MESH':print(o.name,o.matrix_world, o.data.color_attributes.keys(),o.vertex_groups.keys())
    views('ref.png',[s.objects['body'],s.objects['glow']],[0,90,180,-90,37],2000,570,vertex=True)
else:
    exec(open('build.py').read())
