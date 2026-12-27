# Round trip the actual packed model without importing any of the reference meshes.
def check_export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-bearer.glb'))
    obs=list(bpy.context.scene.objects)
    arm,=[o for o in obs if o.type=='ARMATURE']
    assert arm.name=='sw-human'
    assert set(arm.data.bones.keys())==set(rig)
    for i in saved.skin['joints']:
        parent=next(p for p in saved.nodes if i in p.get('children',[]))
        bone=arm.data.bones[saved.nodes[i]['name']]
        assert (bone.parent.name if bone.parent else arm.name)==parent['name']
    assert not bpy.data.actions and not bpy.data.cameras and not bpy.data.lights
    print("Imported objects",[(o.name,o.type) for o in obs])
    # The importer also builds an unskinned Icosphere as a bone widget.
    assert len(saved.g['meshes'])==4
    assert {o.name for o in obs if o.type=='MESH' and o.find_armature()==arm}=={m.name for m in parts}
    for m in parts:
        obj=bpy.data.objects[m.name]
        assert obj.find_armature()==arm
        assert np.allclose(np.array(obj.matrix_world),np.eye(4))
        assert len(obj.data.polygons)==len(m.f)
        assert len(obj.data.uv_layers)==1 and not obj.data.color_attributes and not obj.data.shape_keys
        assert all(1<=len(pt.groups)<=4 for pt in obj.data.vertices)
        assert len(obj.data.materials)==1 and obj.data.materials[0].name=='Ash linen'
    assert saved.g['images'][0]['mimeType']=='image/jpeg'
    assert any(tuple(img.size)==(768,768) for img in bpy.data.images)
    print('Blender reimport OK')
check_export()
