"""Unlit print from the reimported GLB. No relighting of the character."""
import bpy, math,os
import numpy as np
from mathutils import Vector
from rig import action
from sheet import emission
from paint import savepic

def sheet(o,arm,proof=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=3 if proof else 10
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.55
    W,H=1600,1240
    ss=1 if proof else 2
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(o)
    paper=np.ones((H,W,3),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:]=np.array([.984,.961,.918])-.049*np.exp(-((j-712)/182)**2)[:,:,None]*[.54,.89,1.12]
    paper[794:]=[.924,.931,.904]
    paper[793]=[.819,.789,.732]
    captions=[]
    def exposure(x,y,w,h):
        sc.render.resolution_x=w*ss;sc.render.resolution_y=h*ss
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*w*h*ss*ss,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        pic=pixels.reshape(h*ss,w*ss,4)[::-1].copy()
        pic[:,:,:3]*=pic[:,:,3:]
        pic=pic.reshape(h,ss,w,ss,4).mean((1,3))
        area=paper[y:y+h,x:x+w]
        area[:]=area*(1-pic[:,:,3:])+pic[:,:,:3]
    def draw(l,r,a,e,act,f,caption,top=False):
        action(arm,act,f)
        deps=bpy.context.evaluated_depsgraph_get()
        rad=math.radians(a)
        ray=Vector((math.sin(rad),-math.cos(rad),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        p=np.array([(inv@v.co)[:] for v in o.evaluated_get(deps).data.vertices])
        y,y1=(8,742) if top else (808,1165)
        w=r-l;h=y1-y
        ppm=min((w-9)/np.ptp(p[:,0]),474 if top else 229)
        center=(p.min(0)+p.max(0))*.5
        center[1]=p[:,1].min()+(h/2-21)/ppm
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        foot=p[p[:,1]<p[:,1].min()+.038]
        xx=(np.median(foot[:,0])-center[0])*ppm+l+w/2
        yy=y1-24
        dy=12 if top else 6
        paper[:]-=.119*np.exp(-((i-xx)/(.296*ppm))**2-((j-yy)/dy)**2)[:,:,None]*[.82,.97,1.12]
        for u in [-1,1,0]:
            q=inv@Vector((u*.121,-.065,0) if u else (.3,-.129,0))
            x=(q.x-center[0])*ppm+l+w/2
            y2=(center[1]-q.y)*ppm+y+h/2
            spread=(.117+.026*abs(math.sin(rad))) if u else .046
            paper[:]-=.21*np.exp(-((i-x)/(ppm*spread))**2-((j-y2+2)/(.013*ppm))**2)[:,:,None]*[.78,.93,1]
        exposure(l,y,w,h)
        captions.append(((l+r)/2,757 if top else 1195,caption))
    draw(5,419,0,.045,'idle',1,'FRONT',True)
    draw(419,768,-90,.042,'idle',1,'SIDE',True)
    draw(768,1180,180,.043,'idle',1,'BACK',True)
    draw(1180,1595,29,.08,'idle',1,'THREE QUARTERS',True)
    draw(435,645,16,.1,'idle',72,'IDLE')
    draw(645,886,-40,.116,'talk',12,'TALK  /  01')
    draw(886,1123,14,.08,'talk',41,'TALK  /  02')
    draw(1123,1356,-15,.05,'wave',8,'WAVE  /  01')
    draw(1356,1599,28,.093,'wave',22,'WAVE  /  02')
    action(arm,'idle',21)
    ray=Vector((-.023,-1,.018)).normalized()
    cam.location=Vector((-.018,-.16,1.189))+ray*1.7
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.lens=36*1.7/.578
    exposure(0,794,428,H-794)
    paper[794:,428]=[.824,.831,.793]
    cam.data.type='ORTHO'
    o.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.115,.091,.074,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        font=bpy.data.curves.new('caption','FONT')
        font.body=t;font.align_x='CENTER';font.align_y='CENTER'
        font.size=17;font.space_character=1.37
        obj=bpy.data.objects.new('caption',font);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    exposure(0,0,W,H)
    savepic(paper*255,'tmp/sheet.png' if proof else 'out/sheet.png')
