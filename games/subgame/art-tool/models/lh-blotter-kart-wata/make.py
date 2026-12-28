"""Run node blender.mjs make.py to rebuild the GLB, sheet and comparison.

Optional switches after -- 
  ref         render the old asset in eight directions, then stop
  quick       single-sample atlas and six working views, no export
  close       detail contact sheet
  poses       pose contact sheet
  check test  only geometry and quarter-frame deformation checks
"""
import bpy, numpy as np, os, sys, math, struct, json
from mathutils import Vector
from math import pi,sin,cos,sqrt,atan2
ROOT=os.path.dirname(os.path.realpath(__file__))
os.chdir(ROOT)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,ROOT)
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,'refs/kart-wata.glb'),bone_heuristic='BLENDER')
rig=next(o for o in scene.objects if o.type=='ARMATURE')
objects=[o for o in scene.objects if o.type=='MESH']
print('options',arg, 'armature',rig.name)
print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
def wb():
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='VERTEX'
    scene.display.shading.show_shadows=False
    scene.display.shading.show_specular_highlight=False
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    cam=bpy.data.objects.new("view",bpy.data.cameras.new("view"))
    cam.data.type='ORTHO'
    scene.collection.objects.link(cam)
    scene.camera=cam
    return cam
def take(cam,az,el,w,h,width,center=(0,0,.9)):
    a,e=np.radians([az,el])
    d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.location=Vector(center)+d*8
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width*max(1,h/w)
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=os.path.join(ROOT,'tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(scene.render.filepath,check_existing=False)
    arr=np.empty(h*w*4,np.float32)
    im.pixels.foreach_get(arr)
    bpy.data.images.remove(im)
    return arr.reshape(h,w,4)[::-1]
def savepic(arr,path):
    h,w=arr.shape[:2]
    im=bpy.data.images.new(path,width=w,height=h,alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(arr[::-1],np.float32).ravel())
    im.file_format='PNG'
    im.filepath_raw=os.path.join(ROOT,path)
    im.save()
    bpy.data.images.remove(im)
def inspect():
    rig.data.pose_position='REST'
    for b in rig.data.bones:print('bone',b.name,list(b.head_local),list(b.tail_local))
    for o in objects:
        print(o.name,o.matrix_world,[(v.name,v.index) for v in o.vertex_groups],[(v.name,v.domain,v.data_type) for v in o.data.color_attributes])
    cam=wb()
    pic=np.vstack([np.hstack([take(cam,a,e,410,355,2.32) for a,e in row]) for row in [[(0,2),(90,1),(180,3),(-90,0)],[(34,23),(-142,24),(0,90),(0,-90)]]])
    pic[:,:,:3]=pic[:,:,:3]*pic[:,:,3:]+.74*(1-pic[:,:,3:])
    pic[:,:,3]=1
    savepic(pic,'original.png')
if 'ref' in arg:inspect()
if 'ref' not in arg:
    import form as g,check
    g.make()
    check.report(g.V,g.F,True)
    check.gaps(g)
def build():
    import bake
    array=bake.bake(g,2 if 'quick' not in arg else 1)
    tex=bpy.data.images.new('Wata',width=1024,height=1024,alpha=False)
    px=np.ones((1024,1024,4),np.float32)
    px[:,:,:3]=array[::-1]
    tex.pixels.foreach_set(px.flatten())
    tex.filepath_raw=os.path.join(ROOT,'tmp/wata.jpg')
    scene.render.image_settings.quality=98
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.file_format='JPEG'
    tex.file_format='JPEG'
    tex.save(quality=98)
    tex=bpy.data.images.load(tex.filepath_raw,check_existing=False)
    for o in objects:
        if not o.name.startswith('cart'):continue
        light=o.name=='cart-light'
        faces=[(vs,uv) for key,vs,uv in g.F if (key=='light')==light]
        ids=sorted(set(i for face,uv in faces for i in face))
        lookup={q:i for i,q in enumerate(ids)}
        mat=o.data.materials[0]
        mesh=bpy.data.meshes.new(o.name+'_new')
        mesh.from_pydata([g.V[q] for q in ids],[],[tuple(lookup[i] for i in vs) for vs,uv in faces])
        mesh.update()
        layer=mesh.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',np.ascontiguousarray([(u/1024,1-v/1024) for vs,uv in faces for u,v in uv],np.float32).ravel())
        mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
        o.data=mesh
        for name in ["cart","body","head","armL","armR"]:o.vertex_groups.new(name=name)
        for i,q in enumerate(ids):
            for bone,value in g.W[q].items():
                if value>0:o.vertex_groups[bone].add([i],value,'REPLACE')
        mesh.materials.append(mat)
        nt=mat.node_tree
        n=nt.nodes.new('ShaderNodeTexImage')
        n.image=tex
        nt.nodes.active=n
        p=next(b for b in nt.nodes if b.type=='BSDF_PRINCIPLED')
        nt.links.new(n.outputs[0],p.inputs['Base Color'])
        print(o.name,mat.name,len(mesh.vertices))
    rig.data.pose_position='REST'
def flat(cam):
    scene.display.shading.color_type='TEXTURE'
    scene.render.image_settings.color_mode='RGBA'
    scene.display.render_aa='32'
def preview():
    cam=wb()
    flat(cam)
    panels=[]
    for a,e in [(0,3),(90,2),(180,4),(-45,17),(145,21),(-90,7)]:
        panels.append(take(cam,a,e,600,510,2.13,center=(0,0,.86)))
    pic=np.vstack([np.hstack(panels[:3]),np.hstack(panels[3:])])
    pic[:,:,:3]=pic[:,:,:3]*pic[:,:,3:]+np.array([.86,.84,.795])*(1-pic[:,:,3:])
    pic[:,:,3]=1
    savepic(pic,'preview.png')
if 'ref' not in arg and 'check' not in arg:
    build()
    if 'quick' in arg or 'preview' in arg:preview()
def pose(name,t):
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    rig.animation_data.action=bpy.data.actions[name]
    rig.animation_data.action_slot=bpy.data.actions[name].slots[0]
    f=t*scene.render.fps
    scene.frame_set(int(f),subframe=f-int(f))
    bpy.context.view_layer.update()
def moments():
    cam=wb();flat(cam)
    if 'ref' in arg:scene.display.shading.color_type='VERTEX'
    shots=[]
    for name,t,a,e in [('air',.17,0,5),('air',.34,80,4),('cheer',.21,0,5),('cheer',.56,100,5),('cheer',.69,160,21),('idle',.69,176,22),('lean',.042,4,8),('lean',1.29,140,12),('lean',.54,91,3),('hit',.25,-36,14),('hit',.66,184,6),('hit',1.04,-88,1)]:
        pose(name,t)
        shots.append(take(cam,a,e,410,360,2.24,center=(0,0,.952)))
    pic=np.vstack([np.hstack(shots[i:i+4]) for i in range(0,len(shots),4)])
    pic[:,:,:3]=pic[:,:,:3]*pic[:,:,3:]+np.array([.15,.23,.27])*(1-pic[:,:,3:])
    pic[:,:,3]=1
    savepic(pic,'oldposes.png' if 'ref' in arg else 'poses.png')
if 'poses' in arg:moments()
if 'test' in arg:check.anim(g,rig,pose)
def closeups():
    rig.data.pose_position='REST'
    cam=wb();flat(cam)
    shots=[]
    for a,e in [(0,4),(147,12),(45,7),(180,4)]:
        shots.append(take(cam,a,e,700,640,1.03,(0,.184,1.162)))
    pic=np.vstack([np.hstack(shots[:2]),np.hstack(shots[2:])])
    pic[:,:,:3]=pic[:,:,:3]*pic[:,:,3:]+np.array([.61,.73,.71])*(1-pic[:,:,3:])
    pic[:,:,3]=1
    savepic(pic,'close.png')
if 'close' in arg:closeups()
if 'ref' not in arg and 'check' not in arg and 'quick' not in arg:
    import package
    rig.data.pose_position='REST'
    package.export(objects)
    package.audit()
    # Sheet always renders a fresh import of the delivered binary.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,package.target),bone_heuristic='BLENDER')
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
    if 'verify' in arg:moments()
    check.anim(g,rig,pose)
    exec(open('sheet.py').read())
