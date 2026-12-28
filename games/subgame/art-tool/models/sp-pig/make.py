"""Apricot. Run node blender.mjs make.py in this folder.
Pass -- solve to regenerate the skin fitting from the rig, without skin.npz.
Pass -- preview all or -- preview screen for additional small model reviews.
"""
import os,sys,bpy,math,numpy as np, json,struct
from mathutils import Vector, Matrix
from math import sin,cos,pi,sqrt,atan2
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('RUN',os.getcwd(),args)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/sp-moves.glb"),bone_heuristic='BLENDER')
rig=next(o for o in scene.objects if o.type=='ARMATURE')
def pose(name=None,f=0):
    rig.animation_data.action=None
    for b in rig.pose.bones: b.matrix_basis=Matrix.Identity(4)
    if name:
        rig.animation_data.action=next(a for a in bpy.data.actions if a.name.split('_')[0]==name)
        rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    scene.frame_set(f)
    bpy.context.view_layer.update()
for o in list(scene.objects):
    if o!=rig:bpy.data.objects.remove(o,do_unlink=True)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
for track in rig.animation_data.nla_tracks:track.mute=True
pose()
def run(fn): exec(compile(open(fn).read(),fn,'exec'),globals())
for folder in ['out','tmp']:os.makedirs(folder,exist_ok=True)
run('sculpt.py')
import bmesh
from collections import Counter
used=sorted(set(i for f in F for i in f))
mapping={v:i for i,v in enumerate(used)}
P=np.array([P[i] for i in used]);W=[W[i] for i in used];F=[tuple(mapping[i] for i in f) for f in F]
solve='solve' in args or not os.path.exists('skin.npz')
if solve:
    # Surface fitting starts on a temporary consistently wound mesh.
    from mathutils.bvhtree import BVHTree
    m0=bpy.data.meshes.new('proxy')
    m0.from_pydata(P*.001,[],F);m0.update()
    bm=bmesh.new();bm.from_mesh(m0)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(m0);bm.free();m0.calc_loop_triangles()
    tri=np.array([tuple(t.vertices) for t in m0.loop_triangles])
    run('contact.py');run('fit.py');run('refine.py')
    P,W=fit(P,W,F,tags)
    P,W=refine(P,W)
else:
    # This source stores the approved handoff from the motion fitting stage,
    # only skin weights and sculpt offsets, before and after choosing diagonals.
    skin=np.load('skin.npz')
    P+=skin['rest']
    W=[wt(dict(zip(skin['names'].tolist(),row))) for row in skin['weights']]
mesh=bpy.data.meshes.new('whole')
mesh.from_pydata(P*.001,[],F);mesh.update()
bm=bmesh.new();bm.from_mesh(mesh)
print('nonmanifold', Counter(len(e.link_faces) for e in bm.edges if not e.is_manifold))
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
print('vol',bm.calc_volume(signed=True))
from mathutils.bvhtree import BVHTree
bvh=BVHTree.FromBMesh(bm)
def clash(tree,F,tags):
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
    print(len(pairs),'overlaps',Counter((tags[a],tags[b]) for a,b in pairs))
    return pairs
bm.normal_update()
N=np.array([tuple(v.normal) for v in bm.verts])
for f in bm.faces:
    i=f.index
    uvmap=dict(zip(F[i],UV[i]))
    F[i]=[v.index for v in f.verts]
    UV[i]=[uvmap[v] for v in F[i]]
bm.to_mesh(mesh);bm.free()
mesh.update()
mesh.calc_loop_triangles()
tri=np.array([tuple(t.vertices) for t in mesh.loop_triangles])
tri_face=np.array([t.polygon_index for t in mesh.loop_triangles])
TAGS=np.array([tags[i] for i in tri_face])
# Use the identical triangles for contact testing, baking, reviews and export.
UV=[[dict(zip(F[f],UV[f]))[v] for v in tv] for tv,f in zip(tri,tri_face)]
F=tri.tolist();tags=TAGS.tolist()
if solve:
    run("contact.py")
    P,W=refine(P,W,finish=True)
    tip_ids={s:[mapping[v] for v in vs] for s,vs in tip_ids.items()}
    run("details.py")
    P,W=refine(P,W,finish=True,trim=True)
else:
    P+=skin['adjust']
mesh=bpy.data.meshes.new('final')
mesh.from_pydata(P*.001,[],F);mesh.update();mesh.calc_loop_triangles()
tri_face=np.arange(len(tri))
bvh=BVHTree.FromPolygons((P*.001).tolist(),F,all_triangles=True)
clash(bvh,F,tags)
run('restcheck.py')
teamtags=['pom','scarf','tab']
rects={'face':(6,6,1012,353),'coat':(6,369,595,212),'ear.L':(611,369,198,212),'ear.R':(819,369,199,212),
       'hat':(6,591,448,111),'scarf':(464,591,486,111),'keeper':(960,591,58,111),'snout':(821,712,197,163),
       'arm.L':(399,712,201,195),'arm.R':(610,712,201,195),'mouth':(821,885,197,65),
       'leg.L':(6,712,186,163),'leg.R':(202,712,187,163),'pom':(6,885,219,133),'tab':(235,885,120,133),
       'curl':(365,917,446,43),'thumb.L':(821,960,94,58),'thumb.R':(925,960,93,58)}
for i in range(6):rects['digit'+key(2.5-i)+str(i%3)]=(365+76*i,970,66,48)
def coords(t,uv):
    x,y,w,h=rects[t]
    if t=='curl':uv=uv[::-1]
    return ((x+uv[0]*w)/1024,(y+uv[1]*h)/1024)
uvlayer=mesh.uv_layers.new()
for p in mesh.polygons:
    for l,uv in zip(p.loop_indices,UV[p.index]):uvlayer.data[l].uv=coords(tags[p.index],uv)
def saveimg(name,pixels,fmt='PNG',quality=98):
    h,w=pixels.shape[:2]
    img=bpy.data.images.new('canvas',w,h,alpha=False,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    buf=np.ones((h,w,4),dtype=np.float32)
    buf[:,:,:3]=np.clip(pixels[:,:,:3],0,1)
    img.pixels.foreach_set(buf.ravel())
    img.file_format=fmt
    img.filepath_raw=os.path.abspath(name)
    scene.render.image_settings.quality=quality
    img.save(quality=quality)
    bpy.data.images.remove(img)
if 'reuse' not in args:run('bake.py')
tex=bpy.data.images.load(os.path.abspath('tmp/plush.jpg'))
export='preview' not in args
materials=[]
for name in ['apricot','team']:
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    mat=m.node_tree
    it=mat.nodes.new('ShaderNodeTexImage');it.image=tex
    mat.nodes.active=it
    pr=mat.nodes.get('Principled BSDF')
    mat.links.new(it.outputs[0],pr.inputs['Base Color'])
    materials.append(m)
mesh.materials.append(materials[0]);mesh.materials.append(materials[1])
for p in mesh.polygons:p.material_index=int(tags[p.index] in teamtags);p.use_smooth=True
if export: run('export.py')
if 'nosheet' not in args:run('render.py')
