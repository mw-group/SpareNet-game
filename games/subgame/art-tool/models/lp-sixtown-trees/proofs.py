import math,bpy
from pathlib import Path
import numpy as np
from forms import Model,spot
from mathutils import Vector,Matrix

def visible(m):
    # Only the proof sheet clips the buried portion at the game's ground height.
    q=Model()
    for f,tex in zip(m.faces,m.uv):
        tri=np.column_stack([m.v[f],tex])
        out=[]
        for j,x in enumerate(tri):
            y=tri[j-1]
            if (y[2]<0)!=(x[2]<0):out.append(y+(x-y)*(-y[2]/(x[2]-y[2])))
            if x[2]>=0:out.append(x)
        if len(out)<3:continue
        for j in range(2,len(out)):
            a=np.array([out[0],out[j-1],out[j]])
            q.faces.append([q.put(p[:3]) for p in a]);q.uv.append(a[:,3:])
    for k in ('faces','v','uv'):setattr(q,k,np.array(getattr(q,k)))
    return q
def clear():
    sc=bpy.context.scene
    for ob in list(sc.objects):sc.collection.objects.unlink(ob)

def label(text,x,y,size,w,h,mat):
    font=bpy.data.curves.new(text,'FONT')
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.size=size
    font.offset=.29
    font.space_character=1.26
    font.body=text
    ob=bpy.data.objects.new(text,font)
    font.materials.append(mat)
    ob.location=(x-w/2,h/2-y,950)
    bpy.context.scene.collection.objects.link(ob)
def board(paper,material,place,w,h):
    img=bpy.data.images.new('Proof paper',width=w,height=h,alpha=True)
    img.colorspace_settings.name='sRGB'
    img.pixels.foreach_set(np.concatenate([(paper/255)[::-1],np.ones((h,w,1))],2).astype('f').ravel())
    q=Model()
    q.v=np.array([[-w/2,-h/2,-1250],[w/2,-h/2,-1250],[w/2,h/2,-1250],[-w/2,h/2,-1250]])
    q.faces=np.array([[0,1,2],[2,3,0]])
    q.uv=np.array([[[0,0],[1,0],[1,1]],[[1,1],[0,1],[0,0]]])
    bpy.context.scene.collection.objects.link(place(q,material(img),'Background'))
def ink():
    m=bpy.data.materials.new('Ink')
    tree=m.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    sh=tree.nodes.new('ShaderNodeEmission')
    sh.inputs[0].default_value=(.022,.072,.138,1)
    tree.links.new(sh.outputs[0],out.inputs[0])
    return m
def sheet(models,mat,place,render,material):
    clear()
    w,h=1600,1210
    font=ink()
    yy,xx=np.mgrid[:h,:w]
    bg=np.zeros((h,w,3))+[251,248,241]
    sky=yy>=813
    bg[sky]=[139,186,222]+np.clip((yy[sky,None]-812)/395,0,1)*[50,34,13]
    stripe=np.mod((xx-yy*.6),64)
    line=abs(yy-813)<5
    bg[line]=[255,255,251]
    bg[line&(stripe<17)]=[43,85,145]
    bg[line&(stripe>32)&(stripe<49)]=[218,70,53]
    def shadow(x,y,r,s,t,col=(117,79,58)):
        a=slice(max(0,int(y-3*s)),min(h,int(y+3*s)))
        b=slice(max(0,int(x-3*r)),min(w,int(x+3*r)))
        d=spot((xx[a,b]-x)/r,(yy[a,b]-y)/s)*t
        bg[a,b]+=(np.array(col)-bg[a,b])*d[...,None]
    for k,(name,mesh) in enumerate(models.items()):
        cloud=name=='cloud'
        m=mesh if cloud else visible(mesh)
        ob=place(m,mat,name)
        cx=800 if cloud else 276+(k%3)*524
        row=k//3
        ly=1163 if cloud else 368+row*392
        label(name,cx,ly,30,w,h,font)
        for sign in [-1,1]:
            if cloud:
                angle,tilt,x,y,scale=(7,6,422,987,206) if sign<0 else (202,20,1180,987,212)
            else:
                angle,tilt=([(8,7),(4,7),(-5,7),(13,7),(8,8),(2,9)][k] if sign<0 else
                       [(213,33),(216,33),(215,31),(217,32),(196,20),(150,31)][k])
                scale=[303,322,298,307,303,226][k]
                x=cx+sign*118
                y=317+row*392
            R=Matrix.Rotation(math.radians(tilt-90),4,'X')@Matrix.Rotation(math.radians(-angle),4,'Z')
            q=m.v@np.asarray(R)[:3,:3].T
            x-=scale*(q[:,0].min()+q[:,0].max())*.5
            if cloud:y+=scale*(q[:,1].min()+q[:,1].max())*.5
            if k==5:y-=56 if sign>0 else 13
            if k==3:y-=21 if sign>0 else 0
            if k==4:y-=9 if sign>0 else 4
            if k==2 and sign>0:y-=5
            if not cloud:
                s=scale*.3
                fat=sign>0
                if k==5:
                    shadow(x,y+7,108,38 if fat else 12,.39)
                else:
                    shadow(x,y-4,s*.91,19 if fat else 10,.25)
                    shadow(x,y,s*.54,16 if fat else 5,.45)
                    if k==4:
                        for t in [[-.21,-.165,0],[.217,.195,0]]:
                            a,b,_=R@Vector(t)
                            shadow(x+a*scale,y-b*scale,24,6,.32)
            obj=ob.copy()
            bpy.context.scene.collection.objects.link(obj)
            obj.matrix_world=Matrix.Translation((x-w/2,h/2-y,0))@Matrix.Scale(scale,4)@R
    board(bg,material,place,w,h)
    render('out/sheet.png',w,h,samples=32)
def distance(models,mat,place):
    clear()
    # Real perspective proof with a 40-degree vertical field of view. Stage all
    # six ground props in a row on a plane exactly 10 m from the camera.
    sc=bpy.context.scene
    cam=bpy.data.cameras.new('10 m')
    cam.sensor_fit='VERTICAL'
    cam.lens=cam.sensor_height/(2*math.tan(math.radians(20)))
    ob=bpy.data.objects.new('10 m',cam)
    sc.collection.objects.link(ob)
    sc.camera=ob
    tilt=math.radians(55)
    ob.rotation_euler[0]=tilt
    ob.location=(0,-10*math.sin(tilt),10*math.cos(tilt))
    for k,(name,m) in enumerate(models.items()):
        obj=place(m if k==6 else visible(m),mat,name)
        sc.collection.objects.link(obj)
        obj.rotation_euler[2]=math.radians(-28)
        obj.location=((k-2.5)*1.32,0,0) if k<6 else (0,1.2,1.66)
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.52,.72,.75,1)
    sc.render.resolution_x=1200;sc.render.resolution_y=900
    sc.render.use_border=True
    sc.render.use_crop_to_border=True
    sc.render.border_min_x=.06;sc.render.border_max_x=.94
    sc.render.border_min_y=.45;sc.render.border_max_y=.9
    sc.render.filepath=str(Path('tmp/distance.png').resolve())
    sc.cycles.samples=12
    bpy.ops.render.render(write_still=True)
