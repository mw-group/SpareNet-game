"""Run node blender.mjs make.py to rebuild the GLB, comparison and unlit sheet.
Pass -- ref for prototype views, -- check for additional motion, clearance
and detail checks, or -- proof for the multi-view motion contact sheet.
The source paintings are kept beside this file with concept-prompts.md.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
import numpy as np
dir=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,dir)
def path(s):return os.path.join(dir,s)
for folder in ['tmp','out']:os.makedirs(path(folder),exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path("refs/friend.glb"),bone_heuristic='BLENDER',guess_original_bind_pose=False)
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def cam():
    bpy.ops.object.camera_add()
    scene.camera=bpy.context.object
    scene.camera.data.type='ORTHO'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='VERTEX'
    scene.display.shading.show_specular_highlight=False
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.render.film_transparent=True
def shoot(a,name,w=560,h=740,sc=1.96,center=(0,0,.88),elev=0):
    c=scene.camera
    a=math.radians(a)
    delta=Vector((math.sin(a),-math.cos(a),elev))
    c.location=Vector(center)+delta*6
    c.rotation_euler=(-delta).to_track_quat('-Z','Y').to_euler()
    c.data.ortho_scale=sc
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=path(name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    for b in rig.data.bones:print(b.name, *[round(v,4) for v in b.head_local])
    for o in list(scene.objects):
        print(o.name,o.type,o.dimensions[:])
        if o.type=='MESH':print(o.data.color_attributes.keys())
    print('actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    cam()
    for a in [0,90,180]:shoot(a,'tmp/ref'+str(a))

def loadpic(name):
    im=bpy.data.images.load(path(name))
    a=np.empty(len(im.pixels),'f')
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
def savepic(name,a,jpeg=False):
    h,w,_=a.shape
    im=bpy.data.images.new(name,w,h,alpha=False)
    pix=np.ones((h,w,4),'f')
    pix[:,:,:3]=a[::-1]/255.
    im.pixels.foreach_set(pix.ravel())
    im.filepath_raw=path(name)
    if jpeg:
        scene.view_settings.view_transform='Standard'
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=98
        scene.render.image_settings.color_mode='RGB'
        im.save_render(path(name),scene=scene)
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_mode='RGBA'
    else:
        im.file_format='PNG'
        im.save()
    bpy.data.images.remove(im)
def courier():
    import bmesh, form as f,paint
    for ob in list(scene.objects):
        if ob.type=='MESH' and ob.name in ('body','glow'):bpy.data.objects.remove(ob,do_unlink=True)
    f.build()
    # orient across frame and glass before splitting by material
    me=bpy.data.meshes.new('Cage')
    me.from_pydata(np.array(f.V)*.001,[],f.F)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    faces=[tuple(v.index for v in face.verts) for face in bm.faces]
    bm.free()
    if "check" in args:
        import check
        check.offset_hits(faces)
    import shade
    savepic("tmp/map.jpg",shade.bake(me,faces,paint.bake(loadpic)),True)
    tex=bpy.data.images.load(path('tmp/map.jpg'))
    materials=[]
    for name in ['wax','eyes_shine']:
        m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes=True
        m.node_tree.nodes.clear()
        n=m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image=tex
        sh=m.node_tree.nodes.new('ShaderNodeEmission')
        out=m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(n.outputs[0],sh.inputs[0])
        m.node_tree.links.new(sh.outputs[0],out.inputs[0])
        m.node_tree.nodes.active=n
        materials.append(m)
    for ix,na in enumerate(('body','glow')):
        fs=[i for i,val in enumerate(f.M) if val==ix]
        idxs=sorted({i for k in fs for i in faces[k]})
        remap={k:i for i,k in enumerate(idxs)}
        mesh=bpy.data.meshes.new(na)
        mesh.from_pydata([me.vertices[i].co[:] for i in idxs],[],[[remap[j] for j in faces[k]] for k in fs])
        obj=bpy.data.objects.new(na,mesh)
        scene.collection.objects.link(obj)
        mesh.materials.append(materials[ix])
        uv=mesh.uv_layers.new(name='UVMap')
        for p,k in zip(mesh.polygons,fs):
            p.use_smooth=True
            for l,i in zip(p.loop_indices,faces[k]):
                x,y=f.UV[k][f.F[k].index(i)]
                uv.data[l].uv=(x/1024,1-y/1024)
        obj.parent=rig
        groups={b.name:obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
        for i,k in enumerate(idxs):
            for g,weight in f.W[k].items():
                if weight>0:groups[g].add([i],weight,'REPLACE')
        mod=obj.modifiers.new('friend','ARMATURE');mod.object=rig
        mesh.update()
    print('mesh',len(f.V),len(f.F),'triangles')
    bpy.context.view_layer.update()
def action(name,time):
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    rig.animation_data.action=bpy.data.actions[name]
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    scene.frame_set(time)
    bpy.context.view_layer.update()
def preview():
    cam()
    scene.display.shading.color_type='TEXTURE'
    for a in (0,90,180,-90,38):
        shoot(a,'tmp/pose'+str(a),700,950,1.875)
    shoot(0,'tmp/portrait',610,650,.46,(0,-.06,1.55))
    shoot(57,'tmp/head',610,650,.46,(0,-.06,1.55))
    for s in [-1,1]:
        for a in (0,93,-42):
            shoot(a,"tmp/palm"+str(s)+"-"+str(a),390,520,.301,(s*.554,-.034,.844),.08)
    shoot(14,"tmp/lamp",375,625,.407,(.56,-.05,.639),.03)
    shoot(10,"tmp/far",300,240,6,(0,0,.88))
    for name,t in [('idle',25),('walk',7),('down',30),('help',23)]:
        action(name,t)
        shoot(-32,'tmp/'+name,600,790,1.99,(0,-.13,.85 if name!='down' else .5))
if 'ref' not in args:
    courier()
    if "check" in args:
        import check
        check.check(True)
        check.handle(path)
    import deliver
    deliver.write(path,[bpy.data.objects[n] for n in ['body','glow']])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path('out/lp-tallow-friend.glb'),bone_heuristic='BLENDER',guess_original_bind_pose=False)
    scene=bpy.context.scene
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    if 'preview' in args or 'check' in args:preview()
    import audit,sheet
    tris=audit.audit(path)
    if 'preview' not in args:
        sheet.frame(path,scene,rig,cam,shoot,action,savepic,tris)
    if 'proof' in args:
        sheet.proof(path,scene,rig,cam,shoot,action,savepic)
