# A second importer, Blender's glTF extension, checks transforms, winding and UV orientation.
loaded={}
for name in limits:
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(root/'out'/f'{name}.glb'))
    objs=[o for o in set(bpy.data.objects)-before if o.type=='MESH']
    loaded[name]=objs
    assert sum(len(o.data.polygons) for o in objs)==counts[name]
    assert len(objs)==len(assets[name])
    for o in objs:
        assert o.matrix_world==Matrix.Identity(4) and len(o.data.uv_layers)==1
        o.hide_render=True
        m=o.data.materials[0]
        m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
        assert tuple(m.node_tree.nodes.active.image.size)==(4096,4096)
cd.type='PERSP';cd.angle=radians(74);cd.clip_start=.03
sc.render.resolution_x=1520;sc.render.resolution_y=560;sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA';sc.render.film_transparent=True
def in_game(label,models,camera,target):
    cam.location=camera
    cam.rotation_euler=(V(target)-V(camera)).to_track_quat('-Z','Y').to_euler()
    for m,x,y,ang in models:
        for o in loaded[m]:
            o.location=(x,y,0);o.rotation_euler=(0,0,radians(ang));o.hide_render=False
    sc.render.filepath=str(root/('tmp/'+label+'.png'))
    bpy.ops.render.render(write_still=True)
    for m in models:
        for o in loaded[m[0]]:o.hide_render=True
in_game('far',[('crane',-9,8,0),('turbine',1.5,5,17),('pump',-2.4,3,0),
     ('desk-control',5.5,3,-20),('tank',-4,2,0),('cable-drum',-6,2,45),
     ('switchgear',9,4,0),('ducts',-11,4,10),('pipe-valve',7.4,2,30),
     ('pipe-straight',14,12,0),('pipe-bend',10.6,2,0)],(0,-13,1.65),(0,5,3))
in_game('aisle',[('turbine',0,0,0),('cable-drum',3,-.5,25),('tank',-3.55,.22,0),
     ('pump',4.65,0,0),('pipe-bend',-4.4,-1,0)],(-1.25,-4.45,1.66),(0,0,1.24))
in_game('near',[('desk-control',0,0,0),('switchgear',0,1.17,0)],(-.56,-1.06,1.64),(0,0,.93))
print('Round trip verified.')
