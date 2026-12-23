"""Optional end-to-end reimport check. Match poses by position, allowing seam splits."""
from mathutils.kdtree import KDTree
bpy.ops.object.select_all(action='DESELECT')
prior=set(bpy.data.objects)
for name,a in actions.items():a.name='author.'+name
scene.frame_set(0)
bpy.ops.import_scene.gltf(filepath=os.path.join(D,'out','np-boy.glb'),merge_vertices=True)
fresh=set(bpy.data.objects)-prior
print('Imported objects',[(o.name,o.type) for o in fresh])
new=next(o for o in fresh if o.type=="MESH" and o.name.startswith("body"))
skeleton=next(o for o in fresh if o.type=='ARMATURE')
print('Imported mesh',len(new.data.polygons),'triangles',len(skeleton.data.bones),'joints')
print('Imported tracks',[(tr.name,[s.action.name for s in tr.strips]) for tr in skeleton.animation_data.nla_tracks])
print('Actions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
def world_points(o):
    item=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [item.matrix_world@v.co for v in item.data.vertices]
a=skeleton.animation_data
a.use_nla=False
for key,n in duration.items():
    target=next((clip for clip in bpy.data.actions if clip.name.split('_')[0]==key and clip not in actions.values()),None)
    if target is None:
        target=next((tr.strips[0].action for tr in a.nla_tracks if tr.name==key),None)
    if target is None:continue
    a.action=target
    if target.slots:a.action_slot=target.slots[0]
    for f in sorted(set([0,n//2,n])):
        pose(key,f)
        cloud=world_points(obj)
        tree=KDTree(len(cloud))
        for k,p in enumerate(cloud):tree.insert(p,k)
        tree.balance()
        miss=max(tree.find(p)[-1] for p in world_points(new))
        print('Roundtrip',key,f,'max distance (mm)',round(miss*1000,5))
