"""Soft warm overhead light and a cool counterlight. The proof switch bypasses all lighting."""
def material(tex):
    mat=bpy.data.materials.new(tex);mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    def node(kind):return nt.nodes.new('ShaderNode'+kind)
    def link(a,b):nt.links.new(a,b)
    def texture(suffix):
        n=node('TexImage')
        n.image=bpy.data.images.load(str(ROOT/'tmp'/(tex+suffix+'.jpg')))
        if suffix:n.image.colorspace_settings.name='Non-Color'
        return n.outputs[0]
    col=texture('');nr=texture('-normal');orm=texture('-orm')
    out=node('OutputMaterial');bs=node('BsdfPrincipled');em=node('Emission')
    normal=node('NormalMap');link(nr,normal.inputs['Color'])
    link(normal.outputs[0],bs.inputs['Normal'])
    split=node('SeparateColor');link(orm,split.inputs[0])
    link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
    cavity=node('MixRGB');cavity.blend_type='MULTIPLY';cavity.inputs[0].default_value=.25
    link(col,cavity.inputs[1]);link(split.outputs[0],cavity.inputs[2])
    link(cavity.outputs[0],bs.inputs['Base Color']);link(col,em.inputs[0])
    link(bs.outputs[0],out.inputs[0])
    return mat
def flat(toggle):
    for mat in (metal,clothmat):
        nt=mat.node_tree
        def find(key):return next(n for n in nt.nodes if n.type==key)
        nt.links.new(find('EMISSION' if toggle else 'BSDF_PRINCIPLED').outputs[0],find('OUTPUT_MATERIAL').inputs[0])
    sc.cycles.samples=5 if toggle else 10
    sc.cycles.use_denoising=not toggle
def lighting():
    sc.world=bpy.data.worlds.new('Vault')
    sc.world.color=(.47,.52,.59)
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.44,.505,.59,1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.66
    for pos,sz,color,power in [((-840,-450,980),1050,(1,.845,.678),24),((510,700,610),800,(.76,.88,1),18),((980,-540,-180),850,(1,.88,.76),10),((-220,950,150),490,(.84,.89,1),6)]:
        lamp=bpy.data.lights.new('Scrim','AREA');lamp.energy=power*.49e6;lamp.shape='DISK';lamp.size=sz;lamp.color=color
        o=bpy.data.objects.new('softbox',lamp);sc.collection.objects.link(o)
        o.location=pos;o.rotation_euler=(V((0,126,-80))-V(pos)).to_track_quat('-Z','Y').to_euler()
    sc.cycles.max_bounces=2
    sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1
    flat(False)
