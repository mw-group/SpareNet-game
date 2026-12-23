"""Unlit studio contact sheet from the bound model."""
import bpy,os,math
import numpy as np
from mathutils import Vector
from rig import action
def emission(obj,vertex=False):
    m=bpy.data.materials.new('paint preview')
    m.use_nodes=True
    tree=m.node_tree
    if vertex:
        color=tree.nodes.new('ShaderNodeVertexColor');color.layer_name='Color'
    else:
        color=tree.nodes.new('ShaderNodeTexImage')
        color.image=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    em=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(color.outputs[0],em.inputs[0])
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    obj.data.materials[0]=m

def page(body,arm,savepic,proof=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4 if proof else 8
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.55
    W,H=1600,1280
    scale=1 if proof else 2
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(body)
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.982,.957,.911])-.045*np.exp(-((j-730)/175)**2)[:,:,None]*[.54,.89,1.12]
    paper[808:,:,:3]=[.917,.921,.904]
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
    def draw(x0,x1,y0,y1,a,e,label,act=None,frame=1,fit=1,portrait=False):
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=[np.array([(inv@v.co)[:] for v in ob.evaluated_get(deps).data.vertices]) for ob in [body]]
        allv=np.concatenate(pts)
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(allv,axis=0)
        ppm=min((w-12)/dx,(h-20)/dy)*fit
        if not act:ppm=412
        center=(allv.min(0)+allv.max(0))/2
        if not act:center[1]=.822
        if portrait:
            center=np.array((inv@Vector((0,-.024,1.351)))[:])
            ppm=764
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        if not portrait:
            feet=pts[0]
            uu=(feet[:,0]-center[0])*ppm+w/2+x0
            vv=(center[1]-feet[:,1])*ppm+h/2+y0
            yy=min(y1,vv.max())-3
            xx=(uu[vv>yy-15].mean() if np.any(vv>yy-15) else x0+w*.5)
            dy=10 if not act else 6
            softness=(.132 if not act else .085)
            paper[:,:,:3]-=softness*np.exp(-((i-xx)/(.291*ppm))**2-((j-yy)/dy)**2)[:,:,None]*[.75,.99,1.19]
            if not act:
                for s in [-1,1]:
                    foot=inv@Vector((s*.095,-.066,.007))
                    u=(foot.x-center[0])*ppm+w/2+x0
                    v=(center[1]-foot.y)*ppm+h/2+y0
                    paper[:,:,:3]-=.185*np.exp(-((i-u)/(41+22*math.sin(angle)**2))**2-((j-v-3)/6)**2)[:,:,None]*[.78,.93,1]
        over(x0,y0,shot(w,h))
        if not portrait:captions.append(((x0+x1)/2,766 if not act else 1232,label))
    draw(7,416,9,750,0,.03,'FRONT')
    draw(416,761,9,750,90,.03,'SIDE')
    draw(761,1177,9,750,180,.03,'BACK')
    draw(1177,1596,9,750,-37,.085,'THREE QUARTERS')
    # close view from eye height, below it the natural crop through shoulders
    paper[808:,:452,:3]=[.851,.86,.831]
    draw(0,452,808,H,-8,.055,'',portrait=True)
    draw(459,671,824,1201,-6,.078,'IDLE','idle',23)
    draw(671,903,824,1201,24,.095,'TALK  /  01','talk',10)
    draw(903,1135,824,1201,-43,.138,'TALK  /  02','talk',42)
    draw(1135,1360,824,1201,6,.074,'WAVE  /  01','wave',7)
    draw(1360,1595,824,1201,32,.115,'WAVE  /  02','wave',23)
    body.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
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
    body.hide_render=False
