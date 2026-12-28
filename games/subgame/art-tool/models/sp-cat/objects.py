tex=bpy.data.images.load(str(BASE/'tmp/atlas.png'))
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=98
tex.save_render(str(BASE/'tmp/honey.jpg'),scene=scene)
tex=bpy.data.images.load(str(BASE/'tmp/honey.jpg'))
objs={};orig={}
for name in ['body','team']:
    faces=[(inds,st) for region,inds,st in tri if (region in team_names)==(name=='team')]
    ids=sorted(set(i for face,_ in faces for i in face))
    ix={p:i for i,p in enumerate(ids)}
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(V[i])*.002 for i in ids],[],[[ix[i] for i in face] for face,_ in faces])
    mesh.update()
    for p in mesh.polygons:p.use_smooth=True
    uv=mesh.uv_layers.new(name="Paint")
    uv.data.foreach_set('uv',np.array([(x/1024,1-y/1024) for _,us in faces for x,y in us],np.float32).ravel())
    ob=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(ob)
    mat=bpy.data.materials.new('team' if name=='team' else 'Marmalade')
    mat.use_nodes=True;mat.use_backface_culling=True
    tree=mat.node_tree
    img=tree.nodes.new('ShaderNodeTexImage');img.image=tex;img.name='Pigment'
    tree.links.new(img.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    mesh.materials.append(mat)
    objs[name]=ob;orig[name]=ids
