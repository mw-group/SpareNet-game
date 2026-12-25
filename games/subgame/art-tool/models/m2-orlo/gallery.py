import bpy,os,math
import numpy as np
from mathutils import Vector
from rig import action
from sheet import emission
from paint import savepic
def setup(o,quality=5):
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=quality
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    sc.render.dither_intensity=.5
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    emission(o)
    return cam
def shot(w,h,k=1):
    sc=bpy.context.scene
    sc.render.resolution_x=w*k;sc.render.resolution_y=h*k
    sc.render.filepath=os.path.abspath('tmp/exposure.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pixels=np.empty(4*w*h*k**2,dtype='f');im.pixels.foreach_get(pixels)
    bpy.data.images.remove(im)
    frame=pixels.reshape(h*k,w*k,4)[::-1].copy()
    frame[:,:,:3]*=frame[:,:,3:]
    return frame.reshape(h,k,w,k,4).mean((1,3))
def camera(cam,az,el,mid,scale,dist=None):
    a=math.radians(az)
    ray=Vector((math.sin(a),-math.cos(a),el)).normalized()
    rot=(-ray).to_track_quat('-Z','Y')
    cam.location=Vector(mid)+ray*(dist or 5)
    cam.rotation_euler=rot.to_euler()
    if dist:
        cam.data.type='PERSP';cam.data.angle=2*math.atan(.5*scale/dist)
    else:
        cam.data.type='ORTHO';cam.data.ortho_scale=scale
    return rot
def proof(cam,arm):
    action(arm,None,1)
    for i,angs in enumerate([[0,45,90],[-45,-90,180]]):
        views=[]
        for a in angs:
            camera(cam,a,0,(0,-.082,1.506),.876,1.70)
            p=shot(528,656)
            views.append(p[:,:,:3]+(1-p[:,:,3:])*[.964,.934,.87])
        savepic(np.hstack(views),'tmp/head%d.png'%i)
def lineup(cam,arm):
    for s,args in enumerate([[(0,'idle',1),(90,'idle',1),(180,'idle',1),(-39,'idle',1)],[(0,'talk',12),(-39,'talk',45),(-19,'wave',7),(35,'wave',24)],[(0,None,1),(-90,None,1),(180,None,1),(36,None,1)]]):
        views=[]
        for a,act,f in args:
            action(arm,act,f)
            camera(cam,a,.055,(0,-.047,1.04),2.24)
            p=shot(396,790)
            views.append(p[:,:,:3]+(1-p[:,:,3:])*[.975,.949,.90])
        savepic(np.hstack(views),'tmp/line%d.png'%s)
def off_axis(o):
    """A proof copy with the root-weighted prop removed for profile & portrait."""
    import bmesh
    dup=o.copy();dup.data=o.data.copy();bpy.context.collection.objects.link(dup)
    indices=[v.index for v in dup.data.vertices if any(g.weight>.99 and dup.vertex_groups[g.group].name=='root' for g in v.groups)]
    bm=bmesh.new();bm.from_mesh(dup.data);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in indices],context='VERTS')
    bm.to_mesh(dup.data);bm.free()
    dup.hide_render=True
    return dup
def distances(cam,o,plain,arm):
    sc=bpy.context.scene
    source=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    tex=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    small=source.copy();small.scale(512,512)
    tex.image=small
    views=[]
    for a,d,w,mid,act,f in [(0,2,414,(0,-.09,1.046),'idle',1),(-31,2,414,(0,-.09,1.046),'talk',33),(22,5,328,(0,-.08,1.08),'wave',24),(0,20,184,(0,-.08,1.04),'idle',1)]:
        action(arm,act,f)
        camera(cam,a,.01,mid,d*1.15,d)
        p=shot(w,700)
        views.append(p[:,:,:3]+(1-p[:,:,3:])*[.845,.87,.77])
    savepic(np.hstack(views),'tmp/distances.png')
    o.hide_render=True;plain.hide_render=False
    action(arm,None,1)
    views=[]
    for a in [0,-45,90]:
        camera(cam,a,0,(0,-.082,1.506),.876,1.70)
        p=shot(448,546)
        views.append(p[:,:,:3]+(1-p[:,:,3:])*[.964,.934,.87])
    savepic(np.hstack(views),'tmp/reduced.png')
    o.hide_render=False;plain.hide_render=True
    tex.image=source
    bpy.data.images.remove(small)
def page(cam,o,plain,arm,k=2):
    sc=bpy.context.scene
    sc.cycles.samples=9
    W,H=1600,1340
    paper=np.zeros((H,W,3),'f')
    j,i=np.ogrid[:H,:W]
    paper[:]=np.array([.987,.964,.918])-.054*np.exp(-((j-810)/173)**2)[:,:,None]*[.58,.93,1.13]
    paper[881:]=[.901,.914,.923]
    paper[880]=[.722,.706,.668]
    paper[881:,:410]=[.863,.891,.913]
    paper[881:,410]=[.771,.80,.825]
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    captions=[]
    def draw(x0,x1,label,a,e,act='idle',frame=1,bottom=False,omit=False):
        o.hide_render=omit;plain.hide_render=not omit
        actor=plain if omit else o
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        rot=camera(cam,a,e,(0,0,0),1)
        inv=rot.inverted()
        verts=[v.co.copy() for v in actor.evaluated_get(deps).data.vertices]
        p=np.array([(inv@v)[:] for v in verts])
        y0,y1=(892,1285) if bottom else (8,833)
        w=x1-x0;h=y1-y0
        ppm=min((w-9)/np.ptp(p[:,0]),(h-22)/np.ptp(p[:,1])) if bottom else 374
        center=(p.max(0)+p.min(0))/2
        center[1]=1.04
        if omit:center[0]+=.013
        camera(cam,a,e,rot@Vector(center),max(w,h)/ppm)
        def shadow(x,y,rx,ry,strength):
            ax=int(x0+w/2+(x-center[0])*ppm)
            ay=int(y0+h/2+(center[1]-y)*ppm)
            paper[y0:y1,x0:x1]-=strength*np.exp(-((i[:,x0:x1]-ax)/(rx*ppm))**2-((j[y0:y1]-ay)/(ry*ppm))**2)[:,:,None]*[.78,.92,1.05]
        shadow(0,.0,.21 if omit else .32,.037,.095)
        for s in [-1,1,0]:
            if omit and s==0:continue
            mask=[v.z<.024 and ((s==0 and v.x>.28) or (0<s*v.x<.28)) for v in verts]
            group=p[mask]
            if len(group):
                x,y=group[:,:2].mean(0)
                shadow(x,y-.006,.056 if not s else .045+np.ptp(group[:,0])*.45,.016,.245)
        over(x0,y0,shot(w,h,k))
        captions.append(((x0+x1)/2,1305 if bottom else 844,label))
    draw(4,449,'FRONT',0,.029)
    draw(449,702,'SIDE',90,.028,omit=True)
    draw(702,1145,'BACK',180,.035)
    draw(1145,1598,'THREE QUARTERS',-37,.062)
    o.hide_render=True;plain.hide_render=False
    action(arm,None,1)
    camera(cam,-11,.018,(0,-.098,1.5),.875,1.70)
    over(0,881,shot(410,459,k))
    draw(416,601,'IDLE',8,.058,'idle',50,True)
    draw(601,836,'TALK  /  01',-41,.075,'talk',3,True)
    draw(836,1088,'TALK  /  02',2,.05,'talk',53,True)
    draw(1088,1320,'WAVE  /  01',-4,.092,'wave',8,True)
    draw(1320,1597,'WAVE  /  02',-22,.086,'wave',23,True)
    o.hide_render=True;plain.hide_render=True
    m=bpy.data.materials.new('ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.075,.077,.105,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17 if y<900 else 15;f.space_character=1.31
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam.data.type='ORTHO';cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    over(0,0,shot(W,H,k))
    savepic(paper,'out/sheet.png')

def details(cam,arm):
    for i,group in enumerate([[(0,8),(-30,9),(-90,7),(-147,8),(20,15),(-7,22)],[(0,None),(38,None),(-88,None)]]):
        views=[]
        for a,f in group:
            if f:
                action(arm,'wave',f)
                camera(cam,a,.14,(-.152,0,1.155),.64)
            else:
                action(arm,None,1)
                camera(cam,a,.078,(.410,-.095,1.91),.403)
            p=shot(480,406)
            views.append(p[:,:,:3]+(1-p[:,:,3:])*[.865,.889,.85])
        savepic(np.vstack([np.hstack(views[i:i+3]) for i in range(0,len(views),3)]),'tmp/detail%d.png'%i)

def portrait_detail(cam,arm):
    action(arm,None,1)
    for i,angs in enumerate([[0,22],[-52,-88]]):
        views=[]
        for a in angs:
            camera(cam,a,.015,(0,-.137,1.514),.584,1.7)
            p=shot(778,802,2)
            views.append(p[:,:,:3]+(1-p[:,:,3:])*[.83,.86,.87])
        savepic(np.hstack(views),'tmp/portrait%d.png'%i)
