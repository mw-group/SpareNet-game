import bpy, numpy as np
from math import *
from mathutils import Matrix
def compose(s,body,pose,camera,render,array,save,P,game=False):
    W,H=(1600,1152) if not game else (1350,535)
    scale=2
    unit=435
    camera(W*scale,H*scale,W/unit,H/2/unit)
    s.display.shading.color_type='TEXTURE'
    s.display.render_aa='16'
    s.render.image_settings.color_mode='RGBA'
    bg=np.empty((H,W,3),np.float32)
    yy,xx=np.mgrid[:H,:W]
    bg[:]=[248,245,234]
    bg-=((yy-338.)[:,:,None]/425)**2*[11,11,11]
    bg[766:]=[218,230,219]
    bg[766:]-=((yy[766:]-1060)[:,:,None]/330)**2*[17,17,12]
    bg[:]-=((xx-800.)[:,:,None]/805)**2*[6,5,4]
    bg[765:767]*=.915
    def shadow(cx,cy,w,h,d):
        left=max(0,int(cx-w*3));right=min(W,int(cx+w*3))
        top=max(0,int(cy-3*h));bottom=min(H,int(cy+3*h))
        y,x=np.mgrid[top:bottom,left:right]
        bg[top:bottom,left:right]*=(1.-d*np.exp(-((x-cx)/w)**2-((y-cy)/h)**2))[:,:,None]
    def snapshot(cx,base,h,w,act=None,fr=1,yaw=0,pitch=0,distance=0):
        m=bpy.data.meshes.new_from_object(pose(act,fr))
        o=bpy.data.objects.new('Pose',m);s.collection.objects.link(o)
        r=Matrix.Rotation(radians(pitch),4,'X')@Matrix.Rotation(radians(yaw),4,'Z')
        pts=np.array([r@p.co for p in m.vertices])
        lo=pts.min(0);hi=pts.max(0)
        k=min(h/(hi[2]-lo[2]),w/(hi[0]-lo[0]))
        if distance:k=1220/distance
        o.matrix_world=r@Matrix.Scale(k/unit,4)
        o.location.x=(cx-W/2-(lo[0]+hi[0])*.5*k)/unit
        o.location.z=(H-base-k*lo[2])/unit
        if not distance:
            shadow(cx,base-.4,.295*k,.033*k,.152)
            shadow(cx,base-.3,.154*k,.012*k,.125)
            for f,side in [('footR',1),('footL',-1)]:
                v=np.array([p.co for p in m.vertices if any(body.vertex_groups[g.group].name==f and g.weight>.94 for g in p.groups)])
                if len(v)==0:continue
                v=v@np.array(r.to_3x3()).T
                offset=k*(v[:,2].min()-lo[2])
                if offset<18:
                    x=cx+(v[:,0].mean()-(lo[0]+hi[0])/2)*k
                    shadow(x,base-1,.117*k,.021*k,.24*exp(-offset*.073))
        print('placed',act,fr,round((hi[2]-lo[2])*k),round((hi[0]-lo[0])*k))
    if not game:
        for x,w,yaw in [(225,428,0),(596,300,-90),(960,428,180),(1362,399,33)]:snapshot(x,718,679,w,yaw=yaw)
        shots=[('run',5,-23,9),('pass',5,11,12),('kick',6,-37,6),('slide',10,33,12),('sprint',12,-49,11),('cheer',15,-21,7)]
        for i,(act,fr,ang,tilt) in enumerate(shots):
            x=(i+.5)*W/6
            snapshot(x,1085,281,248,act,fr,ang,tilt)
            font=bpy.data.curves.new('Caption','FONT');font.body=act.upper()
            font.space_character=1.24
            font.align_x='CENTER';font.align_y='CENTER'
            font.size=25/unit
            o=bpy.data.objects.new('Label',font);s.collection.objects.link(o)
            o.rotation_euler.x=pi/2;o.location=((x-W/2)/unit,0,(H-1115)/unit)
    else:
        bg[:]=[122,177,110]
        for i,(act,fr,yaw) in enumerate([('run',5,-15),('kick',6,-55),('sprint',13,147),('cheer',17,20),('pass',5,85),('idle',39,180),('slide',12,-22),('run',14,38)]):
            x=117+338*(i%4)+(82 if i>=4 else 0)
            y=239+222*(i//4)
            d=8+i
            snapshot(x,y,0,0,act,fr,yaw,38,d)
            shadow(x,y-7,76*8/d,15*8/d,.23)
    body.hide_render=True
    file='tmp/game' if game else 'tmp/page'
    render(file)
    shot=bpy.data.images.load(P+'/'+file+'.png',check_existing=False)
    rgba=array(shot)
    if not game:rgba[1096*scale:,:,:3]=[.305,.358,.354]
    premul=rgba[:,:,:3]*rgba[:,:,3:]
    def down(x):return x.reshape(H,scale,W,scale,-1).mean(axis=(1,3))
    out=down(premul)+bg*(1-down(rgba[:,:,3:]))/255.
    save(out,'tmp/field.png' if game else 'out/sheet.png')
    for o in list(s.objects):
        if o.name.startswith(('Label','Pose')):bpy.data.objects.remove(o,do_unlink=True)
    body.hide_render=False
