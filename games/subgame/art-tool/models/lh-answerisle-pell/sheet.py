"""Unlit turnarounds and selected action samples, composed in one orthographic view."""
import numpy as np, bpy, math
from mathutils import Matrix
import studio
from paint import line
# Single-stroke lettering, designed on an 8 x 10 grid
letters={
 'A':(9,[(0,10),(4.5,0),(9,10)],[(2,6.5),(7,6.5)]),
 'C':(8,[(8,1),(6,0),(3,0),(1,1.5),(0,4),(0,6),(1,8.5),(3,10),(6,10),(8,9)]),
 'E':(6,[(6,0),(0,0),(0,10),(6,10)],[(0,5),(5,5)]),
 'F':(6,[(6,0),(0,0),(0,10)],[(0,5),(5,5)]),
 'H':(8,[(0,0),(0,10)],[(8,0),(8,10)],[(0,5),(8,5)]),
 'I':(0,[(0,0),(0,10)]),
 'K':(7,[(0,0),(0,10)],[(0,6.5),(6.5,0)],[(2.5,4.2),(7,10)]),
 'L':(6,[(0,0),(0,10),(6,10)]),
 'P':(7,[(0,10),(0,0),(4.5,0),(6,0.5),(7,2),(7,3.5),(6,5),(4.5,5.5),(0,5.5)]),
 'R':(7,[(0,10),(0,0),(4.5,0),(6,.5),(7,2),(7,3.5),(6,5),(4.5,5.5),(0,5.5)],[(3.5,5.5),(7,10)]),
 'S':(7,[(6.6,1),(5,0),(2,0),(.4,1),(.2,2.8),(1,4),(6,6),(7,7.4),(6.6,9),(5,10),(2,10),(0,9)]),
 'T':(8,[(0,0),(8,0)],[(4,0),(4,10)]),
 'V':(9,[(0,0),(4.5,10),(9,0)]),
 'W':(13,[(0,0),(3.5,10),(6.5,1.5),(9.5,10),(13,0)])}
def caption(bg,x,y,title):
    w=sum(letters[t][0]+4.2 for t in title)-4.2
    k=1.48; x0=x-w*k*.5
    yy,xx=np.mgrid[y-4:y+20,int(x)-80:int(x)+80]
    target=bg[y-4:y+20,int(x)-80:int(x)+80]
    guide=np.ones(xx.shape)*5
    for t in title:
        w,*strokes=letters[t]
        for stroke in strokes:
            for (a,b),(d,e) in zip(stroke,stroke[1:]):
                guide=np.minimum(guide,line(xx,yy,x0+a*k,y+b*k,x0+d*k,y+e*k,1.12))
        x0+=k*(w+4.2)
    target+=np.clip(.5-guide,0,1)[:,:,None]*([46,85,83]-target)
def board(sc,body,rest,pose,display,render,root):
    w,h=1600,1110
    sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    shots=[('walk',5,136,29),('wave',21,13,3),('fish',5,-45,4),('pick',9,43,1),('sit',25,-22,7),('cheer',17,-10,5)]
    yy,xx=np.mgrid[0:h,0:w].astype('f')
    bg=np.empty((h,w,3),np.float32)
    bg[:686]=[254,250,239]+(yy[:686]/686)[:,:,None]*[ -6,-8,-14]
    bg[686:]=[222,240,234]+((yy[686:]-686)/424)[:,:,None]*[ -7,-5,-11]
    def place(pos,x,floor,deg,tilt,s,width,spread):
        mat=Matrix.Rotation(math.radians(tilt),4,'X') @ Matrix.Rotation(math.radians(deg),4,'Z')
        size=np.ptp(pos@np.array(mat.to_3x3()).T,axis=0)
        scale=min(s,width/size[0])
        ht=size[2]*scale
        display(pos,deg,tilt,((x-800)/360,0,(555-floor+ht*.5)/360),scale/360)
        shade=np.exp(-(((xx-x)/spread)**2+((yy-floor)/11)**2))
        if floor<700:
            shade+=.93*np.exp(-(((xx-x)/(spread*.6))**2+((yy-floor)/5)**2))
        bg[:]-=shade[:,:,None]*[26,31,29]
    for i,(deg,tilt) in enumerate([(0,0),(-90,0),(180,8),(36,3)]):
        place(rest,200+i*400,645,deg,tilt,360,368,127)
    for i,(name,t,d,tilt) in enumerate(shots):
        x=800+(i-2.5)*262
        place(pose(name,t),x,1040,d,tilt,188,228,70)
        caption(bg,x,1064,name.upper())
    body.hide_render=True
    render('tmp/stage.png',w*2,h*2,(0,-8,0),w/360,'TEXTURE')
    img=bpy.data.images.load(root+'/tmp/stage.png')
    data=np.empty(w*h*16,'f');img.pixels.foreach_get(data)
    data=data.reshape(h,2,w,2,4)[::-1]
    data=np.mean(data,axis=(1,3))
    rgb=data[:,:,:3];a=data[:,:,3:]
    bg+=np.random.default_rng(71).normal(0,.81,(h,w,1))
    fg=rgb*a+(bg/255)*(1-a)
    studio.save(fg.clip(0,1),root+'/out/sheet.png','PNG')
