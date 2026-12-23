import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter,defaultdict
import form
from rig import action
import bpy
def contacts(pos,detail=False):
    pts=[Vector(c) for c in pos];fac=[f[1] for f in form.F]
    tree=BVHTree.FromPolygons(pts,fac,all_triangles=True)
    tags=[f[0] for f in form.F]
    hit=defaultdict(list)
    for i,j in tree.overlap(tree):
        if i>=j or set(fac[i])&set(fac[j]):continue
        hit[tuple(sorted([tags[i],tags[j]]))].append([fac[i],fac[j]])
    if detail:
        for k,v in hit.items():print('CONTACT',k,len(v),v[:2])
        adjacent=[set() for p in pos]
        refs=[[] for p in pos]
        normals=np.zeros_like(pos)
        q=np.array(fac);a,b,c=pos[q].transpose(1,0,2)
        norm=np.cross(b-a,c-a)
        for i,p in enumerate(fac):
            for k in p:adjacent[k].update(p);refs[k].append(i);normals[k]+=norm[i]
        near=defaultdict(list)
        for j,p in enumerate(pts):
            for x,n,i,d in tree.find_nearest_range(p,.00601):
                if adjacent[j].intersection(fac[i]):continue
                if n.dot(Vector(normals[j]).normalized())>.58:near[tuple(sorted([tags[i],tags[refs[j][0]]]))].append([j,fac[i],round(d*1000,3)])
        print('close',dict(near))
        print('size',pos.min(0),pos.max(0))
        assert not near
    return hit
def test(o,arm):
    action(arm,None,1)
    me=o.data;deps=bpy.context.evaluated_depsgraph_get()
    e=np.array([s.vertices[:] for s in me.edges])
    p=np.array(form.P);l=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    face=np.array([f[1] for f in form.F])
    def area(p):
        a,b,c=p[face].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    base=area(p)
    for a in bpy.data.actions:
        minarea=1
        hits=Counter();low=1;hi=1
        for frame in range(round(a.frame_range[1])+1):
            action(arm,a.name,frame)
            eo=o.evaluated_get(deps)
            vec=np.empty(len(p)*3,'f');eo.data.vertices.foreach_get('co',vec)
            vec=vec.reshape(-1,3)
            assert np.isfinite(vec).all()
            q=np.linalg.norm(vec[e[:,0]]-vec[e[:,1]],axis=1)/l
            if q.min()<low:low=q.min();edge=e[q.argmin()]
            hi=max(hi,q.max())
            hits.update(contacts(vec).keys())
            minarea=min(minarea,np.min(area(vec)/base))
        assert minarea>.1 and not hits,(a.name,minarea,hits)
        print('poses',a.name,round(float(low),3),edge,round(float(hi),3),'least relative face area',round(float(minarea),3),dict(hits))
    action(arm,None,1)
def gaps(obj):
    import packing
    m=obj.data
    aux=m.attributes.new(name='cloth',type='INT',domain='FACE')
    keys=list(form.boxes)
    aux.data.foreach_set('value',np.array([keys.index(t) for t,*_ in form.F],dtype=np.int32))
    uv,_,groups=packing.sets(obj)
    bounds=[(uv[ix].min(0)/2,uv[ix].max(0)/2,keys[k]) for k in groups for ix in groups[k]]
    for k,v in groups.items():
        if len(v)>1:print('split',keys[k],[len(s)//3 for s in v])
    ds=sorted((round(float(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0))),3),s,t) for i,(a,b,s) in enumerate(bounds) for c,d,t in bounds[:i])
    print('uv islands',len(bounds),'closest',ds[:4])
    assert ds[0][0]>=8
    m.attributes.remove(aux)
def topology(obj):
    import bmesh
    m=bmesh.new();m.from_mesh(obj.data)
    assert all(v.is_manifold for v in m.verts)
    assert all(e.is_manifold and e.is_contiguous for e in m.edges)
    print('shortest edge',min(e.calc_length() for e in m.edges))
    assert min(e.calc_length() for e in m.edges)>=.014
    angles=sorted([(e.calc_face_angle(),(e.verts[0].index,e.verts[1].index)) for e in m.edges],reverse=True)
    print('dihedrals',[(round(a,2),j) for a,j in angles[:7]])
    print('minimum face area',min(f.calc_area() for f in m.faces))
    m.free()

    uv=np.array([l.uv[:] for l in obj.data.uv_layers.active.data]).reshape(-1,3,2)
    assert np.all(uv>=0) and np.all(uv<=1)
    d=uv[:,1]-uv[:,0];e=uv[:,2]-uv[:,0]
    uvarea=abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])*.5
    print('UV coverage',uvarea.sum(),'minimum area in texels',uvarea.min()*512**2)
    assert uvarea.min()>1e-8
    # Test edge-adjacent faces as well as remote parts in texture space.
    # Convex triangle overlap is equivalent to overlap on all six edge axes.
    a=uv.min(axis=1);b=uv.max(axis=1)
    pairs=[]
    for i,p in enumerate(a):
        left=np.nonzero((b[:i,0]>p[0])&(b[:i,1]>p[1])&(a[:i,0]<b[i,0])&(a[:i,1]<b[i,1]))[0]
        pairs.extend((j,i) for j in left)
    pairs=np.array(pairs)
    q=uv[pairs]
    delta=q-np.roll(q,1,axis=2)
    axes=np.stack([-delta[:,:,:,1],delta[:,:,:,0]],axis=-1).reshape(len(q),6,2)
    dot=np.einsum('nijk,nlk->nijl',q,axes)
    overlap=(dot.max(axis=2).min(axis=1)-dot.min(axis=2).max(axis=1))
    assert np.all(overlap.min(axis=1)<1e-10),pairs[overlap.min(axis=1)>=1e-10][:8]
    print('UV overlaps 0')

def playback(o,arm):
    """Re-weld UV splits by position in the reimported GLB. Confirm that the
    exported weights still move both sides of every chart seam together."""
    action(arm,None,1)
    pos=np.array(form.P,dtype='f')
    from mathutils.kdtree import KDTree
    tree=KDTree(len(pos))
    for i,p in enumerate(pos):tree.insert(Vector(p),i)
    tree.balance()
    matches=[tree.find(v.co) for v in o.data.vertices]
    assert max(d for _,_,d in matches)<.00001
    indices=np.array([i for _,i,_ in matches])
    assert len(set(indices))==len(pos)
    deps=bpy.context.evaluated_depsgraph_get()
    points=np.empty((len(indices),3),'f')
    welded=np.empty_like(pos)
    frames=0
    for a in bpy.data.actions:
        start,end=map(round,a.frame_range)
        for frame in range(start,end+1):
            action(arm,a.name,frame)
            eo=o.evaluated_get(deps)
            eo.data.vertices.foreach_get('co',points.ravel())
            welded[indices]=points
            assert np.max(np.abs(welded[indices]-points))<.00001
            assert not contacts(welded)
            frames+=1
    print('Verified seam continuity and intersections across',frames,'reimported frames')
    action(arm,None,1)
