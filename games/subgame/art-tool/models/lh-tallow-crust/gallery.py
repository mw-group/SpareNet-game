"""Render the delivered GLB in Blender's flat texture mode. The gradient, type
and grounding shadows live only on the presentation sheet."""
import numpy as np
import bpy
from math import pi
from pathlib import Path
from atlas import save

def pixels(path):
    im=bpy.data.images.load(str(Path('tmp/'+path+'.png').resolve()))
    p=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(p)
    out=p.reshape(im.size[1],im.size[0],4)[::-1].copy()
    bpy.data.images.remove(im)
    return out
def run(sc,cam,rig,render,turn='catalog'):
    sc.display.render_aa='16'
    w,h=1600,1200
    yy,xx=np.mgrid[0:h,0:w].astype('f')
    c=np.array([33,44,60])
    dest=np.tile(c.astype('f'),(h,w,1))
    dest+=np.exp(-((yy-389)/354)**2)[...,None]*np.array([31,34,37])
    dest+=np.exp(-((yy-972)/230)**2)[...,None]*np.array([16,20,25])
    dest+=np.exp(-((xx-790)/703)**2)[...,None]*np.array([4,5,6])
    dest-=np.clip((yy-747)/2,0,1)[...,None]*np.array([3,3,4])
    def action(name,fr):
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        sc.frame_set(fr)
    def shot(name,a,ppm,cx,floor,el=0.,height=2.45,mid=1.1):
        size=round(height*ppm)
        render(cam,a,name,size*2,size*2,height,el,mid)
        p=pixels(name)
        p[:,:,:3]*=p[:,:,3:]
        p=p.reshape(size,2,size,2,4).mean((1,3))
        rows,cols=np.where(p[:,:,3]>.02)
        xlo,xhi=cols.min(),cols.max()+1
        ylo,yhi=rows.min(),rows.max()+1
        p=p[ylo:yhi,xlo:xhi]
        H,W=p.shape[:2]
        x0=int(round(cx-W/2));y0=floor-H
        edge=p[:,:,3]
        print(name,'bounds',x0,y0,x0+W,floor)
        contacts=np.where(edge[-min(22,H):].max(0)>.07)[0]
        shadowx=x0+contacts.mean()
        sw=max(48,(contacts[-1]-contacts[0])*.53)
        sy=6 if floor<800 else 4
        for k,dx,dy in [(.29,sw*1.8,sy*1.8),(.51,sw*.95,sy*.7)]:
            dest[:]*=(1-k*np.exp(-((xx-shadowx)/dx)**2-((yy-floor+1)/dy)**2))[:,:,None]
        assert x0>=0 and x0+W<=w and y0>0
        src=dest[y0:y0+H,x0:x0+W]
        src[:]=p[:,:,:3]*255+src*(1-edge[:,:,None])
    if turn=='catalog':
        # Keep the neutral face and stance. Settle only the upper arms partway
        # toward idle for space between the four silhouettes on the sheet.
        action('idle',1)
        hold={b.name:b.matrix_basis.to_quaternion() for b in rig.pose.bones}
        rig.animation_data.action=None
        for bone in rig.pose.bones:
            from mathutils import Matrix
            bone.matrix_basis=Matrix.Identity(4)
            if bone.name in ('armL','armR'):
                q=hold[bone.name]
                bone.rotation_mode='QUATERNION'
                bone.rotation_quaternion=type(q)().slerp(q,.77)
        bpy.context.view_layer.update()
    else:rig.data.pose_position='REST'
    for j,(a,cx) in enumerate(zip([0,pi/2,pi,.78],[251,618,979,1398])):
        shot('turn'+str(j),a,303,cx,708,.028 if j!=3 else .062)
    rig.data.pose_position='POSE'
    labels=['idle','walk','attack','hit','melt','rise']
    shots=[(25,-.08,163),(8,.67,159),(18,.18,142),(5,-.33,145),(13,1.04,167),(26,-.43,162)]
    centers=[132,391,659,936,1200,1461]
    for s,(fr,a,scale),cx in zip(labels,shots,centers):
        action(s,fr)
        shot('gesture-'+s,a,scale,cx,1121,.08 if s not in ['melt','rise'] else .05,2.78,1.13)
    # Tiny on-screen scale proof for the unlit game camera.
    action('idle',1)
    render(cam,.06,'range15',640,480,18.65,0,1.05)
    action('walk',16)
    render(cam,-.41,'range5',640,480,6.22,0,1.05)
    # Flat camera-facing type, drawn separately from the game geometry.
    for o in list(sc.objects):
        if o.type=='MESH':o.hide_render=True
    gold=np.array([255,195,109])
    ivory=np.array([195,206,214])
    def hairline(x0,x1,y,opacity):
        dest[y,x0:x1]=dest[y,x0:x1]*(1-opacity)+gold*opacity
    hairline(219,1122,35,.44)
    hairline(45,785,746,.41);hairline(815,1555,746,.41)
    diamond=(np.abs(xx-800)+np.abs(yy-746)<5)
    dest[diamond]=gold*.84
    def label(s,x,y,size,space,color,align='CENTER'):
        font=bpy.data.curves.new(s,type='FONT')
        font.body=s; font.size=size
        font.align_x=align;font.align_y='CENTER'
        font.space_character=space
        obj=bpy.data.objects.new('Type',font);sc.collection.objects.link(obj)
        obj.location=(x-w/2,h/2-y,0)
        obj.color=tuple(((color/255+.055)/1.055)**2.4)+(1,)
    label('CRUST',49,34,36,1.41,gold,'LEFT')
    label('3,198 TRIANGLES     /     1024²     /     UNLIT',1551,34,18,1.14,ivory,'RIGHT')
    for s,x in zip(labels,centers):label(s.upper(),x,1160,21,1.26,gold)
    cam.location=(0,0,500);cam.rotation_euler=(0,0,0)
    cam.data.ortho_scale=w;cam.data.clip_end=1000
    sc.display.shading.color_type='OBJECT'
    sc.render.resolution_x=w*2;sc.render.resolution_y=h*2
    sc.render.filepath=str(Path('tmp/letters.png').resolve())
    bpy.ops.render.render(write_still=True)
    p=pixels('letters')
    p[:,:,:3]*=p[:,:,3:]
    p=p.reshape(h,2,w,2,4).mean((1,3))
    dest[:]=dest*(1-p[:,:,3:])+255*p[:,:,:3]
    save('out/sheet.png',dest[::-1])
