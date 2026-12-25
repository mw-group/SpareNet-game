import os,bpy,math
from mathutils import Vector
import numpy as np
import rig,paint
from sheet import emission
class Studio:
    def __init__(self,body,arm,samples=4):
        self.body=body;self.arm=arm
        sc=self.sc=bpy.context.scene
        sc.render.engine='CYCLES';sc.cycles.samples=samples
        sc.cycles.max_bounces=0
        sc.cycles.use_denoising=False;sc.cycles.device='CPU'
        sc.render.film_transparent=True
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGBA'
        sc.view_settings.view_transform='Standard'
        sc.render.resolution_percentage=100
        sc.render.dither_intensity=.4
        cam=self.cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
        sc.collection.objects.link(cam);sc.camera=cam
        emission(body)
    def shot(self,w,h,ss=1):
        sc=self.sc
        sc.render.resolution_x=w*ss;sc.render.resolution_y=h*ss
        sc.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.empty(4*w*h*ss**2,dtype='f')
        im.pixels.foreach_get(p)
        bpy.data.images.remove(im)
        frame=p.reshape(h*ss,w*ss,4)[::-1].copy()
        frame[:,:,:3]*=frame[:,:,3:]
        return frame.reshape(h,ss,w,ss,4).mean((1,3))
    def view(self,w,h,a=0,e=.025,act=None,fr=1,ppm=0,focus=None,dist=0,ss=1):
        rig.action(self.arm,act,fr)
        r=math.radians(a)
        ray=Vector((math.sin(r),-math.cos(r),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        cam=self.cam
        inv=rot.inverted()
        me=self.body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        p=np.array([(inv@v.co)[:] for v in me.vertices])
        center=(p.max(0)+p.min(0))*.5
        if focus is not None:center=inv@Vector(focus)
        if not ppm:ppm=min((w-12)/np.ptp(p[:,0]),(h-12)/np.ptp(p[:,1]))
        cam.location=rot@Vector(center)+ray*(dist or 6)
        cam.rotation_euler=rot.to_euler()
        cam.data.type='PERSP' if dist else 'ORTHO'
        if dist:cam.data.angle=2*math.atan(max(w,h)/(2*ppm*dist))
        else:cam.data.ortho_scale=max(w,h)/ppm
        self.points=(p[:,:2]-np.array(center)[:2])*[ppm,-ppm]+[w/2,h/2]
        return self.shot(w,h,ss)
    def grid(self,rows,out):
        p=np.concatenate([np.concatenate([self.view(*args) for args in row],axis=1) for row in rows])
        paint.write((p[:,:,:3]+(1-p[:,:,3:])*[.921,.91,.86])[::-1],out)
    def proof(self):
        self.grid([[(520,560,a,0,None,1,755,(0,-.033,1.5),1.7) for a in [0,45,90]]],'tmp/heads.png')
        self.grid([[(462,680,a,.04,None,1,355) for a in [0,90,180,-38]]],'tmp/body.png')
        self.grid([[(375,518,a,.035,n,f) for a,n,f in [(0,'idle',19),(-28,'talk',5),(32,'talk',22),(0,'wave',8),(-52,'wave',19)]]],'tmp/poses.png')
    def distances(self):
        tex=next(n for n in self.body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        im=tex.image;tex.image=im.copy()
        tex.image.scale(512,512)
        self.grid([[(380,692,a,.028,'idle',1,581/dist,(0,0,.954),dist) for a,dist in [(0,2),(-90,2),(130,4),(0,20)]]],'tmp/game.png')
        self.grid([[(500,520,a,0,None,1,704,(0,-.037,1.495),1.7) for a in [0,-45,-90]]],'tmp/heads512.png')
        tex.image=im
    def page(self,proof=False):
        W,H=1600,1180
        scale=1 if proof else 2
        paper=np.ones((H,W,4),dtype='f')
        j,i=np.ogrid[:H,:W]
        paper[:,:,:3]=np.array([.982,.957,.911])-.045*np.exp(-((j-668)/175)**2)[:,:,None]*[.54,.89,1.12]
        paper[742:,:,:3]=[.917,.921,.904]
        paper[741,:,:3]=[.819,.789,.732]
        def over(x,y,p):
            h,w=p.shape[:2];area=paper[y:y+h,x:x+w,:3]
            area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
        captions=[]
        def draw(x0,x1,y0,y1,a,e,label,act,frame,ppm,top=False):
            w=x1-x0;h=y1-y0
            frame=self.view(w,h,a,e,act,frame,ppm,ss=scale)
            pts=self.points
            left,up=pts.min(0)
            print('layout',label,'margin',round(left,2),round(up,2))
            if min(left,up)<3:raise ValueError('layout')
            x,y=pts.T
            foot=y.max()+y0
            dx=76 if top else 39
            dy=10 if top else 5
            cx=x0+x[y>y.max()-11].mean()
            paper[:,:,:3]-=.145*np.exp(-((i-cx)/(1.52*dx))**2-((j-foot)/dy)**2)[:,:,None]*[.71,.94,1.25]
            if top:
                for s in [-1,1]:
                    mask=(y>y.max()-9)&(s*(x-w/2)>-5)
                    if mask.any():
                        xo=x0+x[mask].mean()
                        paper[:,:,:3]-=.14*np.exp(-((i-xo)/(dx*.67))**2-((j-foot+1)/(dy*.57))**2)[:,:,None]*[.78,.92,1.13]
            over(x0,y0,frame)
            captions.append(((x0+x1)/2,702 if top else 1141,label))
        draw(3,419,8,678,0,.028,'FRONT','idle',1,340,True)
        draw(419,775,8,678,90,.033,'SIDE','idle',1,340,True)
        draw(775,1191,8,678,180,.028,'BACK','idle',1,340,True)
        draw(1191,1599,8,678,-38,.072,'THREE QUARTERS','idle',1,340,True)
        # Close portrait from the conversational camera
        paper[742:,:412,:3]=[.876,.886,.873]
        over(0,747,self.view(412,363,8,.0,None,1,516,(0,-.033,1.491),1.7,scale))
        captions.append((206,1141,'HALVAR'))
        draw(420,630,774,1100,24,.12,'IDLE','idle',26,0)
        draw(633,875,774,1100,-44,.07,'TALK  /  01','talk',4,0)
        draw(876,1126,774,1100,31,.08,'TALK  /  02','talk',21,0)
        draw(1126,1345,774,1100,-12,.08,'WAVE  /  01','wave',7,0)
        draw(1348,1594,774,1100,33,.09,'WAVE  /  02','wave',21,0)
        self.body.hide_render=True
        m=bpy.data.materials.new('Ink');m.use_nodes=True
        tree=m.node_tree
        em=tree.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=(.115,.091,.074,1)
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
        for x,y,t in captions:
            f=bpy.data.curves.new('caption','FONT')
            f.body=t;f.align_x='CENTER';f.align_y='CENTER'
            f.size=17;f.space_character=1.37
            obj=bpy.data.objects.new('caption',f);self.sc.collection.objects.link(obj)
            obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
        cam=self.cam
        cam.data.type='ORTHO'
        cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
        over(0,0,self.shot(W,H,scale))
        paint.write(paper[::-1].copy(),'tmp/sheet.png' if proof else 'out/sheet.png')
    def details(self):
        self.grid([[(440,487,a,.026,'idle',1,1250,(.4,-.128,.658)) for a in [0,58,112,188]],
                   [(440,487,a,.026,'idle',1,826,(.22,-.05,1.088)) for a in [0,40,112,155]]],'tmp/hands.png')
