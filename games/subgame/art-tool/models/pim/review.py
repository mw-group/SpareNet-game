import bpy,numpy as np,os,math
from mathutils import Vector
import rig
def savepic(a,path):
    h,w=a.shape[:2]
    im=bpy.data.images.new('print',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(a,dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def look(body,arm,poses=False):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='16'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    sc.collection.objects.link(cam);sc.camera=cam
    def row(path,w,h,views):
        grid=[]
        for ang,e,name,i,scale,ht in views:
            sc.render.resolution_x=w;sc.render.resolution_y=h
            rig.action(arm,name,i)
            ray=Vector((math.sin(math.radians(ang)),-math.cos(math.radians(ang)),e)).normalized()
            cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
            cam.data.type='ORTHO' if scale<2 else 'PERSP'
            cam.data.ortho_scale=scale;cam.data.angle=math.radians(53)
            cam.location=Vector((0,0,ht))+ray*(scale if scale>=2 else 4)
            sc.render.filepath=os.path.abspath('tmp/look.png')
            bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(sc.render.filepath,check_existing=False)
            px=np.empty(w*h*4,'f');im.pixels.foreach_get(px);bpy.data.images.remove(im)
            a=px.reshape(h,w,4)
            a[:,:,:3]=a[:,:,:3]*a[:,:,3:]+np.array([.952,.929,.88])*(1-a[:,:,3:])
            a[:,:,3]=1;grid.append(a)
        savepic(np.concatenate(grid,axis=1),'tmp/'+path+'.png')
    row('model',446,700,[(a,.04,None,1,1.37,.64) for a in (0,90,180,-39)])
    row('head',500,520,[(a,e,None,1,.51,1.047) for a,e in [(0,0),(-24,.08),(68,.06)]])
    if poses:
        row('wave',232,390,[(a,.13,"wave",23,1.4,.64) for a in [14,54,103,155,181,-128,-53]])
        row('poses' ,315,504,[(a,.08,k,i,1.4,.64) for a,k,i in [(0,'idle',1),(20,'talk',8),(-30,'talk',41),(0,'wave',8),(45,'wave',23)]])
        tex=next(n for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        original=tex.image
        small=original.copy()
        small.scale(512,512);tex.image=small
        row('game',310,600,[(a,.11,'idle',4,d,.65) for a,d in [(0,2),(-85,2),(155,3),(10,20)]])
        row('small',474,480,[(a,.055,'idle',18,.54,1.02) for a in (0,-42)])
        tex.image=original
    bpy.data.objects.remove(cam,do_unlink=True);rig.action(arm,None,1)
