def previews():
    global material
    writepic('tmp/art.jpg',atlas)
    im=bpy.data.images.load(os.path.abspath('tmp/art.jpg'))
    material=bpy.data.materials.new('paint')
    material.use_nodes=True
    T=material.node_tree; T.nodes.clear()
    e=T.nodes.new('ShaderNodeEmission');o=T.nodes.new('ShaderNodeOutputMaterial');a=T.nodes.new('ShaderNodeTexImage');a.image=im
    T.links.new(a.outputs[0],e.inputs[0])
    # Reproduce glTF's single-sided surfaces, even in the view from below.
    geo=T.nodes.new('ShaderNodeNewGeometry')
    blend=T.nodes.new('ShaderNodeMixShader')
    clear=T.nodes.new('ShaderNodeBsdfTransparent')
    T.links.new(geo.outputs['Backfacing'],blend.inputs[0])
    T.links.new(e.outputs[0],blend.inputs[1]);T.links.new(clear.outputs[0],blend.inputs[2])
    T.links.new(blend.outputs[0],o.inputs[0])
    for m in models.values():
        m.materials.append(material);m.materials.append(material)
    sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.cycles.transparent_max_bounces=8
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.cameras.new('ortho');cam.type='ORTHO'
    sc.camera=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,0,180);cam.clip_end=400
    sc.world=bpy.data.worlds.new('studio')
def show(file,items,w,h):
    obs=[]
    from mathutils import Matrix
    for name,x,y,scale,az,elev,center,offset in items:
        m=Matrix.Translation(((x-w/2)/w,(h/2-y)/w,0)) @ Matrix.Scale(scale/w,4) @ Matrix.Rotation(radians(elev-90),4,'X') @ Matrix.Rotation(radians(-az),4,'Z') @ Matrix.Translation(Vector(offset)-Vector(center))
        o=bpy.data.objects.new(name,models[name]);sc.collection.objects.link(o);o.matrix_world=m;obs.append(o)
    sc.camera.data.ortho_scale=max(w,h)/w
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
    bpy.ops.render.render(write_still=True)
    for o in obs:bpy.data.objects.remove(o,do_unlink=True)
def review():
    for n,m in models.items():
        if n not in args and 'review' not in args:continue
        P=soup[n][0]; b=P.min((0,1));t=P.max((0,1));c=(t+b)/2
        scale=min(480/max((t-b)[:2]),540/(t[2]-b[2]))
        front=180 if n.startswith('hall') or n=='door-hall' else 0
        items=[]
        for i,(az,el) in enumerate([(0,5),(90,7),(180,6),(270,5),(35,19),(210,38)]):
            items.append((n,i%3*600+300,i//3*640+315,scale*(.83 if i>3 else 1),az+front,el,c,(0,0,0)))
        show(n,items,1800,1280)
def walk_through():
    cam=sc.camera
    cam.data.type='PERSP'
    sc.cycles.samples=6
    sc.render.resolution_x=1350
    sc.render.resolution_y=838
    for name,parts,eye,target,lens in [
            ('sorting-room',['hall','hall-roof'],(1.47,3.52,1.7),(.15,-3.8,3.04),28),
            ('timbers',['hall','hall-roof'],(.1,1.49,1.7),(-.1,.07,5.06),14),
            ('masonry',['hall'],(-.36,3.26,2.55),(0,-4.21,3.35),30),
            ('quoins',['hall','door-hall','hall-roof'],(8.2,11.62,2.02),(2.8,5.08,2.69),33),
            ('return',['hall-far'],(2,-3.1,5.56),(0,5.39,5.81),54)]:
        obs=[]
        for part in parts:
            ob=bpy.data.objects.new(part,models[part]);sc.collection.objects.link(ob)
            if part=='door-hall':ob.location.y=5
            obs.append(ob)
        cam.location=eye;cam.data.lens=lens
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
        for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)
previews()
run("export.py")
review()
run('studio.py')
run("verify.py")
if 'walk' in args or 'review' in args:walk_through()
