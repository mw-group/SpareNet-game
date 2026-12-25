"""Build and verify Mirre. Run with node blender.mjs make.py.
The two original image studies supply the painted swatches. The control
cages, UV charts, skin, atlas, GLB, checks and unlit sheet are regenerated.
"""
import bpy,numpy as np,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from inspectglb import read
from preserve import clips,stream
from rig import action
def loadref(path='refs/m3-mirre.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    action(arm,None,1)
    return arm,bpy.data.objects['body']
def inspect():
    arm,old=loadref()
    for b in arm.data.bones:print(b.name,np.round(np.array(b.head_local)*1000,2),np.round(np.array(b.tail_local)*1000,2))
    g,r=read('refs/m3-mirre.glb')
    print(clips(g))
    for i,v in enumerate(old.vertex_groups):
        pts=np.array([vtx.co[:] for vtx in old.data.vertices if any(g.group==i and g.weight>.5 for g in vtx.groups)])
        if len(pts):print(v.name,len(pts),np.round(pts.mean(0)*1000),np.round(pts.min(0)*1000),np.round(pts.max(0)*1000))
    print('basket',[(old.vertex_groups[g.group].name,g.weight) for g in max(old.data.vertices,key=lambda v:v.co.y).groups])
    for a in bpy.data.actions:
        print(a.name,a.frame_range[:])
        for f in range(1,round(a.frame_range[1])+1,5):
            action(arm,a.name,f)
            print(f,*[np.round(np.array(arm.pose.bones[k].head)*1000) for k in ('head','handL','handR','foreR')])
import form as m
import bmesh
from mathutils.bvhtree import BVHTree
from collections import Counter
import rig,checks
def build():
    arm,old=loadref()
    oldmesh=old.data
    bpy.data.objects.remove(old,do_unlink=True)
    bpy.data.meshes.remove(oldmesh)
    m.dress()
    m.head()
    m.pack()
    m.finish_sculpt()
    verts,faces,weight=m.finish()
    me=bpy.data.meshes.new('body');me.from_pydata(verts,[],faces.tolist());me.update()
    obj=bpy.data.objects.new('body',me);bpy.context.scene.collection.objects.link(obj)
    lay=me.attributes.new('cloth','INT','FACE')
    lay.data.foreach_set('value',np.array([list(m.tiles).index(k) for k in m.tags],dtype='i'))
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    bm.to_mesh(me);bm.free();me.update()
    for p in me.polygons:p.use_smooth=True
    for b in arm.data.bones:obj.vertex_groups.new(name=b.name)
    for i,d in enumerate(weight):
        for name,w in d.items():obj.vertex_groups[name].add([i],w,'REPLACE')
    rig.bind(obj,arm);bpy.context.view_layer.update()
    return obj,arm,faces
def run():
    for name in ('tmp','out'):os.makedirs(name,exist_ok=True)
    if 'inspect' in sys.argv:return inspect()
    obj,arm,faces=build()
    motion_test(obj,arm)
    if "quick" in sys.argv:return
    import atlas,view
    uv=atlas.unwrap(obj,faces)
    checks.check(obj,m.tiles);checks.charts(obj,m.tiles)
    import packing
    co,extra,charts=packing.sets(obj)
    assert len(extra)==0
    bb=[(co[group].min(0),co[group].max(0)) for chart in charts.values() for group in chart]
    margin=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for i,(a,b) in enumerate(bb) for c,d in bb[:i])
    print('Minimum separation of UV bounds',margin)
    assert margin>=8
    atlas.paint(obj,faces,uv,2)
    import deliver
    deliver.save_mesh(obj,arm)
    view.proof(obj,arm)
    arm,obj=loadref(deliver.OUT)
    view.smaller(obj,arm)
    arm,obj=loadref(deliver.OUT)
    assert len(arm.data.bones)==18 and len(obj.data.polygons)==len(faces)
    assert obj.name==obj.data.name==obj.data.materials[0].name=='body'
    assert max(len(v.groups) for v in obj.data.vertices)<=4
    assert len(obj.data.color_attributes)==0 and not obj.data.shape_keys
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    g,_=read('refs/m3-mirre.glb')
    assert {a.name for a in bpy.data.actions}==set(clips(g))
    for a in bpy.data.actions:
        assert np.allclose(clips(g)[a.name],np.array(a.frame_range)/24)
    view.page(obj,arm,"proof" in sys.argv)
    if "proof" not in sys.argv:deliver.write_notes(len(bb),margin)
def motion_test(o,arm):
    deps=bpy.context.evaluated_depsgraph_get()
    f=[set(p.vertices) for p in o.data.polygons]
    edges=np.array([e.vertices[:] for e in o.data.edges])
    pos=np.array([v.co[:] for v in o.data.vertices])
    length=np.linalg.norm(pos[edges[:,0]]-pos[edges[:,1]],axis=1)
    small=edges[length<.00995]
    print('short edges',len(small),'min',length.min()*1000)
    assert not len(small)
    arch=[i for i,k in enumerate(m.tags) if k.startswith('arch')]
    body=[p.index for p in o.data.polygons if p.index<arch[0] and m.tags[p.index]=='linen']
    for a,end in [(None,1),('idle',97),('talk',67),('wave',31)]:
        totals=Counter();hi=1;lo=1;gap=0
        for n in range(1,end+1):
            action(arm,a,n)
            eo=o.evaluated_get(deps)
            tree=BVHTree.FromObject(o,deps)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not f[i]&f[j]]
            totals.update(tuple(sorted((m.tags[i],m.tags[j]))) for i,j in pairs)
            p=np.empty(len(pos)*3,'f');eo.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)
            scale=np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)/length
            hi=max(hi,scale.max());lo=min(lo,scale.min())
            tree=BVHTree.FromPolygons(p,[list(f[i]) for i in body],all_triangles=True)
            for side in ['arch1','arch-1']:
                best=min(tree.find_nearest(p[i])[3] for j in arch if m.tags[j]==side for i in f[j])
                gap=max(gap,best)
        assert not totals and lo>.45 and hi<2 and gap<.001
        print('Tested',a,end,'frames intersections',totals,'length range',round(float(lo),3),round(float(hi),3),'max strap distance mm',round(gap*1000,3))
    action(arm,None,1)
if __name__=='__main__':run()
