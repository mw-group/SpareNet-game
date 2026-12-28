"""Unlit production proof. No scene elements from here are exported to glTF."""
import numpy as np
import bpy, math
from pathlib import Path
from make import ROOT,glb,names,clear,add,viewpts,renderset,emission

def lin(h):
    return ((np.array(bytes_to_rgb(h))/255+.055)/1.055)**2.4
def bytes_to_rgb(h):return list(bytes.fromhex(h))
def coord(x,y,z=4):return ((x-W*.5)*.01,(H*.5-y)*.01,z)
def poly(pts,color,z=4):
    add('layout',[coord(x,y,z) for x,y in pts],[list(range(len(pts)))],emission(lin(color)))
def line(x,y,w,h,color='c4d1df'):
    poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],color)
def text(s,x,y,size,col='213b6a',align='CENTER',spacing=1.18,shear=0):
    font=bpy.data.curves.new('type','FONT')
    font.body=s;font.size=size/100;font.align_x=align;font.align_y='CENTER'
    font.space_character=spacing;font.shear=shear;font.resolution_u=8
    obj=bpy.data.objects.new('caption',font);bpy.context.scene.collection.objects.link(obj)
    obj.location=coord(x,y,5);font.materials.append(emission(lin(col)))

def trimmed(name,cut):
    d=glb(f'out/{name}.glb')[0]
    pt=d['v'];uv=d['TEXCOORD_0']*[1,-1]+[0,1]
    P=[];T=[];Q=[]
    for tri in d['tri']:
        row=[]
        for i,j in zip(tri,np.roll(tri,-1)):
            a,b=pt[i],pt[j]
            if a[2]>=cut:row.append((a,uv[i]))
            if (a[2]>cut and b[2]<cut) or (a[2]<cut and b[2]>cut):
                t=(cut-a[2])/(b[2]-a[2])
                row.append((a+t*(b-a),uv[i]+t*(uv[j]-uv[i])))
        if len(row)<3:continue
        k=len(P)
        P.extend([p for p,u in row])
        for i in range(1,len(row)-1):
            T.append([k,k+i,k+i+1]);Q.extend([row[j][1] for j in (0,i,i+1)])
    return np.array(P),T,Q

def plate(name,a,cut=0):
    pts,t,uv=trimmed(name,cut)
    p=viewpts(pts,*a)
    center=(p.min(0)+p.max(0))*.5
    height=np.ptp(p[:,1]);width=np.ptp(p[:,0])
    return (p-center,t,uv,center,width,height)
def draw(item,x,y,scale,contact=True):
    v,f,uv,center,w,h=item
    offset=np.array(coord(x,y,0))
    add('study',v*.01*scale+offset,f,surface,uv=uv)
    if contact:
        cx=x-center[0]*scale;cy=y+min(center[1],h*.46)*scale
        spots.append((cx,cy,scale*w*.664,max(8,scale*w*.126)))
def background():
    # Soft contact marks placed separately on the paper
    cols=np.arange(0,W+4,4);rows=np.arange(0,H+4,4)
    x,y=np.meshgrid(cols,rows)
    col=lin('fdfefe')*(1-y[:,:,None]/H)+lin('d4e1f1')*y[:,:,None]/H
    for a,b,r,s in spots:
        (x1,y1),(x2,y2)=np.maximum([[a-r*1.4,b-s*2],[a+r*1.4,b+s*2]],0).astype(int)//4
        sub=np.s_[y1:y2+1,x1:x2+1]
        xx=((x[sub]-a)/r)**2;yy=((y[sub]-b)/s)**2
        m=.128*np.exp(-(1.51*xx+1.32*yy))+.245*np.exp(-(3*xx+6*yy))
        col[sub]*=(1-m[:,:,None]*[1.25,1.06,.84])
    vs=np.stack([(x-W*.5)*.01,(H*.5-y)*.01,np.full_like(x,-6)],-1)
    n=len(cols);i=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    faces=np.stack([i,i+1,i+n+1,i+n],-1)
    add('paper',vs.reshape(-1,3),faces,emission('tint'),col=col.reshape(-1,3))

def init(w,h,s):
    global W,H,surface,spots
    W,H=w,h;spots=[]
    clear();sc=renderset(w,h,s=s)
    sc.camera.data.ortho_scale=max(w,h)*.01
    sc.render.filter_size=1.32
    sc.render.dither_intensity=.4
    im=bpy.data.images.load(str(ROOT/'tmp/atlas.jpg'))
    surface=emission(im)
    return sc
def finish(sc,path):
    background()
    sc.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
def sheet():
    sc=init(1600,1344,48)
    for j in range(3):
        x=37+18*j
        poly([(x,58),(x+12,58),(x+23,25),(x+11,25)],['ffbe0a','175af1','175af1'][j])
    text('WINDBEND',107,42,46,'14274d','LEFT',1.06,.20)
    text('ROADSIDE',391,42,46,'1157de','LEFT',1.06,.20)
    text('ENVIRONMENT     /     12',1557,45,20,'415c86','RIGHT',1.32)
    line(36,78,1528,1.5,'b8c9df')
    specs=[
        (82,303,[30,544,1050,1570],[
            ('bush',(-15,16),(148,23)),('bush2',(-22,26),(165,24)),('tea',(-20,16),(137,23))]),
        (303,660,[30,620,1115,1570],[
            ('fern',(-38,20),(154,41)),('cactus',(18,11),(198,16)),('dry',(-24,12),(156,17))]),
        (660,912,[30,548,1060,1570],[
            ('boulder',(19,14),(199,19)),('boulder2',(-17,14),(153,22)),('rock',(14,14),(205,21))]),
        (912,1318,[30,592,1032,1570],[
            ('crag',(-9,18),(150,18)),('pillar',(-12,9),(194,13)),('pillar2',(14,11),(157,18))])]
    for top,bot,xs,items in specs:
        if top>90:line(36,top,1528,1)
        for j,(name,front,back) in enumerate(items):
            l,r=xs[j:j+2];cx=(l+r)*.5
            if j>0:line(l,top+19,1,bot-top-39)
            ty=bot-29
            text(name,cx,ty,23,'244675',spacing=1.17)
            views=[plate(name,a) for a in (front,back)]
            weights=[1,.89]
            sw=sum(k[4]*weight for k,weight in zip(views,weights))
            sh=max(k[5]*weight for k,weight in zip(views,weights))
            gap=26
            scale=min((r-l-49-gap)/sw,(bot-top-78)/sh)
            x=cx-(scale*sw+gap)/2
            cy=top+(bot-top-35)/2
            for k,weight in zip(views,weights):
                width=k[4]*scale*weight
                draw(k,x+width/2,cy+.25*(sh-k[5]*weight)*scale,scale*weight)
                x+=width+gap
    line(36,1318,1528,1.5,'a6bcd8')
    finish(sc,'out/sheet.png')

def distance():
    # Reference focal scale corresponds to 720 px vertical at 55 degrees.
    sc=init(2616,1616,8)
    rows=[(['bush','bush2','tea','fern'],(5,15,40,150),220),
          (['cactus','dry'],(6,15,45,150),688),
          (['boulder','boulder2','rock','crag'],(10,20,60,150),1063),
          (['pillar','pillar2'],(50,75,100,150),1537)]
    for ns,distances,base in rows:
        x=48
        for d in distances:
            scale=360/math.tan(math.radians(27.5))/d
            group=[plate(k,(14,math.degrees(math.atan2(1.35,d)))) for k in ns]
            groupw=sum(k[4]*scale for k in group)+16*(len(ns)-1)
            w=max(groupw,89)
            text(str(d)+' m',x+w*.5,base+25,19)
            xx=x+(w-groupw)/2
            for k in group:
                draw(k,xx+k[4]*scale*.5,base-k[5]*scale*.5,scale)
                xx+=k[4]*scale+16
            x+=w+31
        line(32,base+50,2552,1)
    finish(sc,'tmp/distance.png')
