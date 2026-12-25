import bpy,os,numpy as np,math
from mathutils import Vector
from rig import action
from sheet import emission
def save(p,path):
    h,w=p.shape[:2]
    im=bpy.data.images.new('page',width=w,height=h,alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(p[::-1],dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def setup(ob):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    emission(ob)
    return cam
def shot(cam,w,h,a=0,at=(0,0,1.485),span=.61,e=0,dist=1.7,flat=False):
    sc=bpy.context.scene
    ang=math.radians(a)
    ray=Vector((math.sin(ang),-math.cos(ang),e)).normalized()
    cam.location=Vector(at)+ray*dist;cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if dist else 'ORTHO';cam.data.lens=36*dist/span if dist else 50
    if not dist:cam.data.ortho_scale=span;cam.location=Vector(at)+ray*5
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    p=np.empty(4*w*h,'f');im.pixels.foreach_get(p)
    bpy.data.images.remove(im)
    p=p.reshape(h,w,4)[::-1].copy()
    if flat:
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.94,.91,.84])*(1-p[:,:,3:])
        p[:,:,3]=1
    return p
def preview(ob,arm,args):
    cam=setup(ob)
    if 'head' in args or not args:
        pics=[shot(cam,480,410,a,flat=True) for a in (0,45,90,-45,-90,180)]
        save(np.vstack([np.hstack(pics[:3]),np.hstack(pics[3:])]),'tmp/head.png')
    if 'turn' in args:
        pics=[shot(cam,524,489,a,(0,0,1.386),.655,e,1.7,True) for a,e in [
            (-68,.05),(-128,.04),(-168,-.04),(26,1.2),(153,.7),(96,-.08)]]
        save(np.vstack([np.hstack(pics[:3]),np.hstack(pics[3:])]),'tmp/turn.png')
        pics=[shot(cam,650,464,a,at,span,.02,1.7,True) for a,at,span in
            [(0,(0,-.086,1.572),.458),(-69,(-.074,-.035,1.481),.39),
            (0,(0,-.02,1.113),.623),(155,(0,-.02,1.113),.623)]]
        save(np.vstack([np.hstack(pics[:2]),np.hstack(pics[2:])]),'tmp/close.png')
    if 'all' in args or not args:
        pics=[shot(cam,422,720,a,(0,0,.845),1.78,.025,0,True) for a in (0,90,180,-34)]
        save(np.hstack(pics),'tmp/body.png')
    if 'motion' in args:
        shots=[]
        for name,fr,a in [('idle',20,0),('idle',42,63),('wave',6,0),('wave',23,22),('talk',4,-25),('talk',18,36),('talk',42,0),('talk',48,-80)]:
            action(arm,name,fr)
            shots.append(shot(cam,410,530,a,(0,0,1.08),1.34,.09,0,True))
        save(np.vstack([np.hstack(shots[:4]),np.hstack(shots[4:])]),'tmp/motion.png')
    if 'detail' in args:
        action(arm,None,1)
        for name,at,ang,span in [('eyes',(0,-.075,1.505),17,.41),('leather',(.091,-.116,.732),29,.465),('wave',(-.09,-.1,1.09),-30,.47)]:
            save(shot(cam,788,688,ang,at,span,.09,1.7,True),'tmp/'+name+'.png')
def player(ob,arm):
    cam=setup(ob)
    image=next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    image.scale(512,512)
    action(arm,'idle',21)
    # 55 degree long-axis field of view. Simulated in-engine texture downsample.
    pics=[shot(cam,422,732,a,(0,0,.854),2*dist*math.tan(math.radians(55)/2),.048,dist,True) for a,dist in [(5,2),(-90,2),(145,6),(0,20)]]
    save(np.hstack(pics),'tmp/game.png')
    pics=[shot(cam,480,410,a,(0,-.075,1.46),.638,.015,1.7,True) for a in (0,45,90)]
    save(np.hstack(pics),'tmp/near.png')
    action(arm,None,1)
def page(ob,arm):
    cam=setup(ob)
    sc=bpy.context.scene;sc.cycles.samples=12
    W,H=1600,1272
    paper=np.ones((H,W,4),'f')
    y,x=np.ogrid[:H,:W]
    paper[:,:,:3]=[.983,.96,.921]-.052*np.exp(-((y-720)/170)**2)[:,:,None]*[.55,.98,1.08]
    paper[803:,:,:3]=[.918,.924,.901];paper[802,:,:3]=[.787,.766,.694]
    def over(left,top,frame):
        area=paper[top:top+frame.shape[0],left:left+frame.shape[1],:3]
        area[:]=area*(1-frame[:,:,3:])+frame[:,:,:3]
    def render(w,h,*args):
        s=2
        p=shot(cam,w*s,h*s,*args)
        p[:,:,:3]*=p[:,:,3:]
        return p.reshape(h,s,w,s,4).mean((1,3))
    captions=[]
    def pose(x0,x1,angle,caption,act=None,frame=1,e=.03):
        action(arm,act,frame)
        a=math.radians(angle);ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        deps=bpy.context.evaluated_depsgraph_get()
        pts=np.asarray([(rot.inverted()@v.co)[:] for v in ob.evaluated_get(deps).data.vertices])
        mid=(pts.max(0)+pts.min(0))*.5
        w=x1-x0;h=395 if act else 747
        top=828 if act else 10
        scale=min((w-13)/np.ptp(pts[:,0]),(h-16)/np.ptp(pts[:,1]),219 if act else 413)
        mid[1]=pts[:,1].min()+(h*.5-17)/scale
        coords=(pts-mid)*[scale,-scale,1]+[(x0+x1)/2,top+h/2,0]
        feet=coords[pts[:,2]<.029]
        for k in [-1,1]:
            group=coords[(pts[:,2]<.026)&(pts[:,0]*k>0)]
            if not len(group):group=feet
            xx,yy=group[:,0].mean(),group[:,1].max()-2
            dx=scale*(.096+.084*math.sin(a)**2)
            shadow=.17*np.exp(-((x-xx)/dx)**2-((y-yy)/(.014*scale))**2)+.07*np.exp(-((x-xx)/(dx*1.9))**2-((y-yy)/(.03*scale))**2)
            paper[:,:,:3]-=shadow[:,:,None]*[.73,.94,1.1]
        over(x0,top,render(w,h,angle,rot@Vector(mid),max(w,h)/scale,e,0))
        captions.append(((x0+x1)*.5,1234 if act else 769,caption))
    pose(2,438,0,'FRONT')
    pose(438,756,90,'SIDE')
    pose(756,1192,180,'BACK')
    pose(1192,1599,-37,'THREE QUARTERS',e=.085)
    action(arm,None,1)
    over(0,803,render(460,469,3,(0,-.036,1.42),.574,.015,1.7))
    pose(468,659,-7,'IDLE','idle',20)
    pose(659,902,32,'TALK  /  01','talk',6,.115)
    pose(902,1132,-37,'TALK  /  02','talk',42,.078)
    pose(1132,1348,12,'WAVE  /  01','wave',7,.095)
    pose(1348,1598,-15,'WAVE  /  02','wave',23,.06)
    ob.hide_render=True
    ink=bpy.data.materials.new('Ink');ink.use_nodes=True
    tree=ink.node_tree;em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.121,.073,.062,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for xx,yy,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER';f.size=17;f.space_character=1.31
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(ink);obj.location=(xx-W/2,0,H/2-yy)
        obj.rotation_euler=(math.pi/2,0,0)
    over(0,0,render(W,H,0,(0,0,0),W,0,0))
    save(paper,'out/sheet.png')
