"""Inspect deformed triangles in Blender, treating vertices split at UVs as one."""
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from finish import pose

def check(ob,rig):
    v=np.array([v.co[:] for v in ob.data.vertices])
    _,first,idx=np.unique(v,axis=0,return_inverse=True,return_index=True)
    tri=idx[np.array([p.vertices[:] for p in ob.data.polygons])]
    neighbours=list(map(set,tri))
    total=0
    for act in bpy.data.actions:
        lo,hi=map(int,act.frame_range)
        for f in range(lo,hi+1):
            pose(rig,act.name,f)
            dg=bpy.context.evaluated_depsgraph_get()
            mesh=ob.evaluated_get(dg).data
            p=np.empty(len(mesh.vertices)*3,dtype=np.float32)
            mesh.vertices.foreach_get('co',p)
            p=p.reshape(-1,3)
            assert np.max(abs(p[first][idx]-p))<.000001
            tree=BVHTree.FromPolygons(p[first],tri,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not neighbours[i]&neighbours[j]]
            assert not hits,(act.name,f,hits[:5])
            total+=1
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    print('Checked frames',total)
    return total
