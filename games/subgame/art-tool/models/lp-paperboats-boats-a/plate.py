"""Set up unlit orthographic plates from the shipping files."""
import bpy, numpy as np, math
from mathutils import Matrix

def swatch(rgb):
    return tuple(((v/255+.055)/1.055)**2.4 for v in rgb)+(1,)

def flat(col=None,image=None):
    mat=bpy.data.materials.new('Ink')
    nt=mat.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission')
    if image:
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image
        nt.links.new(tex.outputs[0],em.inputs[0])
    else: em.inputs[0].default_value=swatch(col)
    nt.links.new(em.outputs[0],out.inputs[0])
    return mat

def piece(points,mat,depth=1000,tc=False):
    m=bpy.data.meshes.new('Panel')
    m.from_pydata([(x,depth,-y) for x,y in points],[],[list(reversed(range(len(points))))])
    if tc:
        uv=m.uv_layers.new()
        uv.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],dtype='f'))
    q=bpy.data.objects.new('Panel',m);bpy.context.scene.collection.objects.link(q)
    q.data.materials.append(mat)

def lettering(x,y,name,size,ink,align='CENTER',track=1.1):
    f=bpy.data.curves.new('Type','FONT')
    f.body=name; f.size=size;f.space_character=track;f.align_x=align;f.align_y='CENTER'
    ob=bpy.data.objects.new('Type',f);bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler.x=math.pi/2;ob.location=(x,-120,-y)
    ob.data.materials.append(ink)
    return ob

def read(glb):
    bpy.ops.import_scene.gltf(filepath=str(glb))
    ob=bpy.context.selected_objects[0]
    tex=next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    ob.data.materials[0]=flat(image=tex)
    return ob

def put(ob,angle,el,scale,x,y,copy=False):
    it=ob.copy() if copy else ob
    if copy:bpy.context.scene.collection.objects.link(it)
    R=Matrix.Rotation(math.radians(el),4,'X') @ Matrix.Rotation(math.radians(angle),4,'Z') @ Matrix.Scale(scale,4)
    p=np.array([tuple(R@v.co) for v in it.data.vertices])
    l,r=p[:,0].min(),p[:,0].max()
    b,t=p[:,2].min(),p[:,2].max()
    mx=x-(l+r)/2
    it.matrix_world=Matrix.Translation((mx,0,-y-b))@R
    print('plate bounds',np.round([mx+l,mx+r,y-t+b,y]))
    return mx,y+b

def camera(w,h,dest,samples=16):
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.filter_size=1.4
    cam=bpy.data.cameras.new('Contact')
    ob=bpy.data.objects.new('Contact',cam);bpy.context.scene.collection.objects.link(ob)
    cam.type='ORTHO';cam.ortho_scale=max(w,h);cam.clip_end=6000
    ob.rotation_euler.x=math.pi/2;ob.location=(w/2,-2000,-h/2)
    sc.camera=ob;sc.render.filepath=str(dest)
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    bpy.ops.render.render(write_still=True)

def backdrop(w,h,shadows,pond=False):
    # Ink on pale warm stock with a light pool of colour under each keel
    yy,xx=np.mgrid[0:h,0:w].astype('f');yy=h-yy
    k=(yy/h)**1.4
    base=np.array([250,246,236],dtype='f')
    end=np.array([229,241,237],dtype='f')
    if pond:
        base=np.array([187,226,221],dtype='f')
        end=np.array([133,191,192],dtype='f')
    rgb=base+(end-base)*k[:,:,None]
    for x,y,width,depth,angle in shadows:
        r=(((xx-x)*math.cos(angle)-(yy-y)*math.sin(angle))/width)**2+(((xx-x)*math.sin(angle)+(yy-y)*math.cos(angle))/depth)**2
        shade=np.exp(-r)*.14+np.exp(-r*3.5)*.086
        rgb+=(np.array([62,71,99],'f')-rgb)*shade[:,:,None]
    rgba=np.ones((h,w,4),dtype='f')
    rgba[:,:,:3]=((rgb/255+.055)/1.055)**2.4
    im=bpy.data.images.new('Backing',w,h,float_buffer=True)
    im.pixels.foreach_set(rgba.ravel())
    piece([(-2,-2),(w+2,-2),(w+2,h+2),(-2,h+2)],flat(image=im),1400,True)

def contact(root,names):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ink=flat((39,53,81));teal=flat((65,106,110));rule=flat((199,211,202))
    piece([(44,48),(115,48),(100,65),(60,65)],flat((211,63,39)))
    piece([(56,48),(82,26),(91,48)],flat((255,178,67)))
    piece([(76,48),(82,26),(94,48)],flat((239,105,42)))
    lettering(136,46,'PAPERBOATS',30,ink,'LEFT',1.23)
    lettering(1551,46,'GARDEN POND    /    RACING FLEET',22,teal,'RIGHT',1.17)
    for y in (87,496,905):
        piece([(45,y),(1555,y),(1555,y+1.35),(45,y+1.35)],rule)
    piece([(799,116),(801,116),(801,1284),(799,1284)],rule)
    shadows=[]
    for i,n in enumerate(names):
        col,row=i//3,i%3
        x=col*778; y=row*409+430
        ob=read(root/'out'/(n+'.glb'))
        a,b=put(ob,-80,5,157,x+263,y)
        shadows.append((a,b+6,128,10,.015))
        c,d=put(ob,142,26,154,x+640,y,True)
        shadows.append((c-3,d+5,87,20,.49))
        lettering(x+411,y+35,n,25.5,ink,'CENTER',1.08)
    backdrop(1600,1314,shadows)
    camera(1600,1314,root/'out/sheet.png',28)

def distance(root,names):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Rear, 30 degrees up. Use the projected angular size of a 60 degree
    # horizontal field of view on a 960 pixel display to compare legibility.
    ink=flat((47,77,86)); shadows=[]
    for j,metres in enumerate([4,10,20]):
        scale=960/(2*metres*math.tan(math.pi/6))
        x=[191,539,784][j]
        lettering(x,34,str(metres)+' m',24,ink)
        for i in range(3):
            ob=read(root/'out'/(names[(3 if j==1 else 0)+i]+'.glb'))
            a,b=put(ob,176,30,scale,x,508+i*482)
            shadows.append((a,b+.28*scale,.51*scale,.18*scale,0))
    backdrop(960,1500,shadows,True)
    camera(960,1500,root/'tmp/distance.png',10)
