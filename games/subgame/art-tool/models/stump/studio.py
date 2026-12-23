import bpy,os,numpy as np,math
import rig
from mathutils import Vector as V

def save(p,fn):
    h,w=p.shape[:2]
    img=bpy.data.images.new('Studio',width=w,height=h,alpha=False)
    data=np.ones((h,w,4),'f')
    data[:,:,:3]=p[::-1,:,:3]
    img.pixels.foreach_set(data.ravel())
    img.filepath_raw=os.path.abspath(fn);img.file_format='PNG';img.save();bpy.data.images.remove(img)

class Studio:
    def __init__(self,arm,body,door,samples=4):
        self.arm=arm;self.body=body;self.door=door
        sc=self.sc=bpy.context.scene
        sc.render.engine='CYCLES'
        sc.cycles.samples=samples;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
        sc.cycles.device='CPU';sc.render.film_transparent=True
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
        sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
        sc.render.dither_intensity=.55
        self.cam=cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
        sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
        for mat in body.data.materials:
            tree=mat.node_tree
            em=tree.nodes.new('ShaderNodeEmission')
            color=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
            tree.links.new(color.outputs[0],em.inputs[0])
            tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    def expose(self,w,h):
        sc=self.sc
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*w*h,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        out=pixels.reshape(h,w,4)[::-1].copy()
        return out
    def view(self,w,h,angle=0,tilt=.105,act=None,when=.5,shield=True,ppm=0,dist=0):
        self.door.hide_render=not shield
        frame=round(1+when*(bpy.data.actions[act].frame_range[1]-1)) if act else 1
        rig.action(self.arm,act,frame)
        a=math.radians(angle)
        ray=V((math.sin(a),-math.cos(a),tilt)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        dep=bpy.context.evaluated_depsgraph_get()
        pts=[np.array([(inv@v.co)[:] for v in ob.evaluated_get(dep).data.vertices]) for ob in ([self.body,self.door] if shield else [self.body])]
        allv=np.concatenate(pts)
        dx,dy,dz=np.ptp(allv,axis=0)
        ppm=min((w-16)/dx,(h-20)/dy,ppm or 1e4)
        center=(allv.min(0)+allv.max(0))/2
        cam=self.cam
        cam.location=rot@V(center)+ray*(dist or 6)
        cam.rotation_euler=rot.to_euler()
        if dist:
            cam.data.type='PERSP';cam.data.angle=math.radians(55)
        else:
            cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h)/ppm
        self.xy=(pts[0][:,:2]-center[:2])*[ppm,-ppm]+[w*.5,h*.5]
        self.ppm=ppm
        return self.expose(w,h)
    def proof(self):
        shots=[]
        for a,e,s in [(0,.095,1),(47,.22,1),(180,.13,1),(-90,.08,1),(0,.13,0),(-38,.54,1)]:
            c=self.view(558,512,a,e,shield=s)
            shots.append(c[:,:,:3]*c[:,:,3:]+[.98,.957,.924]*(1-c[:,:,3:]))
        save(np.vstack((np.hstack(shots[:3]),np.hstack(shots[3:]))),'tmp/proof.png')
    def motion(self):
        shots=[]
        for act in ('wind-sweep','sweep','wind-stomp','stomp','rest','walk'):
            for a,when in [(0,.35),(0,.5),(0,1),(55,1),(180,.86)]:
                c=self.view(340,312,a,.22,act,when)
                shots.append(c[:,:,:3]*c[:,:,3:]+[.93,.91,.89]*(1-c[:,:,3:]))
        save(np.vstack([np.hstack(shots[i:i+5]) for i in range(0,len(shots),5)]),'tmp/motion.png')
    def distance(self,im):
        preview=im.copy()
        preview.scale(512,512)
        nodes=[n for m in self.body.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
        for n in nodes:n.image=preview
        shots=[]
        for a,dist,act in [(0,4,'idle'),(24,7,'walk'),(8,12,'idle'),(0,8,'wind-stomp'),(-8,5,'wind-sweep')]:
            c=self.view(360,350,a,.36,act,1,dist=dist)
            shots.append(c[:,:,:3]*c[:,:,3:]+[.65,.74,.52]*(1-c[:,:,3:]))
        save(np.hstack(shots),'tmp/distance.png')
        for n in nodes:n.image=im
        bpy.data.images.remove(preview)
    def sheet(self,scale=2):
        W,H=1600,1096
        paper=np.ones((H,W,3),'f')
        j,i=np.ogrid[:H,:W]
        paper[:]=[.984,.962,.917]-.042*np.exp(-((j-416)/108)**2)[:,:,None]*[.59,.87,1.1]
        paper[474:]=[.918,.926,.905]
        paper[473]=[.818,.805,.762]
        paper[474:,:425]=[.958,.939,.884]
        paper[474:,425]=[.821,.814,.77]
        captions=[]
        def over(x,y,c):
            h,w=c.shape[0]//scale,c.shape[1]//scale
            c[:,:,:3]*=c[:,:,3:]
            avg=c.reshape(h,scale,w,scale,4).mean((1,3))
            area=paper[y:y+h,x:x+w]
            area[:]=area*(1-avg[:,:,3:])+avg[:,:,:3]
        def frame(x1,x2,y1,y2,title,a,e=.12,cap=0,act=None,time=.5,shield=True,ppm=0):
            c=self.view((x2-x1)*scale,(y2-y1)*scale,a,e,act,time,shield,ppm*scale)
            px=self.ppm/scale
            h=self.xy/scale
            area=paper[y1:y2,x1:x2];yy,xx=np.ogrid[:y2-y1,:x2-x1]
            low=h[:,1].max()
            near=h[h[:,1]>low-.13*px]
            middle=(near[:,0].max()+near[:,0].min())*.5
            fade=np.clip(np.minimum(xx,x2-x1-xx)/(px*.29),0,1)*np.clip((y2-y1-yy)/(.085*px),0,1)
            def shade(x,y,s,t,d):
                area[:]-=d*fade[:,:,None]*np.exp(-((xx-x)/s)**2-((yy-y)/t)**2)[:,:,None]*[.65,.87,1.12]
            shade(middle,low-5,px*.822,px*.087,.097)
            # Restrict contact shadows to the lowest projected surfaces of each pose.
            for chunk in np.array_split(near[np.argsort(near[:,0])],8):
                if len(chunk):
                    shade(chunk[:,0].mean(),chunk[:,1].max()-1,px*.218,px*.034,.05)
            over(x1,y1,c)
            captions.append(((x1+x2)/2,cap or y2+13,title))
        frame(4,451,8,419,'FRONT',0,.082,445,ppm=153)
        frame(451,706,8,419,'SIDE',90,.074,445,ppm=153)
        frame(708,1151,8,419,'BACK',180,.102,445,ppm=153)
        frame(1151,1595,8,419,'THREE QUARTERS',-36,.212,445,ppm=153)
        frame(7,418,526,976,'WITHOUT SHIELD',0,.094,979,shield=False)
        top=[('notice',.50,10,.18,True),('walk',.24,24,.13,True),('hit',0,17,.12,True),('dazed',.28,-20,.19,False)]
        low=[('wind-sweep',1,-19,.30,True),('sweep',.5,23,.27,True),('wind-stomp',1,-9,.19,True),('stomp',.5,25,.014,True)]
        for row,poses in enumerate([top,low]):
            y=482+row*305
            for k,(name,time,a,e,shield) in enumerate(poses):
                x=433+290*k
                frame(x,x+289,y,y+260,name.upper(),a,e,y+279,name,time,shield)
        self.body.hide_render=True;self.door.hide_render=True
        mat=bpy.data.materials.new('Ink');mat.use_nodes=True
        tree=mat.node_tree
        em=tree.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.113,.087,.067,1)
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
        for x,y,title in captions:
            f=bpy.data.curves.new('Legend','FONT')
            f.body=title;f.align_x='CENTER';f.align_y='CENTER'
            f.size=18 if y==445 else 16;f.space_character=1.29
            ob=bpy.data.objects.new(title,f);self.sc.collection.objects.link(ob)
            ob.data.materials.append(mat);ob.location=(x-W/2,H/2-y,0)
        self.cam.location=(0,0,20);self.cam.rotation_euler=(0,0,0)
        self.cam.data.ortho_scale=W;self.cam.data.type='ORTHO'
        self.sc.cycles.samples=12
        over(0,0,self.expose(W*scale,H*scale))
        save(paper,'out/sheet.png')
    def select(self):
        shots=[]
        for act,time,az in [('wind-sweep',1,[-65,-34,-16,12,40,65]),('sweep',.5,[-50,-18,5,28,56,83]),('wind-stomp',1,[-53,-30,-9,14,37,75]),('stomp',.5,[-68,-40,-12,3,20,52]),('walk',.24,[-74,-24,-6,19,33,68])]:
            for a in az:
                c=self.view(278,260,a,.14 if act!='stomp' else -.03,act,time,True)
                shots.append(c[:,:,:3]*c[:,:,3:]+[.95,.94,.89]*(1-c[:,:,3:]))
        save(np.vstack([np.hstack(shots[i:i+6]) for i in range(0,len(shots),6)]),'tmp/pick.png')
