from test import *
import os
from mathutils import Vector
def render(objects,panels,w,h,out):
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.render_aa='8'
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('camera');cam.type='ORTHO';cam.ortho_scale=max(w,h)
    co=bpy.data.objects.new('proof',cam);scene.collection.objects.link(co)
    cam.clip_end=50000
    co.location=(w/2,-20000,h/2);co.rotation_euler=(pi/2,0,0);scene.camera=co
    stash=[]
    for ob in objects:
        ob.hide_render=True
        P,W,F,UV=geometry(ob)
        for f,rot,x,y,z,size,*persp in panels:
            A=deform(P,W,f)*scale if f else P
            A[:,2]-=z
            A=A@rot.T
            if persp:
                A[:,2]+=z-1.57
                A[:,:3]*=2.5/(2.5-A[:,1,None])
                A[:,2]-=z-1.57
            B=A*[-size,-size,size]+[x,0,h-y]
            me=ob.data.copy();me.vertices.foreach_set('co',B.astype('f').ravel());me.update()
            panel=bpy.data.objects.new('proof',me);scene.collection.objects.link(panel)
            stash.append(panel)
    scene.render.filepath=os.path.abspath('tmp/'+out+'.png')
    bpy.ops.render.render(write_still=True)
    for o in stash+[co]:bpy.data.objects.remove(o,do_unlink=True)
def show(objects):
    row=[(stand,yaw(a),180+365*j,535,.86,580) for j,a in enumerate([0,90,180,38,-90])]
    render(objects,row,1825,1070,'proof')
    render(objects,[(stand,yaw(a),255+500*i,390,1.555,2410) for i,a in enumerate((0,42,90))],1500,820,'eyes')
times={'stay':[0,28,44,54,71,99,127,157],'talk':[0,18,30,43,57,68,90,109],'bow':[0,10,17,24,31,39,45,53],'flinch':[0,3,7,12,17,22,26,31]}
angles={'stay':-15,'talk':33,'bow':62,'flinch':-22}
def motions(obs,anims):
    panels=[]
    for j,(name,frames) in enumerate(times.items()):
        for i,t in enumerate(frames):
            panels.append((anims[name][t],yaw(angles[name]),120+245*i,230+460*j,.86,238))
    render(obs,panels,1960,1840,'acting')
