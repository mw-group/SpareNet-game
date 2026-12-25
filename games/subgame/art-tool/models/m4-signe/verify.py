"""Checks on the welded Blender surface and its UV seams."""
import bpy,bmesh,math,numpy as np
from mathutils.bvhtree import BVHTree
import rig,packing,checks,sculpt
def audit(o,arm):
    checks.check(o,sculpt.boxes)
    checks.charts(o,sculpt.boxes)
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert bm.calc_volume(signed=True)>0
    assert len(bm.verts)+len(bm.faces)-len(bm.edges)==2
    length=min(e.calc_length() for e in bm.edges)
    print('Minimum edge',length,'minimum area',min(f.calc_area() for f in bm.faces))
    assert length>.010
    bm.free()
    uv,more,charts=packing.sets(o)
    assert not more
    bounds=[(uv[index].min(0),uv[index].max(0)) for segs in charts.values() for index in segs]
    sep=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('UV gap',sep,'charts',len(bounds))
    assert sep>=8
    a,b,c=uv.reshape(-1,3,2).transpose((1,0,2))
    areas=.5*((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))
    print('minimum UV area',np.min(abs(areas)), 'coverage',sum(abs(areas))/1024**2)
    assert np.min(abs(areas))>.01
    for ix,labels in charts.items():
        z=areas[np.unique(labels[0]//3)]
        if z.min()*z.max()<0:print("UV flipped",list(sculpt.boxes)[ix],(z>0).sum(),(z<0).sum())
    checks.motion_quality(o,arm)
    deps=bpy.context.evaluated_depsgraph_get()
    faces=sculpt.F
    nb=[set(t) for t in faces]
    frames=0
    for name,frame in [(None,1)]+[(a.name,i) for a in bpy.data.actions for i in range(1,round(a.frame_range[1])+1)]:
        rig.action(arm,name,frame)
        pts=[v.co.copy() for v in o.evaluated_get(deps).data.vertices]
        tree=BVHTree.FromPolygons(pts,faces,all_triangles=True)
        conflicts=[(i,j) for i,j in tree.overlap(tree) if i<j and not nb[i]&nb[j]]
        assert not conflicts,(name,frame,conflicts[:4])
        frames+=1
    print('No nonadjacent surface intersections in rest or',frames-1,'animation frames')
    rig.action(arm,None,1)
