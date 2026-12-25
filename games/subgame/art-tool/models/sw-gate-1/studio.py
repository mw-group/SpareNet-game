from math import pi,radians
import mathutils as mu
from mathutils import Vector as V
import numpy as np
import bpy
import atlas as A
from pathlib import Path
sc=bpy.context.scene
bg=np.array([226,221,211])
def linear(c):
    return [((v/255+.055)/1.055)**2.4 for v in c]+[1.]
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global sc,cam
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=3
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.render.use_persistent_data=False
    sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=linear(bg)
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('View'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_end=5000
    cam.data.sensor_fit='HORIZONTAL'
def material(name,path,fog=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    new=nt.nodes.new;join=nt.links.new
    em=new('ShaderNodeEmission')
    img=new('ShaderNodeTexImage')
    img.image=bpy.data.images.load(str(A.ROOT/path),check_existing=True)
    col=img.outputs[0]
    if fog:
        dist=new('ShaderNodeCameraData').outputs['View Z Depth']
        ran=new('ShaderNodeMapRange')
        join(dist,ran.inputs[0])
        ran.inputs[1].default_value=fog[0];ran.inputs[2].default_value=fog[1]
        ran.inputs[3].default_value=0;ran.inputs[4].default_value=1
        ink=new('ShaderNodeMixRGB')
        join(ran.outputs[0],ink.inputs[0])
        join(col,ink.inputs[1])
        ink.inputs[2].default_value=linear(bg)
        col=ink.outputs[0]
    join(col,em.inputs[0])
    join(em.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
    return mat
def render(path,w,h,samples):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=samples
    sc.render.filepath=str(A.ROOT/path)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.compression=15
    bpy.ops.render.render(write_still=True)
    for ob in list(bpy.data.objects):
        if ob.name.startswith('show:'):bpy.data.objects.remove(ob,do_unlink=True)
def inst(obj,mat):
    ob=bpy.data.objects.new('show:'+obj.name,obj.data)
    sc.collection.objects.link(ob)
    ob.matrix_world=mat
    ob.hide_render=False
    return ob
def layout(models,panels,path,width,height,samples=3):
    cam.data.type='ORTHO'
    cam.data.ortho_scale=width
    cam.location=(0,-1900,0)
    cam.rotation_euler=(pi/2,0,0)
    for key,cx,cy,w,h,az,el in panels:
        obs=models[key]
        mat=mu.Matrix.Rotation(radians(el),4,'X') @ mu.Matrix.Rotation(radians(az),4,'Z')
        a=np.array([mat @ v.co for ob in obs for v in ob.data.vertices])
        mid=(a.max(0)+a.min(0))*.5
        scale=min(w/np.ptp(a[:,0]),h/np.ptp(a[:,2]))
        for obj in obs:
            inst(obj,mu.Matrix.Translation((cx-width/2,0,height/2-cy)) @ mu.Matrix.Scale(scale,4) @ mu.Matrix.Translation(-V(mid)) @ mat)
    render(path,width,height,samples)
def check(path):
    a=A.read(path)
    r=A.read('refs/ink-a.jpg')
    h,w=a.shape[:2]
    A.write(path[:-4]+'-review.jpg',np.concatenate([A.crop(r,(960,300,1920,1080),round(h*960/780),h),a],axis=1),92)
def preview(models,keys,out,width=1060,rh=260):
    arr=[]
    for j,k in enumerate(keys):
        for i,az in enumerate([0,34,180,90]):
            el=[7,24,11,7][i] if k!='road' else [84,47,75,30][i]
            arr.append((k,(i+.5)*width/4,rh*(j+.5),width/4-19,rh-20,az,el))
    layout(models,arr,out,width,rh*len(keys))
    check(out)

def bake(models):
    # Render the actual near meshes into a common strip for the distance proxies.
    specs=[('facade','arch',422,846,124,110,10,8.9,0,4.15),
           ('rear','arch',554,846,124,110,10,8.9,180,4.15)]
    for i in range(4):
        specs.append(('p'+str(i),'pier',557+i*32,964,24,56,1.3,4.70,i*90,2.05))
    s=5
    width=248
    height=166
    cam.data.type='ORTHO';cam.data.ortho_scale=width
    cam.location=(0,-1200,0);cam.rotation_euler=(pi/2,0,0)
    def at(i):return (124*i,0) if i<2 else (24*(i-2),110)
    for i,(_,mesh,_,_,w,h,dx,dz,rot,center) in enumerate(specs):
        x,y=at(i)
        mat=mu.Matrix.Translation((x+w*.5-width*.5,0,height*.5-y-h*.5)) @ mu.Matrix.Diagonal((w/dx,10,h/dz,1)) @ mu.Matrix.Translation((0,0,-center)) @ mu.Matrix.Rotation(radians(rot),4,'Z')
        for ob in models[mesh]:inst(ob,mat)
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=[0,1,0,1]
    render('tmp/proxy.png',s*width,s*height,2)
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=linear(bg)
    tex=A.read('tmp/proxy.png')
    for i,(key,_,xx,yy,w,h,*_) in enumerate(specs):
        x,y=at(i)
        pic=tex[y*s:(y+h)*s,x*s:(x+w)*s]
        ok=(pic[:,:,1]-pic[:,:,0]<7)
        mask=ok.reshape(h,s,w,s).sum((1,3))
        pic=(pic*ok[...,None]).reshape(h,s,w,s,3).sum((1,3))/np.maximum(mask[:,:,None],1)
        good=mask>2
        for _ in range(6):
            for d,ax in [(-1,1),(1,1),(1,0),(-1,0)]:
                use=np.roll(good,d,ax)&~good
                pic[use]=np.roll(pic,d,ax)[use]
                good|=use
        A.put(key,xx,yy,np.where(good[...,None],pic*(1.057 if key.startswith("p") else 1),A.black))
    def trim(key,h):
        x,y,w,d=A.box[key]
        return A.crop(A.sheet,(x,y,x+w,y+d),127,h)
    road=[]
    for i in range(10):
        road.extend([trim('step'+str((i//2)%2),2)[::,::(1 if i%2==0 else -1)],trim('rise'+str(i%2),3 if i not in (4,7) else 6)])
    A.put('flight',422,964,np.vstack(road))
    A.write('tmp/atlas.jpg',A.sheet)
    img=bpy.data.images.load(str(A.ROOT/'tmp/atlas.jpg'))
    for mat in bpy.data.materials:
        if mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type=='TEX_IMAGE':n.image=img
def stage(models,path='tmp/pass.png',w=1600,h=944):
    def place(key,x,y,z=0,turn=0):
        M=mu.Matrix.Translation((x,y,z)) @ mu.Matrix.Rotation(turn*pi/2,4,'Z')
        for obj in models[key]:inst(obj,M)
    for j in range(4):
        for i in range(3):
            place('road',(i-1)*4,j*4-8,0,[[0,3,2],[2,1,0],[1,2,3],[3,0,2]][j][i])
    place('arch',0,5.06)
    place('steps',0,8)
    place('road',0,12,2)
    for side in [-1,1]:
        place('pier',side*2.41,6.1,0,-side)
        place('pier',side*3.182,6.158,-.4,-side)
        place('wall',side*2.3,8,0,-side)
        place('wall',side*2.3,12,0,-side)
        place('pier',side*2.35,10,0,-side)
    for i in range(3):
        place('wall',-4.82,2.2-4*i,-2.92,1)
    for j in range(4):
        place('pier',-4.82,4.2-4*j,-2.92,1)
    place('wall',2.88,2,0,-1)
    place('wall',2.88,-2,0,-1)
    place('wall',2.88,-6,0,-1)
    for j in range(4):
        place('pier',2.88,4-4*j,0,-1)
    place('lamp',.485,-5.71)
    cam.location=(-2.08,-9.87,1.38)
    target=V((-.55,4.05,2.15))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP'
    cam.data.lens=24
    cam.data.sensor_width=36
    fog=material('Air','tmp/atlas.jpg',(6.3,66))
    for ob in bpy.data.objects:
        if ob.name.startswith('show:') and 'hard-light' not in ob.name:
            ob.material_slots[0].link='OBJECT'
            ob.material_slots[0].material=fog
    # Put the painted distant wash beyond all geometry, visible in the sky only.
    image=bpy.data.images.load(str(A.ROOT/'paint/distance.png'))
    nt=sc.world.node_tree
    sky=nt.nodes.new('ShaderNodeTexImage')
    sky.image=image
    mapping=nt.nodes.new('ShaderNodeMapping')
    mapping.inputs['Scale'].default_value=(.88,.615,1)
    mapping.inputs['Location'].default_value=(.06,-.044,0)
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Window'],mapping.inputs[0])
    nt.links.new(mapping.outputs[0],sky.inputs[0])
    nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0])
    render(path,w,h,9)
    nt.links.remove(nt.nodes['Background'].inputs[0].links[0])
    check(path)
def label(text,x,y,size,width,height):
    font=bpy.data.curves.new('Caption',type='FONT')
    font.body=text
    font.align_x='CENTER';font.align_y='CENTER'
    font.size=size;font.space_character=1.14
    ob=bpy.data.objects.new('show:'+text,font)
    sc.collection.objects.link(ob)
    ob.rotation_euler=(pi/2,0,0)
    ob.location=(x-width/2,-620,height/2-y)
    mat=bpy.data.materials.get('Soot')
    if not mat:
        mat=bpy.data.materials.new('Soot')
        mat.use_nodes=True
        nt=mat.node_tree
        em=nt.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=linear((50,45,40))
        nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
    font.materials.append(mat)
def sheet(models):
    W,H=1600,1816
    panels=[];rules=[]
    def pair(name,x,y,w,h,az,el,az2,el2):
        far=name.endswith('-far')
        f=19 if far else 24
        for i,(a,e) in enumerate([(az,el),(az2,el2)]):
            panels.append((name,x+w*(.25+.5*i),y+h*.5-13,w*.5-31,h-72,a,e))
        label('sw-'+name,x+w*.5,y+h-26,f,W,H)
        rules.append((x+18,y+h-26,int(x+w*.5-len(name)*f*.27-48)))
        rules.append((int(x+w*.5+len(name)*f*.27+48),y+h-26,x+w-18))
    pair('arch',18,4,819,414,4,6,-145,17)
    pair('lamp',842,4,740,414,9,7,-147,13)
    pair('steps',18,422,745,330,26,24,-137,53)
    pair('road',762,422,820,330,14,44,-171,70)
    pair('wall',18,754,948,461,18,11,-145,23)
    pair('pier',969,754,613,461,-25,9,137,19)
    pair('arch-far',43,1234,779,302,5,8,145,15)
    pair('lamp-far',838,1234,711,302,3,6,213,15)
    pair('wall-far',18,1534,558,282,22,13,-145,12)
    pair('pier-far',574,1534,351,282,19,11,-148,12)
    pair('steps-far',924,1534,658,282,29,22,-140,47)
    layout(models,panels,'tmp/parts.png',W,H,11)
    page=A.read('tmp/parts.png')
    page[1228:]*=[.952,.947,.941]
    for x,y,end in rules:
        page[y:y+1,x:end]=[177,165,150]
    page[1226:1229]=[86,79,70]
    page[0:3]=[65,58,53]
    A.write('out/sheet.png',np.vstack([A.read('tmp/pass.png'),page]))
    check('tmp/parts.png')
