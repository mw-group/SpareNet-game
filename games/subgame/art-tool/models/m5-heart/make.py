"""Build the Heart of the Unopened with node blender.mjs make.py.
Optional modes after make.py: geom motion, preview, sheet, distance.
The sheet and distance modes operate directly on an already exported file.
"""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy,numpy as np
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import model,atlas,rig
from inspectglb import read
from preserve import clips,stream,curves,region
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
sc.view_settings.view_transform='Standard'
def load(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.action(arm,None,1)
    objects=[o for o in sc.objects if o.type=='MESH' and o.parent==arm]
    for o in list(sc.objects):
        if o.type=='MESH' and o.parent!=arm:bpy.data.objects.remove(o,do_unlink=True)
    print('import',path,arm.name,[o.name for o in objects],[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    return arm,objects

def build(m):
    mesh=bpy.data.meshes.new(m.name)
    o=bpy.data.objects.new(m.name,mesh)
    sc.collection.objects.link(o)
    mesh.from_pydata([(x,-d,y+3.25) for x,y,d in m.p],[],[row[0] for row in m.f])
    uv=mesh.uv_layers.new(name='Paint')
    uv.data.foreach_set('uv',np.ascontiguousarray(np.array([row[2] for row in m.f])/[1024,-1024]+[0,1],dtype='f').ravel())
    for f in mesh.polygons:f.use_smooth=True
    for bone in arm.data.bones:o.vertex_groups.new(name=bone.name)
    for i,w in enumerate(m.w):
        for g,val in w.items():
            if val>.0001:o.vertex_groups[g].add([i],val,'REPLACE')
    rig.bind(o,arm)
    mesh.update()
    return o

def check(m,o):
    p=[v.co[:] for v in o.data.vertices];faces=[i[0] for i in m.f]
    tree=BVHTree.FromPolygons(p,faces,all_triangles=True)
    edges=[set() for v in p];labels=['']*len(p)
    for v,_,_,_,g in m.f:
        for i in v:edges[i].update(v);labels[i]=g
    hits=Counter();near=[];selfx=[]
    for i,j in tree.overlap(tree):
        if i<j and not set(faces[i]).intersection(faces[j]):
            a,b=m.f[i][-1],m.f[j][-1]
            hits[tuple(sorted([a,b]))]+=1
            if a==b:selfx.append((i,j))
    for i,v in enumerate(o.data.vertices):
        for loc,n,j,d in tree.find_nearest_range(v.co,.01201):
            if v.normal.dot(n)>.55 and not set(faces[j]).intersection(edges[i]):
                near.append((labels[i],m.f[j][-1],i,j,round(d,4)))
    print('contacts',m.name,hits,'self',selfx[:20],'tight',len(near),near[:20])
    if 'debug' in args:
        for i,j in selfx[:15]:
            print('overlap',m.f[i][-1],i,j,np.round(np.array(m.p)[list(faces[i])],3),np.round(np.array(m.p)[list(faces[j])],3))
    uv=np.concatenate([f[2] for f in m.f])
    uv=np.c_[uv,uv[:,0]*0]
    tr=BVHTree.FromPolygons(uv,np.arange(len(uv)).reshape(-1,3),all_triangles=True)
    uh=[(i,j,m.f[i][1]) for i,j in tr.overlap(tr) if i<j and not set(faces[i]).intersection(faces[j])]
    print('UV overlaps',len(uh),uh[:10])
    assert not hits and not near and not uh

def check_pairs(obs):
    def bvh(o):
        return BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons],all_triangles=True)
    body=obs[0];letter=bvh(body)
    for state in obs[1:]:
        wax=bvh(state)
        tight=[]
        for tree,obj in [(letter,state),(wax,body)]:
            for v in obj.data.vertices:
                for _,n,j,d in tree.find_nearest_range(v.co,.012):
                    if v.normal.dot(n)>.55:tight.append((obj.name,v.index,j,round(d,4)))
        print('12 mm check',state.name,len(tight),tight[:10])
        assert not tight

if 'floor' in args:
    arm,obs=load('refs/m5-heart.glb' if 'old' in args else 'out/m5-heart.glb')
    deps=bpy.context.evaluated_depsgraph_get()
    o=obs[0]
    for a in bpy.data.actions:
        lo=[]
        for frame in range(1,int(a.frame_range[1])+1):
            rig.action(arm,a.name,frame)
            p=np.empty(len(o.data.vertices)*3,'f')
            o.evaluated_get(deps).data.vertices.foreach_get('co',p)
            lo.append(p[2::3].min())
        print('minZ',a.name,round(float(min(lo)),3),1+np.argmin(lo),np.round(lo[::5],2))
elif 'sheet' in args or 'distance' in args:
    import display
    arm,obs=load('out/m5-heart.glb')
    if 'distance' in args:display.distances(arm,obs)
    else:display.page(arm,obs,'proof' in args)
else:
    import paint
    arm,old=load('refs/m5-heart.glb')
    for o in old:
        data=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.meshes.remove(data)
    for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
    source=paint.Pigments()
    models=model.sculpt(source)
    import tailoring;tailoring.tailor(models[0],"stats" in args)
    tailoring.fit_wax(models)
    boxes=atlas.pack(models)
    obs=[build(m) for m in models]
    for m,o in zip(models,obs):check(m,o)
    tailoring.gap(models)
    check_pairs(obs)
    if "motion" in args or not args:tailoring.motion(arm,obs,models)
    if "sweep" in args:tailoring.report(arm,obs[0],models[0])
    if 'geom' not in args:
        import display
        mat=paint.bake(models,obs,source,boxes)
        for o in obs:o.data.materials.append(mat)
        if 'preview' in args:display.preview(arm,obs)
        else:
            import deliver
            deliver.write(arm,obs,models)
            deliver.notes(models,boxes)
            # Render what the game receives, including JPEG compression and skinning.
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc=bpy.context.scene;sc.render.fps=30
            arm,obs=load('out/m5-heart.glb')
            assert len(arm.data.bones)==11 and len(obs)==5
            assert all(len(o.data.uv_layers)==1 and not o.data.color_attributes and not o.data.shape_keys for o in obs)
            assert all(max(len(v.groups) for v in o.data.vertices)<=4 for o in obs)
            display.page(arm,obs)
            deliver.verify()
