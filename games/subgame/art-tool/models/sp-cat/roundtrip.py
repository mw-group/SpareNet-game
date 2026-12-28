"""GLB round trip. Use the imported rig and actual JPEG for a second blink proof."""
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(BASE/'out/sp-cat.glb'),bone_heuristic='BLENDER',disable_bone_shape=True)
rig=next(o for o in scene.objects if o.type=='ARMATURE')
print("Imported",len(rig.data.bones),'bones',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
objs={o.name:o for o in scene.objects if o.type=='MESH'}
print('scene',[(o.type,o.name,o.data.name if o.data else '') for o in scene.objects])
objs={o.data.name:o for o in objs.values()}
assert set(objs)=={'body','team'}
for ob in objs.values():
    image=next(n for n in ob.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    image.name='Pigment'
    print(ob.name,ob.active_material.name,image.image.file_format,tuple(image.image.size),len(ob.data.polygons))
def snapshot(frame):
    scene.frame_set(frame)
    context=bpy.context.evaluated_depsgraph_get()
    xyz=[]
    for ob in objs.values():
        inst=ob.evaluated_get(context)
        xyz.extend(tuple(inst.matrix_world@v.co) for v in inst.data.vertices)
    return np.asarray(xyz)
rest=snapshot(0); opened=snapshot(12); closed=snapshot(25);same=snapshot(48)
print("loop max error",abs(rest-same).max(),"extent",rest.min(axis=0),rest.max(axis=0),"max swing",abs(opened-rest).max(),"blink",abs(closed-rest).max())
assert np.max(np.abs(rest-same))<1.e-5
def mix(a,b,t):return np.array(a)+(b-a)*t[...,None]
stage('studio')
for f in [0,25]:
    scene.frame_set(f)
    a=render('import%d'%f,16 if f==0 else 0,2,624,800,1.52,(0,0,.682))
    savepic('tmp/roundtrip%d.png'%f,flat(a))


# Pose the actual GLB using the sheet's controls after the importer's
# coordinate conversion. Only the imported skin and its groups are used.
assert len(rig.data.bones)==42
assert [a.name for a in bpy.data.actions]==['idle']
assert rig.data.bones['tongue'].parent.name=='jaw'
for side in ('.L','.R'):assert rig.data.bones['mouth'+side].parent.name=='head'
stage('expressions')
scene.frame_set(0)
rig.animation_data.action=None
for name in ('grin','pout','scream','tongue'):
    expression(name)
    pic=render('import_'+name,-10,3,620,490,.841,(0,-.064,.909),2.)
    savepic('tmp/glb_'+name+'.png',flat(pic))
