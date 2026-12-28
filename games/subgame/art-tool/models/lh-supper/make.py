"""Rebuild using node blender.mjs make.py

The model sources are refs/cook0.glb (rig), concept.png (turnaround paint)
and the Python files here. No blend file or external texture is needed.
Optional previews after -- are ref, shape, tests, quick and testing.
"""
import os,sys,math,struct,json,bpy,numpy as np
from math import sin,cos,pi,radians
from mathutils import Vector
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
sys.path.insert(0,root)
for folder in ['tmp','out']:os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def read(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    a=next(o for o in scene.objects if o.type=='ARMATURE')
    m=next(o for o in scene.objects if o.type=='MESH')
    a.data.pose_position='REST'
    bpy.context.view_layer.update()
    return a,m
a,m=read('refs/cook0.glb')
def setup():
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='VERTEX'
    scene.display.render_aa='8'
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('ortho',bpy.data.cameras.new('ortho'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'
    return cam
def shot(cam,ang,el,center,scale,w,h):
    x,t=radians(ang),radians(el)
    off=Vector((sin(x)*cos(t),-cos(x)*cos(t),sin(t)))
    cam.location=Vector(center)+off*7
    cam.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=root+'/tmp/view.png'
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(scene.render.filepath,check_existing=False)
    p=np.empty(w*h*4,'f')
    im.pixels.foreach_get(p)
    bpy.data.images.remove(im)
    import atlas
    p=p.reshape(h,w,4)[::-1]
    p[:,:,:3]=atlas.linear(p[:,:,:3]*255)*p[:,:,3:4]
    return p
def save(path,p):
    h,w=p.shape[:2]
    im=bpy.data.images.new('picture',w,h,alpha=True,float_buffer=True)
    im.pixels.foreach_set(np.asarray(p[::-1],dtype='f').flatten())
    im.save_render(os.path.abspath(path),scene=scene)
    bpy.data.images.remove(im)
def reference():
    print(a.matrix_world,m.matrix_world,m.dimensions,m.bound_box[:],m.data.color_attributes[:])
    for b in a.data.bones: print(b.name,b.head_local[:],b.tail_local[:])
    for act in bpy.data.actions:print(act.name,act.frame_range[:])
    print(m.data.materials[0].node_tree.nodes[:])
    cam=setup()
    if not m.data.color_attributes: scene.display.shading.light='STUDIO'
    h=m.dimensions.z
    save('tmp/reference.png',np.hstack([shot(cam,t,b,(0,0,h*.5),1.25*h,360,400) for t,b in [(0,0),(90,0),(180,0),(-90,0),(-32,28)]]))
if 'ref' in args: reference()
import bmesh
from mathutils.bvhtree import BVHTree
from collections import Counter
def checks(data):
    bm=bmesh.new()
    bm.from_mesh(data)
    bm.faces.ensure_lookup_table()
    bv=BVHTree.FromBMesh(bm,epsilon=0)
    hits=[(bm.faces[l],bm.faces[r]) for l,r in bv.overlap(bv) if l<r and not set(bm.faces[l].verts).intersection(bm.faces[r].verts)]
    def idx(f):return str(keys[f.index][:-1])+' '+str(keys[f.index][-1]) if type(keys[f.index])==tuple else str(keys[f.index])
    print('overlap',len(hits),'nonmanifold edges',sum(1 for e in bm.edges if not e.is_manifold),'nonmanifold verts',sum(1 for v in bm.verts if not v.is_manifold))
    print('areas',Counter(tuple(sorted((faceinfo[x.index][3],faceinfo[y.index][3]))) for x,y in hits))
    for x,y in hits[:24]:print(idx(x),idx(y))
    print('shortest',sorted((round(e.calc_length()*1000,2),[idx(f) for f in e.link_faces]) for e in bm.edges)[:9])
    bm.free()
def build():
    import sculpt as sc
    global keys,faceinfo
    sc.build()
    keys=list(sc.F.keys())
    faceinfo=list(sc.F.values())
    used=sorted({i for f,*_ in faceinfo for i in f})
    lut={k:j for j,k in enumerate(used)}
    pos=np.array(sc.V)[used]*.001
    pos[:,2]*=1.13720703125/np.max(pos[:,2])
    old=m.data
    mat=old.materials[0]
    data=bpy.data.meshes.new('fresh')
    data.from_pydata(pos.tolist(),[],[[lut[i] for i in f] for f,*_ in faceinfo])
    mat.node_tree.nodes.clear()
    data.materials.append(mat)
    m.data=data
    bpy.data.meshes.remove(old)
    data.name='soft'
    for bone in a.data.bones:m.vertex_groups.new(name=bone.name)
    for j,k in enumerate(used):
        for bone,w in sc.W[k].items():
            m.vertex_groups[bone].add([j],w,'REPLACE')
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('volume',bm.calc_volume(signed=True))
    bm.to_mesh(data)
    bm.free()
    data.update()
    data.shade_smooth()
    checks(data)
    import atlas
    if 'tests' in args:
        import pose
        pose.test(a,m,faceinfo,keys)
        return data
    if 'shape' not in args:
        qs=atlas.layout(data,faceinfo,sc.charts,lut)
        colors=atlas.bake(data,faceinfo,sc,lut,qs,1 if 'quick' in args else 2)
        im=bpy.data.images.new('color',1024,1024,float_buffer=True)
        im.pixels.foreach_set(np.asarray(np.dstack([atlas.linear(colors),np.ones((1024,1024))]),dtype='f').flatten())
        scene.view_settings.view_transform='Standard'
        fmt=scene.render.image_settings
        fmt.file_format='JPEG'
        fmt.quality=98
        im.save_render(os.path.abspath('tmp/wax.jpg'),scene=scene)
        bpy.data.images.remove(im)
        fmt.file_format='PNG'
        fmt.color_mode='RGBA'
        im=bpy.data.images.load(os.path.abspath('tmp/wax.jpg'))
        nt=mat.node_tree
        diffuse=nt.nodes.new('ShaderNodeTexImage')
        diffuse.image=im
        nt.nodes.active=diffuse
        shader=nt.nodes.new('ShaderNodeBsdfPrincipled')
        final=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(diffuse.outputs[0],shader.inputs['Base Color'])
        nt.links.new(shader.outputs[0],final.inputs[0])
    return data
def proof(cam,path='tmp/proof.png'):
    save(path,np.hstack([shot(cam,t,b,(0,0,.56),1.29,401,570) for t,b in [(0,0),(90,0),(180,0),(-90,0),(-38,27)]]))
if 'ref' not in args:
    data=build()
    if 'tests' in args:sys.exit(0)
    cam=setup()
    scene.display.shading.light='STUDIO'
    scene.display.shading.color_type='SINGLE'
    scene.display.shading.show_cavity=True
    if 'shape' not in args:
        scene.display.shading.color_type='TEXTURE'
        scene.display.shading.light='FLAT'
        scene.display.shading.show_cavity=False
    proof(cam)
    if 'study' in args:
        save('tmp/close.png',np.hstack([shot(cam,az,el,point,scale,600,620) for az,el,point,scale in [(17,5,(0,-.06,.795),.72),(-36,12,(0,-.025,.29),.82),(156,42,(0,.06,.89),.72)]]))
    if 'shape' not in args:
        import glb,pose
        glb.write(m)
        if 'testing' in args:
            pose.test(a,m,faceinfo,keys)
            pose.motionproof(a,cam,shot,save)
        if 'audit' in args or 'sheet' in args or not args:
            import inspect_motion
            inspect_motion.check()
        if 'sheet' in args or not args:
            import display
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene=bpy.context.scene
            a,m=read(glb.target)
            cam=setup()
            print('reloaded',m.name,a.name,m.dimensions,[v.name for v in bpy.data.actions])
            display.present(a,m,cam,scene,shot,save)
            import verify
            verify.report()
