"""Flat-shaded turntable and six real animation frames from the delivered GLB."""
import bpy,math,numpy as np
from math import cos,sin,pi
from mathutils import Matrix,Vector
from build import toimage
from output import dest
def select(rig,name,t):
    ad=rig.animation_data
    ad.use_nla=False;ad.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    if name:
        rig.data.pose_position='POSE'
        ad.action=bpy.data.actions[name]
        ad.action_slot=ad.action.slots[0]
        f=t*bpy.context.scene.render.fps
        bpy.context.scene.frame_set(int(f),subframe=f-int(f))
    else:rig.data.pose_position='REST'
    bpy.context.view_layer.update()

def rgba(path):
    im=bpy.data.images.load(path)
    w,h=im.size
    a=np.empty(4*w*h,'f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1]
def label(panel,cx,cy,word):
    # Monoline lettering drawn at sheet resolution.
    table={
    'W':[[0,0,3,10,6,3,9,10,12,0]],'A':[[0,10,4.5,0,9,10],[2,6.5,7,6.5]],
    'L':[[0,0,0,10,6,10]],'K':[[0,0,0,10],[7,0,0,5.5,7.4,10]],'I':[[0,0,0,10]],
    'V':[[0,0,4.5,10,9,0]],'E':[[6.5,0,0,0,0,10,6.5,10],[0,4.8,5.7,4.8]],
    'F':[[6.5,0,0,0,0,10],[0,4.8,5.6,4.8]],'H':[[0,0,0,10],[7.5,0,7.5,10],[0,5,7.5,5]],
    'T':[[0,0,8,0],[4,0,4,10]],'P':[[0,10,0,0,4.3,0,5.6,.34,6.65,1.34,7,2.75,6.7,4,5.6,5.1,4.2,5.5,0,5.5]],
    'C':[[8.35,1.5,7,.49,5,0,3.1,.38,1.48,1.48,.37,3.1,0,5,.37,6.9,1.48,8.52,3.1,9.62,5,10,7,9.56,8.4,8.5]],
    'S':[[6.32,1,5,.28,3.53,0,2,.22,.8,1,.47,2.1,.62,3.19,1.48,4.08,5.8,5.73,6.61,6.49,6.94,7.67,6.41,8.84,5.16,9.68,3.54,10,1.5,9.59,0,8.5]]}
    table['R']=table['P']+[[3.5,5.5,7.15,10]]
    widths=[max(max(path[::2]) for path in table[char]) for char in word]
    scale=1.50;track=3.9
    px=cx-(sum(widths)+(len(word)-1)*track)*.5*scale
    patch=panel[cy-16:cy+16,cx-93:cx+93]
    y,x=np.ogrid[cy-16:cy+16,cx-93:cx+93]
    d=np.full(patch.shape[:2],1e3)
    for char,width in zip(word,widths):
        for path in table[char]:
            pts=(np.array(path).reshape(-1,2)-[0,5])*scale+[px,cy]
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                dx,dy=x1-x0,y1-y0
                t=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1)
                d=np.minimum(d,np.hypot(x-x0-t*dx,y-y0-t*dy))
        px+=(width+track)*scale
    patch+=([49,82,81]-patch)*np.clip(1.54-d,0,1)[:,:,None]
def make(env):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    env['sc']=sc;sc.render.fps=30
    rig,body=env['load'](dest)
    env['camera']()
    sc.display.shading.color_type='TEXTURE'
    sc.render.dither_intensity=0
    sc.display.render_aa='16'
    W=1600;H=1110
    out=np.zeros((H,W,3),'f')
    y,x=np.ogrid[:H,:W]
    out[:688]=np.array([254,250,240])+((y[:688]/687)**2)[:,:,None]*[-6,-10,-20]
    out[688:]=np.array([221,239,232])+((y[688:]-688)/422)[:,:,None]*[8,0,-14]
    out+=np.random.default_rng(1197).standard_normal((H,W,1))*.81
    def tile(cx,floor,pixels,az,el,name=None,t=0):
        select(rig,name,t)
        mesh=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        points=np.asarray([v.co[:] for v in mesh.vertices])
        a=math.radians(az);e=math.radians(el)
        left=np.array([cos(a),sin(a),0])
        up=np.array([-sin(a)*sin(e),cos(a)*sin(e),cos(e)])
        u=points@left;v=points@up
        width=np.ptp(u);height=np.ptp(v)
        pixels=min(pixels,(377 if name is None else 245)/width)
        focus=left*(u.min()+u.max())/2+up*(v.min()+v.max())/2
        w=int(width*pixels/2+6)*2;h=int(height*pixels/2+6)*2
        q=3
        path='tmp/tile'+str(cx)
        env['render'](path,az,el,w*q,h*q,h/pixels,focus)
        img=rgba(env['root']+'/'+path+'.png')
        a=img[:,:,3:4];col=img[:,:,:3]*a*255
        col=col.reshape(h,q,w,q,3).mean(axis=(1,3))
        a=a.reshape(h,q,w,q,1).mean(axis=(1,3))
        # soft ground contact
        sx=pixels*.219; sy=pixels*.025
        shadow=np.exp(-((x-cx)/(sx*1.26))**2-((y-floor+1)/(sy*1.6))**2)
        shadow+=.84*np.exp(-((x-cx)/(sx*1.42))**2-((y-floor+1)/(sy*.63))**2)
        out[:]-=shadow[:,:,None]*[19,24,25]
        x0=cx-w//2;y0=floor+5-h
        target=out[y0:y0+h,x0:x0+w]
        target[:]=col+target*(1-a)
        print('Tile',name,cx,w,h)
    for i,(a,e) in enumerate([(0,0),(90,0),(180,0),(32,2.5)]):
        tile(200+400*i,648,340,a,e)
    for i,(name,t,az,el) in enumerate([('walk',.210,146,23),('wave',1.081,7,1),
                        ('fish',1.36,-39,7),('pick',.30,45,10),('sit',.95,18,2),('cheer',.432,-19,1)]):
        cx=round((i+.5)*1600/6)
        tile(cx,1038-(14 if name=='cheer' else 0),172,az,el,name,t)
        label(out,cx,1071,name.upper())
    toimage('Sheet',out[::-1],'out/sheet.png')
    # The game camera test uses the very same flat material, 42 degree vertical field.
    def ingame(i,dist,az,el,action,t):
        select(rig,action,t)
        sc.camera.data.type='PERSP'
        sc.camera.data.sensor_fit='VERTICAL'
        sc.camera.data.lens=sc.camera.data.sensor_height/(2*math.tan(math.radians(21)))
        sc.camera.data.clip_start=.01
        a=math.radians(az);e=math.radians(el)
        d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        env['render']('tmp/game%d'%i,az,el,480,720,2,Vector((0,0,.9))+(dist-8)*d)
    ingame(0,2.5,8,3,'talk',.8)
    ingame(1,6,154,36,'walk',.188)
    ingame(2,9,180,34,'stand',.764)
