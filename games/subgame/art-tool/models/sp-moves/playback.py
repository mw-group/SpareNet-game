import bpy, numpy as np, os
from glb import File,sample
from mathutils import Matrix
def playback(path,compare):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    print('PLAYBACK CHECK',len(rig.data.bones),len(bpy.data.actions))
    a=File(path)
    assert set(rig.data.bones.keys())==set(compare)
    assert len(bpy.data.actions)==len(a.doc['animations'])
    assert all((np.array(b.matrix_local)==compare[b.name]).all() for b in rig.data.bones)
    anim=rig.animation_data
    tracks={t.name:t.strips[0].action for t in anim.nla_tracks}
    print('NLA',list(tracks))
    anim.use_nla=False
    axes=np.array([[1.,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
    worst=0
    for c in a.doc['animations']:
        name=c['name']
        act=tracks.get(name) or bpy.data.actions.get(name)
        if not act:raise ValueError(name)
        anim.action=act
        anim.action_slot=act.slots[0]
        m,t=sample(a,c)
        assert abs(act.frame_range[1]-len(m)+1)<1e-4
        for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
        for frame in range(len(m)):
            scene.frame_set(frame)
            pos=np.array([rig.pose.bones[b].matrix for b in a.bones])
            skin=pos@np.linalg.inv(np.array([compare[b] for b in a.bones]))
            difference=np.max(np.abs(skin-axes@(m[frame]@a.inv)@axes.T))
            worst=max(worst,difference)
            if difference>.0001:
                print(name,frame,difference)
                raise AssertionError('Blender decode mismatch')
    print('Largest playback transform error',worst)
