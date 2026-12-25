from collections import Counter
import numpy as np
import bpy
import sculpture as S
from rig import action
from mathutils.bvhtree import BVHTree
def motions(o,arm,verbose=False):
    dm=bpy.context.evaluated_depsgraph_get()
    me=o.data
    edges=np.array([tuple(e.vertices) for e in me.edges]);p=np.array(S.P)
    i,j=edges.T
    lengths=np.linalg.norm(p[i]-p[j],axis=1)
    faces=list(map(set,S.F))
    print('edges min',lengths.min(), 'edges under 14 mm',sum(lengths<.014))
    assert lengths.min()>=.014
    frames=0;failed=[]
    for a in bpy.data.actions:
        high=0;low=1;hit=Counter();sample={}
        action(arm,a.name,1)
        for frame in range(2,round(a.frame_range[1])*2+1):
            f=frame*.5
            bpy.context.scene.frame_set(int(f),subframe=f%1)
            frames+=1
            obj=o.evaluated_get(dm)
            q=np.array([tuple(v.co) for v in obj.data.vertices])
            stretch=np.linalg.norm(q[i]-q[j],axis=1)/lengths
            if high<stretch.max():high=stretch.max();hi=edges[stretch.argmax()]
            if low>stretch.min():low=stretch.min();lo=edges[stretch.argmin()]
            tr=BVHTree.FromPolygons(q,S.F,all_triangles=True)
            for u,v in tr.overlap(tr):
                if u>=v or faces[u]&faces[v]:continue
                tu,tv=sorted((S.tags[u],S.tags[v]))
                hit[tu,tv]+=1
                if (tu,tv) not in sample:sample[tu,tv]=(f,u,v)
        print('pose',a.name,round(low,2),round(high,2),'edge',hi,p[hi].mean(0).round(3),hit.most_common(6))
        if hit:
            failed.append(a.name)
            if verbose:print(sample)
    print('half frame checks',frames,failed)
    assert not failed
    action(arm,None,1)
def maps(o):
    import packing,bmesh
    # Walk the actual connected UV loops. Pixel-space bounds certify margins.
    m=o.data
    key=m.attributes.new('cloth','INT','FACE')
    ids=list(S.charts)
    for i,t in enumerate(S.tags):key.data[i].value=ids.index(t)
    uv,_,group=packing.sets(o)
    m.attributes.remove(key)
    charts=[(ids[t],(uv[q].min(0)/2,uv[q].max(0)/2),len(q)//3) for t,sets in group.items() for q in sets]
    gaps=[]
    for i,(name,(lo,hi),count) in enumerate(charts):
        for name2,(u,v),n in charts[:i]:
            gaps.append((np.linalg.norm(np.maximum(np.maximum(lo-v,u-hi),0)),name,name2))
    print('UV charts',len(charts),'smallest margin at 512',sorted(gaps)[:6])
    assert min(gaps)[0]>=8
    assert np.all(uv>=0) and np.all(uv<=1024)
    points=[(*p,0) for p in uv]
    tree=BVHTree.FromPolygons(points,np.arange(len(points)).reshape(-1,3),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(S.F[i]).intersection(S.F[j])]
    print('UV overlaps',hits[:20])
    assert not hits
    bm=bmesh.new();bm.from_mesh(m)
    visited=set();shells=[]
    for v in bm.verts:
        if v in visited:continue
        stack=[v];visited.add(v)
        for k in stack:
            for e in k.link_edges:
                a=e.other_vert(k)
                if a not in visited:
                    stack.append(a);visited.add(a)
        shells.append(len(stack))
    print('Shell sizes',shells,'signed volume',bm.calc_volume(signed=True),'smallest triangle',min(f.calc_area() for f in bm.faces))
    assert len(shells)==2 and all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.free()
