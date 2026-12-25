import bpy,os,math,numpy as np
from mathutils import Vector
from rig import action
def setup():
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    return sc,cam
def shot(sc,w,h):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/exposure.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pixels=np.empty(4*w*h,dtype='f')
    im.pixels.foreach_get(pixels)
    bpy.data.images.remove(im)
    return pixels.reshape(h,w,4)[::-1].copy()
def camera(cam,obj,a,e):
    ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),e)).normalized()
    rot=(-ray).to_track_quat('-Z','Y')
    inv=rot.inverted()
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    coords=np.array([(inv@v.co)[:] for v in ev.data.vertices])
    center=(coords.min(0)+coords.max(0))/2
    cam.location=rot@Vector(center)+ray*5
    cam.rotation_euler=rot.to_euler()
    return coords,center
def views(obj,arm,savepic):
    sc,cam=setup()
    rows=[]
    for series in [[(0,None,0,360),(90,None,0,510),(180,None,0,340),(-90,None,0,510)],
                   [(-37,None,0,465),(53,None,0,480),(95,'graze',34,510),(-50,'run',5,480)]]:
        row=[]
        for a,act,frame,w in series:
            action(arm,act,frame)
            coords,c=camera(cam,obj,a,.08 if a%90 else .018)
            h=555
            cam.data.ortho_scale=max(w,h)*max(np.ptp(coords[:,0])/(w-20),np.ptp(coords[:,1])/(h-20))
            p=shot(sc,w,h)
            p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.96,.93,.88])*(1-p[:,:,3:])
            p[:,:,3]=1
            row.append(p)
        rows.append(np.concatenate(row,axis=1))
    page=np.ones((1110,max(q.shape[1] for q in rows),4),'f')*[.96,.93,.88,1]
    for n,r in enumerate(rows):page[n*555:n*555+555,:r.shape[1]]=r
    savepic(page[::-1],'tmp/views.png')
    action(arm,None,1);bpy.data.objects.remove(cam,do_unlink=True)
def detail(obj,arm,savepic):
    sc,cam=setup()
    def snap(w,h,a,e,z,act=None,fr=1):
        action(arm,act,fr)
        coords,c=camera(cam,obj,a,e)
        if z:
            cam.location=Vector((0,-.456,.942))+cam.rotation_euler.to_quaternion()@Vector((0,0,6))
            cam.data.ortho_scale=.593
        else:
            cam.data.ortho_scale=max(w,h)*max(np.ptp(coords[:,0])/(w-20),np.ptp(coords[:,1])/(h-20))
        p=shot(sc,w,h)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.96,.93,.88])*(1-p[:,:,3:])
        p[:,:,3]=1
        return p
    row=[snap(600,640,a,e,True) for a,e in [(0,0),(-34,.09),(50,.14)]]
    savepic(np.concatenate(row,axis=1)[::-1],'tmp/face.png')
    rows=[]
    for series in [[('graze',37,-70),('graze',8,105),('talk',13,10),('hop',9,-50)],[('idle',32,19),('walk',5,-49),('run',3,74),('run',10,-40)]]:
        row=[snap(434,420,a,.13,False,act,fr) for act,fr,a in series]
        rows.append(np.concatenate(row,axis=1))
    savepic(np.concatenate(rows)[::-1],'tmp/moves.png')
    cam.data.type='PERSP';cam.data.angle=math.radians(49)
    row=[]
    for a,dist in [(15,2),(-58,2.2),(45,6),(-55,20)]:
        action(arm,'idle',35)
        ang=math.radians(a)
        mid=Vector((0,-.16,.725))
        cam.location=mid+Vector((math.sin(ang),-math.cos(ang),.17)).normalized()*dist
        cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
        p=shot(sc,430,610)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.73,.79,.65])*(1-p[:,:,3:])
        p[:,:,3]=1
        row.append(p)
    savepic(np.concatenate(row,axis=1)[::-1],'tmp/distance.png')
    action(arm,None,1)
    bpy.data.objects.remove(cam,do_unlink=True)
def review(obj,arm,savepic):
    sc,cam=setup()
    rows=[]
    for series in [[('hop',k,-59) for k in [3,6,8,11,14,17]],[('graze',k,a) for k,a in [(10,94),(23,-107),(44,107),(50,58),(75,-82),(89,-55)]],[('talk',k,a) for k,a in [(4,-18),(7,30),(9,-33),(13,49),(23,5),(18,34)]],[(None,0,a) for a in [-62,-46,-29,26,32,54]]]:
        row=[]
        for act,fr,a in series:
            action(arm,act,fr)
            coords,c=camera(cam,obj,a,.12)
            w=294;h=322;cam.data.ortho_scale=max(w,h)*max(np.ptp(coords[:,0])/(w-20),np.ptp(coords[:,1])/(h-20))
            p=shot(sc,w,h)
            p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.96,.93,.88])*(1-p[:,:,3:])
            p[:,:,3]=1;row.append(p)
        rows.append(np.concatenate(row,axis=1))
    savepic(np.concatenate(rows)[::-1],'tmp/options.png')
    action(arm,None,1);bpy.data.objects.remove(cam,do_unlink=True)
