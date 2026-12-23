import os,math,bpy
from mathutils import Vector
import numpy as np
import rig
from paint import savepic
def setup(body,samples):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
    sc.cycles.device='CPU';sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.5
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    for ma in body.data.materials:
        tree=ma.node_tree
        tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        for node in list(tree.nodes):
            if node.type=='EMISSION':tree.nodes.remove(node)
        em=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(tex.outputs[0],em.inputs[0])
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    return sc,cam

def shot(sc,w,h,scale=1):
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
def stack(body,arm,views,ncol,w,h,path):
    sc,cam=setup(body,5)
    rows=[]
    for k,(a,e,name,frame) in enumerate(views):
        rig.action(arm,name,frame)
        ang=math.radians(a)
        ray=Vector((math.sin(ang),-math.cos(ang),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        ob=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        p=np.array([(rot.inverted()@v.co)[:] for v in ob.data.vertices])
        mid=rot@Vector((p.min(0)+p.max(0))/2)
        cam.location=mid+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)*max(np.ptp(p[:,0])/w,np.ptp(p[:,1])/h)*1.06
        pic=shot(sc,w,h)
        pic[:,:,:3]+=(1-pic[:,:,3:])*[.974,.943,.881]
        pic[:,:,3]=1
        if k%ncol==0:rows.append([])
        rows[-1].append(pic)
    savepic(np.vstack([np.hstack(row) for row in rows])[::-1],path)
def review(body,arm):
    stack(body,arm,[(a,e,None,1) for a,e in [(0,.04),(-37,.21),(90,.04),(-90,.1),(180,.04),(138,.31),(12,.67),(-135,-.36)]],2,670,515,'tmp/turn.png')
def head(body,arm):
    sc,cam=setup(body,8)
    views=[]
    for a,e,z in [(0,.08,.536),(-30,.42,.606),(-70,.45,.721),
                  (65,.17,.692),(-165,.18,.698),(116,.29,.701)]:
        rig.action(arm,None,1)
        ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),e)).normalized()
        mid=Vector((0,0,z))
        cam.location=mid+ray*4
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=.75
        pic=shot(sc,740,494)
        pic[:,:,:3]+=(1-pic[:,:,3:])*[.974,.943,.881]
        pic[:,:,3]=1
        views.append(pic)
    savepic(np.vstack([np.hstack(views[k:k+2]) for k in range(0,6,2)])[::-1],'tmp/head.png')
def boots(body,arm):
    sc,cam=setup(body,8)
    views=[]
    for a,e,name,f in [(0,.1,None,1),(47,.23,None,1),(179,.08,None,1),
                       (0,-6,None,1),(0,.09,'wind',19),(-27,-.19,'wind',19)]:
        rig.action(arm,name,f)
        ob=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        bottom=[v.co for v in ob.data.vertices if any(
            body.vertex_groups[g.group].name.startswith('foot') and g.weight>.77 for g in v.groups)]
        mid=sum(bottom,Vector())/len(bottom)
        if not name:mid.z=.118
        ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),e)).normalized()
        cam.location=mid+ray*4
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=.68
        pic=shot(sc,650,345)
        pic[:,:,:3]+=(1-pic[:,:,3:])*[.974,.943,.881]
        pic[:,:,3]=1
        views.append(pic)
    savepic(np.vstack([np.hstack(views[k:k+2]) for k in range(0,6,2)])[::-1],'tmp/roots.png')
def poses(body,arm):
    v=[]
    for name,f in [('idle',13),('notice',9),('wind',10),('wind',19),('leap',8),('rest',1),('run',4),('dazed',22),('hit',1)]:
        v.extend([(a,e,name,f) for a,e in [(0,.16),(66,.17),(-133,.22),(27,.52)]])
    stack(body,arm,v,4,410,296,'tmp/poses.png')

def sheet(body,arm,proof=False):
    sc,cam=setup(body,5 if proof else 12)
    W,H=1600,1160
    scale=1 if proof else 2
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.987,.964,.918])-.052*np.exp(-((j-412)/145)**2)[:,:,None]*[.54,.91,1.12]
    paper[474:,:,:3]=np.array([.935,.936,.91])-.032*np.exp(-((j[474:]-1050)/226)**2)[:,:,None]*[.9,1,.72]
    paper[473,:,:3]=[.819,.789,.732]
    captions=[]
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    def draw(x0,x1,y0,y1,a,e,label,name=None,frame=1,air=0):
        rig.action(arm,name,frame)
        ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        ob=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts=np.array([v.co[:] for v in ob.data.vertices])
        p=np.array([(inv@v.co)[:] for v in ob.data.vertices])
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(p,axis=0)
        # Orthos share scale and floor. Leave room for actual hang time.
        ppm=min((w-23)/dx,(h-22-air)/dy)
        if not name:ppm=310
        else:ppm=min(ppm,225 if name not in ('wind','rest') else 244)
        center=(p.min(0)+p.max(0))/2
        center[1]=p[:,1].min()+(h*.5-12-air)/ppm
        cam.location=rot@Vector(center)+ray*6
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        uu=(p[:,0]-center[0])*ppm+w/2+x0
        vv=(center[1]-p[:,1])*ppm+h/2+y0
        yy=y1-13
        xx=np.mean(uu[(pts[:,2]<pts[:,2].min()+.14)&(np.abs(pts[:,0])<.35)]) if name not in ('wind','rest','leap') else (x0+x1)/2
        if not np.isfinite(xx):xx=(x0+x1)/2
        shadow=.135 if not air else .078
        paper[:,:,:3]-=shadow*np.exp(-((i-xx)/(.35*ppm))**2-((j-yy)/(.042*ppm))**2)[:,:,None]*[.75,.99,1.19]
        if not air:
            for side in (-1,1):
                fl=(pts[:,0]*side>.035)&(pts[:,0]*side<.325)
                bottom=vv[fl].max()
                edge=fl&(vv>bottom-.052*ppm)
                if bottom<yy-.071*ppm:continue
                mid=np.mean(uu[edge])
                wid=max(.096*ppm,np.ptp(uu[edge])*.46)
                paper[:,:,:3]-=.168*np.exp(-((i-mid)/wid)**2-((j-bottom+1)/(.021*ppm))**2)[:,:,None]*[.78,.93,1]
        pic=shot(sc,w,h,scale)
        assert max(pic[:2,:,3].max(),pic[-2:,:,3].max(),pic[:,:2,3].max(),pic[:,-2:,3].max())==0,(label,dx,dy)
        over(x0,y0,pic)
        captions.append(((x0+x1)/2,y1+26,label,18 if not name else 16))
    draw(8,462,12,409,0,.035,'FRONT')
    draw(462,720,12,409,90,.035,'SIDE')
    draw(720,1170,12,409,180,.035,'BACK')
    draw(1170,1594,12,409,-32,.14,'THREE QUARTERS')
    scenes=[
        ('walk',15,-29,.125,0),('run',9,148,.165,7),('notice',9,-6,.14,17),('wind',19,-31,.115,0),
        ('leap',8,35,-.35,28),('rest',3,23,-.14,0),('hit',7,-38,.23,0),('dazed',3,-12,.19,0)]
    for k,(name,f,a,e,air) in enumerate(scenes):
        x=k%4*392+16;y=491+335*(k//4)
        draw(x,x+392,y,y+267,a,e,name.upper(),name,f,air)
    body.hide_render=True
    ink=bpy.data.materials.new('Ink');ink.use_nodes=True
    tree=ink.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.121,.077,.074,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t,size in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=size;f.space_character=1.34
        ob=bpy.data.objects.new('caption',f);sc.collection.objects.link(ob)
        ob.data.materials.append(ink);ob.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    over(0,0,shot(sc,W,H,scale))
    savepic(paper[::-1].copy(),'tmp/sheet.png' if proof else 'out/sheet.png')

def distance(body,arm):
    sc,cam=setup(body,8)
    cam.data.type='PERSP';cam.data.angle=math.radians(55)
    w=448;h=320;pics=[]
    for name,f,a,d in [('idle',1,0,4),('walk',7,-26,7),('wind',19,-9,11),('run',9,12,4),('dazed',22,-15,8),('idle',1,3,12)]:
        rig.action(arm,name,f)
        ang=math.radians(a)
        ray=Vector((math.sin(ang),-math.cos(ang),.38)).normalized()
        mid=Vector((0,0,.47))
        cam.location=mid+ray*d
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        pic=shot(sc,w,h)
        pic[:,:,:3]+=(1-pic[:,:,3:])*[.71,.806,.555]
        pic[:,:,3]=1
        pics.append(pic)
    savepic(np.vstack([np.hstack(pics[:3]),np.hstack(pics[3:])])[::-1],'tmp/distance.png')
def choices(body,arm):
    stack(body,arm,[(a,e,name,f) for name,f,a1,e in [
        ('notice',9,[-32,0,29,57],.10),
        ('walk',15,[-51,-21,17,36],.115),
        ('run',9,[153,128,-48,34],.165),
        ('wind',19,[-44,-15,15,43],.04),
        ('leap',8,[-60,-19,9,40],-.39),
        ('rest',3,[-29,-12,12,37],-.15),
        ('hit',7,[-27,-16,20,35],.21),
        ('dazed',3,[-35,-10,8,36],.15)] for a in a1],4,370,265,'tmp/choices.png')

def mask(body,arm):
    sc,cam=setup(body,8)
    next(n for n in body.data.materials[0].node_tree.nodes if n.type=='EMISSION').inputs['Strength'].default_value=.07
    rig.action(arm,None,1)
    cam.data.ortho_scale=.58
    cam.location=Vector((0,-4,.49))
    cam.rotation_euler=(math.pi/2,0,0)
    savepic(shot(sc,800,480)[::-1],'tmp/night.png')
