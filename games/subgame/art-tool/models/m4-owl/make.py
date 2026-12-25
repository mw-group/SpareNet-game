"""Rebuild in the owl workspace with node blender.mjs make.py.
Inputs are the original reference rig and the saved painted turnaround.
The exported GLB is also the source of every view in the contact sheet.
"""
import os,sys,bpy,numpy as np
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from rig import action
def load(file='refs/m4-owl.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    arm=bpy.data.objects['m4-owl']
    action(arm,None,1)
    return bpy.data.objects['owl'],arm
import sculpture as S
def base():
    neck=S.build_head()
    shoulder,ankle,rump=S.trunk(neck)
    for s in [1,-1]:S.wing(s,shoulder[s])
    return ankle,rump
def stats(o):
    import bmesh
    from mathutils.bvhtree import BVHTree
    pts=np.array(S.P)
    print('bounds',pts.min(0),pts.max(0))
    bm=bmesh.new();bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    def tag(i):return S.tags[i]
    def contact(i,j):return not set(S.F[i]).intersection(S.F[j])
    cross=[(tag(i),tag(j),i,j) for i,j in tree.overlap(tree) if i<j and contact(i,j)]
    print('crossings',len(cross),cross[:15])
    for _,_,i,j in sorted(cross,key=lambda c:c[2]):
        if "L" not in tag(i):print(i,j,*(np.round(np.array(S.A[l])[:,:2],1).tolist() for l in (i,j)))
    assert not cross
    print('open edges',len([e for e in bm.edges if not e.is_manifold]))
    tight=[]
    for v in bm.verts:
        if not v.link_faces:continue
        for p,n,i,d in tree.find_nearest_range(v.co,.006):
            f=bm.faces[i]
            if v in f.verts:continue
            if v.normal.dot(n)>.65:
                if any(x in f.verts for e in v.link_edges for x in e.verts):continue
                tight.append((round(d,4),tag(v.link_faces[0].index),tag(i),v.index,i))
    print('too close',len(tight),sorted(tight)[:12])
    assert not tight
    for tag0 in dict.fromkeys(S.tags):
        sel=np.where(np.array(S.tags)==tag0)[0]
        arr=np.array(S.T)[sel]
        a,b,c=arr.transpose(1,0,2);d=b-a;e=c-a
        areas=d[:,0]*e[:,1]-e[:,0]*d[:,1]
        face=np.array([list(o.data.polygons[i].vertices) for i in sel])
        for k,(row,idx) in enumerate(zip(face,sel)):
            if S.F[idx][(S.F[idx].index(row[0])+1)%3]!=row[1]:areas[k]*=-1
        bad=areas*np.sign(np.median(areas))<=.001
        assert not bad.any(),('UV orientation',tag0,sel[bad])
    bm.free()
if __name__=='__main__':
    o,arm=load()
    old=o.data
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.meshes.remove(old)
    ankle,rump=base()
    S.tail(rump,ankle);S.feet(ankle)
    S.wreath();S.clean()
    import soften;soften.relax(arm)
    action(arm,None,1)
    o=S.make()
    stats(o)
    import paint,rig
    paint.save(paint.bake(o,3),'tmp/paint.jpg')
    paint.materials(o)
    rig.bind(o,arm)
    import inspectmesh;inspectmesh.maps(o);inspectmesh.motions(o,arm)
    import deliver
    deliver.export(o,arm)
    deliver.assemble()
    o,arm=load('out/m4-owl.glb')
    from studio import Studio
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(512,512) and len(o.data.uv_layers)==1
    assert not o.data.color_attributes and not o.data.shape_keys
    assert o.parent==arm and len(arm.data.bones)==11 and len(bpy.data.actions)==11
    assert len(o.data.polygons)==len(S.F) and max(len(v.groups) for v in o.data.vertices)<=4
    scene=Studio(o,arm)
    scene.studies()
    scene.distance()
    scene.q=2
    scene.sc.cycles.samples=10
    scene.page()
    deliver.verify('out/m4-owl.glb')
    deliver.notes(len(S.F))
