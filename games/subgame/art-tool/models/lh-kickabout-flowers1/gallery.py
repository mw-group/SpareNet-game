import bpy,math,os,numpy as np
from mathutils import Matrix,Vector
def scene():
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    s=sc.display.shading
    s.light='FLAT';s.color_type='TEXTURE'
    s.show_object_outline=False;s.show_cavity=False;s.show_shadows=False
    s.show_specular_highlight=False
    bpy.ops.object.camera_add(location=(0,-6,0),rotation=(math.pi/2,0,0))
    sc.camera=bpy.context.object
    sc.camera.data.type='ORTHO'
    bpy.data.objects['body'].hide_render=True
    bpy.data.objects['flowers1'].hide_render=True
    return sc
def sample(pose,az=0,alt=0):
    sc=bpy.context.scene
    body=bpy.data.objects['body'];arm=body.find_armature()
    if pose:
        an=arm.animation_data
        an.use_nla=False
        arm.data.pose_position='POSE'
        name,fr=pose
        a=bpy.data.actions[name]
        an.action=a
        an.action_slot=a.slots[0]
        sc.frame_set(fr)
    else:arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(body.evaluated_get(dg),depsgraph=dg)
    me.transform(Matrix.Rotation(math.radians(alt),4,'X')@Matrix.Rotation(math.radians(az),4,'Z'))
    me.update()
    o=bpy.data.objects.new('Study',me)
    sc.collection.objects.link(o)
    return o
def render(sc,path,w,h,scale):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.camera.data.ortho_scale=scale*max(h/w,1)
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    for o in list(sc.objects):
        if o.name.startswith('Study'):bpy.data.objects.remove(o,do_unlink=True)
def grid(views,dst,col,cw,ch,h,fit=True):
    rows=(len(views)+col-1)//col
    sc=bpy.context.scene
    for i,(pose,az,alt) in enumerate(views):
        o=sample(pose,az,alt)
        bb=np.array(o.bound_box)
        sz=np.ptp(bb,axis=0)
        k=min(.96*cw*h/ch/sz[0],.94*h/sz[2]) if fit else 1
        o.scale[:]=[k]*3
        o.location=Vector(((i%col-(col-1)/2)*cw*h/ch,0,((rows-1)/2-i//col)*h))-Vector(bb.mean(axis=0))*k
    render(sc,dst,cw*col,ch*rows,cw*col*h/ch)
def review():
    sc=scene()
    poses=[]
    for a,az in [('idle',20),('pass',-35),('kick',-50),('run',35),('sprint',65),('slide',-35),('cheer',-25),('sad',5),('fall',75),('draw',20)]:
        for k in [.03,.25,.5,.75,.98]:
            f=1+round((bpy.data.actions[a].frame_range[1]-1)*k)
            poses.append(((a,f),az,6))
    grid(poses[:25],'tmp/motion1.png',5,290,342,1.83)
    grid(poses[25:],'tmp/motion2.png',5,290,342,1.83)
    grid([(None,a,0) for a in (0,-55,-90,145)],'tmp/detail.png',4,640,916,1.7,False)
    grid([(None,a,el) for a,el in [(90,0),(40,12),(-139,10),(0,63)]],'tmp/reverse.png',4,400,608,1.74,False)
    grid([((a,f),az,36) for a,f,az in [('run',2,10),('kick',6,-65),('sprint',9,120),('idle',4,-10),('pass',7,65),('run',10,172),('cheer',7,-26),('slide',6,90)]],'tmp/pitch.png',4,207,215,2.65,False)

def sheet():
    import bake
    sc=scene()
    W,H=1600,1152
    scale=430.
    poses=[('run',5,32,4),('pass',5,-17,4),('kick',5,-32,3),('slide',8,-33,5),('sprint',4,55,7),('cheer',8,-19,4)]
    yy,xx=np.mgrid[0:H,0:W].astype('f')
    bg=np.zeros((H,W,3),'f')
    # Soft ivory paper and a cooler strip for the motion studies.
    bg[:767]=[248,246,235]
    bg[767:]=[214,229,221]
    bg[766:768]=[186,200,191]
    bg-=((.80*((xx-800)/800)**2+.78*((yy-447)/785)**2)*7.5)[:,:,None]
    bg-=np.exp(-((yy-721)/37)**2)[:,:,None]*11
    bg+=((yy-767).clip(0)/385)[:,:,None]*6
    def stage(o,cx,baseline,s,act=False):
        bb=np.array(o.bound_box)
        center=(bb[:,0].max()+bb[:,0].min())*.5
        k=s/scale
        o.scale[:]=[k]*3
        o.location=((cx-800-center*s)/scale,0.,(H/2-baseline-bb[:,2].min()*s)/scale)
        # Contact shadows under the posed feet, outside the delivered game mesh.
        pos=np.array([v.co for v in o.data.vertices])
        h=pos[:,2]-pos[:,2].min()
        offset=(pos[h<.094,0].mean()-center)*s
        shadow=np.zeros((H,W),'f')
        for fac,rx,ry,off,amp in [(0,.48,.069,.020,16),(.5,.31,.039,.012,21),(1,.185,.018,.006,51)]:
            shadow+=amp*np.exp(-((xx-cx-fac*offset)/(s*rx))**2-((yy-baseline-off*s)/(s*ry+1))**2)
        bg[:]-=shadow[...,None]*np.array([.91,.92,.82])
    for az,cx in zip([0,-90,180,-36],[210,607,976,1380]):
        stage(sample(None,az),cx,715,scale)
    for i,(name,frame,az,alt) in enumerate(poses):
        cx=145+i*262
        o=sample((name,frame),az,alt)
        size=np.ptp(np.array(o.bound_box),axis=0)
        s=min(182,245/size[0],285/size[2])
        stage(o,cx,1082,s,True)
        f=bpy.data.curves.new(name,'FONT')
        f.body=name.upper()
        f.align_x='CENTER';f.align_y='CENTER'
        f.space_character=1.27;f.size=22/scale
        label=bpy.data.objects.new('Study',f)
        label.location=((cx-800)/scale,0,(H/2-1115)/scale)
        label.rotation_euler[0]=math.pi/2;sc.collection.objects.link(label)
        mat=bpy.data.materials.new('ink')
        mat.diffuse_color=(.070,.114,.103,1.)
        f.materials.append(mat)
    path='tmp/plate.png'
    render(sc,path,W*2,H*2,W/scale)
    pic=bpy.data.images.load(os.path.abspath(path))
    pic.colorspace_settings.name="Non-Color"
    arr=np.empty(W*H*16,'f')
    pic.pixels.foreach_get(arr)
    arr=arr.reshape(H*2,W*2,4)[::-1]
    arr[:,:,:3]*=arr[:,:,3:]
    arr=arr.reshape(H,2,W,2,4).mean(axis=(1,3))
    out=arr[:,:,:3]*255+bg*(1-arr[:,:,3:])
    bake.write('out/sheet.png',out)
