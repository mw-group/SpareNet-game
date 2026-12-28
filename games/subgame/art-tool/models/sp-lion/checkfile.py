# Separate Blender import. Match corner positions including seams, then
# check that pose evaluation agrees across the round trip.
def check_import():
    from mathutils.kdtree import KDTree
    moments=[('idle',0),('aim',11),('glad',19),('throw',7),('fall-back',8),('run',3),('sad',64),('dizzy',30)]
    source=[pose(n,f) for n,f in moments]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(root/'out/sp-lion.glb'),bone_heuristic='BLENDER')
    s=bpy.context.scene
    ar=next(o for o in s.objects if o.type=='ARMATURE')
    for t in ar.animation_data.nla_tracks:t.mute=True
    kd=KDTree(len(P))
    for i,pt in enumerate(P):kd.insert(pt*.001,i)
    kd.balance()
    seen=[]
    for o in s.objects:
        if o.type!='MESH' or not o.find_armature():continue
        assert o.name in ['body','team']
        seen.append(o.name)
        print('Read-back',o.name,len(o.data.polygons),o.data.materials[0].name)
        lookup=[kd.find(v.co) for v in o.data.vertices]
        assert max(dd for co,i,dd in lookup)<1e-5
        index=[i for co,i,dd in lookup]
        for (n,f),p in zip(moments,source):
            for b in ar.pose.bones:b.matrix_basis=Matrix.Identity(4)
            ar.animation_data.action=bpy.data.actions[n];s.frame_set(f)
            ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            xyz=np.array([v.co[:] for v in ev.vertices])
            err=np.linalg.norm(xyz-p[index],axis=1)
            print('Roundtrip',o.name,n,err.max())
            assert err.max()<.00001
    assert len(seen)==2
check_import()
