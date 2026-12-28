"""Rest and skinned surface validation, using the triangles from the reimported GLB."""
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

def motion(action,time):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    ad.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    ad.action=action
    ad.action_slot=action.slots[0]
    s.frame_set(int(time),subframe=time%1)
    bpy.context.view_layer.update()

def verify_surface():
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    mesh=soft.data
    def getpts():
        ev=soft.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pos=np.empty(len(mesh.vertices)*3,dtype='f')
        ev.data.vertices.foreach_get('co',pos)
        return pos.reshape(-1,3)*1000
    pts=getpts()
    loops=np.array([poly.vertices[:] for poly in mesh.polygons])
    rest,keep,inverse=np.unique(pts,axis=0,return_index=True,return_inverse=True)
    geom=inverse.ravel()[loops]
    geom_list=[tuple(t) for t in geom.tolist()]
    links=[set(t) for t in geom_list]
    def area(pos):
        a,b,c=pos[geom].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    def contacts(pos):
        tree=BVHTree.FromPolygons(pos.tolist(),geom_list,all_triangles=True)
        return [(a,b) for a,b in tree.overlap(tree) if a<b and links[a].isdisjoint(links[b])]
    base_area=area(rest)
    assert base_area.min()>0 and not contacts(rest)
    # Inspect the rest surface at 4 mm. Check both point/face and edge/edge distances.
    from mathutils import Vector
    from mathutils.geometry import closest_point_on_tri
    broad=BVHTree.FromPolygons(rest.tolist(),geom_list,all_triangles=True,epsilon=4.0)
    near=[(i,j) for i,j in broad.overlap(broad) if i<j and links[i].isdisjoint(links[j])]
    short=[]
    for i,j in near:
        a,b=([Vector(co) for co in rest[geom[q]]] for q in (i,j))
        for src,dst in [(a,b),(b,a)]:
            if any((x-closest_point_on_tri(x,*dst)).length<4 for x in src):
                short.append((i,j))
        for u,p in enumerate(a):
            for v,q in enumerate(b):
                e=a[u-1]-p
                f=b[v-1]-q
                axis=e.cross(f)
                n2=axis.length_squared
                if n2<1e-6:continue
                t=(q-p).cross(f).dot(axis)/n2
                h=(q-p).cross(e).dot(axis)/n2
                if 0<t<1 and 0<h<1 and ((p+e*t)-(q+f*h)).length<4:
                    short.append((i,j))
    print('Disjoint face pairs within 4 mm at rest',len(set(short)),short[:10])
    assert not short
    print('Welded GLB topology',rest.shape,len(geom))
    for act in bpy.data.actions:
        bad=[];min_ratio=1;peak=1
        for time in np.arange(0,act.frame_range[1]+.1,.5):
            motion(act,time)
            raw=getpts()
            pose=raw[keep]
            # UV cuts must remain closed down to a small fraction of a millimetre.
            assert np.max(np.abs(raw-pose[inverse.ravel()]))<.002
            ratio=area(pose)/base_area
            min_ratio=min(min_ratio,ratio.min())
            peak=max(peak,ratio.max())
            bad.extend(contacts(pose))
        print('Action',act.name,'intersections',len(bad),'face area ratios',min_ratio,peak)
        assert not bad and min_ratio>0
    rig.data.pose_position='REST'
