"""Run node blender.mjs make.py to recreate the three deliverables.
Optional development modes: ref, clay, fast, close, preview, test, sheet.
Input: refs/club3.glb. No generated caches or external Python packages needed.
"""
import os,sys,math,bpy,numpy as np
from mathutils import Vector
from math import sin,cos,pi
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
for directory in ("out","tmp"):os.makedirs(directory,exist_ok=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/club3.glb"))
rig=bpy.data.objects['club3']
old=bpy.data.objects['soft']
rig.data.pose_position='REST'
bpy.context.view_layer.update()
print('rig',rig.matrix_world,'mesh',old.matrix_world,'s',s.render.fps,args)
for b in rig.data.bones: print(b.name,*[tuple(round(c,5) for c in v) for v in (b.head_local,b.tail_local)])
print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
def init_render(mode):
    s.render.engine='BLENDER_WORKBENCH'
    d=s.display.shading
    d.light='FLAT'
    d.color_type=mode
    d.show_specular_highlight=False
    d.show_shadows=False
    d.show_cavity=False
    s.display.render_aa='16'
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='Standard'
    bpy.ops.object.camera_add()
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'
def render(name,angle,center=(0,0,.69),h=1.5,w=540,r=810,tilt=0):
    cam=s.camera
    cam.location=Vector(center)+Vector((sin(angle)*cos(tilt),-cos(angle)*cos(tilt),sin(tilt)))*5
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=h*max(1,w/r)
    s.render.resolution_x=w
    s.render.resolution_y=r
    s.render.resolution_percentage=100
    s.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    print(old.data.color_attributes.keys())
    init_render('VERTEX')
    for i,a in enumerate([0,pi/2,pi,-pi/2,.68]): render('ref'+str(i),a,w=440,r=665)
    np.savez('tmp/ref.npz',p=np.array([v.co[:] for v in old.data.vertices]),w=np.array([[next((g.weight for g in v.groups if g.group==j),0) for j in range(len(old.vertex_groups))] for v in old.data.vertices]),names=np.array(old.vertex_groups.keys()))
else:
    import form as g
    import bmesh
    g.build()
    assert np.isfinite(g.P).all()
    bpy.data.objects.remove(old,do_unlink=True)
    mesh=bpy.data.meshes.new('Frog')
    mesh.from_pydata([tuple(.001*x for x in p) for p in g.P],[],g.F)
    uv=mesh.uv_layers.new(name='Bowling')
    for p,f in zip(mesh.polygons,g.UV):
        for id,(u,v) in zip(p.loop_indices,f):uv.data[id].uv=(u/1024,1-v/1024)
        p.use_smooth=True
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    ob=bpy.data.objects.new('soft',mesh)
    s.collection.objects.link(ob)
    ob.parent=rig
    for bone in rig.data.bones:
        group=ob.vertex_groups.new(name=bone.name)
        for i,w in enumerate(g.W):
            if bone.name in w:group.add([i],w[bone.name],'REPLACE')
    ob.modifiers.new('club3','ARMATURE').object=rig
    bpy.context.view_layer.update()
    exec(open('check.py').read())
    if 'clay' in args:
        init_render('SINGLE')
        d=s.display.shading
        d.light='STUDIO';d.show_cavity=True;d.cavity_type='BOTH'
        d.curvature_ridge_factor=1.25
        d.single_color=(.58,.67,.45)
        for i,a in enumerate([0,pi/2,pi,.71]):
            render('clay'+str(i),a)
        for i,a in enumerate([.3,1.75,-1.2]):
            render('hand'+str(i),a,(.34,-.015,.42),.25,530,530,.15)
        render('detail',1,(0,0,1.17),.6,860,700,.38)
    else:
        exec(open('finish.py').read())
