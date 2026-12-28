import bpy,math, numpy as np, os
from mathutils import Matrix
def render(sc,actor,pose,root):
    # Arrange evaluated copies from the exported file, including the posed frames.
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_specular_highlight=False;sh.show_object_outline=False
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='8'
    W,H=1600,1090
    sc.render.resolution_x=W*2;sc.render.resolution_y=H*2;sc.render.resolution_percentage=100
    bpy.ops.object.camera_add(location=(0,-5,0),rotation=(math.pi/2,0,0))
    cam=bpy.context.object;sc.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=4
    # Unlit seamless paper backdrop and painted support shadows.
    Y,X=np.ogrid[:H,:W]
    ground=np.broadcast_to(np.where((Y<700)[...,None],[239.,241.,236.],[248.,235.,217.]),(H,W,3)).copy()
    ground-=(((X-800)/800)**2*6+np.cos(Y*.0097)*2.7)[:,:,None]
    def shadow(x,z,w,h,strength):
        d=((X-x)/w)**2+((Y-z)/h)**2
        ground[:]-=np.exp(-d)[:,:,None]*np.array([.84,1,1.04])*strength
    raw=np.array([v.co[:] for v in actor.data.vertices])
    def instance(x,z,angle,px,act='',frame=1,elevation=0,limit=None):
        m=actor.data.copy()
        instance=bpy.data.objects.new('on set',m)
        sc.collection.objects.link(instance)
        P=pose(act,frame,actor) if act else raw
        r=Matrix.Rotation(math.radians(elevation),3,'X')@Matrix.Rotation(math.radians(angle),3,'Z')
        p=P@np.array(r).T
        lo,hi=p.min(0),p.max(0)
        if limit: px=min(px,limit/(hi[0]-lo[0]),333/(hi[2]-lo[2]))
        mid=(lo[0]+hi[0])*.5
        p[:,0]-=mid;p[:,2]-=lo[2];p*=px
        cx=x-W/2;cz=H/2-z
        m.vertices.foreach_set('co',np.ascontiguousarray((p+np.array([cx,0,cz]))/400,dtype=np.float32).ravel())
        m.update()
        shadow(x,z+1,px*.303,px*.038,29)
        for side in (-1,1):
            s=p[(raw[:,0]*side>0)&(raw[:,2]<.017)]
            foot=s[s[:,2]<s[:,2].min()+.036*px]
            t=(foot[:,0].min()+foot[:,0].max())*.5
            radius=(foot[:,0].max()-foot[:,0].min())*.58
            shadow(x+t,z+1,.10*px+radius*.54,.015*px,46*np.exp(-foot[:,2].min()/(px*.06)))
            shadow(x+t,z+.5,radius,.008*px,68*np.exp(-foot[:,2].min()/(px*.016)))
    for j,angle in enumerate([0,90,180,-36]):
        instance(200+400*j,650,angle,416,elevation=3 if j==3 else 0)
    moments=[('ready',37,157,6,239),('throw',28,89,2,247),('throw',40,-16,5,304),
             ('glad',18,-20,3,221),('cheer',8,0,1,223),('sad',27,-24,2,224)]
    for x,(a,f,d,h,limit) in zip([130,384,679,963,1211,1467],moments):
        instance(x,1042,d,225,a,f,h,limit)
    actor.hide_render=True
    sc.render.filepath=root+'/tmp/set.png'
    bpy.ops.render.render(write_still=True)
    src=bpy.data.images.load(sc.render.filepath)
    values=np.empty(len(src.pixels),np.float32);src.pixels.foreach_get(values)
    fg=values.reshape((2*H,2*W,4))[::-1]
    a=fg[:,:,3:]
    rgb=(fg[:,:,:3]*a).reshape(H,2,W,2,3).mean(axis=(1,3))
    bg=ground*(1-a.reshape(H,2,W,2,1).mean(axis=(1,3)))/255
    out=bpy.data.images.new('Sheet',width=W,height=H,alpha=False)
    rgba=np.ones((H,W,4),np.float32)
    rgba[:,:,:3]=(rgb+bg)[::-1]
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw=root+'/out/sheet.png';out.file_format='PNG'
    out.save()
