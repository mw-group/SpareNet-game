"""Unlit Workbench turntable and pose sheet of the final, re-imported GLB."""
import bpy,os,numpy as np
from math import *
from mathutils import Vector, Matrix
import actions
def panel(scene,shadows,W,H):
    # A textured backdrop behind the characters gives consistent flat lighting.
    plane=bpy.data.meshes.new('paper')
    plane.from_pydata([(0,394,0),(W,394,0),(W,394,H),(0,394,H)],[],[[0,1,2,3]])
    uv=plane.uv_layers.new()
    for l,p in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):l.uv=p
    m=bpy.data.materials.new('vellum')
    m.use_nodes=True
    n=m.node_tree.nodes.new('ShaderNodeTexImage')
    n.image=bpy.data.images.new('paper',W,H,alpha=False)
    y,x=np.mgrid[0:H,0:W].astype('f')
    c=np.ones((H,W,4),'f')
    c[:,:,:3]=np.where((y>424)[...,None],(253,247,233),(224,240,233))
    c[:,:,:3]+=np.where((y>424)[...,None],((y-424)/686)[...,None]*[0,3,8],(1-y/424)[...,None]*[2,-1,-9])
    c[:,:,:3]-=np.exp(-((y-460)/62)**2)[...,None]*[3,4,5]
    for cx,cy,w,h,strength in shadows:
        c[:,:,:3]-=np.exp(-((x-cx)/w)**2-((y-cy)/h)**2)[...,None]*(np.array([.89,1,1.17])*strength)
    c[:,:,:3]+=np.random.default_rng(924).normal(0,1.2,(H,W,1))
    c[:,:,:3]=np.clip(c[:,:,:3]/255,0,1)
    n.image.pixels.foreach_set(c.ravel())
    n.image.update();m.node_tree.nodes.active=n
    plane.materials.append(m)
    scene.collection.objects.link(bpy.data.objects.new('paper',plane))
def label(scene,word,x,z):
    font=bpy.data.curves.new('caption','FONT')
    font.body=word.upper();font.space_character=1.26
    font.align_x='CENTER';font.align_y='CENTER';font.size=32
    ob=bpy.data.objects.new(word,font)
    scene.collection.objects.link(ob)
    ob.location=(x,1,z);ob.rotation_euler=(pi/2,0,0)
    mat=bpy.data.materials.get('ink') or bpy.data.materials.new('ink')
    mat.diffuse_color=(.037,.105,.097,1)
    ob.data.materials.append(mat)
def frame(scene,w,h,name):
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath(name)
    bpy.ops.render.render(write_still=True)
def sheet(scene,arm,body,camera):
    W=1600;H=1110
    body.hide_render=True
    camera.location=(W/2,-2100,H/2);camera.rotation_euler=(pi/2,0,0)
    camera.data.clip_end=5000;camera.data.ortho_scale=W
    shadows=[]
    def pose(mesh,az,el,cx,ground,factor,air=0):
        ob=bpy.data.objects.new('Maro',mesh)
        scene.collection.objects.link(ob)
        rot=Matrix.Rotation(radians(-el),4,'X')@Matrix.Rotation(radians(az),4,'Z')
        pts=np.asarray([v.co[:] for v in mesh.vertices])@np.array(rot)[:3,:3].T
        start=pts.min(0);end=pts.max(0)
        dx=cx-(start[0]+end[0])*.5*factor
        ob.matrix_world=Matrix.Translation((dx,0,ground+air-start[2]*factor))@Matrix.Diagonal((factor,factor,factor,1))@rot
        feet=pts[pts[:,2]<start[2]+.046]
        sh=dx+feet[:,0].mean()*factor
        shadows.append((sh,ground,factor*.4,factor*.045,14))
        for side in [-1,1]:
            toe=feet[(feet[:,0]-feet[:,0].mean())*side>0]
            if len(toe)>0:shadows.append((dx+toe[:,0].mean()*factor,ground+1,factor*.138,factor*.015,47 if air==0 else 10))
    for i,(az,el) in enumerate([(0,0),(90,0),(180,0),(-39,-3)]):
        pose(body.data,az,el,200+i*400,463,335)
    for i,(word,t,az,el) in enumerate([('walk',.245,147,-34),('wave',.48,12,4),('fish',.27,-45,-5),('pick',.49,32,-2),('sit',.18,-23,-4),('cheer',.37,6,0)]):
        cx=(i+.5)*W/6
        mesh=actions.sample(scene,arm,body,word,t)
        pose(mesh,az,el,cx,68,172,14 if word=='cheer' else 0)
        label(scene,word,cx,38)
    panel(scene,shadows,W,H)
    frame(scene,W,H,'out/sheet.png')
def gameplay(scene,arm,body,cam):
    cam.data.type='PERSP';cam.data.lens=40
    for name,motion,t,az,el,dist in [('above','walk',.23,161,34,7.5),('talk','talk',.2,-18,4,2.5)]:
        mesh=actions.sample(scene,arm,body,motion,t)
        v=bpy.data.objects.new('game',mesh)
        scene.collection.objects.link(v)
        body.hide_render=True
        aim=Vector((0,0,.89))
        cam.location=aim+Vector((sin(radians(-az))*cos(radians(el)),-cos(radians(az))*cos(radians(el)),sin(radians(el))))*dist
        cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
        frame(scene,840,840,'tmp/'+name+'.png')
        v.hide_render=True
    cam.data.type='ORTHO'
