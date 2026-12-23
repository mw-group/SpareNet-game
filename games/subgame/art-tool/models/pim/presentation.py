"""Unlit sheet. Adapted from the hero's sheet script."""
import bpy,os,math
from mathutils import Vector
import numpy as np
from sheet import emission
from rig import action
from review import savepic

def page(body,arm,proof=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4 if proof else 9
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.55
    W,H=1600,1290
    scale=1 if proof else 2
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(body)
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.982,.957,.911])-.045*np.exp(-((j-730)/175)**2)[:,:,None]*[.54,.89,1.12]
    paper[808:,:,:3]=[.909,.93,.913]
    paper[807,:,:3]=[.819,.789,.732]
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
    def draw(x0,x1,y0,y1,a,e,label,act=None,frame=1):
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=np.array([(inv@v.co)[:] for v in body.evaluated_get(deps).data.vertices])
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(pts,axis=0)
        ppm=min((w-5)/dx,(h-16)/dy)
        center=(pts.min(0)+pts.max(0))/2
        if not act:ppm=528;center[1]=.636
        else:
            ppm=min(284,ppm)
            center[1]=pts[:,1].min()+(h/2-15)/ppm
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        uu=(pts[:,0]-center[0])*ppm+w/2+x0
        vv=(center[1]-pts[:,1])*ppm+h/2+y0
        print('Crop',label,round(min(uu)-x0),round(x1-max(uu)),round(min(vv)-y0),round(y1-max(vv)))
        yy=vv.max()-3
        xx=uu[vv>yy-13].mean()
        dy=11 if not act else 6
        softness=(.137 if not act else .112)
        paper[:,:,:3]-=softness*np.exp(-((i-xx)/(.215*ppm))**2-((j-yy)/dy)**2)[:,:,None]*[.75,.99,1.19]
        if not act:
            for s in [-1,1]:
                foot=inv@Vector((s*.085,-.066,.005))
                u=(foot.x-center[0])*ppm+w/2+x0
                v=(center[1]-foot.y)*ppm+h/2+y0
                paper[:,:,:3]-=.163*np.exp(-((i-u)/(44+23*math.sin(angle)**2))**2-((j-v-3)/6)**2)[:,:,None]*[.78,.93,1]
        over(x0,y0,shot(w,h))
        captions.append(((x0+x1)/2,769 if not act else 1249,label))
    draw(10,458,8,752,0,.038,'FRONT')
    draw(458,756,8,752,90,.05,'SIDE')
    draw(756,1204,8,752,180,.04,'BACK')
    draw(1204,1599,8,752,-37,.12,'THREE QUARTERS')
    draw(497,674,832,1215,-13,.10,'IDLE','idle',27)
    draw(674,922,832,1215,22,.115,'TALK  /  01','talk',7)
    draw(922,1163,832,1215,-39,.12,'TALK  /  02','talk',43)
    draw(1163,1375,832,1215,4,.085,'WAVE  /  01','wave',8)
    draw(1375,1592,832,1215,156,.12,'WAVE  /  02','wave',23)
    # Portrait at a separate scale
    action(arm,None,1)
    ray=Vector((-.115,-1,.021)).normalized()
    cam.location=Vector((-.006,0,1.034))+ray*5
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=.554
    over(0,808,shot(480,482))
    body.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree;em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.115,.091,.074,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17;f.space_character=1.37
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    over(0,0,shot(W,H))
    savepic(paper[::-1].copy(),'tmp/sheet.png' if proof else 'out/sheet.png')
