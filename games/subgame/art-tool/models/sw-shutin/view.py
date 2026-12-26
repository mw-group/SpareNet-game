"""Collect the individually skinned meshes under an orthographic Workbench camera."""
import bpy,os
from control import *
def preview(obs,M,shots,width,height,name,supersample=1,camera=None):
    sc=bpy.context.scene
    for ob in obs:ob.hide_render=True
    temp=[]
    for f,angle,el,x,y,scale,centre,dist in shots:
        R=rx(el)@rz(-angle)
        for ob,m in zip(obs,M):
            if getattr(f,'plain',False) and ob.name=='body':continue
            p=deformed(m,f)
            if getattr(f,'plain',False):
                for q,reg in zip(m.F,m.reg):
                    if reg.startswith('pull'):
                        for j in q:p[j,1]=-.271-abs(m.V[j][1]-(-.257 if reg[-1]=='L' else -.233))
            p=(p-centre)@R.T
            if dist:
                p[:,[0,2]]*=dist/(dist+p[:,1,None])
            p=p*scale+v(x,0,height-y)
            a=bpy.data.objects.new('Study',ob.data.copy())
            sc.collection.objects.link(a)
            a.data.vertices.foreach_set('co',p.astype('f').ravel())
            if getattr(f,'plain',False):
                from layout import charts
                uv=a.data.uv_layers.active
                for l in uv.data:
                    u,t=l.uv.x*1024,(1-l.uv.y)*1024
                    for k in S:
                        lx,ly,lw,lh=charts['door'+k]
                        if lx-.1<=u<=lx+lw+.1 and ly-.1<=t<=ly+lh+.1:
                            x0,y0,b,h=charts['inside'+k]
                            l.uv=((x0+b*(u-lx)/lw)/1024,1-(y0+h*(t-ly)/lh)/1024)
            a.data.update()
            temp.append(a)
    cam=bpy.data.objects.new('Stand',bpy.data.cameras.new('Stand'))
    sc.collection.objects.link(cam)
    cam.location=(width/2,-6000,height/2)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(width,height)
    cam.data.clip_end=12000
    if camera:
        dist,focal=camera
        cam.data.type='PERSP'
        cam.data.sensor_fit='HORIZONTAL'
        cam.data.lens=36*focal/width
        cam.location.y=-dist
        cam.data.clip_end=50
        cam.data.clip_start=.1
    sc.camera=cam
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=sh.show_cavity=sh.show_specular_highlight=False
    sc.render.resolution_x=int(width*supersample);sc.render.resolution_y=int(height*supersample)
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
    for a in temp+[cam]:bpy.data.objects.remove(a,do_unlink=True)
    for ob in obs:ob.hide_render=False
