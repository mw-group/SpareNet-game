"""Contact print, from the exported file. Emission only, Standard display."""
import bpy,os,math
import numpy as np
from mathutils import Vector
from rig import action
from sheet import emission
from atelier import pixels,save
def page(body,arm,proof=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4 if proof else 8
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.4
    W,H=1600,1246
    scale=1 if proof else 2
    cam=bpy.data.objects.new('Proof press',bpy.data.cameras.new('Proof press'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    emission(body)
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.982,.957,.911])-.05*np.exp(-((j-700)/162)**2)[:,:,None]*[.54,.89,1.12]
    paper[774:,:,:3]=[.916,.923,.912]
    paper[773,:,:3]=[.819,.789,.732]
    def shot(x0,y0,w,h):
        sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        frame=pixels('tmp/exposure.png')
        frame[:,:,:3]*=frame[:,:,3:]
        p=frame.reshape(h,scale,w,scale,4).mean((1,3))
        area=paper[y0:y0+h,x0:x0+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    captions=[]
    def draw(x0,x1,a,e,label,act='idle',frame=70,view='upper'):
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y');inv=rot.inverted()
        p=np.array([(inv@v.co)[:] for v in body.evaluated_get(deps).data.vertices])
        upper=view=='upper';face=view=='face'
        y0,y1=(9,715) if upper else (792,1180)
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(p,axis=0)
        center=(p.min(0)+p.max(0))/2
        if face:
            ppm=578
            center=inv@Vector((-.04,-.16,1.482))
        elif upper:
            ppm=min(368,(w-9)/dx)
            center[1]=p[:,1].min()+(h/2-16)/ppm
        else:
            ppm=min(190,(w-12)/dx)
            center[1]=p[:,1].min()+(h/2-12)/ppm
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        if not face:
            xx=x0+w*.5-ppm*center[0];yy=y1-(16 if upper else 12)-2
            paper[:,:,:3]-=.126*np.exp(-((i-xx)/(.326*ppm))**2-((j-yy)/(10 if upper else 5))**2)[:,:,None]*[.75,.99,1.19]
            for s in [-1,1]:
                foot=inv@Vector((s*.15,-.082,.004))
                u=(foot.x-center[0])*ppm+w/2+x0
                v=(center[1]-foot.y)*ppm+h/2+y0
                paper[:,:,:3]-=.203*np.exp(-((i-u)/((.132+.078*math.sin(angle)**2)*ppm))**2-((j-v-2)/(.017*ppm))**2)[:,:,None]*[.72,.93,1]
        print('shot',label,ppm)
        shot(x0,y0,w,h)
        captions.append(((x0+x1)/2,735 if upper else 1210,label))
    draw(7,425,0,.04,'FRONT')
    draw(425,766,90,.047,'SIDE')
    draw(766,1183,180,.045,'BACK')
    draw(1183,1596,-36,.096,'THREE QUARTERS')
    draw(0,409,-11,.043,'TOBIT    /    MILLER','idle',55,'face')
    draw(410,610,31,.113,'IDLE','idle',22,'pose')
    draw(610,854,-46,.068,'TALK  /  01','talk',7,'pose')
    draw(854,1122,22,.147,'TALK  /  02','talk',42,'pose')
    draw(1122,1346,3,.036,'WAVE  /  01','wave',7,'pose')
    draw(1346,1596,-26,.09,'WAVE  /  02','wave',23,'pose')
    body.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.115,.091,.074,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17 if y<770 else 16;f.space_character=1.37
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    sc.cycles.samples=9
    shot(0,0,W,H)
    save(paper[::-1].copy(),'tmp/sheet.png' if proof else 'out/sheet.png')
