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
    sc.cycles.samples=3 if proof else 7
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
        
        action(arm,act or "idle",frame if act else 70)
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
        if not act:ppm=min(402,(w-15)/dx)
        center=(allv.min(0)+allv.max(0))/2
        if not act:center[1]=.85
        if portrait:
            ppm=755
            center=(inv@Vector((0,-.06,1.440)))[:]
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
                    foot=inv@Vector((s*.14,-.066,.007))
                    u=(foot.x-center[0])*ppm+w/2+x0
                    v=(center[1]-foot.y)*ppm+h/2+y0
                    paper[:,:,:3]-=.185*np.exp(-((i-u)/(41+22*math.sin(angle)**2))**2-((j-v-3)/6)**2)[:,:,None]*[.78,.93,1]
        over(x0,y0,shot(w,h))
        captions.append(((x0+x1)/2,770 if not act else 1183,label))
    draw(0,427,9,752,0,.021,'FRONT')
    draw(427,741,9,752,-90,.023,'SIDE')
    draw(741,1168,9,752,180,.021,'BACK')
    draw(1168,1600,9,752,31,.096,'THREE QUARTERS')
    draw(0,378,808,1220,6,.025,'','idle',66,portrait=True)
    draw(385,609,828,1152,-9,.055,'IDLE','idle',20)
    draw(609,855,828,1152,-56,.117,'TALK  /  01','talk',6)
    draw(855,1110,828,1152,29,.086,'TALK  /  02','talk',22)
    draw(1110,1344,828,1152,-9,.065,'WAVE  /  01','wave',8)
    draw(1344,1598,828,1152,48,.055,'WAVE  /  02','wave',23)
    if proof:
        # 512-pixel runtime preview at conversation and approach distances
        im=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        def headshot(label):
            # Actual pinhole view at 1.7 m, with sufficient crop to assess stud,
            # hairline and forehead joins. Also look down on both shoulder seams.
            cam.data.type='PERSP'
            action(arm,None,1)
            def row(angles,ht,tilt,fov):
                frames=[]
                for deg in angles:
                    cam.data.angle=math.radians(fov)
                    a=math.radians(deg)
                    mid=Vector((0,0,ht))
                    ray=Vector((math.sin(a),-math.cos(a),tilt)).normalized()
                    cam.location=mid+ray*1.7
                    cam.data.shift_x=(.125*math.sin(a)+.022*math.cos(a)) if ht>1.4 else 0
                    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
                    p=shot(640,536)
                    p[:,:,:3]+=(1-p[:,:,3:])*[.959,.916,.843]
                    p[:,:,3]=1
                    frames.append(p)
                cam.data.shift_x=0
                return np.concatenate(frames,axis=1)
            savepic(np.concatenate([row([0,45,90],1.419,0,25),
                      row([-45,-90,172],1.419,.05,25)],axis=0)[::-1].copy(),'tmp/heads'+label+'.png')
            if label=='1024':
                savepic(np.concatenate([row([0,52,120],1.05,.22,25),
                    row([180,-38,-153],1.065,.63,26)],axis=0)[::-1].copy(),'tmp/shoulders.png')
        headshot('1024')
        im.scale(512,512)
        headshot('512')
        cam.data.type='PERSP'
        cam.data.angle=math.radians(56)
        frames=[]
        action(arm,'idle',62)
        for dist,deg in [(2,0),(2,-90),(2,39),(6,-26),(20,10)]:
            a=math.radians(deg)
            mid=Vector((0,0,.89))
            cam.location=mid+Vector((math.sin(a),-math.cos(a),.06)).normalized()*dist
            cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
            p=shot(360,610)
            p[:,:,:3]+=(1-p[:,:,3:])*[.74,.79,.66]
            p[:,:,3]=1
            frames.append(p)
        savepic(np.concatenate(frames,axis=1)[::-1].copy(),'tmp/approach.png')
        cam.data.type='ORTHO'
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
