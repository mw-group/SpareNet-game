import bpy,os,math
import numpy as np
from mathutils import Vector
from rig import action
from sheet import emission
from atelier import savepic
def page(obj,arm,proof=True,extras=False,far=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4 if proof else 10
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.4
    W,H=1600,1580
    scale=1 if proof else 2
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(obj);obj.data.materials[1]=obj.data.materials[0]
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.982,.957,.911])-.045*np.exp(-((j%514-460)/175)**2)[:,:,None]*[.54,.89,1.12]
    paper[1028:,:,:3]=[.917,.921,.904]
    paper[1027,:,:3]=[.819,.789,.732]
    def shot(w,h):
        sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*w*h*scale**2,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        frame=pixels.reshape(h*scale,w*scale,4)[::-1].copy()
        frame[:,:,:3]*=frame[:,:,3:]
        return frame.reshape(h,scale,w,scale,4).mean((1,3))
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    captions=[]
    def draw(x0,x1,y0,y1,a,e,label,act=None,frame=1,dist=None):
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        obj2=obj.evaluated_get(deps)
        P=np.array([(inv@v.co)[:] for v in obj2.data.vertices])
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(P,axis=0)
        ppm=min((w-32)/dx,(h-28)/dy)
        center=(P.min(0)+P.max(0))/2
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        if dist:
            cam.data.type='PERSP';cam.data.angle=math.radians(56)
            cam.location=rot@Vector(center)+ray*dist
        if (not act or act in ('walk','idle')) and not dist:
            yy=y0+h/2+dy*ppm/2-1
            xx=x0+w/2-center[0]*ppm
            paper[:,:,:3]-=.16*np.exp(-((i-xx)/(.381*ppm))**2-((j-yy)/8)**2)[:,:,None]*[.75,.99,1.19]
            if not act:
                for s in [-1,1]:
                    foot=inv@Vector((s*.185,-.111,.007))
                    u=(foot.x-center[0])*ppm+w/2+x0
                    v=(center[1]-foot.y)*ppm+h/2+y0
                    paper[:,:,:3]-=.17*np.exp(-((i-u)/(.144*ppm))**2-((j-v-2)/5)**2)[:,:,None]*[.78,.93,1]
        over(x0,y0,shot(w,h))
        captions.append(((x0+x1)/2,y1+11,label))
    if extras:
        draw(0,740,0,475,-90,.1,'LEFT')
        draw(740,1600,0,475,0,-.77,'UNDERSIDE')
        draw(0,840,514,985,0,1.46,'TOP')
        draw(840,1600,514,985,-34,.28,'IDLE','idle',1)
        options=[('dive',7,164,-.15),('fly',19,143,-.39),('idle',1,75,.34),('idle',1,160,.21),('dazed',3,0,.15),('rest',25,165,.17),('wind-dive',15,171,.25),('notice',8,-84,.14)]
    elif far:
        img=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        img.scale(512,512)
        for k,(name,f,ang,dist) in enumerate([('fly',1,0,4),('idle',16,32,4),('fly',12,0,8),('walk',8,-38,12),('notice',11,0,6),('dive',8,34,8)]):
            x=k%2*800;y=k//2*512
            draw(x,x+800,y,y+480,ang,.24,name,name,f,dist)
        savepic(paper[::-1].copy(),'tmp/range.png')
        return
    else:
        draw(0,975,0,470,0,.162,'FRONT')
        draw(975,1600,0,470,90,.082,'SIDE')
        draw(0,840,514,984,180,.447,'BACK')
        draw(840,1600,514,984,36,.205,'THREE QUARTERS')
        options=[('idle',6,12,.263),('walk',5,68,.246),('fly',16,-19,.394),('notice',9,31,.775),
        ('wind-dive',25,39,.233),('dive',8,38,.026),('hit',7,-32,.146),('dazed',14,28,-.04)]
    for k,(a,f,ang,e) in enumerate(options):
        x=(k%4)*400;y=1039+k//4*271
        label={'wind-dive':'WIND-DIVE  /  END','dive':'DIVE  /  MID','hit':'HIT  /  MID'}.get(a,a.upper())
        draw(x,x+400,y,y+228,ang,e,label,a,f)
    obj.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree;em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.115,.091,.074,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17;f.space_character=1.37
        ob=bpy.data.objects.new('caption',f);sc.collection.objects.link(ob)
        ob.data.materials.append(m);ob.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    over(0,0,shot(W,H))
    savepic(paper[::-1].copy(),('tmp/extra.png' if extras else 'tmp/sheet.png') if proof else 'out/sheet.png')
def details(obj,arm):
    # Larger exposures use the same emission-only scene and the JPEG in the file
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=5
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
    sc.cycles.device='CPU';sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.resolution_x=710;sc.render.resolution_y=560
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(obj);obj.data.materials[1]=obj.data.materials[0]
    frames=[]
    for a,e,scale,center in [(0,.11,.923,(0,-.47,1.264)),(66,.11,.929,(0,-.49,1.255)),(29,.29,1.378,(.096,-.25,.635)),(-84,.35,1.58,(-.414,.13,.89))]:
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        cam.location=Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler();cam.data.ortho_scale=scale
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*710*560,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        frame=pixels.reshape(560,710,4).copy()
        frame[:,:,:3]=frame[:,:,:3]*frame[:,:,3:]+np.array([.63,.76,.8])*(1-frame[:,:,3:])
        frames.append(frame)
    savepic(np.vstack((np.hstack(frames[2:]),np.hstack(frames[:2]))),'tmp/detail.png')
