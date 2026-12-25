"""Unlit studio contact sheet from the bound model."""
import bpy,os,math,bmesh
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
    def draw(x0,x1,y0,y1,a,e,label,act=None,frame=1,fit=1):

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
        if not act:ppm=min((w-10)/dx,405)
        center=(allv.min(0)+allv.max(0))/2
        if not act:center[1]=.785
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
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
                foot=inv@Vector((s*.108,-.066,.007))
                u=(foot.x-center[0])*ppm+w/2+x0
                v=(center[1]-foot.y)*ppm+h/2+y0
                paper[:,:,:3]-=.185*np.exp(-((i-u)/(41+22*math.sin(angle)**2))**2-((j-v-3)/6)**2)[:,:,None]*[.78,.93,1]
        spade=inv@Vector((.355,-.143,-.021))
        u=(spade.x-center[0])*ppm+w/2+x0
        v=(center[1]-spade.y)*ppm+h/2+y0
        paper[:,:,:3]-=.13*np.exp(-((i-u)/(.065*ppm))**2-((j-v)/(.014*ppm))**2)[:,:,None]*[.78,.93,1]
        over(x0,y0,shot(w,h))
        captions.append(((x0+x1)/2,770 if not act else 1183,label))

    draw(1,450,9,752,0,.035,'FRONT')
    draw(450,725,9,752,90,.035,'SIDE')
    draw(725,1173,9,752,180,.035,'BACK')
    draw(1173,1599,9,752,-38,.095,'THREE QUARTERS')
    action(arm,None,1)
    # Isolate Ebba for the portrait only. Keep the fixed prop in every full view.
    original=body.data
    headshot=original.copy()
    bm=bmesh.new();bm.from_mesh(headshot)
    layer=bm.verts.layers.deform.active
    index=body.vertex_groups['root'].index
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[layer].get(index,0)>.99],context='VERTS')
    bm.to_mesh(headshot);bm.free()
    body.data=headshot
    cam.location=Vector((.43,-4.91,1.425))
    cam.rotation_euler=(Vector((.002,-.02,1.328))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=.62
    over(4,812,shot(406,405))
    body.data=original
    bpy.data.meshes.remove(headshot)
    draw(416,641,828,1152,-4,.07,'IDLE','idle',29)
    draw(641,887,828,1152,-19,.06,'TALK  /  01','talk',8)
    draw(887,1120,828,1152,21,.13,'TALK  /  02','talk',42)
    draw(1120,1362,828,1152,-12,.1,'WAVE  /  01','wave',7)
    draw(1362,1597,828,1152,11,.12,'WAVE  /  02','wave',24)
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
def angles(body,arm,savepic):
    sc=bpy.context.scene
    cam=sc.camera
    cam.data.type='PERSP'
    body.hide_render=False
    sc.cycles.samples=8
    for o in bpy.data.objects:
        if o.type=='FONT':o.hide_render=True
    def view(angle,elev,dist,mid,w,h,fov):
        ray=Vector((math.sin(math.radians(angle)),-math.cos(math.radians(angle)),elev)).normalized()
        cam.location=Vector(mid)+ray*dist
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        cam.data.angle=math.radians(fov)
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.empty(h*w*4,dtype='f');im.pixels.foreach_get(p)
        p=p.reshape(h,w,4)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.78,.833,.84])*(1-p[:,:,3:])
        p[:,:,3]=1
        bpy.data.images.remove(im)
        return p
    action(arm,None,1)
    views=[view(a,.04,1.7,(0,-.04,1.322),593,523,20.5) for a in [0,35,72]]
    underside=[view(a,-.48,1.7,(0,-.04,1.322),593,523,20.5) for a in [0,40,100]]
    savepic(np.vstack((np.hstack(underside),np.hstack(views))),'tmp/jaw.png')
    collar=[view(a,.14,1.7,(-.172,-.01,.957),512,400,16.2) for a in [0,-52,-112]]
    over=[view(a,.48,1.7,(-.172,-.01,.957),512,400,16.2) for a in [24,-24,-167]]
    savepic(np.vstack((np.hstack(over),np.hstack(collar))),'tmp/sleeves.png')
    more=[]
    for s in [1,-1]:
        more.append(np.hstack([view(s*a,.08,1.7,(.123*s,-.09,1.288),520,590,13.8) for a in [18,55,79]]))
    savepic(np.vstack(more[::-1]),'tmp/temples.png')
    lifts=[]
    for i in [2,9,24]:
        action(arm,'wave',i)
        lifts.append(np.hstack([view(a,.07,2,(-.23,-.025,1.039),441,283,18.2) for a in [0,-55,-114]]))
    savepic(np.vstack(lifts[::-1]),'tmp/lifts.png')
    action(arm,None,1)
    angles=[0,45,90,160,-45,-90]
    imgs=[view(a,0,1.7,(0,-.015,1.33),505,468,20.5) for a in angles]
    savepic(np.vstack((np.hstack(imgs[3:]),np.hstack(imgs[:3]))),'tmp/faces.png')
    imgs=[]
    for act,frame in [('wave',7),('wave',24),('talk',42)]:
        action(arm,act,frame)
        imgs.append(np.hstack([view(a,.068,4,(0,-.07,.85),315,406,26.6) for a in [-62,-31,0,24,51]]))
    savepic(np.vstack(imgs[::-1]),'tmp/gestures.png')
    action(arm,'idle',14)
    mat=body.data.materials[0]
    im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    im.scale(512,512)
    views=[view(a,e,d,(0,-.04,.82),413,715,52) for a,e,d in [(0,.07,2),(-40,.09,2),(26,.2,5),(0,.1,20)]]
    savepic(np.hstack(views),'tmp/distance.png')
