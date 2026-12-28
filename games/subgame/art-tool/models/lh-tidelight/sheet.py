import bpy,pose, math, numpy as np
from mathutils import Vector,Matrix
from math import radians,pi
def draw(path):
    d,b=pose.readfile(path('out/lh-tidelight.glb'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene;S.render.fps=24
    bpy.ops.import_scene.gltf(filepath=path('out/lh-tidelight.glb'),bone_heuristic='BLENDER')
    arm=next(o for o in S.objects if o.type=='ARMATURE')
    arm.hide_render=True
    M=[bpy.data.objects[m['name']] for m in d['meshes']]
    for ob in M:
        m=ob.data.materials[0]
        m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    for o in S.objects:o.hide_render=True
    S.render.engine='BLENDER_WORKBENCH'
    S.render.film_transparent=True
    sh=S.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_specular_highlight=False;sh.show_shadows=False;sh.show_cavity=False
    S.display.render_aa='16';S.view_settings.view_transform='Standard'
    S.render.resolution_percentage=100;S.render.image_settings.color_mode='RGBA'
    cam=bpy.data.cameras.new('Proof');cam.type='ORTHO'
    camera=bpy.data.objects.new('Viewer',cam);S.collection.objects.link(camera);S.camera=camera
    camera.location=(0,-10,0);camera.rotation_euler[0]=pi/2
    # Use the re-imported GLB, including decoded JPEG and assigned skin weights.
    def skin(act,t):
        tr={k:pose.Q.T@v@pose.Q for k,v in pose.pose(d,b,next((a for a in d['animations'] if a['name']==act),None),t).items()}
        parts=[]
        for ob in M:
            me=ob.data
            pos=np.ones((len(me.vertices),4));pos[:,:3]=np.array([v.co for v in me.vertices])@pose.Q[:3,:3]
            w=np.zeros((len(me.vertices),len(ob.vertex_groups)))
            for v in me.vertices:
                for g in v.groups:w[v.index,g.group]=g.weight
            mat=np.array([tr[g.name] for g in ob.vertex_groups])
            parts.append(np.einsum('ijk,ik->ij',(w@mat.reshape(-1,16)).reshape(-1,4,4),pos)[:,:3]@pose.Q[:3,:3].T)
        return parts
    def bitmap(name,width,height,aa=2):
        S.render.resolution_x=width*aa;S.render.resolution_y=height*aa
        fp=path('tmp/'+name+'.png');S.render.filepath=fp
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(fp)
        z=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(z);bpy.data.images.remove(im)
        z=z.reshape(height*aa,width*aa,4)[::-1]
        z[:,:,:3]*=z[:,:,3:]
        return z.reshape(height,aa,width,aa,4).mean(axis=(1,3))
    def arrange(name,entries,width,height,mag,game=False):
        objects=[];feet=[]
        for X,Y,ang,elev,act,t in entries:
            part=skin(act,t)
            rot=np.array((Matrix.Rotation(radians(elev),3,'X')@Matrix.Rotation(radians(ang),3,'Z')))
            v=np.vstack(part)@rot.T
            x0=(v[:,0].min()+v[:,0].max())*.5
            if not act and ang in (0,180):x0=0
            z0=v[:,2].min()
            sx=(X-.5*width)/mag-x0;sz=(.5*height-Y)/mag-z0
            print('view',ang,act,'bounds',np.round([*(mag*(v[:,0].min()+sx)+width*.5,mag*(v[:,0].max()+sx)+width*.5),height*.5-mag*(v[:,2].max()+sz)]))
            if game:sx=0;sz=-1.10
            for o,p in zip(M,part):
                me=o.data.copy()
                me.vertices.foreach_set('co',np.array(p@rot.T+[sx,0,sz],np.float32).ravel())
                me.update()
                ob=bpy.data.objects.new('Print',me)
                S.collection.objects.link(ob);objects.append(ob)
            feet.append((width*.5+mag*sx,Y,ang))
        cam.ortho_scale=width/mag
        out=bitmap(name,width,height,1 if game else 2)
        for o in objects:bpy.data.objects.remove(o,do_unlink=True)
        return out,feet
    def output(name,im):
        h,w=im.shape[:2]
        pic=bpy.data.images.new(name,width=w,height=h,alpha=False)
        a=np.ones((h,w,4),np.float32);a[:,:,:3]=np.clip(im[::-1],0,1)
        pic.pixels.foreach_set(a.ravel());pic.update()
        pic.filepath_raw=path(name+'.png');pic.file_format='PNG';pic.save()
    def comp(im,bg):return im[:,:,:3]+(1-im[:,:,3:])*bg
    def bg(w,h,top,btm):
        y,x=np.ogrid[0:h,0:w]
        q=(1-np.cos(y/h*pi))*.5
        return ((1-q[:,:,None])*np.array(top)+q[:,:,None]*np.array(btm)+0*x[:,:,None])/255
    def oval(im,x,y,rx,ry,a):
        Y,X=np.ogrid[0:len(im),0:im.shape[1]]
        im*=1-a*np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)[:,:,None]*[.96,.86,.77]
    poses=[(200,636,0,0,None,0),(575,636,90,0,None,0),(928,636,180,1,None,0),(1355,636,-38,5,None,0)]
    plate,feet=arrange('rotations',poses,1600,684,248)
    bg1=bg(1600,684,[221,227,227],[251,242,225])
    for x,y,a in feet:
        oval(bg1,x+8,y-1,133,10,.16)
        if abs(a)==90:oval(bg1,x-16,y-1,52,4,.25)
        else:
            for j in [-1,1]:oval(bg1,x+44*j*math.cos(radians(a)),y-2,34,5,.25)
    top=comp(plate,bg1)
    action=[('run',.23,-61,6,335),('jump',.26,155,13,315),('fly',.52,24,0,316),
            ('slide',.25,-59,7,324),('stumble',.41,145,11,334),('cheer',.33,31,4,331)]
    xs=[139,400,657,937,1200,1454]
    poses=[(x,y,ang,tilt,a,t) for x,(a,t,ang,tilt,y) in zip(xs,action)]
    plate,feet=arrange('gestures',poses,1600,392,121)
    bg2=bg(1600,392,[48,83,105],[118,157,169])
    for (x,y,a),act in zip(feet,action):
        oval(bg2,x,334,95,6,.08 if act[0] in ['jump','fly'] else .23)
    bottom=comp(plate,bg2)
    # Discreet labels set with the bundled Blender font
    labels=[]
    for x,(act,t,a,e,y) in zip(xs,action):
        font=bpy.data.curves.new('Caption','FONT');font.body=act.upper();font.align_x='CENTER';font.align_y='CENTER'
        font.size=19;font.space_character=1.35
        label=bpy.data.objects.new('Name',font);S.collection.objects.link(label)
        label.location=(x-800,0,0);label.rotation_euler[0]=pi/2;labels.append(label)
    cam.ortho_scale=1600
    words=bitmap('labels',1600,44)[:,:,3:4]
    bottom[343:387]=bottom[343:387]*(1-words)+words*np.array([1,.992,.933])
    for o in labels:bpy.data.objects.remove(o,do_unlink=True)
    output('out/sheet',np.vstack([top,bottom]))
    # gameplay camera, vertical FOV 58 degrees
    cam.type='PERSP';cam.sensor_fit='VERTICAL';cam.lens=cam.sensor_height/(2*math.tan(radians(29)))
    frames=[]
    for i,(dist,act,t,ang) in enumerate([(4.,'run',.26,180),(5.5,'jump',.1,172),(7.,'slide',.1,166),(5.5,'fly',.2,180)]):
        camera.location[1]=-dist
        plate,f=arrange('game%d'%i,[(192,500,ang,16,act,t)],384,550,116,True)
        frames.append(comp(plate,bg(384,550,[238,171,147],[48,93,115])))
    output('tmp/distance',np.hstack(frames))
