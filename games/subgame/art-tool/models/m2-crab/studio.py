import bpy,os,math,numpy as np
from mathutils import Vector
from rig import action

def save(pixels,path):
    im=bpy.data.images.new('Proof',pixels.shape[1],pixels.shape[0],alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(pixels[::-1],dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
class Booth:
    def __init__(self,arm,final=False):
        self.arm=arm
        self.k=bpy.data.objects['knot'];self.s=bpy.data.objects['shield']
        sc=self.sc=bpy.context.scene
        sc.render.engine='CYCLES';sc.cycles.device='CPU'
        sc.cycles.samples=8 if final else 3
        sc.cycles.max_bounces=0
        sc.cycles.use_denoising=False
        sc.render.film_transparent=True
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
        sc.render.resolution_percentage=100
        sc.view_settings.view_transform='Standard'
        self.cam=cam=bpy.data.objects.new('Proof camera',bpy.data.cameras.new('Proof camera'))
        sc.collection.objects.link(cam);sc.camera=cam
        cam.data.type='ORTHO'
        self.scale=2 if final else 1
        for mat in list(self.k.data.materials):
            tr=mat.node_tree; im=next(n for n in tr.nodes if n.type=='TEX_IMAGE')
            em=tr.nodes.new('ShaderNodeEmission')
            tr.links.new(im.outputs[0],em.inputs[0]);tr.links.new(em.outputs[0],tr.nodes['Material Output'].inputs[0])
    def render(self,w,h):
        sc=self.sc;scale=self.scale
        sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        data=np.empty(4*w*h*scale**2,dtype='f');im.pixels.foreach_get(data)
        bpy.data.images.remove(im)
        p=data.reshape(h*scale,w*scale,4)[::-1].copy()
        p[:,:,:3]*=p[:,:,3:]
        return p.reshape(h,scale,w,scale,4).mean((1,3))
    def view(self,w,h,a=0,e=.13,clip=None,time=1,shield=True,dist=0,bg=(.98,.952,.907),margin=1.09):
        self.k.hide_render=False;self.s.hide_render=not shield
        action(self.arm,clip,time)
        deps=bpy.context.evaluated_depsgraph_get()
        a=math.radians(a)
        ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        objects=[self.k,self.s] if shield else [self.k]
        verts=[v.co.copy() for o in objects for v in o.evaluated_get(deps).data.vertices]
        pts=np.array([(inv@v)[:] for v in verts])
        center=(pts.max(0)+pts.min(0))/2
        cam=self.cam;cam.rotation_euler=rot.to_euler()
        cam.location=rot@Vector(center)+ray*(dist or 8)
        cam.data.type='PERSP' if dist else 'ORTHO'
        if dist:cam.data.angle=math.radians(55)
        dx,dy,dz=np.ptp(pts,axis=0)
        ppm=min(w/dx,h/dy)/margin
        cam.data.ortho_scale=max(w,h)/ppm
        p=self.render(w,h)
        Y,X=np.ogrid[:h,:w]
        paper=np.ones((h,w,4),'f')
        paper[:,:,:3]=bg
        if not dist:
            origin=inv@Vector((0,0,0))
            sx=(origin.x-center[0])*ppm+w/2
            sy=(center[1]-origin.y)*ppm+h/2
            sh=.195*np.exp(-((X-sx)/(.98*ppm))**2-((Y-sy)/((.077+.75*abs(e))*ppm))**2)
            tracked=set()
            for i,v in enumerate(verts):
                if -.017<v.z<.017 and abs(v.x)>.805 and tuple(v) not in tracked:
                    tracked.add(tuple(v))
                    sx=(pts[i,0]-center[0])*ppm+w/2
                    sy=(center[1]-pts[i,1])*ppm+h/2
                    sh+=.155*np.exp(-((X-sx)/(.133*ppm))**2-((Y-sy)/((.024+.13*abs(e))*ppm))**2)
            sh*=np.clip(np.minimum(X,w-1-X)/18,0,1)*np.clip(np.minimum(Y,h-1-Y)/14,0,1)
            paper[:,:,:3]-=np.minimum(.31,sh[:,:,None])*[.7,.93,1.08]
        paper[:,:,:3]=paper[:,:,:3]*(1-p[:,:,3:])+p[:,:,:3]
        return paper

def proof(arm):
    b=Booth(arm)
    views=[(0,.1),(-36,.23),(90,.12),(180,.17),(0,.24,'idle',17),(-90,.28,'idle',1),(0,.11,None,1,False),(155,.44,None,1,False)]
    rows=[]
    for a,c in zip(views[::2],views[1::2]):rows.append(np.hstack([b.view(730,565,*t) for t in [a,c]]))
    save(np.vstack(rows),'tmp/proof.png')
def test(arm):
    b=Booth(arm)
    views=[('idle',1,0),('notice',9,-25),('walk',12,50),('hit',1,-28),('wind-sweep',25,22),('sweep',5,0),('sweep',8,-40),('sweep',8,30),('wind-stomp',31,0),('wind-stomp',31,-65),('stomp',8,25),('stomp',8,86),('rest',3,0),('dazed',34,8),('hit',5,-90),('walk',7,-32)]
    frames=[b.view(409,341,a,.245,c,t,c!='dazed') for c,t,a in views]
    save(np.vstack([np.hstack(frames[i:i+4]) for i in range(0,len(frames),4)]),'tmp/actions.png')
def distance(arm):
    b=Booth(arm)
    ims=set(n.image for m in b.k.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    for im in ims:im.scale(512,512)
    b.sc.cycles.samples=10
    save(np.hstack([b.view(428,420,a,.275,'idle',f,True,d,(.736,.788,.712)) for f,d,a in [(5,4,0),(48,6,-26),(18,8,132),(19,12,8)]]),'tmp/distance.png')

    save(np.hstack([b.view(428,454,a,.32,'idle',19,False,d,(.736,.788,.712)) for d,a in [(4,175),(6,0),(8,154),(12,189)]]),'tmp/reveal.png')

def sheet(arm,final):
    b=Booth(arm,final)
    w,h=1600,1536
    paper=np.ones((h,w,4),dtype='f')
    ink=(.978,.951,.907);sub=(.917,.923,.913)
    paper[:,:,:3]=ink
    paper[843:,:,:3]=sub
    paper[842,:,:3]=(.827,.794,.746)
    labels=[]
    def tile(x0,x1,y0,y1,label,*args,margin=1.083):
        bg=sub if y0>=842 else ink
        page=b.view(x1-x0,y1-y0-36,*args,bg=bg,margin=margin)
        paper[y0:y1-36,x0:x1]=page
        labels.append(((x0+x1)/2,y1-21,label))
    tile(9,405,4,396,'FRONT',0,.118)
    tile(405,807,4,396,'SIDE',90,.125)
    tile(807,1197,4,396,'BACK',180,.15)
    tile(1197,1591,4,396,'THREE QUARTERS',-33,.27)
    tile(12,589,395,827,'IDLE',5,.216,'idle',13,margin=1.077)
    tile(591,1090,395,827,'SHIELD OFF    /    FRONT',0,.105,None,1,False)
    # use the same pose, hiding only the detachable slate
    tile(1090,1588,395,827,'SHIELD OFF    /    BACK',176,.435,None,1,False)
    tile(8,404,856,1188,'WALK',25,.21,'walk',12)
    tile(404,796,856,1188,'NOTICE',-17,.23,'notice',9)
    tile(796,1195,856,1188,'HIT',-25,.18,'hit',2)
    tile(1195,1592,856,1188,'DAZED',12,.24,'dazed',33,False)
    tile(8,404,1189,1527,'WIND-SWEEP    /    END',-39,.25,'wind-sweep',25)
    tile(404,796,1189,1527,'SWEEP    /    MID',80,.27,'sweep',8)
    tile(796,1195,1189,1527,'WIND-STOMP    /    END',36,.184,'wind-stomp',31)
    tile(1195,1592,1189,1527,'STOMP    /    MID',-16,.225,'stomp',8)
    # Subtle grading of the stage alone
    yy=np.arange(h)
    for y0,bg in [(337,ink),(766,ink),(1121,sub),(1461,sub)]:
        empty=np.clip(1-np.abs(paper[:,:,:3]-bg).max(2)*8,0,1)
        paper[:,:,:3]-=empty[:,:,None]*(.023*np.exp(-((yy-y0)/105)**2))[:,None,None]*[.67,.94,1.11]
    b.k.hide_render=b.s.hide_render=True
    mat=bpy.data.materials.new('Captions')
    mat.use_nodes=True;tr=mat.node_tree
    em=tr.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.121,.094,.079,1)
    tr.links.new(em.outputs[0],tr.nodes['Material Output'].inputs[0])
    for x,y,t in labels:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=16.2;f.space_character=1.3
        ob=bpy.data.objects.new('caption',f);b.sc.collection.objects.link(ob)
        ob.data.materials.append(mat);ob.location=(x-w/2,h/2-y,0)
    b.cam.location=(0,0,20);b.cam.rotation_euler=(0,0,0);b.cam.data.ortho_scale=w
    p=b.render(w,h)
    paper[:,:,:3]=paper[:,:,:3]*(1-p[:,:,3:])+p[:,:,:3]
    save(paper,'out/sheet.png' if final else 'tmp/sheet.png')


def study(arm):
    b=Booth(arm)
    b.sc.cycles.samples=6
    views=[(180,.49,None,1,False),(148,.26,None,1,False),
           (180,2.7,None,1,False),(-90,.17,None,1,False),
           (0,.122),(39,.28,'idle',19)]
    save(np.vstack([np.hstack([b.view(774,516,*v) for v in pair]) for pair in zip(views[::2],views[1::2])]),'tmp/study.png')

def detail(arm):
    b=Booth(arm)
    b.sc.cycles.samples=6
    def crop(a,e,aim,w,h,span,shield=False):
        import math
        b.s.hide_render=not shield
        action(b.arm,None,1)
        a=math.radians(a)
        ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
        b.cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        b.cam.location=Vector(aim)+ray*8
        b.cam.data.ortho_scale=span
        p=b.render(w,h)
        p[:,:,:3]+=np.array((.98,.952,.907))*(1-p[:,:,3:])
        p[:,:,3]=1.
        return p
    angles=[(180,.235),(170,.77),(-122,.51),(84,.29),(0,.12),(-25,.53)]
    save(np.vstack([np.hstack([crop(a,e,(0,.05,1.20),568,409,2.04) for a,e in pair]) for pair in zip(angles[::2],angles[1::2])]),'tmp/detail.png')
