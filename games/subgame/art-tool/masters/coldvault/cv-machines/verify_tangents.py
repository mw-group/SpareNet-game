# Compare tangent handedness against Blender's stock exporter on a small primitive.
me=bpy.data.meshes.new('sample')
me.from_pydata([(0,0,0),(1,0,0),(0,1,0)],[],[(0,1,2)])
uvs=me.uv_layers.new()
uvs.data.foreach_set('uv',np.array([0,0,1,0,0,1],dtype='f'))
ob=bpy.data.objects.new('sample',me)
sc.collection.objects.link(ob)
ob.select_set(True);bpy.context.view_layer.objects.active=ob
me.calc_tangents()
print('BLENDER',me.loops[0].bitangent_sign)
bpy.ops.export_scene.gltf(filepath=str(root/'hd/test.glb'),use_selection=True,export_tangents=True,export_materials='NONE')
data=Path('hd/test.glb').read_bytes()
size=struct.unpack_from('<I',data,12)[0]
doc=json.loads(data[20:20+size])
attrs=doc['meshes'][0]['primitives'][0]['attributes']
ac=doc['accessors'][attrs['TANGENT']]
print('REFERENCE GLTF',struct.unpack_from('4f',data,28+size+doc['bufferViews'][ac['bufferView']].get('byteOffset',0)))
bpy.data.objects.remove(ob,do_unlink=True)
