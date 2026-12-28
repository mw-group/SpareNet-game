import paint
from mathutils.bvhtree import BVHTree
def bake():
    # Cosine-weighted hemispherical visibility, with a soft distance falloff.
    vs=np.array([v.co[:] for v in mesh.vertices]);ns=np.array([v.normal[:] for v in mesh.vertices])
    fs=[tuple(p.vertices) for p in mesh.polygons]
    tree=BVHTree.FromPolygons(vs,fs,all_triangles=True)
    occ=[]
    samples=144
    i=np.arange(samples)
    a=2.39996323*i
    z=(i+.5)*2/samples-1
    sphere=np.stack((np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z),axis=1)
    for j,(p,n) in enumerate(zip(vs,ns)):
        co=p+n*.002
        w=sphere@n
        ambient=0
        for d in np.where(w>0)[0]:
            dist=tree.ray_cast(co,sphere[d],.32)[3]
            if dist is not None:ambient+=w[d]*(1-dist/.32)**1.12
        occ.append(ambient*4/samples)
    cols=paint.generate(ns,np.array(occ),1 if 'draft' in args else 2)
    data=np.ones((1024,1024,4),np.float32)
    data[:,:,:3]=np.where(cols<.04045,cols/12.92,((cols+.055)/1.055)**2.4)
    im=bpy.data.images.new('Saffron',width=1024,height=1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(data.ravel());im.update()
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
    im.save_render(D+'/tmp/saffron.jpg',scene=sc)
    sc.render.image_settings.file_format='PNG'
    bpy.data.images.remove(im)
if 'cache' not in args:bake()
img=bpy.data.images.load(D+'/tmp/saffron.jpg')
uvmap=mesh.uv_layers.new(name='Paint')
for p,(f,n,uv) in zip(mesh.polygons,s.F):
    assert set(p.vertices)==set(f)
    coords=paint.layout(n,uv)/1024.
    for j in p.loop_indices:
        uvmap.data[j].uv=coords[f.index(mesh.loops[j].vertex_index)]
mat=bpy.data.materials['wax']
mat.use_nodes=True
nodes=mat.node_tree.nodes
nodes.clear()
tex=nodes.new('ShaderNodeTexImage')
tex.image=img
bsdf=nodes.new('ShaderNodeBsdfPrincipled')
bsdf.inputs['Roughness'].default_value=.75
outnode=nodes.new('ShaderNodeOutputMaterial')
mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
mat.node_tree.links.new(bsdf.outputs[0],outnode.inputs[0])
nodes.active=tex
mesh.materials.append(mat)
sd.light='FLAT';sd.color_type='TEXTURE'
sc.world.color=(.90,.858,.761)
if 'preview' in args:
    stage("look",[(0,3),(90,0),(180,12),(-135,42),(36,7),(0,90)],2,1840,1720,3.22,(0,-.434,.42))
    stage("team",[(0,4),(152,37),(180,45),(52,19)],2,1330,535,5.54,(0,-.434,.39))
else:exec(open('package.py').read())
