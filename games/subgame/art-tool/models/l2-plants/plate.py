"""Typeset the two-view specimen plate in the Blender scene."""
import bpy, bmesh, numpy as np
from mathutils import Matrix,Vector

def sheet(plants,mat,mesh,place,rotation,render,emission,rgb,background):
    W,H=1600,1504
    parchment=(249,244,230)
    background(parchment)
    ink=emission(rgb((39,64,77)))
    copper=emission(rgb((162,79,44)))
    small=emission(rgb((72,99,102)))
    straw=emission(rgb((197,177,140)))
    def text(x,y,string,size,colour=ink,align='LEFT',tracking=1.,weight=0):
        data=bpy.data.curves.new('Type','FONT')
        data.body=string
        data.align_x=align
        data.align_y='CENTER'
        data.size=size
        data.space_character=tracking
        data.offset=weight
        data.materials.append(colour)
        ob=bpy.data.objects.new('caption',data)
        bpy.context.scene.collection.objects.link(ob)
        ob.location=(x,H-y,1500)
    def rect(x,y,r,b,paint,depth=1250):
        data=bpy.data.meshes.new('rule')
        data.from_pydata([(x,H-y,depth),(x,H-b,depth),(r,H-b,depth),(r,H-y,depth)],[],[(0,1,2,3)])
        data.materials.append(paint)
        ob=bpy.data.objects.new('rule',data)
        bpy.context.scene.collection.objects.link(ob)
    def rule(y,x1=52,x2=1548):
        rect(x1,y,x2,y+1.65,straw)
        rect(x1,y-1.2,x1+58,y+3,copper,1252)
    def label(num,x,y,right,k):
        rule(y,x,right)
        text(x,y+36,'%02d'%num,26,copper,weight=.21)
        text(x+59,y+36,plants[k].name,35,ink,weight=.32)
        text(right,y+37,str(len(plants[k].f))+' TRI',20,small,'RIGHT',1.13)
    text(50,60,'Slatemoor',77,weight=.9)
    text(461,66,'MOORLAND PLANTS',24,small,tracking=1.27,weight=.24)
    text(1549,66,'UNLIT     /     SHARED 512 PX ATLAS',21,ink,'RIGHT',1.18,weight=.25)
    label(1,52,117,1066,0)
    label(2,1124,117,1548,5)
    label(3,52,790,770,1)
    label(4,829,790,1548,4)
    label(5,52,1155,770,2)
    label(6,829,1155,1548,3)
    # Ground only exists on this proof. A contact wash fades into the paper.
    def wash(w):
        y,x=np.mgrid[-1:1:256j,-1:1:256j]
        r=x*x+y*y
        shadow=(.37*np.exp(-r*5)+.54*np.exp(-r*r*w))*np.clip((1-r)/.36,0,1)
        a=np.ones((256,256,4),'f')
        c=np.array(parchment)[None,None,:]-shadow[:,:,None]*[111,113,102]
        a[:,:,:3]=((c/255+.055)/1.055)**2.4
        im=bpy.data.images.new('Contact',256,256,alpha=False,float_buffer=True)
        im.pixels.foreach_set(a.ravel())
        return emission(im=im)
    tree_wash=wash(127);bush_wash=wash(8);grass_wash=wash(35)
    def specimen(i,x,y,s,a,e):
        plant=plants[i]
        pts=plant.v@np.array(rotation(a,e))[:3,:3].T
        x-=s*(pts[:,0].max()+pts[:,0].min())/2
        data=mesh(plant,mat)
        # Crop the proof copy at grade, leaving the export untouched.
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                               plane_co=(0,0,-.00025),plane_no=(0,0,1),
                               dist=.00001,clear_inner=True)
        bm.to_mesh(data)
        bm.free()
        place(data,plant.name,x,H-y,s,a,e)
        w,h,pig=[(.91,1.79,tree_wash),(1.103,1.157,bush_wash),(.688,.76,bush_wash),(.408,.411,bush_wash),(.412,.42,grass_wash),(.91,1.79,tree_wash)][i]
        data=bpy.data.meshes.new('ground')
        data.from_pydata([(-w,-h,0),(w,-h,0),(w,h,0),(-w,h,0)],[],[(0,1,2,3)])
        data.uv_layers.new(name='Wash').data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],dtype='f'))
        data.materials.append(pig)
        if i==4:x-=s*.062*np.cos(np.deg2rad(a))
        place(data,'ground',x,H-y,s,0,e)
    specimen(0,284,738,111,-9,6)
    specimen(0,823,738,111,156,9)
    specimen(5,1334,460,52,-9,6)
    specimen(5,1334,747,52,156,9)
    specimen(1,221,1084,154,-16,12)
    specimen(1,588,1080,154,149,19)
    specimen(4,1005,1105,282,-5,5)
    specimen(4,1363,1105,282,156,7)
    specimen(2,219,1437,246,12,11)
    specimen(2,597,1430,242,-149,17)
    specimen(3,1004,1430,394,-22,13)
    specimen(3,1372,1432,392,156,18)
    render('out/sheet.png',W,H,24)
