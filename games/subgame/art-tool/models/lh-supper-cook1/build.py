import bpy, bmesh
from mathutils.bvhtree import BVHTree
from sculpt import *
from collections import defaultdict
def clean():
    used=sorted({i for f in F for i in f})
    remap={i:j for j,i in enumerate(used)}
    for data in [V,A,W]:data[:]=[data[i] for i in used]
    F[:]=[[remap[i] for i in f] for f in F]
    ss={tuple(sorted((remap[i],remap[j]))) for i,j in seams if i in remap and j in remap}
    seams.clear();seams.update(ss)
def bmesh_model():
    bm=bmesh.new()
    verts=[bm.verts.new(v) for v in V]
    for f in F:bm.faces.new([verts[i] for i in f])
    bm.verts.index_update();bm.faces.index_update();bm.edges.index_update()
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    return bm
def check(bm,path='tmp/check'):
    def xyz(f):
        return [P[f.index],f.index,[np.rint(v.co[:]).astype(int).tolist() for v in f.verts]]
    bm.faces.ensure_lookup_table()
    bv=BVHTree.FromBMesh(bm)
    bad=[(i,j) for i,j in bv.overlap(bv) if i<j and not set(F[i])&set(F[j])]
    print('checks',len(bad),Counter((P[i],P[j]) for i,j in bad),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
    with open(path,'w') as file:
        for e in bm.edges:
            if not e.is_manifold:print('edge',np.round([v.co[:] for v in e.verts],1),file=file)
        for i,j in sorted(bad):
            print(xyz(bm.faces[i]),xyz(bm.faces[j]),file=file)
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle()>2.08:
                print('fold',round(degrees(e.calc_face_angle())),*[xyz(f) for f in e.link_faces],file=file)
        for e in bm.edges:
            if e.calc_length()<3:print('short',round(e.calc_length(),2),[P[f.index] for f in e.link_faces],np.round([v.co[:] for v in e.verts],1),file=file)
def sculpt():
    clean()
    bm=bmesh_model()
    count();check(bm)
    return bm
# sculpted cage finish and rig
def assemble(bm,old):
    tag=bm.faces.layers.int.new('region')
    labels=list(dict.fromkeys(P))
    groups={'chin':'scarf','skull':'band','roll':'band','cere':'bill','lip':'bill'}
    for f in bm.faces:f[tag]=labels.index(P[f.index])
    for e in bm.edges:
        e.seam=tuple(sorted(v.index for v in e.verts)) in seams or len(set(groups.get(P[f.index],P[f.index]) for f in e.link_faces))>1
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.faces.index_update()
    bm.normal_update()
    p=[labels[f[tag]] for f in bm.faces]
    F[:]=[[v.index for v in f.verts] for f in bm.faces]
    P[:]=p
    check(bm,'tmp/checktri')
    me=bpy.data.meshes.new('Penguin')
    bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=True
    names=[g.name for g in old.vertex_groups]
    old.data=me
    old.vertex_groups.clear()
    for n in names:old.vertex_groups.new(name=n)
    for i,w in enumerate(W):
        weights=sorted(((t,n) for n,t in w.items() if t>1e-5),reverse=True)[:4]
        for t,n in weights:old.vertex_groups[n].add([i],t/sum(q for q,_ in weights),'REPLACE')
    me.name='soft'
    bpy.ops.object.select_all(action='DESELECT')
    old.select_set(True)
    bpy.context.view_layer.objects.active=old
    return me
def unwrap(me):
    me.uv_layers.new(name='Paint')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    print(bpy.ops.uv.unwrap.get_rna_type().properties.keys())
    bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=15,margin=.001,margin_method='FRACTION',no_flip=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=me.uv_layers.active.data
    scale={'head':1.58,'body':1.32,'bill':1.42,'lip':1.42,'cere':1.42,'inside':1.2,'sole':.66,'tail':.88,'roll':1.08,'band':1.08,'skull':1.08,'leg':.94,'curl':1.28}
    for f,p in zip(me.polygons,P):
        for i in f.loop_indices:uv[i].uv*=scale.get(p,1.)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0055,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    coords=np.array([t.uv[:] for t in me.uv_layers.active.data]).reshape(-1,3,2)*1024
    np.savez('tmp/mesh.npz',v=V,a=A,f=F,p=P,uv=coords,n=[v.normal[:] for v in me.vertices])
    b,c=(coords[:,1]-coords[:,0]).T,(coords[:,2]-coords[:,0]).T
    areas=(b[0]*c[1]-b[1]*c[0])*.5
    print('UV',np.min(coords),np.max(coords),np.sum(abs(areas))/1024**2,Counter(np.array(P)[areas<0]),np.min(abs(areas)))
