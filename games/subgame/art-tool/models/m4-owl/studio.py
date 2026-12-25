import os,bpy,math
import numpy as np
from mathutils import Vector
from rig import action
from paint import save
class Studio:
    def __init__(self,obj,arm,quality=1):
        self.arm=arm;self.obj=obj
        sc=bpy.context.scene
        self.sc=sc;self.q=quality
        sc.render.engine='CYCLES'
        sc.cycles.samples=4 if quality==1 else 10
        sc.cycles.max_bounces=0
        sc.cycles.use_denoising=False
        sc.cycles.device='CPU'
        sc.render.film_transparent=True
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGBA'
        sc.view_settings.view_transform='Standard'
        sc.render.resolution_percentage=100
        sc.render.dither_intensity=.42
        self.cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
        sc.collection.objects.link(self.cam);sc.camera=self.cam
        self.cam.data.type='ORTHO'
        for m in obj.data.materials:
            tree=m.node_tree
            color=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
            em=tree.nodes.new('ShaderNodeEmission')
            tree.links.new(color.outputs[0],em.inputs[0])
            tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
    def render(self,w,h):
        sc=self.sc
        sc.render.image_settings.color_mode="RGBA"
        sc.render.resolution_x=w*self.q;sc.render.resolution_y=h*self.q
        sc.render.filepath=os.path.abspath('tmp/frame.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*w*h*self.q**2,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        frame=pixels.reshape(h*self.q,w*self.q,4)[::-1].copy()
        frame[:,:,:3]*=frame[:,:,3:]
        return frame.reshape(h,self.q,w,self.q,4).mean((1,3))
    def view(self,w,h,a,e,act=None,f=1,fit=1,distance=None):
        cam=self.cam
        action(self.arm,act,f)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=np.array([(inv@v.co)[:] for v in self.obj.evaluated_get(deps).data.vertices])
        dx,dy,dz=np.ptp(pts,axis=0)
        ppm=min((w-18)/dx,(h-18)/dy)*fit
        center=(pts.min(0)+pts.max(0))/2
        cam.location=rot@Vector(center)+ray*(distance or 5)
        cam.rotation_euler=rot.to_euler()
        cam.data.type='PERSP' if distance else 'ORTHO'
        if distance:cam.data.angle=math.radians(55)
        cam.data.ortho_scale=max(w,h)/ppm
        return self.render(w,h)
    def studies(self,path='tmp/study.png'):
        a=[[(0,.19),(43,.38),(-90,.2)],[(180,-.17),(130,.42),(-27,.11,'idle',1)],[(12,.26,'wind-dive',25),(42,.32,'wind-throw',27),(-8,.28,'dive',8)]]
        p=np.concatenate([np.concatenate([self.view(534,386,*k) for k in row],axis=1) for row in a])
        save(p[:,:,:3]+(1-p[:,:,3:])*[.87,.882,.874],path)
    def distance(self):
        shots=[]
        for d,s,a,act,f in [(4,0,.27,'fly',1),(7,-18,.34,'idle',7),(12,12,.34,'wind-dive',25)]:
            p=self.view(600,360,s,a,act,f,1,d)
            shots.append(p[:,:,:3]+(1-p[:,:,3:])*[.606,.735,.601])
        save(np.concatenate(shots,axis=1),'tmp/distance.png')
    def page(self,file='out/sheet.png'):
        W,H=1600,1770
        j,i=np.ogrid[:H,:W]
        paper=np.ones((H,W,3),'f')
        paper[:]=[.977,.954,.911]
        paper[1102:]=[.916,.922,.913]
        paper[1101]=[.818,.794,.76]
        for floor in [480,1015]:
            paper-=.049*np.exp(-((j-floor)/141)**2)[:,:,None]*[.56,.88,1.08]
        captions=[]
        def overlay(x,y,p):
            h,w=p.shape[:2]
            a=paper[y:y+h,x:x+w]
            a[:]=a*(1-p[:,:,3:])+p[:,:,:3]
        def cell(x0,x1,y0,y1,angle,pitch,label,clip=None,frame=1,fit=.96):
            w=x1-x0;h=y1-y0
            p=self.view(w,h,angle,pitch,clip,frame,fit)
            y,x=np.where(p[:,:,3]>.5)
            cy=y.max();feet=x[y>cy-6];cx=feet.mean()
            if not clip or clip in ('idle','walk'):
                k=.09 if not clip else .065
                sx=(cy-y.min())*(.22 if angle!=90 else .27)
                u=x0+cx;v=y0+cy-4
                paper[:]-=k*np.exp(-((i-u)/sx)**2-((j-v)/(sx*.16))**2)[:,:,None]*[.87,1.,1.24]
                for a,b in [(feet.min(),cx),(cx,feet.max())]:
                    xfoot=(a+b)*.5+x0
                    paper[:]-=k*1.4*np.exp(-((i-xfoot)/(.495*sx))**2-((j-v-3)/(.06*sx))**2)[:,:,None]*[.89,1.,1.07]
            overlay(x0,y0,p)
            captions.append(((x0+x1)/2,y1+16,label))
        cell(12,1022,7,512,0,.32,'FRONT')
        cell(1022,1588,7,512,90,.063,'SIDE')
        cell(9,847,564,1042,180,-.31,'BACK')
        cell(847,1591,564,1042,-38,.53,'THREE QUARTERS')
        for index,(title,clip,f,a,e) in enumerate([
                ('IDLE','idle',21,23,.155),('WALK','walk',6,-54,.26),
                ('FLY','fly',8,-20,.20),('HIT','hit',7,32,.18),
                ('WIND-THROW','wind-throw',27,37,.19),('THROW','throw',8,-28,-.04),
                ('WIND-DIVE','wind-dive',25,8,.16),('DIVE','dive',8,54,-.09)]):
            x=index%4*400;y=1111+index//4*328
            cell(x+6,x+394,y,y+271,a,e,title,clip,f,.96)
        self.obj.hide_render=True
        m=bpy.data.materials.new('Ink');m.use_nodes=True
        tree=m.node_tree
        em=tree.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=(.115,.091,.074,1)
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
        for x,y,caption in captions:
            f=bpy.data.curves.new('caption','FONT')
            f.body=caption;f.align_x='CENTER';f.align_y='CENTER'
            f.size=18 if y<1100 else 16;f.space_character=1.36
            o=bpy.data.objects.new('caption',f);self.sc.collection.objects.link(o)
            o.data.materials.append(m);o.location=(x-W/2,H/2-y,0)
        cam=self.cam;cam.data.type='ORTHO'
        cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=max(W,H)
        overlay(0,0,self.render(W,H))
        save(paper,file)
