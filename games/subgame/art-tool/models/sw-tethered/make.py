"""Build with node blender.mjs make.py. No previous exports are required.
Sources are the sculpt and rig controls, the fixed UV and occlusion layer
ground.npz, and the three paint references portrait, linen and floss.
Use -- study for the unlit turn, close-ups and pose tests without publishing.
"""
import os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from sculpt import *
from collections import Counter
start=time.time()
flip=np.diag([1.,-1.,1.])
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    files=bpy.context.preferences.filepaths
    if hasattr(files,'file_preview_type'):files.file_preview_type='NONE'
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=96
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    return sc

def mesh(m,name,bind):
    me=bpy.data.meshes.new(name)
    P=bind.skin(m)
    me.from_pydata(P@flip,[],m.F)
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    for n in bones:ob.vertex_groups.new(name=n)
    for j,w in enumerate(m.W):
        for n,r in w.items():ob.vertex_groups[n].add([j],r,'REPLACE')
    for label,count,values in [('source',len(m.P),np.arange(len(m.P))),('section',len(m.F),np.arange(len(m.F)))]:
        a=me.attributes.new(label,'INT','POINT' if label=='source' else 'FACE')
        a.data.foreach_set('value',values.astype('i'))
    bm=bmesh.new();bm.from_mesh(me)
    for e in bm.edges:e.seam=key(*[a.index for a in e.verts]) in m.seams
    bmesh.ops.delete(bm,geom=[a for a in bm.verts if not a.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    print(name,len(bm.verts),len(bm.faces),'boundary',sum(not e.is_manifold for e in bm.edges))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.update();me.uv_layers.new()
    m.ob=ob
    m.ids=np.array([q.value for q in me.attributes['source'].data])
    m.FT=np.array([p.vertices[:] for p in me.polygons])
    m.tagsT=np.array([m.tags[tuple(sorted(m.F[q.value]))] for q in me.attributes['section'].data])
    print('tags',Counter(m.tagsT))
    print('bounds',P.min(0),P.max(0))
    return ob

def check(m,f,label='bind',verbose=True):
    P=f.skin(m)[m.ids]
    faces=m.FT
    tri=BVHTree.FromPolygons(P.tolist(),faces.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tri.overlap(tri) if i<j and not set(faces[i])&set(faces[j])]
    print(label,len(hits),Counter(tuple(sorted([str(m.tagsT[i]),str(m.tagsT[j])])) for i,j in hits))
    if verbose:
        log=set()
        for i,j in hits:
            pair=tuple(sorted([str(m.tagsT[i]),str(m.tagsT[j])]))
            if pair in log:continue
            log.add(pair)
            print(pair,m.ids[faces[i]],m.ids[faces[j]],np.round(P[faces[i]].mean(0),3))
    assert not hits
    return tri

def unwrap(ms):
    from layout import uv_charts
    src=np.load('ground.npz')
    for m in ms:
        uv_charts(m,m.ob.name,src)
        tr=m.uv
        p=np.c_[tr.reshape(-1,2),np.zeros(tr.size//2)]
        area=np.cross(np.c_[tr[:,1]-tr[:,0],np.zeros(len(tr))],np.c_[tr[:,2]-tr[:,0],np.zeros(len(tr))])[:,2]/2
        tree=BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.FT[i])&set(m.FT[j])]
        print('atlas',np.abs(area).sum(),area.min(),len(hits),'overlaps',Counter((str(m.tagsT[i]),str(m.tagsT[j])) for i,j in hits),'reversed',Counter(str(t) for t in m.tagsT[area<0]))
        assert area.min()>0 and not hits

if __name__=='__main__':
    for folder in ("tmp","out"):os.makedirs(folder,exist_ok=True)
    sc=setup()
    bind=rest();ms=[body(),stone()]
    for name,m in zip(('body','stone'),ms):
        mesh(m,name,bind);check(m,bind)
    assert sum(len(m.FT) for m in ms)<=3200
    if 'test' not in sys.argv:
        from ink import paint
        unwrap(ms)
        paint(ms)
    from gallery import *
    studies(ms,sc,bind,'test' in sys.argv)
    portraits(ms,sc,bind)
    if "test" not in sys.argv:
        from publish import publish
        stress(ms,sc,bind)
        if "study" not in sys.argv:
            publish(ms,bind)
            from check import inspect
            inspect(ms,bind)
            from sheet import sheet
            sheet(ms,sc,bind)
            from verify import uv_distance
            uv_distance()
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.scene.render.fps=30
            bpy.ops.import_scene.gltf(filepath=os.path.abspath("out/sw-tethered.glb"))
            print("Blender reimport",[(a.name,a.frame_range[:]) for a in bpy.data.actions])
            print("meshes",[(p.name,len(p.data.polygons)) for p in bpy.context.scene.objects if p.type=='MESH' and p.find_armature()])
            print("bones",list(bpy.data.objects['sw-kite'].data.bones.keys()))
    print('elapsed' ,time.time()-start)
