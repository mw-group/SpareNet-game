import bake
img=bpy.data.images.load(os.path.abspath('tmp/league.jpg')) if 'reuse' in args else bake.bake(mesh,1 if 'fast' in args else 2)
mat=bpy.data.materials['wax']
if not mat.node_tree: mat.use_nodes=True
nt=mat.node_tree
nt.nodes.clear()
node=nt.nodes.new('ShaderNodeTexImage')
node.image=img
nt.nodes.active=node
emit=nt.nodes.new('ShaderNodeEmission')
nt.links.new(node.outputs['Color'],emit.inputs['Color'])
out=nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(emit.outputs[0],out.inputs[0])
mesh.materials.append(mat)
init_render('TEXTURE')
for i,a in enumerate([0,pi/2,pi,.69,-pi/2,-2.4]):
    render('look'+str(i),a,w=590,r=900)
render('face',.15,(0,-.02,1.16),.55,890,710,.015)
exec(open('motion.py').read())
if 'reuse' not in args or 'export' in args:
    import glb
    glb.dump(mesh)
if 'close' in args:
    for ii,aa in enumerate([0,1,1.56,2.3]):render('close'+str(ii),aa,(.34,-.012,.41),.207,415,420,-.1)
if not args or 'sheet' in args:exec(open('sheet.py').read())
