"""Build Pepper in Blender 5.1 with node blender.mjs make.py.

The default run rebuilds, tests the skin, exports and reads the GLB back,
renders the delivery sheet and checks the downsampled look. Optional preview
flags after -- include quick, check, fast, detail, half, review, export, sheet.
"""
import bpy,bmesh,os,sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path[:0]=[ROOT,ROOT+'/refs']
import sculpt as S,finishing,rig,checks,bake
for sub in ("out","tmp"):os.makedirs(sub,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args:args=['check','export','sheet','detail','half']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/m2-goat.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
for o in list(sc.objects):
    if o.type=='MESH':
        mesh=o.data;bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
print(arm.name,[(a.name,list(a.frame_range)) for a in bpy.data.actions])
rig.action(arm,None,1)
bm=bmesh.new()
used=sorted(set(v for f in S.faces for v in f))
ids={i:bm.verts.new(Vector(S.P(i))*.001) for i in used}
rev={v:i for i,v in ids.items()}
tags=list(dict.fromkeys(S.tags))
lay=bm.faces.layers.int.new('cloth')
for f,t in zip(S.faces,S.tags):
    p=bm.faces.new([ids[i] for i in f]);p[lay]=tags.index(t)
    p.smooth=True
for e in bm.edges:
    ij=tuple(sorted(rev[v] for v in e.verts))
    if ij in S.seams:e.seam=True
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
bm.normal_update();bm.faces.ensure_lookup_table();bm.faces.index_update();bm.verts.index_update()
def fair_triangles():
    # Keep even the shortest triangle altitudes above a centimetre.
    # Move each vertex only a fraction of the distance to the constraint.
    v=np.array(S.verts)
    init=v.copy()
    t=np.array([[rev[u] for u in f.verts] for f in bm.faces])
    tri=np.vstack([np.roll(t,k,axis=1) for k in range(3)])
    for k in range(90):
        p,q,r=v[tri].transpose(1,0,2)
        e=r-q
        b=np.sum((p-q)*e,axis=1)/np.sum(e*e,axis=1)
        h=p-q-b[:,None]*e
        length=np.linalg.norm(h,axis=1)
        take=length<10.26
        if length.min()>10.24:break
        b=b[take,None]
        shift=.43*(10.26-length[take,None])*h[take]/length[take,None]
        shift/=1+b*b+(1-b)**2
        i,j,l=tri[take].T
        np.add.at(v,i,shift)
        np.add.at(v,j,shift*(b-1))
        np.add.at(v,l,-shift*b)
    print('Fairing min altitude',length.min(),'max movement',np.linalg.norm(v-init,axis=1).max())
    for i,vert in ids.items():
        S.verts[i][:]=v[i]
        vert.co=Vector(v[i])*.001
    bm.normal_update()
fair_triangles()
print('mesh',len(bm.verts),len(bm.faces),bm.calc_volume(signed=True))
assert len(bm.faces)<=2200
mesh=bpy.data.meshes.new('goat')
original=[rev[v] for v in bm.verts]
def tag(f):return tags[f[lay]]
def identify(f):return tag(f),[rev[v] for v in f.verts]
def analysis():
    tree=BVHTree.FromBMesh(bm)
    bad=[(bm.faces[i],bm.faces[j]) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    print('overlaps',len(bad),Counter((tag(a),tag(b)) for a,b in bad))
    for pair in bad[:30]:print(*[identify(f) for f in pair])
    assert not bad
    print('folds',[(tuple(rev[v] for v in e.verts),round(e.calc_face_angle(),2),tag(e.link_faces[0])) for e in bm.edges if e.calc_face_angle()>2.15][:45])
    print('tiny',[(identify(f),round(f.calc_area()*1e6)) for f in bm.faces if f.calc_area()<.00004][:15])
analysis()
bm.to_mesh(mesh)
obj=bpy.data.objects.new('goat',mesh);sc.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj;obj.select_set(True);arm.select_set(False)
import skin;skin.solve(obj,original,tags)
for b in arm.data.bones:obj.vertex_groups.new(name=b.name)
for j,i in enumerate(original):
    for bone,w in S.weights[i].items():
        if w>0:obj.vertex_groups[bone].add([j],w,'REPLACE')
rig.bind(obj,arm)
def unwrap():
    mesh.uv_layers.new(name='Paint')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.003)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=mesh.uv_layers.active.data
    # density by chart
    import packing
    _,_,charts=packing.sets(obj)
    for j,parts in charts.items():
        for ix in parts:
            k=Counter(tags[mesh.attributes['cloth'].data[p//3].value] for p in ix).most_common(1)[0][0]
            fac={'face':1.92,'crest':1.45,'bell':1.55,'earR':1.24,'earL':1.24,'sole':.55,'beard':1.32,'hornL':1.14,'hornR':1.14}.get(k,.87 if 'hind' in k or 'fore' in k else 1)
            for p in ix:uv[int(p)].uv*=fac
    # Use the selected face density. With -- search, retest density choices.
    source=np.array([l.uv[:] for l in uv])
    face=np.array([tags[mesh.attributes['cloth'].data[p//3].value]=='face' for p in range(len(uv))])
    head=face[::3]
    best_score=0
    for fac in ([1,.948,1.045,1.083,.982] if 'search' in args else [1.045]):
        layout=source.copy()
        layout[face]*=fac
        mesh.uv_layers.active.data.foreach_set('uv',layout.astype('f').ravel())
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0044,shape_method='AABB' if 'fast' in args else 'CONCAVE')
        bpy.ops.object.mode_set(mode='OBJECT')
        result=np.array([l.uv[:] for l in mesh.uv_layers.active.data])
        a,b,c=result.reshape(-1,3,2).transpose(1,0,2)
        area=np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])*.5
        print('UV candidate',fac,area.sum(),area[head].sum())
        score=area.sum()+.16*area[head].sum()
        if score>best_score:best_score=score;best=result
    mesh.uv_layers.active.data.foreach_set('uv',best.astype('f').ravel())
    mesh.update()
    checks.check(obj,tags);checks.charts(obj,tags)
def savepic(p,path):
    h,w=p.shape[:2]
    im=bpy.data.images.new('Proof',w,h,alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(np.clip(p,0,1),dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def motion():
    deps=bpy.context.evaluated_depsgraph_get()
    for a in bpy.data.actions:
        hits=Counter();pairs=Counter()
        for i in range(1,round(a.frame_range[1])+1):
            rig.action(arm,a.name,i)
            ev=obj.evaluated_get(deps)
            pts=[v.co for v in ev.data.vertices]
            tree=BVHTree.FromPolygons(pts,[p.vertices[:] for p in mesh.polygons],all_triangles=True)
            for j,k in tree.overlap(tree):
                if j<k and not set(mesh.polygons[j].vertices)&set(mesh.polygons[k].vertices):
                    hits[(tag(bm.faces[j]),tag(bm.faces[k]))]+=1
                    pairs[j,k]+=1
        print(a.name,'hits',sum(hits.values()),hits.most_common(12))
        if pairs:
            print([(identify(bm.faces[j]),identify(bm.faces[k]),n) for (j,k),n in pairs.most_common(4)])
        assert not pairs,a.name
    rig.action(arm,None,1)
if 'check' in args:
    checks.motion_quality(obj,arm);motion()
if 'quick' not in args:
    unwrap()
    import colour,display
    colour.paint(obj,original,tags)
    if 'export' in args:
        import delivery,verify
        delivery.export(obj,arm)
        obj,arm=delivery.reload()
        sc=bpy.context.scene
        verify.check()
        verify.document()
    display.views(obj,arm,savepic)
    if 'review' in args:display.review(obj,arm,savepic)
    if 'detail' in args:
        tex=next(n for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        saved=tex.image
        if 'half' in args:
            tex.image=saved.copy()
            tex.image.scale(512,512)
        display.detail(obj,arm,savepic)
        tex.image=saved
    if 'sheet' in args:
        import page
        page.sheet(obj,arm,savepic)
