"""Rebuild both files and the proof sheet in Blender 5.1.

node blender.mjs make.py
Optional flags following -- are tests (extra contact sheets), preview
(no export), check (skip sheet), audit and import (round trip).
"""
import os,sys,bpy,bmesh
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import model,paint
from motion import *
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
scene=bpy.context.scene
scene.render.fps=30
tex=paint.bake()
mat=bpy.data.materials.new('Hearth')
mat.use_nodes=True
mat.use_backface_culling=False
nodes=mat.node_tree.nodes
img=nodes.new('ShaderNodeTexImage');img.image=tex
shader=nodes.get('Principled BSDF')
mat.node_tree.links.new(img.outputs['Color'],shader.inputs['Base Color'])
def build(m):
    me=bpy.data.meshes.new(m.name);ob=bpy.data.objects.new(m.name,me)
    bpy.context.collection.objects.link(ob)
    me.from_pydata(m.v,[],m.f)
    uv=me.uv_layers.new(name='Pattern')
    for loop,(x,y) in zip(uv.data,np.array(m.uv).reshape(-1,2)):loop.uv=(x/512,1-y/512)
    me.materials.append(mat)
    groups={}
    for i,w in enumerate(m.w):
        for name,value in w.items():
            if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
            groups[name].add([i],float(value),'REPLACE')
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    for fa in bm.faces:fa.smooth=True
    bm.to_mesh(me);bm.free();me.update()
    print(m.name,len(m.f),'triangles')
    return ob
def rig(objects):
    arm=bpy.data.objects.new('sw-kin',bpy.data.armatures.new('sw-kin'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(p,a,b) in bones.items():
        bo=arm.data.edit_bones.new(name);bo.head=a;bo.tail=b
        if p:bo.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm;ob.modifiers.new('sw-kin','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
kin=model.kin()
obs=[build(m) for m in kin]
arm=rig(obs)
import proof
proof.turn(kin,tex)
import furniture
props=[furniture.table(),furniture.chair()]
tables=[build(m) for m in props]
if 'tests' in sys.argv:
    import inspect_mesh
    inspect_mesh.check(kin)
    inspect_mesh.stage(kin,props)
    proof.tests(kin,tex)
    proof.strip_walk(kin,tex)
    proof.save(np.hstack([proof.draw(proof.batch(props),proof.loadimg(tex),600,570,148,ctr=(.065,-.25,.47),scale=1.89,az=a,el=e) for a,e in [(-20,19),(157,15),(0,84)]]),'tmp/table.png')
if 'preview' not in sys.argv:
    import publish,verify
    publish.export('sw-kin',[arm]+obs)
    publish.export('sw-table',tables)
    ms,prop,player,stats=verify.check()
    verify.document(ms,prop,stats)
    if 'audit' in sys.argv:
        import inspect_mesh
        inspect_mesh.audit(ms,prop,player)
        inspect_mesh.stage(kin,props)
    if 'check' not in sys.argv:
        import render
        render.print_sheet(ms,prop,tex,player)
if 'import' in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    for name in ['sw-kin','sw-table']:
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'))
    print('actions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    assert len(bpy.data.actions)==8 and len(bpy.data.objects['sw-kin'].data.bones)==19
    print('bones',[a.name for a in bpy.data.objects['sw-kin'].data.bones])
