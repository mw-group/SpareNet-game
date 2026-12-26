"""Place skinned samples from the exported GLB in one emission-only proof scene."""
import bpy
from motion import *
from layout import *
from mathutils import Matrix
def studio(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gl=GL(path)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=5;sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.render.resolution_x=W*2;sc.render.resolution_y=H*2
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    bpy.context.collection.objects.link(cam)
    cam.data.type='ORTHO';cam.data.ortho_scale=H*.01
    cam.location=(W*.005,H*.005,15);sc.camera=cam
    base=[]
    for index,o in enumerate(gl.meshes):
        path=os.path.abspath('tmp/proof-'+str(index)+'.jpg')
        open(path,'wb').write(gl.img(index))
        tex=bpy.data.images.load(path)
        m=bpy.data.materials.new('Pigment');m.use_nodes=True
        ns=m.node_tree.nodes;ns.clear()
        out=ns.new('ShaderNodeOutputMaterial')
        em=ns.new('ShaderNodeEmission')
        im=ns.new('ShaderNodeTexImage');im.image=tex
        m.node_tree.links.new(im.outputs['Color'],em.inputs['Color'])
        m.node_tree.links.new(em.outputs[0],out.inputs[0])
        me=bpy.data.meshes.new('baked')
        me.from_pydata(o['P'].tolist(),[],o['F'].tolist())
        uv=o['U'][o['F']].copy();uv[:,:,1]=1-uv[:,:,1]
        me.uv_layers.new().data.foreach_set('uv',uv.flatten())
        me.materials.append(m)
        base.append(me)
    def place(i,pts,x,y,scale):
        me=base[i].copy()
        ob=bpy.data.objects.new('proof',me)
        bpy.context.collection.objects.link(ob)
        verts=pts*scale*.01+v(.01*x,.01*(H-y),0)
        me.vertices.foreach_set('co',verts.astype('f').ravel())
        me.update()
    def view(f,az,el,x,w,y,height,maxscale,pad=6):
        M=yaw(az)@pitch(-el)
        projection=np.column_stack((-M@X,M@Z,M@Y))
        vv=[points(o,f)@projection for o in gl.meshes]
        p=np.vstack(vv);lo=p.min(0);hi=p.max(0)
        scale=min(maxscale,(w-2*pad)/(hi[0]-lo[0]),height/hi[1])
        center=x+w/2-scale*(hi[0]+lo[0])/2
        for i,a in enumerate(vv):place(i,a,center,y,scale)
    for x,w,a,e,name in hero:view(gl.pose('pole-light1',0),a,e,x,w,432,323,188,11)
    pole=GL('refs/sw-pole.glb')
    p=pole.arr(0)
    place(1,np.column_stack((p[:,1]-.55,p[:,0],-p[:,2])),1385,48,151)
    for row,(n,T) in enumerate(duration.items()):
        for col,t in enumerate(np.linspace(0,T,12)):
            view(gl.pose('pole-'+n,t),90,0,32+col*128,128,top+block*row+151,105,62,5)
    sc.render.filepath=os.path.abspath('tmp/frames.png')
    bpy.ops.render.render(write_still=True)
