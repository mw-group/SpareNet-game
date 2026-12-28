def finish(skins):
    for s in skins:check(s)
    image=bpy.data.images.load(str(TMP/'Hearthvale.jpg'))
    mat=bpy.data.materials.new('Hearthvale')
    mat.use_nodes=True
    mat.use_backface_culling=True
    nt=mat.node_tree
    nt.nodes.clear()
    tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=image
    em=nt.nodes.new('ShaderNodeEmission')
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],out.inputs[0])
    objects=[s.construct(mat) for s in skins]
    if len(objects)==3:deliver(objects,nt,tex,out)
    nt.links.new(em.outputs[0],out.inputs[0])
    back=nt.nodes.new("ShaderNodeNewGeometry")
    trans=nt.nodes.new("ShaderNodeBsdfTransparent")
    shader=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(back.outputs["Backfacing"],shader.inputs[0])
    nt.links.new(em.outputs[0],shader.inputs[1])
    nt.links.new(trans.outputs[0],shader.inputs[2])
    nt.links.new(shader.outputs[0],out.inputs[0])
    import view
    view.show(globals(),objects)
