# Optional independent import proof using Blender's stock glTF loader and flat Workbench.
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='FLAT'
scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_cavity=False
scene.display.shading.show_object_outline=False
scene.display.shading.show_shadows=False
scene.display.shading.show_specular_highlight=False
scene.display.shading.background_type='WORLD'
scene.world=bpy.data.worlds.new('Paper')
scene.world.color=(.81,.765,.656)
scene.view_settings.view_transform='Standard'
scene.display.render_aa='8'
scene.render.resolution_percentage=100
scene.render.resolution_x=1600
scene.render.resolution_y=934
scene.render.image_settings.file_format='PNG'
cam=bpy.data.cameras.new('Layout')
cam.type='ORTHO';cam.ortho_scale=24
eye=bpy.data.objects.new('Layout',cam);scene.collection.objects.link(eye)
scene.camera=eye
eye.location=(0,-25,0)
eye.rotation_euler=(pi/2,0,0)
for k,(name,budget) in enumerate(limits.items()):
    for far in [False,True]:
        path=out/('sw-'+name+('-far' if far else '')+'.glb')
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
        ob,=bpy.context.selected_objects
        mesh=ob.data
        assert mesh.uv_layers.active and len(mesh.polygons)<=budget[int(far)]
        assert len(mesh.materials)==1 and ob.type=='MESH'
        assert abs(ob.matrix_world.determinant()-1)<1.e-6
        # Give Workbench's active image shortcut the same base color.
        ma=mesh.materials[0];nt=ma.node_tree
        tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
        nt.nodes.active=tex
        ob.rotation_mode='XYZ'
        ob.rotation_euler=(radians(46 if name in ('deck','mat','line') else 14),0,radians(-40 if name=='crate-open' else 26))
        bpy.context.view_layer.update()
        q=np.array([ob.matrix_world@p.co for p in mesh.vertices])
        f=min(3.56/np.ptp(q[:,0]),3.01/np.ptp(q[:,2]))
        ob.scale=(f,f,f)
        c=(q.min(0)+q.max(0))*.5
        ob.location=((k%3*2+int(far))*4-10-f*c[0],0,5.25-k//3*3.5-f*c[2])
scene.render.filepath=str(ROOT/'tmp'/'workbench.png')
bpy.ops.render.render(write_still=True)
print('Independent Blender reimport of all GLBs passed in',round(time.monotonic()-start,2),'s')
