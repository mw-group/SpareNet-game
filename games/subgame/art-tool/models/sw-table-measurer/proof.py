import bpy, os
from rig import *
from mathutils import Vector
def setup():
    global scene,cam,mat,base_meshes
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.samples=3;scene.cycles.use_denoising=False
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard';scene.render.resolution_percentage=100
    scene.render.fps=30
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('Study',bpy.data.cameras.new('Study'))
    scene.collection.objects.link(cam);scene.camera=cam
    scene.render.filter_size=1.;scene.cycles.max_bounces=0
    w=G['bufferViews'][G['images'][0]['bufferView']]; off=w.get('byteOffset',0)
    with open('tmp/paper.jpg','wb') as a:a.write(B[off:off+w['byteLength']])
    tex=bpy.data.images.load(os.path.abspath('tmp/paper.jpg'))
    def emission(name,c):
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        em=nodes.new('ShaderNodeEmission')
        nt=mat.node_tree.links
        if c is None:
            img=nodes.new('ShaderNodeTexImage');img.image=tex
            nt.new(img.outputs['Color'],em.inputs['Color'])
        else:em.inputs['Color'].default_value=(*((np.array(c)/255+.055)/1.055)**2.4,1)
        nt.new(em.outputs['Emission'],nodes['Material Output'].inputs['Surface'])
        return mat
    mat=emission('Oiled cloth',None)
    base_meshes=[]
    for m in models:
        me=bpy.data.meshes.new(m.name)
        me.from_pydata(m.p.tolist(),[],m.f.tolist())
        uv=me.uv_layers.new()
        uv.data.foreach_set('uv',(m.uv*[1,-1]+[0,1]).astype('f').ravel())
        me.materials.append(mat);base_meshes.append(me)
    for i,(p,d,c) in enumerate([((0,620,342),(900,500,36),(149,116,87)),*(( (x,y,162),(47,47,324),(122,94,77)) for x in (-400,400) for y in (436,804)),((0,550,400),(176,176,80),(148,179,165))]):
        me=bpy.data.meshes.new('preview')
        corners=np.array([[x,y,z] for z in [-1,1] for y in [-1,1] for x in [-1,1]])*np.array(d)/2+p
        me.from_pydata(corners.tolist(),[],[[0,1,3,2],[4,6,7,5],[0,4,5,1],[1,5,7,3],[2,3,7,6],[0,2,6,4]])
        for j,shade in enumerate([.74,1.,.8,.65,.85,.67]):
            me.materials.append(emission('proxy',np.array(c)*shade))
            me.polygons[j].material_index=j
        base_meshes.append(me)
def mosaic(path,views,cols,w,h,samples=3):
    rows=(len(views)+cols-1)//cols
    cam.location=(0,-8,0);cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO';cam.data.ortho_scale=max(cols,rows*h/w)
    scene.render.resolution_x=w*cols;scene.render.resolution_y=h*rows
    scene.cycles.samples=samples
    objects=[]
    for j,item in enumerate(views):
        palette,a,e,size,c,props,*dist=item
        # Camera position in artist coordinates, elevation positive above the floor
        orient=pitch(e)@yaw(-a)
        for k,src in enumerate(base_meshes):
            if k>=3 and not props:continue
            p=deform(models[k],palette) if k<3 else np.array([x.co[:] for x in src.vertices])
            q=(p-c)@orient.T
            if dist:
                # Perspective projection for matching a physical camera in tiled views
                q[:,[0,2]]*=dist[0]/(dist[0]-q[:,1:2])
            q[:,1]*=-1
            q/=size
            q+=v(j%cols-(cols-1)*.5,0,((rows-1)*.5-j//cols)*h/w)
            me=src.copy()
            me.vertices.foreach_set('co',q.astype('f').ravel());me.update()
            ob=bpy.data.objects.new('view',me)
            scene.collection.objects.link(ob);objects.append(ob)
    scene.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
    for ob in objects:
        d=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(d)
def study(pal,path):
    mosaic(path,[(pal,a,e,scale,v(0,y,465),b) for a,e,scale,y,b in [(0,8,1240,130,0),(90,4,1470,230,1),(-90,9,1470,230,1),(-38,19,1440,220,1),(180,4,1200,120,0),(18,65,1450,223,0)]],3,590,570,4)
def hero(pa,sz=1340):
    # Above and behind a 1.80 m player standing at Y=2.5 m.
    c=v(0,270,314)
    camera=v(0,2810,2080)
    a=np.degrees(np.arctan2(camera[2]-c[2],camera[1]-c[1]))
    return (pa,0,a,sz,c,True,norm(camera-c))
def strip(frames,version=''):
    times=list(range(0,180,15))
    panels=[[ (frames[t],0,6,1210,v(10,233,435),True) for t in times],
        [(frames[t],90,2,1420,v(0,251,462),True) for t in times],
        [hero(frames[t],1580) for t in times]]
    mosaic('strip'+version,sum(panels,[]),6,383,361,3)
def prints(frames):
    strip(frames)
    main=frames[0]
    for path,pa,a,e,sz,c,props,w,h in [
      ('portrait',main,-13,16,1355,(0,158,372),False,1700,1540),
      ('gaze',frames[108],54,11,602,(0,252,760),False,1440,820),
      ('lap',main,-15,24,708,(0,271,298),False,1440,720),
      ('front',main,0,4,1150,(23,197,451),False,820,820),
      ('side',main,90,3,1440,(0,246,466),True,910,820),
      ('rear',main,180,6,1170,(12,200,461),False,820,820),
      ('turn',main,40,17,1650,(0,225,461),True,910,820)]:
        mosaic(path,[(pa,a,e,sz,v(*c),props)],1,w,h,6)
    mosaic('game',[(main,-88,5,2380,v(0,239,452),True,3500)],1,920,550,5)
    mosaic('black',[(frames[t],90,0,1450,v(0,243,465),False) for t in range(0,180,15)],12,293,220,3)
