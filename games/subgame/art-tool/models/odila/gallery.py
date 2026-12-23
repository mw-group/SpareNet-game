import bpy,numpy as np,math,os
from mathutils import Vector
from rig import action
from pigments import savepic
def start(samples='8'):
    global sc,cam
    sc=bpy.context.scene
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa=samples
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
def shot(w,h,ang,e,target,scale):
    ray=Vector((math.sin(math.radians(ang)),-math.cos(math.radians(ang)),e)).normalized()
    cam.location=Vector(target)+ray*5;cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    a=np.empty((h,w,4),'f');im.pixels.foreach_get(a.ravel());bpy.data.images.remove(im)
    a[:,:,:3]=a[:,:,:3]*a[:,:,3:]+np.array([.90,.87,.81])*(1-a[:,:,3:]);a[:,:,3]=1
    return a
def review(o,arm,filename='tmp/portrait.png'):
    # Head study, 1.7 m from the head pivot. Same crop on each rotation.
    start('16')
    cam.data.type='PERSP';cam.data.angle=2*math.atan(.32/1.7)
    def pose(angle,e=0):
        ray=Vector((math.sin(math.radians(angle)),-math.cos(math.radians(angle)),e)).normalized()
        return shot(610,620,angle,e,Vector((0,0,1.393))+ray*(1.7-5),1)
    a=np.concatenate([pose(a) for a in (0,45,90)],1)
    b=np.concatenate([pose(a,.05) for a in (-15,-45,-90)],1)
    savepic(np.vstack([b,a]),filename)
    cam.data.type='ORTHO'

def test(o,arm):
    start()
    a=np.concatenate([shot(504,512,a,0,(0,0,1.389),.60) for a in (0,42,90)],1)
    b=np.concatenate([shot(504,512,a,.15,(0,0,1.389),.60) for a in (-37,135,180)],1)
    savepic(np.vstack([b,a]),'tmp/heads.png')
    a=np.concatenate([shot(465,810,a,.032,(0,0,.82),1.74) for a in (0,90,180,-38)],1)
    savepic(a,'tmp/turn.png')
    stack=[]
    for act,i,a in [('idle',5,0),('talk',10,-35),('wave',6,20),('wave',23,124)]:
        action(arm,act,i)
        stack.append(shot(400,620,a,.12,(0,0,.82),1.83))
    savepic(np.concatenate(stack,1),'tmp/motion.png')
    action(arm,None,1)
def distances(o,arm):
    # 55 degree vertical field, a walk up from far to close
    cam.data.type='PERSP';cam.data.angle=math.radians(55)
    action(arm,'idle',13)
    views=[]
    for dist,angle in [(2,7),(4,-38),(6,105),(10,165),(20,0)]:
        v=Vector((math.sin(math.radians(angle)),-math.cos(math.radians(angle)),.08)).normalized()
        aim=Vector((0,0,.9))
        views.append(shot(344,640,angle,.08,aim+v*(dist-5),1))
    savepic(np.concatenate(views,axis=1),'tmp/distances.png')
    action(arm,None,1)
def details(o,arm):
    cam.data.type='ORTHO'
    action(arm,None,1)
    a=np.concatenate([shot(444,500,a,e,mid,s) for a,e,mid,s in [(-55,.08,(-.418,-.036,.605),.315),(61,.23,(.095,-.06,.14),.39),(-28,.08,(0,-.1,.985),.53)]],1)
    action(arm,'wave',7)
    b=np.concatenate([shot(444,500,a,.1,(-.298,-.032,1.202),.615) for a in (0,-35,180)],1)
    savepic(np.vstack([b,a]),'tmp/details.png')
    action(arm,None,1)

def mip(o,arm):
    # Simulate the engine's 2:1 texture reduction, leaving the GLB intact.
    start('16')
    node=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    src=node.image
    half=src.copy()
    half.scale(512,512)
    node.image=half
    cam.data.type='PERSP';cam.data.angle=2*math.atan(.325/1.7)
    row=[]
    for a in [0,45,90]:
        ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),0))
        row.append(shot(475,475,a,0,Vector((0,0,1.388))+ray*(1.7-5),1))
    savepic(np.concatenate(row,axis=1),'tmp/mip.png')
    node.image=src
    bpy.data.images.remove(half)
    cam.data.type='ORTHO'

def eyebrow(o,arm):
    start('16')
    cam.data.type='PERSP';cam.data.angle=2*math.atan(.226/1.7)
    def shot_at(a):
        ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),0))
        return shot(1100,598,a,0,Vector((0,-.13,1.322))+ray*(1.7-5),1)
    top=shot_at(0)
    cam.data.angle=2*math.atan(.278/1.7)
    side=shot_at(47)
    savepic(np.vstack([side,top]),'tmp/lids.png')
    cam.data.type='ORTHO'

def fitting(o,arm):
    # Check the far temple where it occludes against the hair.
    start('8')
    cam.data.type='PERSP';cam.data.angle=2*math.atan(.13/1.7)
    def view(a):
        ray=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),0))
        return shot(220,300,a,0,Vector((.176,-.081,1.354))+ray*(1.7-5),1)
    top=np.concatenate([view(a) for a in range(0,-40,-5)],axis=1)
    bot=np.concatenate([view(a) for a in range(20,171,20)],axis=1)
    savepic(np.vstack([bot,top]),'tmp/fitting.png')
    cam.data.type='ORTHO'
