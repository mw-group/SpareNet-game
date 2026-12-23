import bpy,bmesh,numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def check(obj,boxes):
    me=obj.data
    bm=bmesh.new();bm.from_mesh(me)
    lay=bm.faces.layers.int['cloth']
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    def tag(f):return list(boxes)[f[lay]]
    near=Counter();tight=[];nn=[]
    for v in bm.verts:
        for p,n,i,d in tree.find_nearest_range(v.co,.00401):
            f=bm.faces[i]
            if v in f.verts:continue
            cosine=n.dot(v.normal)
            a,b=tag(v.link_faces[0]),tag(f)
            if cosine>.65:
                if any(vert in f.verts for e in v.link_edges for vert in e.verts):continue
                near[tuple(sorted((a,b)))]+=1
                tight.append((d,cosine,v.index,i,a,b))
    print('4mm clearance',near,sorted(tight)[:8])
    tiny=[]
    for i,f in enumerate(bm.faces):
        if f.calc_area()<.000015:tiny.append(tag(f))
    visited=set();ss=[]
    for v in bm.verts:
        if v in visited:continue
        chunk=[v];visited.add(v)
        for x in chunk:
            for e in x.link_edges:
                k=e.other_vert(x)
                if k not in visited:visited.add(k);chunk.append(k)
        ss.append(len(chunk))
    print('shells',ss,'narrow tris',Counter(tiny))
    # chart boundary and UV overlap tests
    uv=bm.loops.layers.uv.active
    points=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
    ids=[tuple(range(3*i,3*i+3)) for i in range(len(bm.faces))]
    t=BVHTree.FromPolygons(points,ids,all_triangles=True)
    def poly(f):return {l.vert.index for l in f.loops}
    hits=Counter()
    for i,j in t.overlap(t):
        if i>=j:continue
        f,g=bm.faces[i],bm.faces[j]
        if not poly(f)&poly(g):hits[tag(f),tag(g)]+=1
    print('uv nonadjacent overlaps',hits)
    bm.free()
def motion_quality(obj,arm):
    import rig
    rig.action(arm,None,1)
    m=obj.data
    edges=np.array([e.vertices[:] for e in m.edges])
    v=np.array([v.co[:] for v in m.vertices])
    sizes=np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)
    d=bpy.context.evaluated_depsgraph_get()
    n=0;worst=[]
    for a in bpy.data.actions:
        peak=0;low=1
        for i in range(1,round(a.frame_range[1])+1):
            rig.action(arm,a.name,i)
            n+=1
            eo=obj.evaluated_get(d)
            pts=np.empty(len(v)*3,'f')
            eo.data.vertices.foreach_get('co',pts)
            p=pts.reshape(-1,3)
            assert np.isfinite(p).all()
            ratio=np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1)/sizes
            if ratio.max()>peak:
                peak=ratio.max();k=ratio.argmax()
                position=v[edges[k]].mean(0)
            low=min(low,ratio.min())
        worst.append((round(float(peak),2),a.name,position.round(3).tolist(),round(float(low),2)))
    print('animation frames',n,'stretch',sorted(worst,reverse=True)[:7])
    rig.action(arm,None,1)

def prop_clearance(obj,arm,prop,boxes):
    import rig
    deps=bpy.context.evaluated_depsgraph_get()
    tags=list(boxes)
    labels=[tags[t.value] for t in obj.data.attributes['cloth'].data]
    for a in bpy.data.actions:
        hit=Counter()
        for i in range(1,round(a.frame_range[1])+1,2):
            rig.action(arm,a.name,i)
            tree=BVHTree.FromObject(obj,deps)
            tree2=BVHTree.FromObject(prop,deps)
            contact=set(labels[j] for j,k in tree.overlap(tree2))
            for key in contact-{'armL','thumbL'}:hit[key]+=1
        if hit:print('blade',a.name,hit)
    rig.action(arm,None,1)

def swordpath(arm,prop):
    import rig
    for a in ('glide','charge','climb','swim','whirl'):
        for i in ([1,23] if a in ('glide','charge') else [1,7,13,19,25]):
            rig.action(arm,a,i)
            h=arm.pose.bones['head'];t=arm.pose.bones['handL']
            mat=h.bone.matrix_local@h.matrix.inverted()@t.matrix@t.bone.matrix_local.inverted()
            pts=[mat@Vector((-.43443,y,.64734)) for y in [-.145,-1.24]]
            p0,p1=np.array(pts)
            dist=np.linalg.norm(p1-p0)
            v=(p1-p0)/dist
            param=np.dot(np.array([0,0,1.5])-p0,v)
            print('path',a,i,'start, end',np.round(p0,3),np.round(p1,3),'near',np.round(p0+v*param,3))
    rig.action(arm,None,1)

def charts(o,boxes):
    import bmesh
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    lay=bm.faces.layers.int['cloth']
    uv=bm.loops.layers.uv.active
    def tag(f):return list(boxes)[f[lay]]
    def tex(l):return tuple(round(x*1024,3) for x in l[uv].uv)
    seen=set()
    sizes={}
    for f in bm.faces:
        if f in seen:continue
        seen.add(f)
        visit=[f]
        for p in visit:
            for l in p.loops:
                q=l.link_loop_radial_next
                if q.face in seen:continue
                if tex(l)==tex(q.link_loop_next) and tex(q)==tex(l.link_loop_next):
                    seen.add(q.face)
                    visit.append(q.face)
        sizes.setdefault(tag(f),[]).append(len(visit))
    print('uv charts',sum(map(len,sizes.values())),{k:v for k,v in sizes.items() if len(v)>1})
    bm.free()

def anchor_test(o,arm,boxes):
    import rig
    tag=list(boxes)
    polys=[list(p.vertices) for p,t in zip(o.data.polygons,o.data.attributes['cloth'].data) if tag[t.value]=='coat']
    loop={i for p,t in zip(o.data.polygons,o.data.attributes['cloth'].data) if tag[t.value]=='loop' for i in p.vertices}
    deps=bpy.context.evaluated_depsgraph_get()
    for name,i in [(None,1),('idle',4),('run',5),('cut2',6),('glide',1),('climb',13)]:
        rig.action(arm,name,i)
        pts=[v.co.copy() for v in o.evaluated_get(deps).data.vertices]
        tree=BVHTree.FromPolygons(pts,polys,all_triangles=True)
        closest=[tree.find_nearest(pts[j])[-1] for j in loop]
        print('anchor',name,np.round(np.sort(closest)[:6]*1000,1))
    rig.action(arm,None,1)

def roundtrip():
    import os,rig
    from inspectglb import read
    from preserve import clips,region,stream
    g,r=read('refs/hero.glb')
    ranges=clips(g)
    print('Reference action lengths in seconds', {name:round(end-start,6) for name,(start,end) in ranges.items()})
    maps=[]
    for file in ('out/courier.glb','out/courier-far.glb'):
        gltf,data=read(file)
        assert ranges==clips(gltf)
        assert 'cameras' not in gltf and 'extensionsRequired' not in gltf
        assert gltf['nodes']==g['nodes'] and gltf['skins']==g['skins']
        assert gltf['meshes'][1]==g['meshes'][1] and gltf['materials'][1]==g['materials'][1]
        for idx in range(6,13):assert np.array_equal(stream(gltf,data,idx),stream(g,r,idx))
        png=data[region(gltf,gltf['images'][0]['bufferView'])]
        maps.append(png)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        sc.render.fps=24
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
        o=bpy.data.objects['body']
        arm=bpy.data.objects['hero']
        assert len(arm.data.bones)==21 and len(o.data.color_attributes)==0
        assert len(o.data.uv_layers)==1 and not o.data.shape_keys
        assert len(o.data.polygons) in (5806,810)
        im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(im.size)==(1024,1024)
        assert max(len(v.groups) for v in o.data.vertices)<=4
        assert all(abs(sum(g.weight for g in v.groups)-1)<.00002 for v in o.data.vertices)
        assert o.parent==arm
        assert {a.name for a in bpy.data.actions}==set(ranges)
        for a in bpy.data.actions:
            t0,t1=ranges[a.name]
            assert np.allclose([t0,t1],np.array(a.frame_range)/24)
            rig.action(arm,a.name,int((a.frame_range[0]+a.frame_range[1])/2))
            obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            assert np.isfinite(np.array(obj.bound_box)).all()
        print('Reimported',file,len(o.data.polygons),'triangles on body,',len(bpy.data.actions),'action ranges matched.')
    assert maps[0]==maps[1]
    print('Same embedded PNG, inverse binds and unchanged opener streams verified.')
