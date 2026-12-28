exec(open('motion.py').read())
if 'arms' in args:
    snapshots([('attack',9,0,-1,0),('attack',10,-51,0,0),('idle',1,0,1,0)])
    cam_render('arms.png',[],[],1800,650,3,1.27,0)
if not any(k in args for k in ('arms','motion')):
    import glb
    glb.package(obs)
    glb.verify()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb.destination))
    rig=bpy.data.objects['drip']
    actions={a.name:a for a in bpy.data.actions}
    obs=[bpy.data.objects[k] for k in ('body','glow')]
    for o in obs:
        nt=o.data.materials[0].node_tree
        nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    exec(open('distance.py' if 'far' in args else 'sides.py' if 'sides' in args else 'sheet.py').read())
