import bmesh,numpy as np,bpy
from collections import Counter
from mathutils.bvhtree import BVHTree
def basic(m,verbose=False):
    b=bmesh.new();b.from_mesh(m.o.data)
    b.verts.ensure_lookup_table();b.faces.ensure_lookup_table();a=b.faces.layers.int['cloth']
    def tag(f):return m.names[f[a]]
    def label(i):return tag(b.faces[i])
    seen=set();parts=[]
    for v in b.verts:
        if v in seen:continue
        q=[v];seen.add(v)
        for k in q:
            for e in k.link_edges:
                p=e.other_vert(k)
                if p not in seen:seen.add(p);q.append(p)
        parts.append(len(q))
    tree=BVHTree.FromBMesh(b)
    hits=Counter();gaps=Counter();example={}
    for i,j in tree.overlap(tree):
        if i<=j or set(b.faces[i].verts)&set(b.faces[j].verts):continue
        k=tuple(sorted((label(i),label(j))))
        hits[k]+=1
        if k not in example:example[k]=[list(v.index for v in b.faces[l].verts) for l in (i,j)]
    for v in b.verts:
        for _,n,i,d in tree.find_nearest_range(v.co,.00601):
            f=b.faces[i]
            if v in f.verts or n.dot(v.normal)<.6:continue
            gaps[tag(v.link_faces[0]),tag(f)]+=1
    print('shells',parts,'boundaries',Counter(tag(e.link_faces[0]) for e in b.edges if not e.is_manifold),'short edges',Counter(tag(e.link_faces[0]) for e in b.edges if e.calc_length()<.014),'intersections',hits,'6mm',gaps)
    if verbose:
        for e in b.edges:
            if e.calc_length()<.014:print("short", [v.index for v in e.verts], [v.co[:] for v in e.verts])
        for k,fs in example.items():
            if any('L' in l for l in k):continue
            print(k,fs,[np.round(b.verts[j].co,3).tolist() for f in fs for j in f])
    assert not hits and not gaps
    assert min(e.calc_length() for e in b.edges)>=.014
    assert m.name!='knot' or all(e.is_manifold for e in b.edges)
    b.free()
    return len(parts)

def compare(knot,shield):
    def tree(m):
        fs=[p.vertices[:] for p in m.o.data.polygons]
        return BVHTree.FromPolygons(m.p,fs,all_triangles=True)
    s=tree(shield);b=tree(knot)
    print('cross',Counter((shield.names[shield.idx[i]],knot.names[knot.idx[j]]) for i,j in s.overlap(b)))
    assert not s.overlap(b)
    for src,t in ((knot,s),(shield,b)):
        for v in src.o.data.vertices:
            _,n,_,d=t.find_nearest(v.co)
            assert d>.006 or v.normal.dot(n)<.6

def moving(arm,m,s):
    import rig
    rig.action(arm,None,1)
    m0=np.array(m.p)
    e=np.array([a.vertices[:] for a in m.o.data.edges])
    lengths=lambda p:np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    orig=lengths(m0);deps=bpy.context.evaluated_depsgraph_get()
    def points(m):
        d=np.empty((len(m.p),3),'f')
        m.o.evaluated_get(deps).data.vertices.foreach_get('co',d.ravel())
        return d
    # Monitor the underside of the slate as the body pitches in either direction.
    bib=s.tri[np.array([s.names[t]=='underbib' for t in s.idx])]
    chest=m.tri[np.array([m.names[t]=='woven' for t in m.idx])]
    chest=chest[(m0[chest,1].min(1)<-.37)&(abs(m0[chest,0]).min(1)<.44)]
    count=0
    nearest=(1000,'',0)
    for act in bpy.data.actions:
        hit=Counter();cross=Counter();worst=0;low=1;z=5
        for i in range(1,int(act.frame_range[1])+1):
            count+=1
            rig.action(arm,act.name,i)
            p=points(m);p2=points(s)
            assert np.isfinite(p).all()
            ratio=lengths(p)/orig
            if ratio.max()>worst:worst=ratio.max();pos=m0[e[ratio.argmax()]].mean(0)
            if ratio.min()<low:low=ratio.min();pmin=m0[e[ratio.argmin()]].mean(0)
            z=min(z,p[:,2].min())
            a=BVHTree.FromPolygons(p,m.tri,all_triangles=True)
            b=BVHTree.FromPolygons(p2,s.tri,all_triangles=True)
            inner=BVHTree.FromPolygons(p2,bib,all_triangles=True)
            on_slate=min(a.find_nearest(v)[-1] for v in p2[np.unique(bib)])
            on_chest=min(inner.find_nearest(v)[-1] for v in p[np.unique(chest)])
            nearest=min(nearest,(min(on_chest,on_slate),act.name,i))
            def label(m,i):return m.names[m.idx[i]].split('_')[0]
            hit.update(set(tuple(sorted([label(m,j),label(m,k)])) for j,k in a.overlap(a) if j<k and not set(m.f[j])&set(m.f[k])))
            cross.update(set((label(m,j),label(s,k)) for j,k in a.overlap(b)))
        assert not cross and low>.3 and worst<1.85,(act.name,cross,low,worst)
        print(act.name,'low/high',round(float(low),2),pmin.round(2),round(float(worst),2),pos.round(2),'z min',round(float(z),2),dict(hit),dict(cross))
    rig.action(arm,None,1)
    print("Frames checked",count,"minimum sampled bib gap",nearest)
    assert nearest[0]>.006
