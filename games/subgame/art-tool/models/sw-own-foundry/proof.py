"""Blender review contact sheet. Assemble each angle in a single emission pass."""
from choreography import *
import bpy
def flat_material(asset,id_):
    path=os.path.abspath('tmp/'+id_+'.jpg')
    with open(path,'wb') as fp:fp.write(asset.img())
    mat=bpy.data.materials.new(id_)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(path)
    emission=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tex.outputs['Color'],emission.inputs[0])
    mat.node_tree.links.new(emission.outputs[0],out.inputs['Surface'])
    return mat
def grid(gl):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=2;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Charcoal')
    sc.world.color=(.037,.056,.073)
    cam=bpy.data.cameras.new('Review')
    sc.camera=bpy.data.objects.new('Review',cam)
    sc.collection.objects.link(sc.camera);cam.type='ORTHO'
    sc.camera.location=(0,0,12)
    cam.ortho_scale=36
    sc.render.resolution_x=3456;sc.render.resolution_y=3456
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=os.path.abspath('tmp/blender.png')
    hero=gl.meshes[0]
    def obj(m,verts,mat):
        me=bpy.data.meshes.new(mat.name)
        me.from_pydata(verts.tolist(),[],m['F'].tolist())
        uv=me.uv_layers.new()
        U=m['U'][m['F']].copy();U[:,:,1]=1-U[:,:,1]
        uv.data.foreach_set('uv',U.astype('f').ravel())
        me.materials.append(mat)
        ob=bpy.data.objects.new(mat.name,me)
        sc.collection.objects.link(ob)
    field=flat_material(gl,'field')
    for i,n in enumerate(names):
        wep=File(tools[i])
        mat=flat_material(wep,tools[i])
        for j,t in enumerate(np.linspace(0,ends[i],12)):
            f=gl.pose(n,t)
            meshes=[(hero,points(hero,f),field)]
            for u,m in enumerate(wep.meshes):
                if u==1 and t>.78:continue
                P=prop(m,f)
                if i==1 and t>.72:P=v(0,1.2,.45)+m['P']@shaft(0,90,180).T
                meshes.append((m,P,mat))
            for k,(ang,el) in enumerate([(90,3),(0,3),(146,11)]):
                M=yaw(ang)@pitch(-el)@np.stack([-X,Z,Y],1)
                view=[(m,p@M,material) for m,p,material in meshes]
                P=np.vstack([p for m,p,material in view]);center=.5*(P.max(0)+P.min(0))
                offset=v(3*j-16.5,16.5-9*i-3*k,0)
                for m,p,material in view:obj(m,(p-center)*1.02+offset,material)
    bpy.ops.render.render(write_still=True)
