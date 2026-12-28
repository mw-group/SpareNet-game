# Reimport the actual delivery. Render straight from the embedded JPEG.
def gallery():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global ob,arm,mesh,sc,mat
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/lh-supper-cook3.glb'),bone_heuristic='BLENDER')
    ob=bpy.data.objects['soft']; arm=bpy.data.objects['cook3'];mesh=ob.data;mat=mesh.materials[0]
    mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    pose('',0)
    frames=[(204,560,465,0,0,'',0),(607,560,465,90,0,'',0),(995,560,465,180,0,'',0),(1384,551,465,-38,10,'',0)]
    frames.extend([(138+265*i,915,237,a,e,n,t) for i,(a,e,n,t) in enumerate([
        (16,12,'chop',.05),(-35,24,'scrub',.76),(42,12,'hold',.34),(205,25,'haul',.34),(-42,13,'walk',.27),(-14,9,'glad',.5)])])
    preview('out/sheet.png',1600,966,frames,[233,242,239],[(597,[199,222,223])])
    # distance study at 6, 7, 8, 9 metres and a 46-degree vertical FOV
    preview('game.png',1200,450,[(160+300*i,320,1080/(2*d*tan(radians(23))),a,38,n,t) for i,(d,a,n,t) in enumerate([
        (6,22,'idle',0),(7,-42,'chop',.25),(8,150,'haul',.39),(9,10,'glad',.79)])],[162,208,212])
gallery()
