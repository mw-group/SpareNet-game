def setup():
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.cycles.transparent_max_bounces=10
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.33,.315,.30,1)
    camera=bpy.data.cameras.new('Check')
    camera.type='ORTHO'
    ob=bpy.data.objects.new('Check',camera)
    sc.collection.objects.link(ob)
    sc.camera=ob
def view(name,angle,h,w,scale,z,tilt=0,samples=4,xx=0,yy=0):
    ob=sc.camera
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=samples
    ob.data.ortho_scale=scale*max(w,h)/h
    ob.rotation_euler=(rad(90-tilt),0,rad(angle))
    ob.location=Vector((xx,yy,z))+ob.rotation_euler.to_matrix()@Vector((0,0,5))
    sc.render.filepath=str(DIR/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
def panel(views,name):
    save_pixels('tmp/'+name+'.png',np.concatenate([pixels('tmp/'+n+'.png') for n in views],1))
setup()
def mat(name,atlas,glass=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;nodes.clear()
    links=m.node_tree.links
    out=nodes.new('ShaderNodeOutputMaterial')
    t=nodes.new('ShaderNodeTexImage')
    t.image=bpy.data.images.load(str(DIR/('tmp/'+atlas+'-base'+('.jpg' if atlas=='body' else '.png'))),check_existing=True)
    e=nodes.new('ShaderNodeEmission')
    links.new(t.outputs[0],e.inputs[0])
    shader=e.outputs[0]
    if glass:
        g=nodes.new('ShaderNodeBsdfTransparent')
        mix=nodes.new('ShaderNodeMixShader')
        links.new(t.outputs[1],mix.inputs[0]);links.new(g.outputs[0],mix.inputs[1]);links.new(shader,mix.inputs[2])
        shader=mix.outputs[0]
    links.new(shader,out.inputs[0])
    return m
def assign(ob,isfar):
    me=ob.data
    for name,at,clear in [('Watch','body',False),('head','head',False),('Shield','head',True)]:me.materials.append(mat(name,'far' if isfar else at,clear))
    ids=np.array([2 if r in lens_tags else int(r in portrait_tags) for r in tags],'i')
    me.polygons.foreach_set('material_index',ids[getarr(me.attributes['part'].data,'value',1,'i').ravel()])
assign(body,False)
assign(far,True)
far.hide_render=True
body.hide_render=False
if 'draft' in args or 'test' in args:
    for n,a in enumerate((0,90,180,-90,38)):
        view('v'+str(n),a,980,[430,267,430,267,410][n],1.94,.91)
    panel(['v'+str(n) for n in range(5)],'views')
    for n,a in enumerate((0,38,90)):
        view('h'+str(n),a,530,480,.46,1.61,0,12)
    panel(['h0','h1','h2'],'faces')
    view('glove',55,560,535,.33,.91,5,8,.36,-.057)
    view('belt',41,560,645,.47,1.05,8,8,0,-.01)
    view('knee',-66,560,480,.54,.68,4,8,-.13,0)
    panel(['glove','belt','knee'],'details')
    body.hide_render=True;far.hide_render=False
    for n,a in enumerate((0,75,180,-41)):
        view('d'+str(n),a,720,354,1.95,.91,0,6)
    panel(['d'+str(n) for n in range(4)],'far')
if not args or 'build' in args:
    stage('pack')
    stage('inspect_asset')
    Path('out/notes.md').write_bytes(Path('notes.md').read_bytes())
