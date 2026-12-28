"""Unlit turnaround and action contact sheet, rendered from the shipping file."""
import bpy,os,math
from mathutils import Vector
import numpy as np
def save(data,path):
    h,w=data.shape[:2]
    out=bpy.data.images.new('sheet',width=w,height=h,alpha=False,float_buffer=True)
    rgba=np.ones((h,w,4),dtype='f')
    rgb=np.clip(data[::-1]/255,0,1)
    rgba[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    out.pixels.foreach_set(rgba.ravel())
    out.update()
    out.save_render(os.path.abspath(path),scene=bpy.context.scene)
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/lh-sixtown.glb'))
    arm=bpy.data.objects['postman']
    arm.animation_data.use_nla=False
    mat=bpy.data.materials['wax']
    mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    s.display.render_aa='16'
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add()
    cam=s.camera=bpy.context.object
    cam.data.type='ORTHO'
    s.render.resolution_percentage=100
    def plate(w,h):
        k=2
        s.render.resolution_x=w*k;s.render.resolution_y=h*k
        path=os.path.abspath('tmp/plate.png')
        s.render.filepath=path
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(path,check_existing=False)
        ar=np.empty(w*k*h*k*4,dtype='f')
        im.pixels.foreach_get(ar)
        bpy.data.images.remove(im)
        ar=ar.reshape(h,k,w,k,4)
        ar[:,:,:,:,:3]*=ar[:,:,:,:,3:4]
        return ar.mean((1,3))[::-1]
    def pose(az,el,action=None,frame=1,w=420,h=650,scale=2.59):
        if action:
            arm.data.pose_position='POSE'
            arm.animation_data.action=bpy.data.actions[action]
            arm.animation_data.action_slot=arm.animation_data.action.slots[0]
            s.frame_set(frame)
        else:arm.data.pose_position='REST'
        look=Vector((0,0,1.14))
        a=math.radians(az);e=math.radians(el)
        cam.location=look+10*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=scale*max(w/h,1)
        return plate(w,h)
    H,W=1090,1600
    y,x=np.mgrid[:H,:W]
    art=np.full((H,W,3),[251.,248.,241.],dtype='f')
    art-=(y/650)[:,:,None]*[5,5,5]
    art[658:]=[227,237,241]
    art[658:]+=np.linspace(0,8,H-658)[:,None,None]*[1,1,1]
    def shadow(cx,cy,w,h,power):
        a=np.exp(-(((x-cx)/w)**2+((y-cy)/h)**2))
        art[:]-=a[:,:,None]*power*np.array([.96,.98,1.])
    def put(img,cx,base):
        mask=img[:,:,3]>.06
        yy,xx=np.nonzero(mask)
        img=img[yy.min():yy.max()+1,xx.min():xx.max()+1]
        h,w=img.shape[:2]
        x0=round(cx-w/2);y0=base-h
        bg=art[y0:base,x0:x0+w]
        bg[:]=bg*(1-img[:,:,3:4])+255*img[:,:,:3]
        print('mount',cx,base,h,w)
    for i,(az,el) in enumerate([(0,0),(90,0),(180,0),(-37,8)]):
        cx=208+i*394
        shadow(cx,613,107,10,28)
        shadow(cx,613,144,21,12)
        put(pose(az,el),cx,615)
    acts=[('walk',5,-54,8),('push',5,70,8),('look',15,18,29),('over',7,-72,6),('cheer',5,-10,3),('wave',13,24,10)]
    for i,(act,f,az,el) in enumerate(acts):
        cx=149+260*i
        shadow(cx,1001,60,7,25)
        shadow(cx,1002,79,14,11)
        put(pose(az,el,act,f,292,364,2.71),cx,994 if act in ('over','walk') else 1002)
    # Printed airmail edge and the six action names
    stripe=((x[654:662]-y[654:662]*.66)%64)
    tape=art[654:662]
    tape[:]=[251,248,241]
    tape[stripe<16]=[45,81,142]
    tape[(stripe>32)&(stripe<48)]=[207,68,56]
    # Check the gameplay silhouette on a 10 metre orthographic span at 40 degrees.
    field=np.full((322,960,3),[144.,186.,144.],dtype='f')
    for i,(az,action,frame) in enumerate([(-35,'stand',1),(55,'push',5),(150,'walk',9),(-125,'wave',13),(15,'cheer',15)]):
        img=pose(az,40,action,frame,192,322,10*(322/640))
        b=field[:,192*i:192*i+192]
        b[:]=b*(1-img[:,:,3:4])+255*img[:,:,:3]
    save(field,'tmp/distance.png')
    for ob in s.objects:
        if ob!=cam:ob.hide_render=True
    for i,(act,*_) in enumerate(acts):
        text=bpy.data.curves.new(act,'FONT')
        text.body=act.upper();text.align_x='CENTER';text.align_y='CENTER'
        text.size=20;text.space_character=1.31
        ob=bpy.data.objects.new(act,text)
        s.collection.objects.link(ob)
        ob.location=(149+260*i-800,0,0)
    cam.location=(0,0,10);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=1600
    sh.color_type='SINGLE';sh.single_color=(1,1,1)
    mask=plate(1600,60)[:,:,3:4]
    art[1009:1069]=art[1009:1069]*(1-mask)+mask*[40,65,94]
    save(art,'out/sheet.png')
