# Verify the actual game files using Blender's own glTF importer.
def vertices(obj):
    mesh=obj.data
    table=defaultdict(list)
    for l in mesh.loops:
        t=mesh.uv_layers.active.data[l.index].uv
        table[tuple(obj.matrix_world@mesh.vertices[l.vertex_index].co)].append(tuple(t))
    return table
for n in todo:
    ob=models[n];before=vertices(ob)
    bpy.data.objects.remove(ob,do_unlink=True)
    keep=set(bpy.data.images)
    status=bpy.ops.import_scene.gltf(filepath=str(root/'out'/(n+'.glb')))
    ob=bpy.context.view_layer.objects.active
    assert status=={'FINISHED'} and ob.type=='MESH' and ob.name==n
    after=vertices(ob)
    assert len(ob.data.polygons)==stats[n][0] and before.keys()==after.keys(),n
    # glTF flips V using a single precision subtraction. Compare each set of
    # per-corner UVs at every position directly rather than rounding to decimal bins.
    worst=0.
    for point,values in before.items():
        other=after[point]
        assert len(values)==len(other)
        for u in values:
            best=min(range(len(other)),key=lambda j:math.dist(u,other[j]))
            worst=max(worst, math.dist(u,other.pop(best)))
    print(n,'maximum UV delta in pixels',4096*worst)
    assert worst<1.25e-7,n
    assert len(ob.data.color_attributes)==0 and ob.data.shape_keys==None
    imported=ob.data.materials[0]
    images={node.image for node in imported.node_tree.nodes if node.type=='TEX_IMAGE'}
    assert len(images)==3 and all(tuple(image.size)==(4096,4096) for image in images),n
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.hide_render=True;models[n]=ob
    bpy.data.materials.remove(imported)
    for img in set(bpy.data.images)-keep:bpy.data.images.remove(img)
    print('Verified import',n,flush=True)
