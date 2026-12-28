"""Unlit orthographic plates from a fresh import, with paper and contact shadows."""
import bpy,numpy as np
from pathlib import Path
def read(fn):
    im=bpy.data.images.load(str(Path(fn).resolve()),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    h,w=im.size[1],im.size[0]
    q=np.empty((h,w,4),dtype='f')
    im.pixels.foreach_get(q.ravel())
    bpy.data.images.remove(im)
    return q[::-1]
def display(scene,base,render_setup,view,animate,save_image,rig,old):
    cam=render_setup()
    scene.cycles.samples=4
    yy,xx=np.mgrid[0:974,0:1600]
    light=np.exp(-((xx-800)/1200)**2-((yy-356)/410)**2)[:,:,None]
    page=np.array([218,232,231])+light*[22,14,9]
    page[598:]=np.array([191,215,217])+light[598:]*[18,16,13]
    def pose(action,frame):
        if action:animate(action,frame)
        else:rig.data.pose_position='REST'
        bpy.context.view_layer.update()
        e=old.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([e.matrix_world@v.co for v in e.data.vertices])
    # Record angles in Blender's horizontal plane, height above the horizon.
    shots=[('',0,0,0),('',0,90,0),('',0,180,0),('',0,-39,10),
           ('chop',1.25,-18,22),('scrub',8.75,58,17),('haul',3.75,-47,13),
           ('idle',56,148,17),('walk',10,40,12),('glad',16.25,-24,10)]
    for i,(act,f,az,el) in enumerate(shots):
        v=pose(act,f)
        a,e=np.radians([az,el])
        H=v@np.array([np.cos(a),np.sin(a),0])
        Z=v@np.array([-np.sin(a)*np.sin(e),np.cos(a)*np.sin(e),np.cos(e)])
        cx=200+i*400 if i<4 else round((i-3.5)*1600/6)
        cy=295 if i<4 else 784
        scale=466 if i<4 else min(252,248/np.ptp(H),324/np.ptp(Z))
        if i<4 and i==1:cx+=5
        fn=f'tmp/plate{i}.png'
        midx=(H.max()+H.min())*.5
        midz=(Z.max()+Z.min())*.5
        center=(np.cos(a)*midx-np.sin(a)*np.sin(e)*midz,np.sin(a)*midx+np.cos(a)*np.sin(e)*midz,np.cos(e)*midz)
        dims=(400,580) if i<4 else (264,360)
        ss=2
        view(cam,az,el,tuple(d*ss for d in dims),dims[1]/scale,center,fn)
        pic=read(fn)
        w,h=dims
        x0=cx-w//2;y0=cy-h//2
        target=page[y0:y0+h,x0:x0+w]
        y,x=np.mgrid[0:h,0:w]
        y=y-h/2;x=x-w/2
        ball=v[:,2]<v[:,2].min()+.012
        foot_z=Z[ball]
        foot_x=H[ball]
        dy=-(foot_z.min()-midz)*scale
        dx=(foot_x.mean()-midx)*scale
        sub=scale/466
        strength=np.exp(-abs(v[:,2].min())*3.)
        shadow=.105*np.exp(-((x-dx)/117/sub)**2-((y-dy+3*sub)/17/sub)**2)
        for sign in [-1,1]:
            low=(v[:,0]*sign>0)&(v[:,2]<.05+v[:,2].min())
            if not low.any():continue
            dx=(H[low].mean()-midx)*scale
            dz=-(Z[low].min()-midz)*scale
            shadow+=.125*np.exp(-((x-dx)/(55*sub))**2-((y-dz+2*sub)/(8*sub))**2)
        target*=1-(shadow*strength)[:,:,None]*[1,.80,.72]
        alpha=pic[:,:,3:]
        out=pic[:,:,:3]*alpha*255
        def reduce(a):return a.reshape(h,ss,w,ss,-1).mean((1,3))
        target[:]=reduce(out)+target*(1-reduce(alpha))
    save_image('out/sheet.png',page[::-1])
    cam.data.type='PERSP'
    cam.data.lens=46
    for i,(az,dist,action) in enumerate([(32,6,'idle'),(-36,9,'haul'),(98,7,'walk'),(-12,7,'scrub')]):
        pose(action,3.75)
        view(cam,az,36,(680,680),dist,(0,0,.53),f'tmp/game{i}.png')
