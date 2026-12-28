import bpy,numpy as np
from mathutils import Matrix
from collections import Counter
def test(rig,meshes,sc):
    """Evaluate the reimported GLB on the source frame clock and measure deformation."""
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ob=next(x for x in meshes if x.name=='frame')
    mesh=ob.data
    def pos():
        v=ob.evaluated_get(dg).data.vertices
        P=np.empty(len(v)*3,'f')
        v.foreach_get('co',P)
        return P.reshape(-1,3)
    T=np.array([t.vertices[:] for t in mesh.polygons])
    def area(p):
        a,b,c=p[T].transpose(1,0,2)
        return np.linalg.norm(np.cross(a-c,b-c),axis=1)
    ref=pos()
    base=area(ref)
    assert base.min()>1.e-8
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    frames=0
    for action in bpy.data.actions:
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
        d=[]
        start,end=map(round,action.frame_range[:])
        for frame in range(start,end+1):
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            p=pos()
            assert np.isfinite(p).all()
            d.append(area(p)/base)
            frames+=1
        d=np.array(d)
        f,i=np.unravel_index(d.argmin(),d.shape)
        g,j=np.unravel_index(d.argmax(),d.shape)
        print('Skin',action.name,start,end, 'min area ratio', d.min().round(3),start+f,i,'max',d.max().round(3),start+g,j,'at',ref[T[i]].mean(0).round(2),'and',ref[T[j]].mean(0).round(2))
    return frames
