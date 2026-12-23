def split_glass():
    select_only([near])
    # All window edges are identical on the two sides of the material split.
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.context.tool_settings.mesh_select_mode=(False,False,True)
    near.active_material_index=1
    bpy.ops.object.material_slot_select()
    bpy.ops.mesh.separate(type='SELECTED')
    bpy.ops.object.mode_set(mode='OBJECT')
    glass=next(ob for ob in bpy.context.selected_objects if ob!=near)
    glass.name=glass.data.name='hard-light'
    glass.data.materials.pop(index=0)
    near.data.materials.pop(index=1)
    log('panes',len(glass.data.polygons))
    return glass
def write_glb(objects,stem):
    select_only(objects)
    for ob in objects:
        for mat_ in ob.data.materials:
            tree=mat_.node_tree
            tree.links.new(tree.nodes.get("Image Texture").outputs[0],tree.nodes.get("Material Output").inputs[0])
            mat_.use_backface_culling=True
    bpy.ops.export_scene.gltf(filepath=os.path.abspath("out/"+stem+".glb"),export_format='GLB',
        use_selection=True,export_apply=True,export_texcoords=True,export_normals=True,export_tangents=False,
        export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_morph=False,
        export_vertex_color='NONE',export_draco_mesh_compression_enable=False,export_image_format='AUTO')
glass=split_glass()
write_glb([near,glass],'village-house')
near.name=near.data.name="Keeper"
far.name=far.data.name="hard"
write_glb([far],'village-house-far')
# Blender emits an identical texture descriptor per material. Coalesce the
# descriptors so importers allocating per index create only one GPU texture.
def share_base_colour(path):
    import struct,json
    with open(path,'rb') as f:raw=f.read()
    oldlen,=struct.unpack_from('<I',raw,12)
    doc=json.loads(raw[20:20+oldlen])
    assert len(doc['images'])==1
    if len(doc['textures'])==1:return
    first=doc['textures'][0]
    assert all(tex==first for tex in doc['textures'])
    doc['textures']=[first]
    for m in doc['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    data=json.dumps(doc,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    rest=raw[20+oldlen:]
    with open(path,'wb') as f:
        f.write(raw[:8]+struct.pack('<II',20+len(data)+len(rest),len(data))+b'JSON'+data+rest)
share_base_colour('out/village-house.glb')
