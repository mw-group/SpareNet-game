import bpy
from make import clear, camera, snap
from tailoring import Pattern

def relief():
    scene=clear()
    ob=Pattern().object()
    mat=bpy.data.materials.new('clay')
    mat.use_nodes=True
    n=mat.node_tree.nodes
    link=mat.node_tree.links.new
    ao=n.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value=.08
    ao.samples=8
    geo=n.new('ShaderNodeNewGeometry')
    dot=n.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(-.36,-.37,.65)
    link(geo.outputs['Normal'],dot.inputs[0])
    add=n.new('ShaderNodeMath')
    add.operation='ADD'
    add.inputs[1].default_value=.54
    link(dot.outputs[1],add.inputs[0])
    mult=n.new('ShaderNodeMath')
    mult.operation='MULTIPLY'
    link(add.outputs[0],mult.inputs[0])
    link(ao.outputs['AO'],mult.inputs[1])
    em=n.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.13,.45,.32,1)
    link(mult.outputs[0],em.inputs[1])
    link(em.outputs[0],n.get('Material Output').inputs[0])
    ob.data.materials.append(mat)
    for look,aim,span,name in [((.2,-2,1.47),(1.24,.62,.005),.36,'corner'),((-.8,-2,1),(0,.64,.005),.38,'middle'),((2,-3,1.9),(0,0,0),3.06,'full')]:
        camera(scene,look,span,1000,610,aim)
        snap(scene,'tmp/clay-'+name+'.png')
