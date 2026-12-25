import os,bpy
from math import pi
from mathutils import Vector
from rig import *
def studies(ms,sc,bind,test=False):
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='STUDIO' if test else 'FLAT'
    sc.display.shading.color_type='SINGLE' if test else 'TEXTURE'
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_object_outline=False
    sc.display.shading.show_cavity=test
    sc.display.render_aa='8'
    sc.world=bpy.data.worlds.new('ground')
    sc.world.color=(.18,.18,.18)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    cam=bpy.data.objects.new('studio',bpy.data.cameras.new('ortho'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    cam.location=(0,-7,1.435);cam.rotation_euler=(pi/2,0,0)
    cam.data.ortho_scale=6.2
    sc.render.resolution_x=2000;sc.render.resolution_y=1000
    objs=[]
    for i,a in enumerate([0,90,180,-40]):
        for m in ms:
            ob=m.ob.copy();sc.collection.objects.link(ob)
            ob.rotation_euler[2]=-radians(a)
            ob.location.x=(i-1.5)*1.55
            objs.append(ob)
    for m in ms:m.ob.hide_render=True
    sc.render.filepath=os.path.abspath('tmp/test.png')
    bpy.ops.render.render(write_still=True)
    for o in objs+[cam]:bpy.data.objects.remove(o,do_unlink=True)
    for m in ms:m.ob.hide_render=False

def stress(ms,sc,bind):
    from moves import trial,motion
    from publish import prep,deformed
    prep(ms,bind)
    sole=ms[1].P[:ms[1].rock]
    cam=bpy.data.objects.new('studio',bpy.data.cameras.new('ortho'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    cam.location=(0,-7,0);cam.rotation_euler=(pi/2,0,0)
    cam.data.ortho_scale=10
    sc.render.resolution_x=2000;sc.render.resolution_y=1200
    objs=[]
    for i in range(10):
        row=i//5
        angle=[-42,85,66,-30,79,15,70,-37,81,-50][i]
        f=trial(i,sole) if i<5 else motion('idle' if i<7 else 'walk',[0,32,10,23,36][i-5],sole)
        points=[deformed(m,f,bind)[m.ids]@yaw(-angle).T for m in ms]
        full=np.vstack(points)
        middle=(full.max(0)+full.min(0))/2
        scale=min(1.9/np.ptp(full[:,0]),2.86/np.ptp(full[:,2]))
        for m,P in zip(ms,points):
            ob=m.ob.copy();ob.data=m.ob.data.copy()
            ob.data.vertices.foreach_set('co',((P-middle)*[1,-1,1]*scale).astype('f').ravel());ob.data.update()
            sc.collection.objects.link(ob)
            ob.location=(2*(i%5-2),0,1.5-row*3)
            objs.append(ob)
    for m in ms:m.ob.hide_render=True
    sc.render.filepath=os.path.abspath('tmp/stress.png');bpy.ops.render.render(write_still=True)
    for o in objs+[cam]:bpy.data.objects.remove(o,do_unlink=True)
    for m in ms:m.ob.hide_render=False

def portraits(ms,sc,bind):
    cam=bpy.data.objects.new('studio',bpy.data.cameras.new('ortho'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    cam.location=(0,-7,0);cam.rotation_euler=(pi/2,0,0)
    for m in ms:m.ob.hide_render=True
    for n,angles,h,w,center in [
        (0,[0,-90,-35,29],.707,.75,bind.point("head",v(.016,-.179,1.82))),
        (1,[0,-90,185,-33],.56,.555,v(0,0,.222))]:
        cam.data.ortho_scale=w*4
        sc.render.resolution_x=2304;sc.render.resolution_y=int(2304*h/(w*4))
        objs=[]
        for j,a in enumerate(angles):
            ob=ms[n].ob.copy();ob.hide_render=False;sc.collection.objects.link(ob)
            ob.rotation_euler[2]=radians(a)
            loc=(yaw(a)@center)*[-1,1,-1]
            ob.location=loc+v((j-1.5)*w,0,0)
            objs.append(ob)
        sc.render.filepath=os.path.abspath('tmp/'+['hair','quarry'][n]+'.png')
        bpy.ops.render.render(write_still=True)
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.objects.remove(cam,do_unlink=True)
    for m in ms:m.ob.hide_render=False
