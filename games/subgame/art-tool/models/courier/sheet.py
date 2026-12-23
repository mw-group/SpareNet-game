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

def page(body,arm,prop,savepic,proof=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5 if proof else 14
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.55
    W,H=1600,1220
    scale=1 if proof else 2
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(body);emission(prop,True)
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
    def draw(x0,x1,y0,y1,a,e,label,act=None,frame=1,fit=1,weapon=False):
        prop.hide_render=not weapon
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=[np.array([(inv@v.co)[:] for v in ob.evaluated_get(deps).data.vertices]) for ob in ([body,prop] if weapon else [body])]
        allv=np.concatenate(pts)
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(allv,axis=0)
        ppm=min((w-12)/dx,(h-20)/dy)*fit
        if not act:ppm=376
        center=(allv.min(0)+allv.max(0))/2
        if not act:center[1]=.93
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        if not act or act in ['idle','cut2','run']:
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
                    foot=inv@Vector((s*.125,-.066,.007))
                    u=(foot.x-center[0])*ppm+w/2+x0
                    v=(center[1]-foot.y)*ppm+h/2+y0
                    paper[:,:,:3]-=.185*np.exp(-((i-u)/(41+22*math.sin(angle)**2))**2-((j-v-3)/6)**2)[:,:,None]*[.78,.93,1]
        over(x0,y0,shot(w,h))
        captions.append(((x0+x1)/2,770 if not act else 1183,label))
    draw(9,413,9,752,0,.035,'FRONT')
    draw(413,768,9,752,90,.04,'SIDE')
    draw(768,1174,9,752,180,.035,'BACK')
    draw(1174,1591,9,752,-36,.105,'THREE QUARTERS')
    draw(13,234,828,1152,-10,.1,'IDLE','idle',23,weapon=True)
    draw(234,499,828,1152,-58,.128,'RUN  /  01','run',5,weapon=True)
    draw(499,764,828,1152,137,.212,'RUN  /  02','run',15,weapon=True)
    draw(764,1035,828,1152,-31,.17,'CUT 2','cut2',6,weapon=True)
    draw(1035,1324,828,1152,49,-.18,'GLIDE','glide',15,weapon=True)
    draw(1324,1589,828,1152,-139,.17,'CLIMB','climb',18,weapon=True)
    body.hide_render=True;prop.hide_render=True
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
