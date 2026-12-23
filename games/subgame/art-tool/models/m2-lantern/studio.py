"""Unlit paint proofs and contact sheet. Render at double resolution for final."""
import bpy,os,math
import numpy as np
from mathutils import Vector
from rig import action
def savepic(px,path,quality=97):
    h,w=px.shape[:2]
    im=bpy.data.images.new('page',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    a=np.ones((h,w,4),'f');a[:,:,:3]=np.clip(px[:,:,:3],0,1)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='JPEG' if path.endswith('jpg') else 'PNG'
    im.save(quality=quality)
    bpy.data.images.remove(im)
def material(o,p):
    import form
    path=os.path.abspath('tmp/gouache.jpg')
    savepic(p/255,path)
    im=bpy.data.images.load(path,check_existing=False)
    im.pack()
    for name in ('body','eyes_shine'):
        m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
        m.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
        m.node_tree.nodes.active=tex
        o.data.materials.append(m)
    for p,(_,_,_,sh) in zip(o.data.polygons,form.F):
        p.use_smooth=True;p.material_index=int(sh)
    o.data.update()
def page(body,arm,final=False):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5 if final else 3
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    W,H=1600,942
    scale=2 if final else 1
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    for m in body.data.materials:
        tree=m.node_tree
        tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        em=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(tex.outputs[0],em.inputs[0])
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    paper=np.ones((H,W,4),dtype='f');j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.982,.957,.911])-.045*np.exp(-((j-536)/123)**2)[:,:,None]*[.54,.89,1.12]
    paper[626:,:,:3]=[.916,.922,.906];paper[625,:,:3]=[.818,.79,.74]
    def shot(w,h):
        sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        buf=np.empty(4*w*h*scale**2,dtype='f')
        im.pixels.foreach_get(buf);bpy.data.images.remove(im)
        frame=buf.reshape(h*scale,w*scale,4)[::-1].copy()
        frame[:,:,:3]*=frame[:,:,3:]
        return frame.reshape(h,scale,w,scale,4).mean((1,3))
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    captions=[]
    def draw(x0,x1,y0,y1,a,e,label,act=None,f=0,ppm=None):
        action(arm,act,round(bpy.data.actions[act].frame_range[1]*f) if act else 1)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=np.array([(inv@v.co)[:] for v in body.evaluated_get(deps).data.vertices])
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(pts,axis=0)
        if not ppm:ppm=min((w-11)/dx,(h-12)/dy,280 if not act else 125)
        center=(pts.min(0)+pts.max(0))/2
        cam.location=rot@Vector(center)+ray*5;cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        if label:
            yy=y1+(5 if act else 0);xx=(x1+x0)/2
            paper[:,:,:3]-=.164*np.exp(-((i-xx)/(.31*ppm))**2-((j-yy)/(.039*ppm))**2)[:,:,None]*[.75,.99,1.19]
            captions.append((xx,593 if not act else 906,label))
        over(x0,y0,shot(w,h))
    draw(5,425,5,559,0,.043,'FRONT')
    draw(425,767,5,559,-90,.04,'SIDE')
    draw(767,1184,5,559,180,.06,'BACK')
    draw(1184,1595,5,559,-28,.152,'THREE QUARTERS')
    for k,(label,angle,elev,f) in enumerate([('idle',0,.16,.23),('walk',36,.24,.38),('notice',-10,.19,.614),('wind-throw',0,.08,1),('throw',-18,.11,.5),('hit',24,.16,.1),('dazed',-17,.18,.28),('rest',-39,.23,.39)]):
        draw(k*200,k*200+200,636,870,angle,elev,label.upper(),label,f)
    if final:
        from gamecheck import strip
        strip(shot,cam,arm,body,savepic)
        cam.data.type='ORTHO';cam.data.sensor_fit='AUTO'
    body.hide_render=True
    if final:
        m=bpy.data.materials.new('Ink');m.use_nodes=True
        tree=m.node_tree
        em=tree.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.115,.091,.074,1)
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
        for x,y,t in captions:
            f=bpy.data.curves.new('caption','FONT')
            f.body=t;f.align_x='CENTER';f.align_y='CENTER'
            f.size=18 if y<600 else 16;f.space_character=1.32
            obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
            obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
        cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
        over(0,0,shot(W,H))
    savepic(paper[::-1].copy(),'out/sheet.png' if final else 'tmp/proof.png')
