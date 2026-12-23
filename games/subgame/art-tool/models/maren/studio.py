import bpy,os,numpy as np,math
from mathutils import Vector
from rig import action
import sheet
def save(p,path):
    im=bpy.data.images.new('Sheet',p.shape[1],p.shape[0],alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(p[::-1],dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
class Studio:
    def __init__(self,body,arm,quality=0):
        sc=bpy.context.scene
        self.sc=sc;self.arm=arm;self.body=body
        sc.render.engine='CYCLES'
        sc.cycles.samples=[3,6,9][quality]
        sc.cycles.max_bounces=0
        sc.cycles.use_denoising=False
        sc.cycles.device='CPU'
        sc.render.film_transparent=True
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_mode='RGBA'
        sc.view_settings.view_transform='Standard'
        sc.render.resolution_percentage=100
        sc.render.dither_intensity=.55
        cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
        sc.collection.objects.link(cam);sc.camera=cam
        self.cam=cam;self.scale=2 if quality==2 else 1
        sheet.emission(body)
    def expose(self,w,h):
        sc=self.sc;scale=self.scale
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
    def view(self,w,h,a=0,e=.03,act=None,f=1,ppm=None,mid=None,d=0,angle=None):
        action(self.arm,act,f)
        cam=self.cam
        cam.data.type='PERSP' if d else 'ORTHO'
        phi=math.radians(a)
        ray=Vector((math.sin(phi),-math.cos(phi),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        obj=self.body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts=np.array([(inv@v.co)[:] for v in obj.data.vertices])
        dx,dy,dz=np.ptp(pts,axis=0)
        ppm=ppm or min((w-12)/dx,(h-22)/dy)
        center=inv@Vector(mid) if mid else Vector((pts.min(0)+pts.max(0))/2)
        cam.location=rot@center+ray*(d or 5)
        cam.rotation_euler=rot.to_euler()
        if d:cam.data.angle=math.radians(angle) if angle else 2*math.atan(max(w,h)/ppm/(d*2))
        else:cam.data.ortho_scale=max(w,h)/ppm
        self.center=center;self.ppm=ppm;self.pts=pts;self.inv=inv
        return self.expose(w,h)
    def contact(self,rows,path,color=(.95,.91,.84)):
        pics=[]
        for row in rows:
            pics.append(np.concatenate([self.view(*cfg) for cfg in row],1))
        allp=np.concatenate(pics)
        allp[:,:,:3]+=np.asarray(color)*(1-allp[:,:,3:])
        allp[:,:,3]=1
        save(allp,path)
    def proof(self):
        self.contact([[(447,696,a,.05) for a in [0,90,180,-39]],[(447,696,a,.057,c,f) for a,c,f in [(0,'idle',1),(18,'talk',13),(-18,'wave',5),(-90,'idle',42)]]],'tmp/proof.png')
    def portrait(self):
        self.contact([[(650,538,a,0,None,1,930,(0,-.01,1.395),1.7) for a in r] for r in [(0,45,90),(-22,-45,-90)]],'tmp/face.png')
    def game(self):
        tex=next(n for n in self.body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        source=tex.image
        thumb=source.copy()
        thumb.scale(512,512)
        tex.image=thumb
        shots=[(440,620,0,.015,'idle',1,0,(0,-.02,.86),2,54),(360,620,-25,.08,'wave',11,0,(0,-.02,.86),3,50),(264,620,35,.13,'talk',1,0,(0,-.02,.86),6,50),(210,620,-18,.13,'idle',54,0,(0,-.02,.86),20,50),(505,620,-5,0,'idle',42,1100,(0,-.06,1.34),2)]
        self.contact([shots],'tmp/game.png',(.69,.77,.8))
        tex.image=source
        bpy.data.images.remove(thumb)
    def layout(self,path,variation=True):
        W,H=1600,1256
        paper=np.ones((H,W,4),'f')
        j,i=np.ogrid[:H,:W]
        paper[:,:,:3]=np.array([.983,.962,.927])-.06*np.exp(-((j-704)/136)**2)[:,:,None]*[.53,.78,1.]
        paper[773:,:,:3]=[.894,.914,.899]
        paper[772,:,:3]=[.775,.794,.76]
        captions=[]
        def paste(x,y,p):
            h,w=p.shape[:2]
            dst=paper[y:y+h,x:x+w,:3]
            dst[:]=dst*(1-p[:,:,3:])+p[:,:,:3]
        def draw(x1,x2,a,caption,act=None,f=1,tilt=.04,front=False):
            land=act is None and not front
            if land and variation:act='idle'
            y1,y2=(10,720) if land else (795,1189)
            w=x2-x1;h=y2-y1
            if front:
                p=self.view(w,h,a,0,act,f,666,(0,-.032,1.422),1.7)
            else:
                p=self.view(w,h,a,tilt,act,f,392 if land else None)
            if not front:
                px=self.ppm
                uv=(self.pts[:,:2]-np.array(self.center[:2]))*[px,-px]+[(x1+x2)/2,(y1+y2)/2]
                edges=self.pts[self.pts[:,1]<self.pts[:,1].min()+.038,0]
                x=(edges.mean()-self.center.x)*px+(x1+x2)/2
                y=uv[:,1].max()-2
                paper[:,:,:3]-=(.126 if land else .092)*np.exp(-((i-x)/(.30*px))**2-((j-y)/(.028*px))**2)[:,:,None]*[.75,.98,1.15]
                for s in [-1,1]:
                    m=self.inv@Vector((s*.114,-.061,.003))
                    u=(m.x-self.center.x)*px+w*.5+x1
                    v=(self.center.y-m.y)*px+h*.5+y1
                    paper[:,:,:3]-=.21*np.exp(-((i-u)/((.11+.065*math.sin(math.radians(a))**2)*px))**2-((j-v)/(.014*px))**2)[:,:,None]*[.79,.9,1.]
            paste(x1,y1,p)
            captions.append(((x1+x2)*.5,737 if land else 1217,caption))
        draw(6,442,0,'FRONT')
        draw(442,758,-90,'SIDE')
        draw(758,1194,180,'BACK')
        draw(1194,1594,-32 if variation else -35,'THREE QUARTERS',tilt=.088)
        draw(6,476,-6 if variation else -7,'MAREN   /   LIGHTHOUSE KEEPER',front=True)
        draw(476,688,-13,'IDLE','idle',37,.08)
        draw(688,928,-45,'TALK  /  01','talk',8,.145)
        draw(928,1158,17,'TALK  /  02','talk',23,.056)
        draw(1158,1371,-17,'WAVE  /  01','wave',8,.03)
        draw(1371,1599,31,'WAVE  /  02','wave',23,.109)
        self.body.hide_render=True
        m=bpy.data.materials.new('Ink');m.use_nodes=True
        tree=m.node_tree
        em=tree.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=(.089,.091,.081,1)
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
        for x,y,t in captions:
            f=bpy.data.curves.new('caption','FONT')
            f.body=t;f.align_x='CENTER';f.align_y='CENTER'
            f.size=17;f.space_character=1.30
            ob=bpy.data.objects.new('caption',f)
            self.sc.collection.objects.link(ob)
            ob.data.materials.append(m);ob.location=(x-W/2,H/2-y,0)
        cam=self.cam
        cam.data.type='ORTHO'
        cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
        paste(0,0,self.expose(W,H))
        save(paper,path)
        for ob in list(self.sc.objects):
            if ob.type=='FONT':bpy.data.objects.remove(ob,do_unlink=True)
        self.body.hide_render=False
    def detail(self):
        self.contact([[(380,400,a,.03,None,1,1250,(.48,-.04,.628)) for a in [0,57,114,201]],[(380,490,a,.1,None,1,731,(0,0,.958)) for a in [0,-75,185,39]]],'tmp/detail.png')
