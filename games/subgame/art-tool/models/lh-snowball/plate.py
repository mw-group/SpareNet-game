"""Unlit contact sheet. Workbench renders the re-imported GLB onto transparency.
Composite onto a plain snow ground with a shadow under the runner footprints."""
import bpy, numpy as np
from math import cos,sin,radians
from pathlib import Path
def loading(name):
    im=bpy.data.images.load(str(Path('tmp',name+'.png').resolve()),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    a=np.empty((im.size[1],im.size[0],4),np.float32)
    im.pixels.foreach_get(a.ravel())
    bpy.data.images.remove(im)
    return a[::-1]
def save(name,data):
    h,w=data.shape[:2]
    im=bpy.data.images.new('Turnaround',w,h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    rgb=np.ones((h,w,4),dtype='f')
    rgb[:,:,:3]=np.clip(data[::-1],0,1)
    im.pixels.foreach_set(rgb.ravel())
    im.file_format='PNG'
    im.filepath_raw=str(Path(name).resolve())
    im.save()
def ground(w,h,baseline,bottom=False):
    y,x=np.mgrid[:h,:w]
    t=np.clip((y-baseline+h*.4)/(h*.45),0,1)
    a=(np.array([200,224,243]) if bottom else np.array([177,212,238]))[None,None,:]
    b=np.array([237,246,252])[None,None,:]
    return (a+(b-a)*(t*t*(3-2*t))[:,:,None]+(3*np.sin(x*.009)+5*np.cos(y*.018))[:,:,None]) /255.
def shadow(x,y,a,e):
    # horizontal and vertical screen position, in metres, relative to the projected origin
    k=sin(e)
    q=cos(a)
    s=sin(a)
    def streak(x,y,dx,dy,width):
        t=np.clip((x*dx+y*dy)/(dx**2+dy**2+1e-8),-1,1)
        return np.exp(-((x-t*dx)**2+(y-t*dy)**2)/width**2)
    sh=.133*streak(x,y,s*.67,-q*k*.67,.224)
    for side in [-.438,.438]:
        X=x-side*q-.018*s
        Y=y-side*s*k+.018*q*k
        sh+=.33*streak(X,Y,.821*s,-.821*q*k,.032)
        sh+=.17*streak(X,Y,.842*s,-.842*q*k,.096)
    return np.clip(sh,0,.68)
def plate(rig,snap,action,viewsetup):
    viewsetup(False)
    # The top row shares a common scale. Six sampled instants play across the bottom.
    main=[(0,6),(90,6),(180,11),(-38,12)]
    moments=[('ride',9,22,9),('ride',32,204,17),('cheer',4,-49,6),('cheer',11,5,4),('shock',13,55,6),('shock',18,-19,10)]
    s=bpy.context.scene
    def row(angles,h,base,ppm,anim=False):
        ss=3
        data=ground(1600,h,base,anim)
        count=len(angles)
        left=10 if anim else 15
        w=(1600-left*2)/count
        for col,p in enumerate(angles):
            if anim:
                clip,t,az,el=p
                rig.data.pose_position='POSE'
                action(rig,clip,t)
            else:
                rig.data.pose_position='REST'
                az,el=p
            bpy.context.view_layer.update()
            deps=bpy.context.evaluated_depsgraph_get()
            points=np.array([v.co[:] for name in ['man','sledge'] for v in bpy.data.objects[name].evaluated_get(deps).data.vertices])
            a,e=radians(az),radians(el)
            right=points@np.array([cos(a),sin(a),0.])
            up=points@np.array([-sin(a)*sin(e),cos(a)*sin(e),cos(e)])
            mid=(right.min()+right.max())*.5
            scale=min(ppm,(w-13)/np.ptp(right),(base-15)/max(up),(h-base-9)/max(.01,-min(up)))
            cx=round(left+w*(col+.5))
            # generous render safe area, cropped only outside the footprint
            W=round(w)+76
            R=max(h,W)
            zc=(base-h/2)/scale/cos(e)
            key='frame'+str(col+4*anim)
            snap(key,az,el,R/scale,W*ss,h*ss,(mid*cos(a),mid*sin(a),zc))
            im=loading(key)
            assert max(im[[0,-1],:,3].max(),im[:,[0,-1],3].max())==0
            alpha=im[:,:,3:]
            im[:,:,:3]*=alpha
            im=im.reshape(h,ss,W,ss,4).mean(axis=(1,3))
            lo=cx-W//2
            L=max(0,-lo);R=min(W,1600-lo)
            bg=data[:,lo+L:lo+R]
            Y,X=np.mgrid[0:h,L:R]
            shade=shadow((X+.5-W*.5)/scale+mid,(Y+.5-base)/scale,a,e)
            bg[:]=bg*(1-shade[:,:,None])+np.array([.176,.33,.536])*shade[:,:,None]
            fg=im[:,L:R]
            bg[:]=fg[:,:,:3]+bg*(1-fg[:,:,3:])
        return data
    top=row(main,424,353,149)
    low=row(moments,303,243,91,True)
    save('out/sheet.png',np.concatenate([top,low]))
