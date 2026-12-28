"""Rebuild with node blender.mjs make.py
Optional arguments are draft quick, sheet quick, motions, overlap, and test check.
"""
import os, sys, bpy, math
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
from mathutils import Vector, Matrix
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/sp-moves.glb'),bone_heuristic='BLENDER')
arm=next(o for o in scene.objects if o.type=='ARMATURE')
if 'rig' in args:
    print('ARM',arm.name,arm.matrix_world,[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    for b in arm.data.bones:
        print(b.name,*[tuple(round(x,4) for x in arm.matrix_world@v) for v in (b.head_local,b.tail_local)])
    for a in bpy.data.actions:
        print(a.name,[(s.name_display,s.identifier) for s in a.slots])
    sys.exit()
for tr in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(tr)
arm.animation_data.action=None
def pose(a,f=0):
    if arm.animation_data.action and arm.animation_data.action.name != a:
        for b in arm.pose.bones:b.matrix_basis.identity()
    arm.animation_data.action=bpy.data.actions.get(a) if a else None
    if not a:
        for b in arm.pose.bones: b.matrix_basis.identity()
    scene.frame_set(f)
if 'face' in args:
 for a in list(bpy.data.actions):
    print(a.name)
    frames=[int(x) for x in np.linspace(0,a.frame_range[1],6)]
    for f in frames:
        pose(a.name,f)
        b=arm.pose.bones
        def rel(n):
            p=b[n]
            return b['head'].bone.matrix_local @ b['head'].matrix.inverted() @ p.matrix @ p.bone.matrix_local.inverted()
        def delta(n):
            p=b[n].bone.head_local
            return '/'.join(str(round(x*1000)) for x in rel(n)@p-p)+'|'+ '/'.join(str(round(math.degrees(x))) for x in rel(n).to_euler())
        print(f,*[delta(n) for n in ('jaw','tongue','mouth.L','lid.L','brow.L','ear1.L','ear2.L')])
 sys.exit()
import model as M
import bmesh, collections
from mathutils.bvhtree import BVHTree
for obj in list(scene.objects):
    if obj!=arm:bpy.data.objects.remove(obj,do_unlink=True)
for ma in list(bpy.data.materials):bpy.data.materials.remove(ma)
pose(None)
m=bpy.data.meshes.new('Sculpt')
m.from_pydata([v*.001 for v in M.V],[],M.F);m.update()
obj=bpy.data.objects.new('Sculpt',m);scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj;obj.select_set(True);arm.select_set(False)
bm=bmesh.new();bm.from_mesh(m)
print('edges',[(e.index,[v.index for v in e.verts]) for e in bm.edges if not e.is_manifold][:15])
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:e.seam=tuple(sorted([v.index for v in e.verts])) in M.seams
bm.to_mesh(m);bm.free();m.update()
for p in m.polygons:p.use_smooth=True
def bind(obj,lookup):
    groups={b.name:obj.vertex_groups.new(name=b.name) for b in arm.data.bones}
    for i,j in enumerate(lookup):
        for k,w in M.W[j].items():groups[k].add([i],w,'REPLACE')
    mod=obj.modifiers.new('Snowball','ARMATURE');mod.object=arm
    obj.parent=arm
bind(obj,range(len(M.V)))
faces=[tuple(p.vertices) for p in m.polygons]
def collision(vs,detail=False):
    tree=BVHTree.FromPolygons(vs,faces)
    pairs=[(i,j) for i,j in tree.overlap(tree) if j>i and not set(faces[i]).intersection(faces[j])]
    count=collections.Counter(tuple(sorted((M.T[i],M.T[j]))) for i,j in pairs)
    if detail:
        print('self',count)
        for i,j in pairs[:65]:print(M.T[i],M.T[j],i,j,faces[i],faces[j],tuple(round(c*1000) for c in vs[faces[i][0]]))
    return count
collision([v.co for v in m.vertices],True)
if 'test' in args:
    for a in bpy.data.actions:
        worst={}
        for f in range(0,int(a.frame_range[1])+1,2):
            pose(a.name,f)
            dep=bpy.context.evaluated_depsgraph_get()
            e=obj.evaluated_get(dep)
            cnt=collision([v.co for v in e.data.vertices])
            for k,n in cnt.items(): worst[k]=max((n,f),worst.get(k,(0,0)))
        print(a.name,' '.join(b+'/'+c+':'+str(n)+'@'+str(f) for (b,c),(n,f) in sorted(worst.items())))
    pose(None)
if 'check' in args:sys.exit()
m.uv_layers.new()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.003)
bpy.ops.object.mode_set(mode='OBJECT')
# allot more texture area to the face
from bpy_extras.mesh_utils import mesh_linked_uv_islands
uv=m.uv_layers.active.data
islands=mesh_linked_uv_islands(m)
for isl in islands:
    tags=collections.Counter(M.T[f] for f in isl)
    scale=1.42 if 'eye' in tags else (1.17 if 'shirt' in tags or 'band' in tags else 1.)
    for f in isl:
        for l in m.polygons[f].loop_indices:uv[l].uv*=scale
print('uv charts',len(islands))
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0044,shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
uv=m.uv_layers.active.data
# The angle solver can leave two sides of a closing dart almost on top
# of each other. Weld coincident UVs of the same vertex at subpixel scale.
uvs=collections.defaultdict(list)
for l in m.loops:uvs[l.vertex_index].append(l.index)
for ids in uvs.values():
    if len(ids)<2:continue
    for l in ids:
        adj=[k for k in ids if (uv[l].uv-uv[k].uv).length<.22/1024]
        if len(adj)>1:
            c=sum((uv[k].uv for k in adj),Vector((0,0)))/len(adj)
            for k in adj:uv[k].uv=c
m.calc_loop_triangles()
def area(t):
    a,b,c=[uv[i].uv for i in t.loops]
    return ((b-a).x*(c-a).y-(b-a).y*(c-a).x)/2
import inspectuv
gap=inspectuv.margins(m,uv,islands)
print("Atlas minimum gap",gap)
bad=[(M.T[t.polygon_index],t.polygon_index,t.vertices[:]) for t in m.loop_triangles if area(t)<1e-10]
print('coverage',sum(abs(area(t)) for t in m.loop_triangles),'flipped',len(bad),bad[:45])
for isl in islands:
    print(collections.Counter(M.T[f] for f in isl).most_common(3), round(sum(abs(area(t)) for t in m.loop_triangles if t.polygon_index in isl),5))
if "overlap" in args:

    import inspectuv
    inspectuv.overlaps(m,uv,M)
    sys.exit()
if "fit" in args or "sheet" in args or "export" in args or not args:
    from fit import fit
    fit(m,pose,arm,list(bpy.data.actions),"all" in args or not args)
    verts=[p*.001 for p in M.V]
    base=[v.co.copy() for v in m.vertices]
    for j in range(6):
        tree=BVHTree.FromPolygons(verts,faces)
        overlap=[(a,b) for a,b in tree.overlap(tree) if a<b and set(faces[a]).isdisjoint(faces[b])]
        if not overlap:break
        print("Re-fair",collections.Counter((M.T[a],M.T[b]) for a,b in overlap))
        affected={k for pair in overlap for i in pair for k in faces[i]}
        outer={u for k in affected for u in M.neighbor[k]}-affected
        for k in affected:verts[k]=verts[k].lerp(base[k],.6 if j<5 else 1)
        for k in outer:verts[k]=verts[k].lerp(base[k],.25)
    for i,v in enumerate(m.vertices):
        v.co=verts[i]
        M.V[i]=verts[i]*1000.
    m.update()
    assert not collision([v.co for v in m.vertices])
    obj.vertex_groups.clear()
    obj.modifiers.clear()
    bind(obj,range(len(M.V)))
    pose(None)
import bake
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=98
m.calc_loop_triangles()
uv=m.uv_layers.active.data
coverage=sum(abs(area(t)) for t in m.loop_triangles)
print('Final UV',coverage,min(area(t) for t in m.loop_triangles))
assert gap>=8 and not bad
arr=bake.bake(m,args)
def imageout(a,path,alpha=False):
    h,w=a.shape[:2];im=bpy.data.images.new('paint',width=w,height=h,alpha=alpha,float_buffer=True)
    c=np.ones((h,w,4),np.float32)
    c[:,:,:3]=np.where(a[:,:,:3]<=.04045,a[:,:,:3]/12.92,((a[:,:,:3]+.055)/1.055)**2.4)
    if alpha:c[:,:,3]=a[:,:,3]
    im.pixels.foreach_set(c.ravel())
    im.save_render(os.path.abspath(path),scene=scene)
    bpy.data.images.remove(im)
imageout(arr,'tmp/colour.jpg')
texture=bpy.data.images.load(os.path.abspath('tmp/colour.jpg'))
def material(name):
    ma=bpy.data.materials.new(name);ma.use_nodes=True
    nt=ma.node_tree; nt.nodes.clear()
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=texture
    em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
    return ma
mat=material('body')
m.materials.append(mat)
scene.render.engine='CYCLES'
scene.cycles.samples=3 if 'quick' in args else 6
scene.cycles.use_denoising=False
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
cam=bpy.data.cameras.new('orthographic')
camera=bpy.data.objects.new('ortho',cam);scene.collection.objects.link(camera);scene.camera=camera
cam.type='ORTHO';scene.render.resolution_percentage=100
scene.render.use_persistent_data=True
def render(name,a,f,angle,elev,w=450,h=520,scale=1.55,offset=None):
    pose(a,f)
    r=math.radians(angle);e=math.radians(elev)
    view=Vector((math.sin(r)*math.cos(e),-math.cos(r)*math.cos(e),math.sin(e)))
    rot=(-view).to_track_quat('-Z','Y')
    camera.rotation_euler=rot.to_euler()
    if offset==None:
        ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        parts=[ob]
        if obj.name=="body":parts.append(scene.objects["team"].evaluated_get(bpy.context.evaluated_depsgraph_get()))
        coords=np.array([(rot.inverted()@v.co)[:] for part in parts for v in part.data.vertices])
        mid=(coords.min(axis=0)+coords.max(axis=0))*.5
        offset=rot@Vector(mid)
        if not scale: scale=max(np.ptp(coords,axis=0)[:2]*max(w,h)/np.array([w,h]))*1.068
    camera.location=Vector(offset)+view*6;cam.ortho_scale=scale
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'draft' in args:
 for i,(a,f,az,el) in enumerate([(None,0,0,2),(None,0,87,3),(None,0,175,6),(None,0,34,6),('idle',10,7,5),('glad',11,-10,9),('sad',14,6,10),('run',3,156,31)]):
    render('draft'+str(i),a,f,az,el,440,490,None)
if 'motions' in args:
    for i,a in enumerate(bpy.data.actions):
        for k,t in enumerate((.19,.46,.78)):
            render('mot'+str(i*3+k),a.name,int(t*a.frame_range[1]),[-17,12,37][k],[8,5,20][k],220,230,None)
    render('high',None,0,15,5,810,920,None)
if 'export' in args or "sheet" in args or not args:
    import deliver
    dest='out/sp-monkey.glb'
    deliver.pack(m,'tmp/colour.jpg',dest)
    audit=deliver.verify(dest)
if 'sheet' in args or not args:
    import subprocess

    # Render the packed GLB back in Blender, including the shared rig
    for o in list(scene.objects):
        if o!=camera:bpy.data.objects.remove(o,do_unlink=True)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    for ma in list(bpy.data.materials):bpy.data.materials.remove(ma)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dest),bone_heuristic='BLENDER')
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    for tr in list(arm.animation_data.nla_tracks):arm.animation_data.nla_tracks.remove(tr)
    pose(None)
    obj=scene.objects['body'];team=scene.objects['team']
    texture=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert texture.size[:]==(1024,1024)
    for item in (obj,team):
        ma=material('preview');item.data.materials[0]=ma
        if item==team:
            nt=ma.node_tree;em=next(n for n in nt.nodes if n.type=='EMISSION')
            tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
            mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(.90,.018,.028,1)
            nt.links.new(tex.outputs[0],mul.inputs[1]);nt.links.new(mul.outputs[0],em.inputs[0])
    pose(None)
    # full angle exploration for animation stills
    if 'angles' in args:
        takes=[('knead',[(10,20,21),(22,-22,28),(26,8,22),(28,15,12)]),
               ('throw',[(4,-12,9),(6,-26,10),(9,-66,16),(10,22,11)]),
               ('fall-back',[(7,33,10),(13,25,12),(18,64,15),(21,57,31)]),
               ('fall-front',[(7,33,12),(10,49,9),(14,74,16),(20,50,16)]),
               ('dizzy',[(6,4,11),(14,-27,17),(32,23,10),(42,27,23)]),
               ('run',[(0,60,7),(3,48,7),(7,147,27),(14,-57,4)]),
               ('glad',[(9,26,6),(18,-11,6),(34,28,10),(55,-18,8)]),
               ('sad',[(13,1,0),(27,15,25),(53,10,6),(66,35,27)])]
        for i,(a,variants) in enumerate(takes):
            for k,(f,az,el) in enumerate(variants):render('pick'+str(i*4+k),a,f,az,el,282,295,None)
        render('test',None,0,0,2,600,700,None)
        print('Pillow',subprocess.run(['python3','-c','import PIL;print(PIL.__version__)']).returncode)
    if 'angles' not in args:
        import json
        takes=[(None,0,0,2),(None,0,90,3),(None,0,180,3),(None,0,-32,10),
               ('knead',23,-19,26),('throw',5,-20,10),('fall-back',9,36,12),('fall-front',11,62,5),
               ('dizzy',14,-20,15),('run',14,-55,5),('glad',10,29,8),('sad',13,2,2)]
        with open('tmp/takes.json','w') as f:json.dump(takes,f)
        for i,(a,f,az,el) in enumerate(takes):
            render('show'+str(i),a,f,az,el,640,700,None)
        subprocess.run(['python3','sheet.py'],check=True)
        render('play', 'run',3,169,35,300,300,3.74)
        deliver.notes(audit,gap,coverage,len(islands))
        # Unlit QA stills from every clip including both recoveries.
        for i,a in enumerate(bpy.data.actions):
            for k,t in enumerate((.20,.47,.78)):
                render('mot'+str(i*3+k),a.name,round(t*a.frame_range[1]),[-18,16,46][k],[8,5,19][k],206,216,None)
        subprocess.run(['python3','proof.py','mot','9','7'],check=True)
        subprocess.run(['python3','audit.py'],check=True)

