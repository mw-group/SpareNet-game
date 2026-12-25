import bpy,numpy as np,bmesh
from mathutils.bvhtree import BVHTree
from collections import Counter
def clearance(c):
    m=c.obj.data;bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table()
    names=list(c.panel);att=bm.faces.layers.int['cloth']
    tree=BVHTree.FromBMesh(bm)
    def tag(f):return names[f[att]]
    cases=[]
    for v in bm.verts:
        for p,n,i,d in tree.find_nearest_range(v.co,.00605):
            f=bm.faces[i]
            if v in f.verts or n.dot(v.normal)<.58:continue
            if any(t in f.verts for e in v.link_edges for t in e.verts):continue
            cases.append((d,v.index,v.co,i,n.dot(v.normal),tag(v.link_faces[0]),tag(f)))
    for d,i,p,j,n,a,b in sorted(cases):print('gap',a,b,i,j,*np.round(np.array(p),3),round(n,2),round(1000*d,2))
    assert not cases
    print('bounds',np.min(c.pts,0),np.max(c.pts,0))
    bm.free()
def check_frames(c,d,arm):
    import rig
    deps=bpy.context.evaluated_depsgraph_get()
    tags=[list(c.panel)[t.value] for t in c.obj.data.attributes['cloth'].data]
    sub=[j for j,k in enumerate(tags) if k.startswith(('face','muzzle','arm','leg','eye','feel','thumb','hook','claw'))]
    polys=[c.obj.data.polygons[i].vertices[:] for i in sub]
    names=[tags[i] for i in sub]
    vsets=[set(t) for t in polys]
    for a in bpy.data.actions:
        inside=Counter()
        cover=Counter();low=0
        for i in range(1,round(a.frame_range[1])+1):
            rig.action(arm,a.name,i)
            ps=[v.co[:] for v in c.obj.evaluated_get(deps).data.vertices]
            low=min(low,min(v[2] for v in ps))
            T=BVHTree.FromPolygons(ps,polys,all_triangles=True)
            door=BVHTree.FromObject(d.obj,deps)
            for name in set(names[j] for j,k in T.overlap(door)):cover[name]+=1
            groups=set()
            for j,k in T.overlap(T):
                if j>=k or vsets[j]&vsets[k]:continue
                groups.add('/'.join(sorted([names[j],names[k]])))
            for g in groups:inside[g]+=1
        print(a.name,'low',round(low,3),'lid contact',cover,'folds',dict(inside))
        assert not cover
    rig.action(arm,None,1)

def spacing(cages):
    import packing
    charts=[]
    for c in cages:
        uv,extra,groups=packing.sets(c.obj)
        assert not extra
        for g in groups.values():
            for ix in g:charts.append((uv[ix].min(0),uv[ix].max(0)))
    gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for i,(a,b) in enumerate(charts) for c,d in charts[:i])
    print('charts',len(charts),'minimum spacing',round(float(gap),3))
    assert gap>=8
