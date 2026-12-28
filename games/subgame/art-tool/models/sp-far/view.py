from mathutils import Vector
import bpy, math, numpy as np
from math import sin,cos,radians,pi
from pathlib import Path
def show(g,objects,stage=False):
    globals().update(g)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=4
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.filter_width=1.1
    sc.render.film_transparent=True
    data=bpy.data.cameras.new('Proof')
    cam=bpy.data.objects.new('Proof',data)
    sc.collection.objects.link(cam)
    data.clip_start=.04
    data.clip_end=2000
    sc.camera=cam
    def draw(label,vis,w,h,loc,center,scale=0,lens=35):
        for ob in sc.objects:
            if ob.type=='MESH':ob.hide_render=ob not in vis
        data.type='ORTHO' if scale else 'PERSP'
        if scale:data.ortho_scale=scale
        else:data.lens=lens
        cam.location=loc
        cam.rotation_euler=(Vector(center)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=w
        sc.render.resolution_y=h
        sc.render.filepath=str(TMP/(label+'.png'))
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        im.colorspace_settings.name='Non-Color'
        a=np.empty(w*h*4,dtype=np.float32)
        im.pixels.foreach_get(a)
        a=a.reshape(h,w,4)[::-1].copy()
        bpy.data.images.remove(im)
        return a
    def onsky(a):
        bg=mix([137,177,221],[255,220,215],np.linspace(.02,.94,len(a))[:,None])
        return mix(bg,a[:,:,:3]*255,a[:,:,3])
    def ortho(ob,ang,tilt,w,h,fill,label):
        a,t=radians(ang),radians(tilt)
        d=Vector((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))
        rot=(-d).to_track_quat('-Z','Y')
        vs=np.array([rot.inverted()@Vector(v.co) for v in ob.data.vertices])
        bmin=vs.min(axis=0); bmax=vs.max(axis=0)
        target=rot@Vector(.5*(bmin+bmax))
        size=max((bmax-bmin)[0],(bmax-bmin)[1]*w/h)/fill
        return draw(ob.name+'-'+label,[ob],w,h,target+500*d,target,size)
    if not stage:
        if len(objects)>2:
            save(onsky(ortho(objects[2],-16,11,1800,760,.93,'details')),TMP/'details.png')
        for ob in objects:
            panels=[]
            house=ob.name=='hamlet'
            for ang,tilt,name in [(0,6,'front'),(180,9,'back'),(-37,17,'left'),(90,9,'side'),(-90,10,'other'),(32,26,'high')]:
                panels.append(onsky(ortho(ob,ang,tilt,750,330 if house else 245,.91,name)))
            contact=np.vstack([np.hstack(panels[k:k+2]) for k in range(0,6,2)])
            save(contact,TMP/(ob.name+'-proof.png'))
    if len(objects)>2:
        dist=[]
        for d in [60,100,160,200]:
            im=draw('depth%d'%d,[objects[2]],1024,190,(0,-d,1.8),(0,0,4),lens=32)
            dist.append(onsky(im))
        save(np.vstack(dist),TMP/'depth.png')
    rings=[]
    for ob in objects[:2]:
        rings.append(ob)
        for j in [1,2,3]:
            dup=ob.copy();sc.collection.objects.link(dup)
            dup.rotation_euler.z=j*pi/2
            rings.append(dup)
    vis=rings.copy()
    if len(objects)>2:
        ham=objects[2]
        ham.location.y=60
        vis.append(ham)
    rows=[]
    for i,a in enumerate([0,45,20]):
        a=radians(a)
        rows.append(onsky(draw('field%d'%i,vis,1400,360,(0,0,2),(sin(a)*100,cos(a)*100,14),lens=21 if i==0 else 33)))
    save(np.vstack(rows),TMP/'field.png')
    if len(objects)>2:
        ham.location.y=60
        def turn(ob,*args):
            ob.location.y=0
            return ortho(ob,*args)
        sheet(objects,vis,draw,turn)
