import bpy,math
import numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
def begin(w,h):
    global sc,cam,W,H
    W,H=w,h
    sc=bpy.context.scene
    for ob in sc.objects:ob.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_shadows=False;sc.display.shading.show_cavity=False
    sc.display.shading.show_object_outline=False;sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_backface_culling=True
    sc.display.render_aa='16'
    sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.view_settings.view_transform='Standard';sc.render.film_transparent=False
    cam=bpy.data.objects.new('Print',bpy.data.cameras.new('Print'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=max(W,H)/500
    cam.location=(W/1000,-15,-H/1000);cam.rotation_euler=(math.pi/2,0,0)
def ink(c):
    return tuple((v/255/12.92 if v<10 else ((v/255+.055)/1.055)**2.4) for v in c)+(1.,)
def solid(o,color):
    mat=bpy.data.materials.new('Ground')
    mat.diffuse_color=ink(color)
    o.data.materials.append(mat)
    sc.collection.objects.link(o)
    return o
def rect(x,y,w,h,c,z=7):
    mesh=bpy.data.meshes.new('Paper')
    mesh.from_pydata([(i/500,z,-j/500) for i,j in ((x,y),(x,y+h),(x+w,y+h),(x+w,y))],[],[(0,1,2,3)])
    return solid(bpy.data.objects.new('Paper',mesh),c)
def view(yaw=0,tilt=0,roll=0):
    return (Matrix.Rotation(math.radians(roll),4,'Y')@Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(math.radians(yaw),4,'Z'))
def put(src,x,y,scale,yaw=0,tilt=0,roll=0,center=(0,0,0),d=0,matrix=None):
    dest=bpy.data.objects.new('Study',src.data)
    sc.collection.objects.link(dest)
    dest.matrix_world=Matrix.Translation((x/500,d,-y/500))@Matrix.Scale(scale/500,4)@view(yaw,tilt,roll)@Matrix.Translation(-Vector(center))@(matrix if matrix is not None else Matrix.Identity(4))
    return dest
def render(path):
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath=str(Path(path).absolute())
    bpy.ops.render.render(write_still=True)
def review(name,ob):
    begin(1440,980)
    rect(0,0,W,H,(138,133,129))
    rect(0,515,480,465,(13,12,12),6)
    rect(960,515,480,465,(232,229,220),6)
    if name=='dial':
        for x,a,t in [(275,0,0),(815,180,0),(1225,87,-9)]:put(ob,x,257,865,a,t)
        for i,a in enumerate([29,-126,-30]):put(ob,240+480*i,750,757,a,13)
    if name=='rule':
        for i,a in enumerate([0,90,180,220,60]):
            put(ob,135+i*275,240,173,a,0,0,center=(0,0,.70))
        for i in range(3):
            put(ob,240+i*480,747,163,(i-1)*32,0,-14,center=(0,0,.7))
    if name=='plumb':
        for i,a in enumerate([0,90,180]):
            put(ob,247+470*i,245,980,a,0,0,center=(0,0,-.13))
        for i,a in enumerate([-36,146,18]):
            put(ob,240+i*480,747,910,a,-18,9,center=(0,0,-.13))
    render('tmp/'+name+'-review.png')
