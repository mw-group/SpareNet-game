import bpy
from mathutils import Matrix,Vector
from math import *
import numpy as np
from pathlib import Path
scene=bpy.context.scene
render=scene.render
render.engine='BLENDER_WORKBENCH'
render.film_transparent=True
render.image_settings.color_mode='RGBA'
shade=scene.display.shading
shade.light='FLAT';shade.color_type='TEXTURE'
shade.show_object_outline=False
shade.show_specular_highlight=False
shade.show_shadows=False
shade.show_cavity=False
scene.display.render_aa='8'
render.resolution_percentage=100
cam=bpy.data.cameras.new('proof')
cam.type='ORTHO';cam.clip_end=10000
scene.camera=bpy.data.objects.new('proof',cam)
scene.collection.objects.link(scene.camera)
def board(w,h):
    for obj in list(scene.objects):
        if obj.type!='CAMERA':bpy.data.objects.remove(obj,do_unlink=True)
    render.resolution_x=w;render.resolution_y=h
    cam.ortho_scale=max(w,h)
    scene.camera.location=(w/2,-4000,h/2)
    scene.camera.rotation_euler=(pi/2,0,0)
def place(m,x,y,w,h,az,el,s=None):
    rot=Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
    # clip to grade for the proof, preserving the subterranean skirt in the asset
    pts=np.array(m.P)
    clipped=pts[:,2].min()<0
    if clipped:
        if not hasattr(m,'visible'):
            import bmesh
            m.visible=m.mesh.copy()
            bm=bmesh.new();bm.from_mesh(m.visible)
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True,dist=.00001)
            bm.to_mesh(m.visible);bm.free()
        me=m.visible
    else: me=m.mesh
    pp=np.array([rot@v.co for v in me.vertices])
    lo=pp.min(0);hi=pp.max(0)
    if s is None:s=min(w/(hi[0]-lo[0]),h/(hi[2]-lo[2]))
    obj=bpy.data.objects.new('sample',me)
    scene.collection.objects.link(obj)
    obj.matrix_world=Matrix.Translation((x-s*(lo[0]+hi[0])/2,0,render.resolution_y-y-s*(lo[2]+hi[2])/2))@rot@Matrix.Scale(float(s),4)
def draw(name):
    render.filepath=str(Path.cwd()/name)
    bpy.ops.render.render(write_still=True)
def inspect(items):
    board(1800,len(items)*288)
    for j,m in enumerate(items):
        for i,(az,el) in enumerate([(0,6),(90,7),(180,6),(270,6),(33,25),(202,40)]):
            place(m,150+300*i,j*288+144,280,263,az,el)
    draw('tmp/inspect.png')
def pairs(items):
    board(1540,1200)
    for j,(a,b) in enumerate([(0,9),(1,10),(3,11),(5,12)]):
        for i,k in enumerate([a,b]):
            for d,az in enumerate([7,147]):
                place(items[k],160+(2*d+i)*315,150+300*j,294,266,az,13)
            for d,az in enumerate([0,36,111,180]):
                place(items[k],1330+i*130,48+300*j+69*d,120,65,az,3,s=10)
    draw('tmp/pairs.png')
def lettering(x,y,text,size,colour,spacing=1,align='LEFT'):
    crv=bpy.data.curves.new('type',type='FONT')
    crv.body=text
    crv.align_x=align;crv.align_y='CENTER'
    crv.size=size;crv.space_character=spacing
    crv.resolution_u=8
    obj=bpy.data.objects.new('label',crv)
    obj.location=(x,-1800,render.resolution_y-y);obj.rotation_euler.x=pi/2
    scene.collection.objects.link(obj)
    mt=bpy.data.materials.new('ink')
    mt.diffuse_color=tuple(((np.array(colour)/255+.055)/1.055)**2.4)+(1,)
    crv.materials.append(mt)
def proof(items,savepixels):
    # Index, top margin, height, left and right views, distance counterpart
    rows=[(1,128,401,(-11,13),(206,23),10),(0,529,355,(20,11),(211,23),9),
          (3,884,350,(15,13),(205,23),11),(5,1234,393,(23,11),(209,19),12)]
    W,H=1600,2688
    board(W,H)
    paper=np.zeros((H,W,3),np.float32);paper[:]=[254,247,231]
    ink=(40,70,83);red=(166,74,44);line=(207,183,146)
    def rule(y):
        paper[y:y+2,48:-48]=line
        paper[y:y+3,48:115]=red
    def split(x,y,h):paper[y+21:y+h-21,x:x+2]=line
    def label(k,x,y,far=False):
        m=items[k]
        lettering(x,y,m.name,31 if not far else 27,ink)
        lettering(x+225 if not far else x+268,y-1,str(len(m.F))+' TRI',17,red,1.14)
    def shadow(cx,cy,sx,sy,strength):
        x0=max(0,int(cx-sx*2.5));x1=min(W,int(cx+sx*2.5))
        y0=max(0,int(cy-sy*3));y1=min(H,int(cy+sy*3))
        yy,xx=np.mgrid[y0:y1,x0:x1]
        a=strength*np.exp(-((xx-cx)/sx)**2-((yy-cy)/sy)**2)
        rect=paper[y0:y1,x0:x1]
        rect+=(np.array([107,63,47])-rect)*a[...,None]
    def model(k,x,y,w,h,angle):
        az,el=angle
        place(items[k],x,y,w,h,az,el)
        ob=scene.objects[-1]
        sc=ob.matrix_world
        p=np.array([sc@v.co for v in ob.data.vertices])
        base=p[:,2].min()
        mask=p[:,2]<base+.086*np.ptp(p[:,2])
        center=p[mask,0].mean()
        width=np.ptp(p[:,0])
        if k in [3,4,5,11,12]:
            # narrow contact follows the actual direction of the wall at grade
            shape=np.array(sc)[:3,:]
            L=np.ptp(np.array(items[k].P)[:,0])*.5
            for i in np.linspace(-L,L,40):
                pt=shape@np.array([i,0,0,1])
                shadow(pt[0],H-pt[2]+1,width*.105,max(5,width*.026+sc[2][1]*.55),.074)
        elif k==7:
            for indices in [slice(0,20),slice(20,34),slice(34,None)]:
                q=p[indices]
                shadow(q[:,0].mean(),H-q[:,2].min()-4,np.ptp(q[:,0])*.45,9,.22)
        elif k==8:
            for q in [p[:10],p[10:25]]:
                shadow(q[:,0].mean(),H-q[:,2].min()-2,np.ptp(q[:,0])*.45,9,.22)
        else:
            sy=width*(.045 if k in (3,4,11) else .079)
            shadow(x,H-base-.36*sy,width*.45,sy,.194)
            shadow(.4*center+.6*x,H-base-.13*sy,width*.34,sy*.43,.18)
    lettering(48,54,'The Drowned Coast',61,ink)
    lettering(51,99,'LAND  03      /      SANDSTONE   &   SHORE FINDS',19,red,1.19)
    lettering(1550,58,'UNLIT     /     512 PX PREVIEW',21,ink,1.14,'RIGHT')
    lettering(1550,91,'ONE SHARED 1024 PX ATLAS',18,ink,1.12,'RIGHT')
    for k,y,h,a,b,far in rows:
        rule(y);split(1010,y,h)
        label(k,53,y+33);label(far,1044,y+33,True)
        for i,ang in enumerate([a,b]):
            model(k,280+465*i,y+h/2+18,436,h-81,ang)
            model(far,1156+261*i,y+h/2+17,194,187,ang)
    panels=[(2,48,1627,736,323,(-7,17),(156,29)),(4,822,1627,730,323,(16,12),(204,21)),(6,48,1950,736,377,(-12,10),(237,28)),(7,822,1950,730,377,(12,31),(176,42)),(8,48,2327,1504,348,(-11,15),(194,32))]
    for k,x,y,w,h,a,b in panels:
        if x==48:
            rule(y)
            if k!=8:split(803,y,h)
        label(k,x+4,y+36)
        for i,ang in enumerate([a,b]):
            model(k,x+w*(.25+.5*i),y+h/2+21,w*.445,h-93,ang)
    draw('tmp/art.png')
    img=bpy.data.images.load(str(Path.cwd()/'tmp/art.png'))
    pix=np.empty((H,W,4),np.float32)
    img.pixels.foreach_get(pix.ravel())
    pix=pix[::-1]
    paper+=(pix[:,:,:3]*255-paper)*pix[:,:,3:]
    savepixels('out/sheet.png',paper)
