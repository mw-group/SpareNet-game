"""Render the imported GLB in emission. All typography, board graphics and
contact shadows are presentation-only and live in the review scene."""
import bpy
from mathutils import Vector,Matrix
import numpy as np
from math import pi,sin,cos
from pathlib import Path
import paint
def ink(col):
    mat=bpy.data.materials.new('Lettering')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear()
    em=nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*[(c/255/1.055+.055/1.055)**2.4 for c in col],1)
    mat.node_tree.links.new(em.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return mat
def point(x,y,z=-2):
    return ((x-800)/250,z,(512-y)/250)
def type_on_board(txt,x,y,size,col,space=1.22,bold=0,slant=0):
    f=bpy.data.curves.new('type','FONT')
    f.body=txt;f.align_x='CENTER';f.align_y='CENTER'
    f.space_character=space
    f.size=size/250;f.shear=slant
    f.offset=bold/250
    ob=bpy.data.objects.new('Label',f)
    bpy.context.collection.objects.link(ob)
    ob.rotation_euler=(pi/2,0,0)
    ob.location=point(x,y)
    ob.data.materials.append(col)
def board(sc,shadows):
    a=np.arange(1600,dtype='f')[None,:]+.5
    h=np.arange(1024,dtype='f')[:,None]+.5
    p=paint.mix([245,241,232],[255,252,244],paint.g(h-305,182))
    p=paint.mix(p,[234,226,211],paint.g(h-554,72))
    pl=paint.mix([58,43,78],[29,23,44],paint.step(647,999,h))
    p=paint.mix(p,pl,paint.step(648,649,h))+np.zeros_like(a)[...,None]
    p[644:650]=[73,39,115]
    p[644:650,:221]=[255,184,30]
    p[644:650,221:238]=[247,97,52]
    p[67:69,391:918]=[188,177,163]
    p[67:69,386:389]=[188,177,163]
    for x,y,w,s in shadows:
        shape=paint.g((a-x)/w,1)
        k=paint.g(h-y,18*s)*shape*.137+paint.g(h-y+2,6*s)*paint.g((a-x)/w,.81)*.25
        p*=1.-(k*(1.75 if y>650 else 1.))[...,None]
    # The painted driver crest is repeated in the title.
    x=a[:,:135]-93
    y=h[:128,:]-68
    radius=np.hypot(x,y)
    sub=p[:128,:135]
    for i in range(3):
        d=paint.capsule(x,y,-55+9*i,-9+i*9,-19,-9+i*9,2.7)
        sub=paint.mix(sub,[114,55,164],paint.inside(d,.6))
    sub=paint.mix(sub,[43,29,66],paint.inside(radius-33,.5))
    sub=paint.mix(sub,[255,181,25],paint.inside(radius-27,.6))
    sub=paint.mix(sub,[43,29,66],paint.inside(paint.star(x,-y-1,21),.65))
    p[:128,:135]=sub
    paint.save_img(sc,'tmp/board.png',p[::-1],False)
def sheet(sc,ob,pose,arrange,emiss,render):
    dark=ink((41,28,63));grey=ink((64,59,78));white=ink((253,245,230));gold=ink((255,193,60))
    type_on_board('MOKU',246,68,66,dark,1.095,3.25,.24)
    type_on_board('3,498  TRIANGLES       /       1024  ×  1024  RGB       /       UNLIT',1234,69,16.3,grey,1.14,.16)
    shadows=[]
    def show(x,bottom,w,maxheight,angle,tilt,scale):
        obj=arrange(ob,angle,tilt,0,0,mid=0)
        M=obj.matrix_world.copy()
        vs=np.array([tuple(M@v.co) for v in obj.data.vertices])
        left,base=vs[:,[0,2]].min(0);right,top=vs[:,[0,2]].max(0)
        s=min(w/(right-left),maxheight/(top-base),scale)
        obj.matrix_world=Matrix.Translation(((x-800-(left+right)*.5*s)/250,0,(512-bottom-base*s)/250))@Matrix.Diagonal((s/250,s/250,s/250,1))@M
        shadows.append((x,bottom-1,.47*(right-left)*s,s/250))
    for label,x,w,ang,tilt,scale in [('FRONT',168,289,0,2.5,282),('SIDE',550,453,-90,2.3,242),('BACK',945,292,180,4,282),('THREE QUARTERS',1325,491,-34,13,250)]:
        show(x,550,w,409,ang,tilt,scale)
        type_on_board(label,x,600,16.2,grey,1.37,.13)
    moments=[('idle',20,165,17),('lean',2,26,8),('air',5,-49,9),('hit',15,15,10),('lean',30,-143,16),('cheer',7,-16,10)]
    for i,(a,f,ang,tilt) in enumerate(moments):
        x=(i+.5)*1600/6
        pose(a,f)
        show(x,888,234,202,ang,tilt,133)
        type_on_board(a.upper(),x,937,20.5,white,1.22,.21)
        type_on_board(f'{f/24:.2f}  s',x,967,15,gold,1.1,.05)
    board(sc,shadows)
    mesh=bpy.data.meshes.new('board')
    mesh.from_pydata([point(x,y,3) for x,y in [(0,1024),(1600,1024),(1600,0),(0,0)]],[],[(0,1,2,3)])
    mesh.uv_layers.new().uv.foreach_set('vector',[0.,0.,1.,0.,1.,1.,0.,1.])
    mat=bpy.data.materials.new('paper')
    emiss(mat,bpy.data.images.load(str(Path('tmp/board.png').absolute())))
    mesh.materials.append(mat)
    paper=bpy.data.objects.new('paper',mesh)
    bpy.context.collection.objects.link(paper)
    ob.hide_render=True
    render(sc,1600,1024,6.4,'out/sheet.png',24)
