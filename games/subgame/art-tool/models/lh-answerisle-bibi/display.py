import os, bpy, numpy as np
from mathutils import Matrix,Vector
from math import radians,pi,sin,cos

def emission(name,colour=None,tex=None):
    mat=bpy.data.materials.new(name)
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    em=tree.nodes.new('ShaderNodeEmission')
    if tex is not None:
        t=tree.nodes.new('ShaderNodeTexImage')
        t.image=tex
        tree.links.new(t.outputs[0],em.inputs[0])
    else:em.inputs[0].default_value=(*colour,1.)
    tree.links.new(em.outputs[0],out.inputs[0])
    return mat

def linear(c):
    a=np.clip(c/255.,0.,1.)
    return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)

def bitmap(p,name):
    h,w,_=p.shape
    im=bpy.data.images.new(name,w,h,float_buffer=True)
    im.pixels.foreach_set(np.concatenate((p[::-1],np.ones((h,w,1))),axis=2).astype('f').ravel())
    return im

def setup():
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.use_denoising=False
    s.cycles.samples=6
    s.cycles.max_bounces=0
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100
    s.render.film_transparent=False
    def camera():
        cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Orthographic'))
        s.collection.objects.link(cam)
        cam.location=0,-9,0;cam.rotation_euler[0]=pi/2
        s.camera=cam
        return cam
    return s,camera()

def distance(body,pose):
    s,cam=setup()
    cam.location=(0,0,0)
    cam.data.type='PERSP'
    cam.data.lens=42
    s.world=bpy.data.worlds.new('distance')
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.745,.83,.795,1)
    s.render.resolution_x=1480;s.render.resolution_y=760
    for name,f,az,el,d,offset in [('talk',9,1,0,2.5,0),('walk',4,173,33,6,.292),('walk',13,-142,34,9,-.29)]:
        pose(name,f)
        o=bpy.data.objects.new('Probe',bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get())))
        s.collection.objects.link(o)
        o.matrix_world=Matrix.Rotation(offset,4,'Z')@Matrix.Translation((0,d,0))@Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(-radians(az),4,'Z')@Matrix.Translation((0,0,-.986 if name=='talk' else -.815))
    body.hide_render=True
    s.render.filepath=os.path.abspath('tmp/distance.png')
    bpy.ops.render.render(write_still=True)
    for o in list(s.objects):
        if o.name.startswith('Probe'):bpy.data.objects.remove(o,do_unlink=True)
    body.hide_render=False

def sheet(body,pose,fast=False):
    s,cam=setup()
    cam.data.type='ORTHO';cam.data.ortho_scale=16
    W=1600;H=1110;split=683
    AA=1 if fast else 2
    s.render.resolution_x=W*AA;s.render.resolution_y=H*AA
    s.cycles.samples=5 if fast else 8
    s.render.filepath=os.path.abspath('tmp/layout.png')
    def position(x,y,d=0):
        return Matrix.Translation(((x-W/2)/100,d,(H/2-y)/100))
    def portrait(x,y,az,el,ppm,name=None,frame=1):
        pose(name,frame)
        snap=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        obj=bpy.data.objects.new(name or 'rest',snap)
        s.collection.objects.link(obj)
        rot=Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(-radians(az),4,'Z')
        a=np.array([tuple(rot@v.co) for v in snap.vertices])
        d=(a[:,0].min()+a[:,0].max())*.5
        dx=d*ppm
        dy=ppm*a[:,2].min()
        obj.matrix_world=position(x-dx,y+dy)@Matrix.Scale(ppm/100,4)@rot
        print('layout',name,x,int(ppm*(a[:,0].max()-a[:,0].min())),int(y-ppm*np.ptp(a[:,2])))
        return x-dx
    def words(name,x):
        txt=bpy.data.curves.new('Caption','FONT')
        txt.body=name.upper()
        txt.size=.288;txt.align_x='CENTER';txt.align_y='CENTER'
        txt.space_character=1.27
        o=bpy.data.objects.new(name+' label',txt)
        s.collection.objects.link(o)
        o.matrix_world=position(x,1073)@Matrix.Rotation(pi/2,4,'X')
        txt.materials.append(ink)
    ink=emission('lettering',linear(np.asarray([62,88,84])))
    paper=np.empty((H,W,3),'f')
    paper[:split]=np.linspace((255,252,245),(250,243,227),split)[:,None,:]
    paper[split:]=np.linspace((226,242,237),(218,235,224),H-split)[:,None,:]
    Y,X=np.ogrid[:H,:W]
    def shade(x,y,w,h,alpha):
        a=int(max(0,x-3*w));b=int(min(W,x+3*w));c=int(max(0,y-3*h));d=int(min(H,y+3*h))
        shade=np.exp(-((X[:,a:b]-x)/w)**2-((Y[c:d]-y)/h)**2)
        paper[c:d,a:b]-=alpha*shade[:,:,None]*np.array([114,121,120])[None,None,:]
    for i,(x,az,el,sc) in enumerate([(204,0,0,367),(590,90,0,367),(983,180,7,364),(1391,-38,4,364)]):
        center=portrait(x,645,az,el,sc)
        shade(x,646,126,14,.196)
        for j in (-1,1):
            shade(center+48*j*cos(radians(az))-13*sin(radians(az)),645-max(0,sin(radians(az))*j*6),51 if i!=1 else 61,4.2,.36)
    actions=[('walk',5,145,24,186),('wave',19,9,3,185),('fish',10,36,9,182),('pick',8,51,6,188),('sit',42,-31,3,187),('cheer',9,-16,2,182)]
    for i,(name,fr,az,el,sc) in enumerate(actions):
        x=141+263.6*i
        y=1023 if name=='cheer' else 1040
        center=portrait(x,y,az,el,sc,name,fr)
        shade(center,1040,64,8,.25)
        shade(center,1040,39,4,.105 if name=='cheer' else .30)
        words(name,x)
    paper+=np.random.default_rng(630).normal(0,.68,(H,W,1)).astype('f')
    bpy.ops.mesh.primitive_plane_add(size=2)
    plane=bpy.context.object
    plane.matrix_world=position(W/2,H/2,4.)@Matrix.Rotation(pi/2,4,'X')@Matrix.Diagonal((8,H/200,1,1))
    plane.data.materials.append(emission('paper',tex=bitmap(linear(paper),'warm stock')))
    body.hide_render=True
    bpy.ops.render.render(write_still=True)
    # Resolve supersampling in linear light.
    raw=bpy.data.images.load(s.render.filepath,check_existing=False)
    raw.colorspace_settings.name='Non-Color'
    data=np.empty(W*H*AA*AA*4,dtype='f')
    raw.pixels.foreach_get(data)
    p=linear(data.reshape(H*AA,W*AA,4)[::-1,:,:3]*255)
    p=p.reshape(H,AA,W,AA,3).mean(axis=(1,3))
    im=bitmap(p,'Bibi sheet')
    im.save_render(os.path.abspath('out/sheet.png'),scene=s)
