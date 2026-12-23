cam=bpy.data.objects.new("Ortho",bpy.data.cameras.new("Layout"))
sc.collection.objects.link(cam)
sc.camera=cam
def card(name,deg,elev=0,w=800,h=640,width=10.35,target=(0,0,3.09),distance=0):
    a,b=np.radians([deg,elev])
    aim=Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    cam.location=Vector(target)+aim*(distance or 30)
    cam.rotation_euler=(-aim).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=4000
    cam.data.type='PERSP' if distance else 'ORTHO'
    if distance:cam.data.lens=distance*36/width
    cam.data.ortho_scale=width
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
def floor():
    bpy.ops.mesh.primitive_plane_add(size=6000)
    g=bpy.context.object
    return g
def clay():
    g=floor()
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='STUDIO'
    sc.display.shading.color_type='SINGLE'
    sc.display.shading.show_cavity=True
    sc.display.shading.cavity_type='BOTH'
    sc.display.shading.show_shadows=True
    sc.display.render_aa='8'
    card('clay',36,14,1000,800,11.9)
    card('rear',-140,20,1000,800,11.9)
    bpy.data.objects.remove(g,do_unlink=True)
    sc.render.engine='CYCLES'
def stage():
    g=floor()
    g.data.materials.append(mat('Paper',image))
    nt=g.data.materials[0].node_tree
    nt.nodes.remove(nt.nodes.get('Image Texture'))
    col=(.917,.842,.723,1)
    nt.nodes.get('Emission').inputs[0].default_value=col
    sc.render.film_transparent=False
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get("Background").inputs[0].default_value=col
    return g
def compare():
    g=stage()
    for o in (near,far):
        near.hide_render=o!=near; far.hide_render=o!=far
        sc.cycles.samples=5
        card(o.name+'A',-25,1.65,500,320,32,(0,0,3.1),60)
        card(o.name+'B',134,5,500,320,32,(0,0,3.1),60)
    card('lod',33,11,750,600,12)
    near.hide_render=False;far.hide_render=True
    card('knock',-9,1,880,680,3.4,(-1.42,-2.71,1.36),2.45)
    card('panes',24,11,880,680,3.4,(1.51,-2.85,1.35),2.55)
    bpy.data.objects.remove(g,do_unlink=True)
def sheet():
    # Neutral cyclorama & painted grounding shadow. Neither enters the GLBs.
    far.hide_render=True;near.hide_render=False
    sc.render.film_transparent=False
    sc.world.use_nodes=True
    paper=np.array([250.,241.,226.])
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*srgb(paper/255),1)
    bpy.ops.mesh.primitive_plane_add(size=160)
    g=bpy.context.object
    y,x=np.mgrid[0:600,0:600].astype('f')
    x=(x-299.5)/30;y=(299.5-y)/30
    def dist(x,y,a,b):
        return np.hypot(np.maximum(abs(x)-a,0),np.maximum(abs(y)-b,0))
    d=dist(x,y,3.521,2.736)
    e=dist(x+1.47,y+3.04,1.038,.418)
    falloff=.58*np.exp(-np.minimum(d,e)*4.5)+.19*np.exp(-d*1.45)
    ground=lerp(paper,np.array([58,26,41]),falloff)
    g.data.materials.append(mat('Parchment',save('tmp/ground',ground)))
    for loop in g.data.uv_layers.active.data:
        loop.uv=(loop.uv-Vector((.5,.5)))*8+Vector((.5,.5))
    g.data.materials[0].node_tree.nodes.get("Image Texture").extension='EXTEND'
    sc.cycles.samples=20
    sc.render.filter_size=1.32
    card("01",0,4.3,800,650,9.32,(0,0,3.057))
    card("02",90,1.9,800,650,9.32,(0,0,3.057))
    card("03",180,5.3,800,650,9.32,(0,0,3.057))
    card("04",31,12.7,800,650,11.58,(0,0,2.987))
    save('out/sheet',np.concatenate([np.concatenate([load('tmp/0'+str(i)) for i in row],1) for row in ((1,2),(3,4))]))
    bpy.data.objects.remove(g,do_unlink=True)
def inspect_files():
    # Final check from exported bytes, with culling & the embedded image
    for ob in list(sc.objects):
        if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    for key in ('','-far'):
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/village-house'+key+'.glb'))
        objects=[o for o in sc.objects if o.type=='MESH']
        for ob in objects:
            for ma in ob.data.materials:
                tree=ma.node_tree
                shade=tree.nodes.new('ShaderNodeEmission')
                im=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
                out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
                tree.links.new(im.outputs[0],shade.inputs[0])
                tree.links.new(shade.outputs[0],out.inputs[0])
        g=stage()
        sc.cycles.samples=10
        if not key:
            card('left-final',-118,10,1040,780,12.2)
            card('walk',-30,-7,940,690,12.88,(0,0,3.0),12)
        card('horizon'+key,27,2,500,265,56,(0,0,3.18),100)
        card('switch'+key,27,1,600,320,34,(0,0,3.14),60)
        for ob in objects+[g]:bpy.data.objects.remove(ob,do_unlink=True)
