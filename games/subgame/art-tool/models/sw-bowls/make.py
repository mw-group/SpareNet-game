"""Run node blender.mjs make.py for all three deliverables.
Optional stages after the script name:
fit / paint / scan / check / glb / render / sheet / verify / inbetweens.
The PNGs in this folder are the source paintings. Intermediate geometry,
atlas and Cycles passes live under tmp. The sheet uses local Python and Pillow.
"""
import sys,os,subprocess
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
from sculpt import *
stage=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stage=stage[0] if stage else 'all'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
def fit(s):
    me=bpy.data.meshes.new(s.name)
    me.from_pydata(np.asarray(s.V)*.001,[],s.F)
    ob=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(ob)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bm=bmesh.new();bm.from_mesh(me)
    for f in bm.faces:f.material_index=f.index
    for e in bm.edges:e.seam=tuple(sorted(v.index for v in e.verts)) in s.seams
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print(s.name,'nonmanifold',sum(not e.is_manifold for e in bm.edges))
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
    bm.to_mesh(me);bm.free()
    me.uv_layers.new();return ob
def collisions(V,F,names,title,details=18):
    tree=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(F[i]).isdisjoint(F[j])]
    print(title,len(hits),Counter(tuple(sorted([names[i],names[j]])) for i,j in hits).most_common(15))
    for i,j in hits[:details]:print(i,j,names[i],names[j],V[F[[i,j]]].mean(axis=1).round(1).tolist())
    return hits
def unwrap(skins):
    obs=[fit(s) for s in skins]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    for ob,s in zip(obs,skins):
        bm=bmesh.from_edit_mesh(ob.data);uv=bm.loops.layers.uv.active
        for f in bm.faces:
            name=s.paint[f.material_index][0]
            scale=2.7 if name=='face' else 1.75 if name[:4] in ('palm','digi','thum','knot','ear') else .62 if name in ('stone','wood') else 1.18 if name=='bowl' else .8 if name[:4] in ('pant','stra') else 1.
            for l in f.loops:l[uv].uv*=scale
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.005,shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    D={}
    for ob,s in zip(obs,skins):
        me=ob.data;me.update()
        F=np.array([f.vertices[:] for f in me.polygons])
        N=np.array([p.normal[:] for p in me.vertices])
        tag=np.array([s.paint[f.material_index][0] for f in me.polygons])
        st=np.array([[s.paint[f.material_index][1][j] for j in f.vertices] for f in me.polygons])
        uv=np.array([u.uv[:] for u in me.uv_layers[0].data]).reshape(-1,3,2)
        V=np.array(s.V)
        # The cloth patch is authored around its local pivot and attached in motion.py.
        collisions(V,F[tag!="corner"],tag[tag!="corner"],s.name)
        xyz=np.c_[uv.reshape(-1,2)*1024,np.zeros(3*len(uv))]
        tree=BVHTree.FromPolygons(xyz.tolist(),np.arange(3*len(uv)).reshape(-1,3).tolist(),all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(F[i]).isdisjoint(F[j])]
        area=np.linalg.det(uv[:,1:]-uv[:,:1])*.5
        print(s.name,'uv',abs(area).sum(),'flips',Counter(tag[area<0]),'overlap',len(hits),Counter(tag[i] for i,j in hits))
        D[s.name]=(F,tag,st,uv,N)
        np.savez('tmp/'+s.name+'.npz',F=F,tag=tag,st=st,uv=uv,N=N)
        bpy.data.objects.remove(ob,do_unlink=True)
    return D
def data(skins):
    return {s.name:tuple(np.load('tmp/'+s.name+'.npz')[k] for k in ('F','tag','st','uv','N')) for s in skins}
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
skins=build()
D=unwrap(skins) if stage in ('all','fit') else data(skins)
if stage in ('paint','all'):
    import paint
    paint.bake(skins,D)
if stage not in ('fit','paint'):
    import tailor
    # Drive the accepted performance from its original contact surfaces.
    # Reduce only after computing the wipe and baking the full UV atlas.
    tailor.touch(skins,D)
    from reduce_mesh import reduce
    reduce(skins,D)
if stage in ('check','render','all','scan','glb'):
    import motion
    motion.publish(skins,D,stage)

if stage=='contact':
    import checkup
    checkup.audit(skins,D)
if stage in ('verify','all','render'):
    from margin import measure
    from verify import validate,between_samples
    assert measure(D)>=8
    if stage=='all':between_samples(skins,D)
    else:validate(skins,D)
if stage in ('all','render','sheet'):
    body,table=(len(D[key][0]) for key in ('body','table'))
    subprocess.run(['python3','sheet.py',str(body+table)],check=True)
    from pathlib import Path
    template=Path('notes-source.md').read_text()
    Path('out/notes.md').write_text(template.format(body=body,table=table,total=body+table))
if stage in ('inbetweens','glb'):
    import verify
    verify.between_samples(skins,D)
