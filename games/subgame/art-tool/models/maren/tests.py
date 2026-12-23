import bpy,bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import packing,rig
def topology(body,boxes):
    mesh=body.data
    bm=bmesh.new();bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous and e.calc_length()>.010 for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert bm.calc_volume(signed=True)>0 and len(bm.verts)-len(bm.edges)+len(bm.faces)==2
    bm.free()
    uv,loose,islands=packing.sets(body)
    assert not loose
    rects=[(uv[i].min(0),uv[i].max(0)) for chart in islands.values() for i in chart]
    space=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(rects) for c,d in rects[:i])
    assert space>=8
    print('UV islands',len(rects),'minimum space in pixels',space)
    for key,I in islands.items():
        a,b,c=uv[I[0]].reshape(-1,3,2).transpose(1,0,2)
        e,f=b-a,c-a
        det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
        if np.min(det)*np.max(det)<=0:print('orientation change',list(boxes)[key],np.min(det),np.max(det))
    # Check the edge-to-edge distances between nearby disjoint triangles as well.
    polygons=np.array([p.vertices[:] for p in mesh.polygons])
    coords=np.array([v.co[:] for v in mesh.vertices])
    n=np.array([p.normal[:] for p in mesh.polygons])
    tree=BVHTree.FromPolygons(coords,polygons,all_triangles=True,epsilon=.0041)
    pairs=np.array([(a,b) for a,b in tree.overlap(tree) if a<b and set(polygons[a]).isdisjoint(polygons[b])])
    if len(pairs):
        a,b=pairs.T
        keep=np.sum(n[a]*n[b],1)>.64
        a=a[keep];b=b[keep]
        if len(a):
            def closest(p,q):
                d=np.linalg.norm(p-q,axis=1)
                for i in range(3):
                    v=coords[polygons[a,i-1]]
                    e=coords[polygons[a,i]]-v
                    for j in range(3):
                        w=coords[polygons[b,j-1]]
                        f=coords[polygons[b,j]]-w
                        def dot(x,y):return np.sum(x*y,1)
                        ee=dot(e,e);ff=dot(f,f);ef=dot(e,f)
                        ev=dot(e,w-v);fv=dot(f,w-v)
                        s=np.clip((ev*ff-fv*ef)/(ee*ff-ef*ef+1.e-23),0,1)
                        t=np.clip((s*ef-fv)/ff,0,1)
                        s=np.clip((ev+t*ef)/ee,0,1)
                        d=np.minimum(d,np.linalg.norm(v+s[:,None]*e-w-t[:,None]*f,axis=1))
                return d
            dist=closest(coords[polygons[a,0]],coords[polygons[b,0]])
            print('edge distances under 4mm',[(i.item(),j.item(),round(float(d*1000),2)) for i,j,d in zip(a,b,dist) if d<.004][:20])
def reimport(o,arm):
    from inspectglb import read
    from preserve import clips
    ref=clips(read('refs/maren.glb')[0])
    assert len(o.data.materials)==len(o.data.uv_layers)==1 and not o.data.color_attributes and o.name=='body'
    assert len(arm.data.bones)==18 and o.parent==arm and not o.data.shape_keys
    assert max(len(v.groups) for v in o.data.vertices)<=4
    assert {a.name for a in bpy.data.actions}==set(ref)
    for a in bpy.data.actions:
        assert np.allclose(np.array(a.frame_range)/24,ref[a.name])
        rig.action(arm,a.name,round(sum(a.frame_range)*.5))
        assert np.isfinite(np.array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box)).all()
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    rig.action(arm,None,1)
