def mapped(name,images):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    def node(key):return nt.nodes.new('ShaderNode'+key)
    def wire(x,y):nt.links.new(x,y)
    bsdf=nt.nodes.get('Principled BSDF')
    bc,nm,orm=[node('TexImage') for i in range(3)]
    for tex,file in zip((bc,nm,orm),images):
        tex.image=bpy.data.images.load(os.path.abspath(file),check_existing=True)
        if tex!=bc:tex.image.colorspace_settings.name='Non-Color'
    split=node('SeparateColor')
    wire(orm.outputs[0],split.inputs[0])
    contact=node('MixRGB');contact.blend_type='MULTIPLY'
    contact.inputs[0].default_value=.65
    wire(bc.outputs[0],contact.inputs[1]);wire(split.outputs[0],contact.inputs[2])
    wire(contact.outputs[0],bsdf.inputs['Base Color'])
    wire(split.outputs[1],bsdf.inputs['Roughness'])
    wire(split.outputs[2],bsdf.inputs['Metallic'])
    normal=node('NormalMap')
    wire(nm.outputs[0],normal.inputs['Color'])
    wire(normal.outputs[0],bsdf.inputs['Normal'])
    return mat
def studio(show=True,samples=12):
    scn.cycles.samples=samples
    scn.cycles.use_denoising=show
    scn.cycles.use_adaptive_sampling=True
    scn.cycles.adaptive_threshold=.033
    scn.cycles.denoiser='OPENIMAGEDENOISE'
    scn.cycles.sample_clamp_indirect=2.
    for p in vm+wm:
        p.me.materials[0]=blued if show else gunmat
    for ob,*_ in arms:
        ob.data.materials[0]=cop if show else armmat
def showcase():
    for ob,*_ in arms:ob.hide_render=True
    studio(True,14)
    bg=[168,165,154]
    views=[comp(ortho(vm,1720,409,angle,1.06),bg) for angle in [(1,.20,.12),(-1,-.08,.04)]]
    for angle,sz,tar in [((-.86,-.88,.49),.324,(0,.113,.031)),((1,-.65,.36),.337,(0,-.18,-.018))]:
        views.append(comp(ortho(vm,1720,670,angle,sz,tar),bg))
    saveimage('tmp/studio.jpg',np.vstack(views))
    animate('idle',0)
    saveimage('tmp/eye.jpg',comp(firstperson(1920,1080),bg))
    animate('aim-idle',0)
    saveimage('tmp/bead.jpg',comp(firstperson(1920,1080),bg)[456:,520:1400])
blued=mapped('Blued steel and walnut',['tmp/field.jpg','tmp/normal.jpg','tmp/orm.jpg'])
armsets=[]
for i in range(3):
    file='tmp/glove%d.jpg'%i
    open(file,'wb').write(imagebytes(a,d,i))
    armsets.append(file)
cop=mapped('Field kit',armsets)
if 'studio' in argv:showcase()
