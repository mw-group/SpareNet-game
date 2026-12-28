"""Render a game-flat model sheet in the Paperboats house style."""
import numpy as np
import bpy, os
from math import sin,cos,radians,pi
# Geometric lettering. Each stroke is in a ten unit cap-height.
def arc(x,y,rx,ry,a,b,n=15):
    return [(x+rx*cos(i),y+ry*sin(i)) for i in np.linspace(a*pi,b*pi,n)]
glyph={
'A':[[(0,10),(4.4,0),(8.8,10)],[(1.76,6.2),(7.04,6.2)]],
'B':[[(0,10),(0,0),(4.3,0)]+arc(4.3,2.35,2.55,2.35,-.5,.5)+[(0,4.7)],
     [(4.3,4.7)]+arc(4.3,7.35,3,2.65,-.5,.5)+[(0,10)]],
'C':[arc(5,5,5,5,-.24,-1.76,28)],
'D':[[(0,10),(0,0),(3.4,0)]+arc(3.4,5,5.1,5,-.5,.5,25)+[(0,10)]],
'E':[[(6.4,0),(0,0),(0,10),(6.4,10)],[(0,4.83),(5.69,4.83)]],
'F':[[(6.45,0),(0,0),(0,10)],[(0,4.83),(5.65,4.83)]],
'G':[arc(5,5,5,5,-.25,-1.89,28)+[(9.7,5.4),(5.8,5.4)]],
'I':[[(0,0),(0,10)]],
'K':[[(0,0),(0,10)],[(7.35,0),(0,6.56)],[(3.25,3.67),(7.68,10)]],
'L':[[(0,0),(0,10),(6.35,10)]],
'M':[[(0,10),(0,0),(4.62,6.54),(9.24,0),(9.24,10)]],
'N':[[(0,10),(0,0),(8,10),(8,0)]],
'O':[arc(5,5,5,5,0,2,33)],
'P':[[(0,10),(0,0),(4.1,0)]+arc(4.1,2.84,2.95,2.84,-.5,.5)+[(0,5.68)]],
'R':[[(0,10),(0,0),(4.1,0)]+arc(4.1,2.84,2.95,2.84,-.5,.5)+[(0,5.68)],[(3.9,5.68),(7.32,10)]],
'S':[[(7,1.12),(6.15,.49),(4.58,.0),(3.34,.0),(2.10,.26),(.95,1),(.60,1.81),(.6,2.6),(.96,3.58),(2.14,4.27),(5.47,5.23),(6.86,5.96),(7.41,6.92),(7.38,8.05),(6.75,9.12),(5.57,9.79),(4.01,10),(2.49,9.88),(1.08,9.42),(0,8.60)]],
'T':[[(0,0),(8.02,0)],[(4,0),(4,10)]],
'U':[[(0,0),(0,6.2)]+arc(4,6.2,4,3.8,1,0)+[(8,0)]],
'W':[[(0,0),(3.21,10),(6.39,0),(9.57,10),(12.78,0)]],
'/':[[(0,10.23),(3.66,-.23)]],
'0':[arc(3.5,5,3.5,5,0,2,29)],
'1':[[(0,1.77),(2.75,0),(2.75,10)]],
'2':[[(0,2.02),(.56,1.04),(1.62,.29),(2.87,0),(4.36,.16),(5.52,.91),(6.02,1.98),(6.02,3.14),(5.61,4.25),(4.82,5.31),(0,10),(6.51,10)]],
'3':[[(.24,0),(6.24,0),(2.7,4.15),(3.9,4.15)]+arc(3.68,7.05,3.0,2.95,-.5,.65)+[(1.06,9.35),(0,8.44)]],
'4':[[(5.54,10),(5.54,0),(0,6.79),(7.09,6.79)]],
'5':[[(6.18,0),(.96,0),(.51,4.52),(2.14,3.85),(3.42,3.71)]+arc(3.15,6.87,3.42,3.13,-.5,.62)+[(1,9.46),(0,8.70)]],
'6':[arc(3.52,6.82,3.25,3.18,0,2,26),[(.26,6.85),(.10,5.3),(.35,3.0),(1,1.49),(2,.55),(3.42,0),(5.03,.08),(6.42,1.)]],
'7':[[(0,0),(6.8,0),(2.1,10)]],
'8':[arc(3.38,7.29,3.38,2.71,0,2,26),arc(3.38,2.30,2.89,2.30,0,2,26)],
'9':[arc(3.25,3.18,3.25,3.18,0,2,26),[(6.50,3.15),(6.66,4.7),(6.41,7.0),(5.76,8.51),(4.76,9.45),(3.34,10),(1.73,9.92),(.34,9.)]]}
navy=(38,49,72)
teal=(72,110,114)
parchment=(251,246,236)
celadon=(220,237,234)
def line(img,a,b,w,col):
    ax,ay=a
    bx,by=b
    lo=int(min(ax,bx)-w-1)
    top=int(min(ay,by)-w-1)
    y,x=np.mgrid[top:int(max(ay,by)+w+2),lo:int(max(ax,bx)+w+2)]
    dx,dy=bx-ax,by-ay
    z=np.clip(((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1.e-9),0,1)
    alpha=np.clip(.5+w*.5-np.hypot(x-ax-z*dx,y-ay-z*dy),0,1)
    img[y,x]+=(col-img[y,x])*alpha[:,:,None]
def text(img,x,y,string,h,col,align=.5,space=.318):
    stroke=max(1.58,h*.114)
    xx=0
    strokes=[]
    for letter in string:
        if letter==' ':
            xx+=h*.61
            continue
        paths=glyph[letter]
        for path in paths:strokes.append([(xx+u*h*.1,v*h*.1) for u,v in path])
        xx+=h*(.1*max(u for path in paths for u,v in path)+space)
    left=x-(xx-space*h)*align
    for path in strokes:
        pts=[(left+u,y+v-h*.5) for u,v in path]
        for p,q in zip(pts,pts[1:]):line(img,p,q,stroke,col)
def boat(im):
    yy,xx=np.mgrid[:206,:362]*.25
    for tri,col in [
        ([(12,25),(39,2),(52,25)],(255,179,74)),([(31,24),(39,2),(51,25)],(247,122,56)),
        ([(0,23),(71,23),(55,40),(16,40)],(212,62,42))]:
        mask=np.ones(yy.shape,bool)
        for i,(x,y) in enumerate(tri):
            a,b=tri[i-1]
            mask&=(xx-a)*(y-b)<=(yy-b)*(x-a)
        m=mask[:204,:360].reshape(51,4,90,4).mean((1,3))
        sub=im[24:75,48:138]
        sub+=(col-sub)*m[:,:,None]
def render(im,cx,cy,maxw,maxh,yaw,el,view,name,scale=1.):
    # Frame each still on the actual animated extremities.
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ps=np.array([v.co[:] for n in ['soft','ring-light'] for v in bpy.data.objects[n].evaluated_get(dg).data.vertices])
    a,e=radians(yaw),radians(el)
    r=np.array([cos(a),sin(a),0.])
    up=np.array([-sin(a)*sin(e),cos(a)*sin(e),cos(e)])
    p=ps@np.stack([r,up],axis=1)
    mid=(p.min(axis=0)+p.max(axis=0))*.5
    target=mid[0]*r+mid[1]*up
    width,height=p.max(axis=0)-p.min(axis=0)
    pixels=scale*min(maxw/width,maxh/height)
    w=int(np.ceil(pixels*width/2))*2+6
    h=int(np.ceil(pixels*height/2))*2+6
    sample=2
    view(yaw,el,w*sample,h*sample,max(w,h)/pixels,target,name)
    pic=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'))
    raw=np.empty(w*h*4*sample**2,dtype='f')
    pic.pixels.foreach_get(raw)
    bpy.data.images.remove(pic)
    rgba=raw.reshape(h,sample,w,sample,4)[::-1]
    # Loaded Workbench PNG values are sRGB. Average after compositing.
    rgb=rgba[:,:,:,:,:3]*255.
    alpha=rgba[:,:,:,:,3:4]
    y,x=cy-h//2,cx-w//2
    sub=im[y:y+h,x:x+w]
    sub[:]=(rgb*alpha).mean(axis=(1,3))+sub*(1-alpha.mean(axis=(1,3)))
def sheet(pose,view):
    w,h=1600,1984
    paper=np.empty((h,w,3),dtype='f')
    paper[:]=parchment
    paper[1288:]=celadon
    boat(paper)
    text(paper,141,46,'PAPERBOATS',17.8,navy,0,.338)
    text(paper,1551,46,'DUCK   /   GARDEN POND',13.7,teal,1,.32)
    line(paper,(50,810),(1550,810),1.5,(219,216,204))
    pose()
    render(paper,421,438,732,674,28,15,view,'hero')
    render(paper,1184,438,690,653,-141,25,view,'astern')
    for i,(label,angle,pitch) in enumerate([('FRONT',0,7),('PROFILE',90,7),('BACK',180,7)]):
        x=285+515*i
        render(paper,x,1029,488,362,angle,pitch,view,'turn'+str(i))
        text(paper,x,1245,label,13,teal)
    frames=[('swim',1,6,15),('swim',7,79,10),('swim',18,-158,27),
            ('flap',3,-32,15),('flap',8,10,16),('flap',13,144,20)]
    for i,(act,sample,yaw,pitch) in enumerate(frames):
        x,y=285+515*(i%3),1446+335*(i//3)
        pose(act,sample)
        render(paper,x,y,430,261,yaw,pitch,view,'action'+str(i))
        text(paper,x,y+161,act.upper()+'  /  F%02d'%(sample*2+1),13,navy,.5,.274)
    scene=bpy.context.scene
    im=bpy.data.images.new('Duck on the pond',width=w,height=h,alpha=False,float_buffer=True)
    rgba=np.ones((h,w,4),dtype='f')
    rgb=np.clip(paper[::-1]/255,0,1)
    rgba[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(rgba.ravel())
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.compression=45
    scene.render.dither_intensity=0
    im.save_render(os.path.abspath('out/sheet.png'),scene=scene)
