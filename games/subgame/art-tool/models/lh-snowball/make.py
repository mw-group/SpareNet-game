"""Build the complete rider with node blender.mjs make.py.
Optional individual stages: reference, clay, paint, verify, export, sheet.
"""
import bpy, numpy as np, os, sys, math
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
os.chdir(D)
for folder in ("tmp","out"):Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,str(D))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(D,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def importglb(path):
    bpy.ops.import_scene.gltf(filepath=str(D/path),bone_heuristic='BLENDER')
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    return rig
def viewsetup(vertex=True):
    s.render.engine='BLENDER_WORKBENCH'
    s.display.shading.light='FLAT'
    s.display.shading.color_type='VERTEX' if vertex else 'TEXTURE'
    s.display.shading.show_specular_highlight=False
    s.display.shading.show_object_outline=False
    s.display.shading.show_cavity=False
    s.display.shading.show_shadows=False
    s.display.render_aa='8'
    s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add()
    cam=s.camera=bpy.context.object
    cam.data.type='ORTHO'
def snap(name,az,el,scale,width,height,center=(0,0,1)):
    cam=s.camera
    cam.data.ortho_scale=scale
    a,e=map(math.radians,(az,el))
    v=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.location=Vector(center)+v*(10 if cam.data.type=="ORTHO" else scale)
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.resolution_percentage=100
    s.render.filepath=str(D/'tmp'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def reference():
    rig=importglb('refs/rider.glb')
    for b in rig.data.bones: print(b.name,tuple(b.head_local),tuple(b.tail_local))
    print('anim',s.render.fps,rig.animation_data.action,[(t.name,t.mute) for t in rig.animation_data.nla_tracks])
    for a in bpy.data.actions: print(a.name,a.frame_range[:])
    for o in s.objects:
        if o.type=='MESH' and o.data.materials: print(o.name,o.data.color_attributes.active_color, o.data.materials[0])
    rig.data.pose_position='REST'
    viewsetup()
    for i,az in enumerate([0,90,180,-90,40,145,0,180]):
        snap('ref%d'%i,az,[4,3,5,3,18,20,87,-70][i],2.78,620,555)
if 'reference' in args: reference()
def action(r,name,t):
    an=r.animation_data
    an.action=bpy.data.actions[name]
    an.action_slot=an.action.slots[0]
    s.frame_set(t)
def examine():
    r=importglb('refs/rider.glb')
    for a in bpy.data.actions:
        print(a.name)
        for t in range(1,int(a.frame_range[1])+1,4):
            action(r,a.name,t)
            print(t,*[np.round((r.pose.bones[x].head if x=='hat' else r.pose.bones[x].tail),2) for x in ('hat','armR','foreR','tail1','tail2')])
if 'examine' in args: examine()
import bmesh
import qa
import sculpt
def install(model,name,rig):
    obj=bpy.data.objects[name]
    old=obj.data
    mat=old.materials[0]
    mesh=bpy.data.meshes.new(name)
    obj.data=mesh
    bpy.data.meshes.remove(old)
    mesh.name=name
    mesh.from_pydata(model.xyz.tolist(),[],[[i for i,u in f] for k,f in model.faces])
    uv=mesh.uv_layers.new(name='Paint')
    for j,(label,f) in enumerate(model.faces):
        x,y,w,h=model.chart[label]
        for k,(i,(u,v)) in enumerate(f):
            uv.data[j*3+k].uv=((x+5+u*(w-10))/1024,(y+5+v*(h-10))/1024)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print(name,len(bm.faces),'triangles, nonmanifold:',sum(not edge.is_manifold for edge in bm.edges),'min edge',min(e.calc_length() for e in bm.edges))
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
    obj.vertex_groups.clear()
    for bone in rig.data.bones:
        gr=obj.vertex_groups.new(name=bone.name)
        for i,W in enumerate(model.skin):
            if W.get(bone.name,0)>0:gr.add([i],float(W[bone.name]),'REPLACE')
    assert np.allclose(obj.matrix_world,np.eye(4))
    mesh.materials.append(mat)
    mat.diffuse_color=(.6,.55,.49,1)
    return obj
def build():
    r=importglb('refs/rider.glb')
    r.data.pose_position='REST'
    models=[sculpt.rider(),sculpt.sled()]
    objs=[install(m,n,r) for m,n in zip(models,['man','sledge'])]

    if 'clay' in args:
        viewsetup(False)
        s.display.shading.color_type='MATERIAL'
        s.display.shading.light='STUDIO'
        s.display.shading.show_cavity=True
        for i,az in enumerate([0,90,180,140,-32]):
            snap('clay%d'%i,az,[4,2,8,24,10][i],2.84,820,690)
        r.data.pose_position='POSE'
        for i,(act,t,az) in enumerate([('cheer',1,0),('ride',7,145),('shock',13,80)]):
            action(r,act,t)
            snap('pose%d'%i,az,5,3,780,760,(0,0,1.24))
    return models,objs,r
if 'clay' in args:build()
def colour(models,objs):
    import paint
    rgb=paint.bake(models)
    dest=str(D/'tmp'/'paint.jpg')
    img=bpy.data.images.new('Pigments',1024,1024,alpha=False)
    img.colorspace_settings.name='Non-Color'
    data=np.ones((1024,1024,4),np.float32)
    data[:,:,:3]=rgb/255.
    img.pixels.foreach_set(data.ravel())
    img.filepath_raw=dest
    img.file_format='JPEG'
    img.save(quality=97)
    img=bpy.data.images.load(dest,check_existing=False)
    for obj in objs:
        mat=obj.data.materials[0]
        if not mat.node_tree: mat.use_nodes=True
        nd=mat.node_tree.nodes
        nd.clear()
        tex=nd.new('ShaderNodeTexImage')
        tex.image=img
        b=nd.new('ShaderNodeBsdfPrincipled')
        mat.node_tree.links.new(tex.outputs[0],b.inputs[0])
        mat.node_tree.links.new(b.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs[0])
        nd.active=tex
    return Path(dest).read_bytes()
def preview(r):
    viewsetup(False)
    r.data.pose_position='REST'
    for i,az in enumerate([0,90,180,-90,-38,145]):
        snap('test%d'%i,az,[2,3,7,5,14,21][i],2.82,900,740)
    r.data.pose_position='POSE'
    for i,(act,t,az) in enumerate([('cheer',1,0),('ride',7,160),('shock',13,46),('ride',30,185)]):
        action(r,act,t)
        snap('act%d'%i,az,17 if i%2 else 7,3.1 if i!=3 else 4,780 if i!=3 else 300,730 if i!=3 else 245,(0,0,1.2))
if 'paint' in args:
    models,objs,r=build()
    colour(models,objs)
    preview(r)
import glb
target='out/lh-snowball.glb'
def output():
    models,objs,r=build()
    qa.evaluate(models,objs,r,action)
    rgb=colour(models,objs)
    glb.export(target,objs,rgb)
    n,shells,meta=glb.compare(target)
    data=glb.read(target)
    mat=data[0]['materials']
    assert len(data[0]['images'])==1 and all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in mat)
    write_notes(n,shells,meta)
def write_notes(n,shells,meta):
    bones,meshes,mats,animations=meta
    notes=f"""# Snowball

{n:,} triangles · 1,024 × 1,024 JPEG at quality 97 · {sum(shells)} connected shells

The snowman and flying hat use {shells[0]} shells together. The sledge is one welded shell. Rest height matches the reference at 2.01037 m. Both materials share the baked colour atlas with 10 px between charts.

Checked the rest pose, all 91 frames and 88 intervening half-frames. No intersections or same-facing clearances under 4 mm were found. The skin uses at most three weights per vertex.

## GLB comparison

Read back from `refs/rider.glb` and `out/lh-snowball.glb`. The two files match on all nine joint names, the rest transforms, inverse bind matrices, mesh names, material names and animation channels. Every stored time, value and interpolation mode matches.

- Bones in both files — {', '.join(bones)}
- Meshes in both files — {', '.join(meshes)}
- Materials in mesh order — {', '.join(mats)}

| Action in both | First–last frame at 24 fps | Reference span | Export span |
| --- | --- | --- | --- |
"""
    for key,(a,b) in animations.items():
        notes+=f'| {key} | {round(a*24)}–{round(b*24)} | {b-a:.6f} s | {b-a:.6f} s |\n'
    notes+="""
All three clips start at frame 1. Their final timestamps are 0.875000, 1.791667 and 1.125000 seconds respectively.

## Art review

The runner curls still look a little angular up close. I blended the mittens toward the head bone so they clear the brim during `cheer`. That shortens their swing.

Rebuild from the project folder with `node blender.mjs make.py`.
"""
    Path('out/notes.md').write_text(notes)
def open_export():
    global s
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    rig=importglb(target)
    for o in s.objects:
        if o.type=='MESH' and o.data.materials:
            nd=o.data.materials[0].node_tree.nodes
            nd.active=next(a for a in nd if a.type=='TEX_IMAGE')
            print(o.name,nd.active.image.size[:])
            assert tuple(nd.active.image.size)==(1024,1024)
    return rig
if 'export' in args:
    output()
    r=open_export()
    preview(r)
def distance(r):
    r.data.pose_position='POSE'
    cam=s.camera
    cam.data.type='PERSP'
    cam.data.lens=38
    for i,d in enumerate([5,6.5,8]):
        action(r,'ride',[4,14,30][i])
        snap('chase'+str(i),[180,197,167][i],19,d,650,450,(0,0,.94))
if not [a for a in args if a!='--'] or 'sheet' in args:
    import plate
    if 'sheet' not in args:output()
    rig=open_export()
    plate.plate(rig,snap,action,viewsetup)
    distance(rig)
if 'verify' in args:
    models,objs,r=build()
    qa.evaluate(models,objs,r,action)
