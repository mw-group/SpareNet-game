img=bpy.data.images.load(str(DIR/'tmp/patrol.png'))
img.name='Patrol'
img.alpha_mode='STRAIGHT'
def material(name,clear=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    o=tree.nodes.new('ShaderNodeOutputMaterial')
    t=tree.nodes.new('ShaderNodeTexImage')
    t.image=img
    e=tree.nodes.new('ShaderNodeEmission')
    join=tree.links.new
    join(t.outputs[0],e.inputs[0])
    shader=e.outputs[0]
    if clear:
        g=tree.nodes.new('ShaderNodeBsdfTransparent')
        mix=tree.nodes.new('ShaderNodeMixShader')
        join(t.outputs[1],mix.inputs[0]);join(g.outputs[0],mix.inputs[1]);join(shader,mix.inputs[2])
        shader=mix.outputs[0]
        mat.surface_render_method='BLENDED'
    join(shader,o.inputs[0])
    return mat
opaque=material('Watch')
lens=material('Shield',True)
me=body.data
me.materials.append(opaque)
me.materials.append(lens)
for p,t in zip(me.polygons,me.attributes['regions'].data):
    if regions[t.value] in ['glass1','glass0','rim']:p.material_index=1
    p.use_smooth=True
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
if 'test' in args:
    for n,a in enumerate((0,90,180,-90,38)):
        view('v'+str(n),a,980,[430,267,430,267,410][n],1.94,.91)
    panel(['v'+str(n) for n in range(5)],'views')
    for n,a in enumerate((0,38,90)):
        view('h'+str(n),a,530,480,.46,1.61,0,12)
    panel(['h0','h1','h2'],'faces')
if 'lod' in args:
    stage('lod')
    for n,a in enumerate((0,75,180,-41)):
        view('d'+str(n),a,720,354,1.95,.91,0,6)
    panel(['d'+str(n) for n in range(4)],'far')
if 'detail' in args:
    view('glove',55,560,535,.33,.91,5,8,.36,-.057)
    view('belt',41,560,645,.47,1.05,8,8,0,-.01)
    view('knee',-66,560,480,.54,.68,4,8,-.13,0)
    panel(['glove','belt','knee'],'details')
if 'build' in args or not args:
    if 'far' not in globals():stage('lod')
    stage('pack')
    if not args or 'verify' in args: stage('inspect_asset')
