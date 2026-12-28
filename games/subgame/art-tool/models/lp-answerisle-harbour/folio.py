"""Unlit contact prints and type for the delivery sheet. All models are read back
from the GLBs, and shading is exclusively base color sent to emission."""
import bpy, numpy as np
from math import *
from mathutils import Vector,Matrix
def ink(color):
    m=bpy.data.materials.new('type')
    m.use_nodes=True
    nt=m.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*color,1)
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return m,em
def folio(clean,setup,place,unpack,samples=16):
    clean()
    w,h=1600,2460
    setup(w,h,'out/sheet.png',h/100,samples)
    scene=bpy.context.scene
    scene.render.film_transparent=False
    scene.render.image_settings.color_mode='RGB'
    # Soft warm paper fading to the sea glass green on the reference sheet.
    Y,X=np.mgrid[0:h,0:w].astype('f')
    Y=h-1-Y
    paper=np.zeros((h,w,3),'f')
    u=np.clip((Y-1090)/890,0,1)
    u=u*u*(3-2*u)
    for c,(a,b) in enumerate(zip([255,249,235],[227,243,238])):
        paper[:,:,c]=a+(b-a)*u-3*((X-800)/800)**2+1.6*np.cos(Y/73)*np.cos(X/342)
    paper+=np.random.default_rng(570).normal(0,1.22,(h,w,1))
    def world(x,y,z=0):return ((x-w*.5)/100,(h*.5-y)/100,z)
    def add(name,x,y,W,H,views,centers=None):
        group=unpack('out',name)
        for k,(a,e,mw,mh) in enumerate(views):
            cx=x+W*((k+.5)/len(views)) if not centers else centers[k]
            cy=y+H*.48-13
            s=place(group,a,e,*world(cx,cy)[:2],mw/100,mh/100)
            mat=Matrix.Rotation(radians(e)-pi/2,4,'X')@Matrix.Rotation(-radians(a),4,'Z')
            pts=np.array([mat@o.matrix_world@v.co for o in group for v in o.data.vertices])*s*100
            sz=np.ptp(pts,axis=0)
            # A ground shadow only on the paper underneath each silhouette
            tx=(X-cx)/(sz[0]*.396)
            ty=(Y-(cy+.49*sz[1]))/12
            f=np.exp(-tx**2-ty**2)
            shade=(f*.12+np.exp(-.78*tx**2-.14*ty**2)*.082)
            if name.startswith('pier') or name=='bridge':shade*=.55
            paper[:]-=shade[:,:,None]*np.array([172,139,103])
        for o in group:bpy.data.objects.remove(o,do_unlink=True)
        # caption and brass stops
        font=bpy.data.curves.new(name,'FONT')
        font.body=name
        font.size=.324
        font.align_x='CENTER';font.align_y='CENTER'
        font.space_character=1.17
        ob=bpy.data.objects.new(name,font)
        scene.collection.objects.link(ob)
        ob.location=world(x+W/2,y+H-27,8)
        mat,_=ink((.035,.114,.122))
        ob.data.materials.append(mat)
        bpy.context.view_layer.update()
        ext=ob.dimensions.x*50+18
        v=abs(X-(x+W/2))-ext
        d=abs(Y-(y+H-27))
        paper[(v>=1)&(v<79)&(d<1.1)]=[177,192,167]
        paper[abs(v)+d<5]=[211,142,52]
    add('ferry',0,0,1600,538,[(53,25,746,442),(-124,32,746,440)])
    add('bibiboat',0,538,1600,417,[(-44,21,675,332),(113,31,670,326)])
    add('rowboat',28,955,1040,351,[(48,36,470,257),(-130,41,470,255)])
    add('buoy',1064,955,498,351,[(63,17,194,244),(-139,38,194,244)])
    add('pier0',0,1306,1600,379,[(81,23,723,284),(-76,45,733,286)])
    add('pier1',0,1685,1600,405,[(78,28,724,311),(-77,48,733,311)])
    add('bridge',0,2090,1600,370,[(13,27,725,278),(165,42,735,276)])
    bg=bpy.data.images.new('Paper',w,h,alpha=False,is_data=True,float_buffer=True)
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:3]=((np.clip(paper/255,0,1)+.055)/1.055)**2.4
    bg.pixels.foreach_set(rgba.ravel())
    bg.update()
    mat,em=ink((1,1,1))
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bg;tex.extension='EXTEND'
    mat.node_tree.links.new(tex.outputs[0],em.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-22))
    o=bpy.context.object;o.scale=(w/200+.016,h/200+.016,1);o.data.materials.append(mat)
    bpy.ops.render.render(write_still=True)
def distant(clean,setup,place,unpack,names):
    clean()
    setup(1600,860,'tmp/distance.png',19.2,8)
    for i,(name,(x,y,a)) in enumerate(zip(names,[(-6.6,2.65,42),(-.86,2.65,-42),(3.02,2.68,29),(6.85,2.68,61),(-6.6,-2.49,68),(-.12,-2.49,-64),(6.58,-2.49,27)])):
        group=unpack('out',name)
        place(group,a,42,x,y,5.9,4.41,.89 if i in (1,2,3) else None)
        for o in group:bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.render.render(write_still=True)
