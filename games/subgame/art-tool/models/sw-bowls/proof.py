import os,bpy,numpy as np,math
from mathutils import Vector
def render(D,evaluate,stage):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0;sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'));sc.collection.objects.link(cam);sc.camera=cam
    mat=bpy.data.materials.new('Wash')
    mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear()
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/ink.jpg'))
    em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tex.outputs[0],em.inputs['Color'])
    mat.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
    obs=[]
    def pose(n,t):
        for i,(V,kind) in enumerate(zip(evaluate(n,t),('body','table'))):
            verts=(V*np.array([-.001,-.001,.001])).astype('f')
            if len(obs)<2:
                F,tag,st,uv,N=D[kind]
                me=bpy.data.meshes.new(kind);me.from_pydata(verts,[],F)
                me.materials.append(mat)
                me.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
                ob=bpy.data.objects.new(kind,me);sc.collection.objects.link(ob);obs.append(ob)
            else:
                me=obs[i].data;me.vertices.foreach_set('co',verts.ravel());me.update()
    def shot(fn,w,h,angle,elev,width,target=(0,-.1,.51),eye=None,body=False):
        sc.render.resolution_x=w;sc.render.resolution_y=h
        cam.data.type='PERSP' if eye else 'ORTHO'
        a=math.radians(angle);e=math.radians(elev)
        cam.data.ortho_scale=width*max(1,h/w)
        cam.location=Vector(eye) if eye else Vector(target)+Vector([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)])*4
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        if fn in ('three','front','side','other','back'):
            # Frame the actual projected geometry, including the far ends of the plank.
            R=np.array(cam.rotation_euler.to_matrix())
            xy=np.stack([v.co[:] for ob in obs for v in ob.data.vertices])@R
            center=(xy.min(0)+xy.max(0))*.5
            delta=xy.max(0)-xy.min(0)
            cam.location=Vector(R@(center+[0,0,4]))
            cam.data.ortho_scale=max(1,h/w)*max(delta[0],delta[1]*w/h)*1.095
        if eye:cam.data.lens=36*(Vector(target)-cam.location).length/width
        obs[1].hide_render=body
        sc.render.filepath=os.path.abspath('tmp/'+fn+'.png')
        bpy.ops.render.render(write_still=True)
    pose('talk',0)
    shot('front',920,670,0,8,1.65)
    shot('side',820,660,90,4,1.62)
    shot('other',820,660,-90,4,1.62)
    shot('back',840,640,180,9,1.68)
    shot('three',1470,1095,33,18,1.94,(-.153,-.239,.506))
    shot('full',675,1080,0,7,.72,(0,.207,.52),body=True)
    shot('meeting',1000,810,0,0,2.16,(0,-.24,.51),(0,-2.5,1.58))

    pose('talk',16)
    shot('portrait',930,1095,-15,14,.392,(.023,.178,.854))
    if stage=='check':
        for n,keys in [('stay',[22,39,49,59,65,78,101,118]),('talk',[28,51,61,70]),('give',[13,22,27,39,51]),('flinch',[5,12,21])]:
            for t in keys:
                pose(n,t)
                shot(n+str(t),535,490,(-25 if t%2 else 36),21,1.24,(0,-.2,.572))

    if stage in ('render','all'):
        from sequence import selection
        for n,keys in selection.items():
            a,e={'stay':(-17,21),'talk':(-15,16),'give':(-27,14),'flinch':(20,11)}[n]
            for t in keys:
                pose(n,t)
                shot(n+str(t),432,486,a,e,1.07,(.005,-.177,.617))
        # Separate close-ups show the actual texture on the working hands.
        pose('give',39)
        shot('offering',732,455,16,27,.495,(-.015,-.513,.557))
        pose('stay',62)
        shot('wiping',732,455,-23,29,.46,(-.012,-.458,.487))
