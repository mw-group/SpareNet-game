# Round-trip the exported file in a clean scene.
def verify():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-robe.glb'))
    live=list(bpy.context.scene.objects)
    print('Reimported',[(o.name,o.type) for o in live],flush=True)
    arm,=[o for o in live if o.type=='ARMATURE']
    assert arm.name=='sw-human'
    assert set(arm.data.bones.keys())==set(allbones)
    for i in skin['joints']:
        j=next(parent for parent in nodes if i in parent.get('children',[]))
        k=nodes[i]['name']
        bone=arm.data.bones[k]
        assert (bone.parent.name if bone.parent else arm.name)==j['name'],k
    assert {o.name for o in live if o.type=='MESH'}=={m.label for m in models.values()}
    assert not bpy.data.actions and not bpy.data.cameras and not bpy.data.lights
    for m in models.values():
        obj=bpy.data.objects[m.label]
        assert obj.find_armature()==arm
        assert np.allclose(np.array(obj.matrix_world),np.eye(4))
        assert len(obj.data.polygons)==len(m.f)
        assert len(obj.data.uv_layers)==1 and not obj.data.color_attributes and not obj.data.shape_keys
        assert all(1<=len(pt.groups)<=4 for pt in obj.data.vertices)
        assert len(obj.data.materials)==1 and obj.data.materials[0].name=='Chalk'
    tex,=[im for im in bpy.data.images if im.source=='FILE']
    assert tuple(tex.size)==(768,768)
    assert check['images'][0]['mimeType']=='image/jpeg'
    assert len(check['textures'])==len(check['images'])==len(check['materials'])==1
    assert check['accessors'][check['meshes'][3]['primitives'][0]['attributes']['POSITION']]['min'][1]==0.
    print('Reimport passed,',len(arm.data.bones),'bones and one 768 px JPEG')
verify()
