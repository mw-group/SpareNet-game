def setup(pbr):
    for (g,index),m in page_mats.items():
        m.use_nodes=True
        maps=images[g]
        t=m.node_tree;t.nodes.clear();new=t.nodes.new;link=t.links.new
        def tex(i):
            node=new('ShaderNodeTexImage');node.image=maps[i];node.interpolation='Linear'
            return node.outputs
        img=tex(0)
        if not pbr or index==2:
            emit=new('ShaderNodeEmission');link(img[0],emit.inputs[0]);sur=emit.outputs[0]
        else:
            bs=new('ShaderNodeBsdfPrincipled');sur=bs.outputs[0]
            norm=new('ShaderNodeNormalMap');link(tex(1)[0],norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
            channels=new('ShaderNodeSeparateColor');link(tex(2)[0],channels.inputs[0])
            link(channels.outputs[1],bs.inputs['Roughness']);link(channels.outputs[2],bs.inputs['Metallic'])
            mul=new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.7
            link(img[0],mul.inputs[1]);link(channels.outputs[0],mul.inputs[2]);link(mul.outputs[0],bs.inputs['Base Color'])
        a=new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.45
        mx=new('ShaderNodeMixShader');link(new('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1 if index==1 else 2])
        if index==1:
            link(img[1],a.inputs[0]);link(a.outputs[0],mx.inputs[0]);link(sur,mx.inputs[2])
        else:link(new('ShaderNodeNewGeometry').outputs['Backfacing'],mx.inputs[0]);link(sur,mx.inputs[1])
        link(mx.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
