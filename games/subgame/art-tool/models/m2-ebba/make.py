import os,sys
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.dont_write_bytecode=True
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
sys.path[:0]=[base,base+'/refs']
import bpy, bmesh, numpy as np
import rig,checks
def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(name))
    arm=bpy.data.objects['m2-ebba']
    rig.action(arm,None,1)
    return arm,bpy.data.objects['body']
def study():
    arm,o=load('refs/m2-ebba.glb')
    for b in arm.data.bones:print(b.name,np.round(b.head_local[:],4),np.round(b.tail_local[:],4))
    for a in bpy.data.actions:
        print(a.name,a.frame_range)
        for frame in range(1,int(a.frame_range[1])+1,5):
            rig.action(arm,a.name,frame)
            print(frame, ' '.join(n+str(np.round(arm.pose.bones[n].head[:],3)) for n in ['foreL','handL','foreR','handR','head']))
if 'study' in sys.argv:study()
import model as m
from collections import Counter
from mathutils.bvhtree import BVHTree
def geo(arm,o):
    mesh=o.data
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
    m.sculpt()
    pts=sorted(set(i for f in m.F for i in f))
    idx={v:i for i,v in enumerate(pts)}
    v=np.array([m.V[i] for i in pts])
    faces=[[idx[i] for i in f] for f in m.F]
    # Even out very close loop edges, preserving the crest height.
    edges=np.unique(np.sort(np.array([(a,b) for f in faces for a,b in zip(f,f[1:]+f[:1])]),axis=1),axis=0)
    import polish;polish.soften(v,edges,m.labels,faces)
    for j in range(10):
        x,y=edges.T
        delta=v[y]-v[x];dist=np.linalg.norm(delta,axis=1)
        push=delta*(.49*np.maximum(0,10.16/dist-1))[:,None]
        np.add.at(v,x,-push)
        np.add.at(v,y,push)
    v[:,2]=np.minimum(1570,v[:,2])
    me=bpy.data.meshes.new('body')
    me.from_pydata(v/1000.,[],faces);me.update()
    me.attributes.new('cloth','INT','FACE')
    tags=list(dict.fromkeys(m.labels))
    m.tags=tags
    for i,k in enumerate(m.labels):me.attributes['cloth'].data[i].value=tags.index(k)
    uv=me.uv_layers.new(name='Gouache')
    for f,t in zip(me.polygons,m.T):
        for l,(x,y) in zip(f.loop_indices,t):
            uv.data[l].uv=x,y
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    print('Closed manifold, volume',bm.calc_volume(signed=True))
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new('body',me)
    bpy.context.collection.objects.link(o)
    for b in arm.data.bones:o.vertex_groups.new(name=b.name)
    for i,k in enumerate(pts):
        for n,w in m.W[k].items():
            if w>0:o.vertex_groups[n].add([i],w,'REPLACE')
    rig.bind(o,arm)
    me.update()
    return o
def probe(o,arm):
    me=o.data
    rig.action(arm,None,1)
    deps=bpy.context.evaluated_depsgraph_get()
    f=np.array([p.vertices[:] for p in me.polygons]);ts=np.array(m.tags)[[i.value for i in me.attributes['cloth'].data]]
    def collect():
        p=np.empty(len(me.vertices)*3,dtype='f')
        o.evaluated_get(deps).data.vertices.foreach_get('co',p)
        return p.reshape(-1,3)*1000
    v=collect()
    e=np.array([e.vertices[:] for e in me.edges])
    d=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
    print('short edges',sum(d<9.995),np.round(sorted(d)[:20],2))
    assert d.min()>=9.99
    orig=v
    rings=[{i} for i in range(len(v))]
    for i,j in e:
        rings[i].add(j)
        rings[j].add(i)
    triangles=[set(t) for t in f]
    near=Counter()
    def hits(v,detail=False):
        tree=BVHTree.FromPolygons(v,f,all_triangles=True)
        counts=Counter()
        # Check the facing direction across narrow gaps in every pose.
        a,b,c=v[f].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        area=np.linalg.norm(normals,axis=1)
        assert np.all(area>1e-3)
        normals/=area[:,None]
        avg=np.zeros_like(v)
        for col in f.T:np.add.at(avg,col,normals)
        avg/=np.maximum(np.linalg.norm(avg,axis=1)[:,None],1e-5)
        for i,p in enumerate(v):
            for _,n,j,dist in tree.find_nearest_range(p,4.):
                if rings[i].isdisjoint(triangles[j]) and n.dot(avg[i])>.65:
                    near[str(ts[j]),i,j]+=1
        for i,j in tree.overlap(tree):
            if i>=j or set(f[i])&set(f[j]):continue
            k=tuple(sorted([str(ts[i]),str(ts[j])]))
            counts[k]+=1
            if detail and counts[k]<=3:print('intersection',ts[i],ts[j],orig[f[i]].round().astype(int).tolist(),'MOVES',v[f[i]].round().astype(int).tolist(),v[f[j]].round().astype(int).tolist())
        return counts
    assert not hits(v,True)
    for a in bpy.data.actions:
        allc=Counter();worst=(1,);low=(1,)
        for i in range(1,round(a.frame_range[1])+1):
            rig.action(arm,a.name,i)
            p=collect()
            counts=hits(p,i==15)
            allc.update(counts)
            ratio=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)/d
            if ratio.max()>worst[0]:worst=ratio.max(),i,v[e[ratio.argmax()]].round(0).tolist()
            if ratio.min()<low[0]:low=ratio.min(),i,v[e[ratio.argmin()]].round(0).tolist()
        print(a.name,allc,'stretch',worst,low)
        assert not allc
    print('Same-facing gaps under 4 mm across motion',near.most_common(5))
    assert not near
    rig.action(arm,None,1)
if 'study' not in sys.argv:
    arm,old=load('refs/m2-ebba.glb')
    o=geo(arm,old)
    if 'probe' in sys.argv:
        probe(o,arm)
        checks.check(o,m.tags)
def savepic(a,path):
    h,w=a.shape[:2]
    im=bpy.data.images.new('Page',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(np.ascontiguousarray(a,'f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
if 'study' not in sys.argv and 'probe' not in sys.argv:
    import paint,studio
    paint.material(o)
    checks.check(o,m.tags)
    checks.charts(o,m.tags)
    probe(o,arm)
    import deliver
    if 'proof' in sys.argv:deliver.dest='tmp/review.glb'
    stats=deliver.export(o,arm)
    arm,o=load(deliver.dest)
    deliver.roundtrip(o,arm,stats[0])
    studio.page(o,arm,savepic,proof='proof' in sys.argv)
    studio.angles(o,arm,savepic)
    if 'proof' not in sys.argv:deliver.notes(*stats)
