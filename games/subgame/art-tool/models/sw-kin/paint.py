"""Bake the paintings on the tailor's pattern. Work in paper values
(sRGB), supersample and extend the bleed before compressing once."""
import numpy as np
from numpy import sin,cos,pi,abs,exp,maximum as mx,minimum as mn
import bpy,os
def source(path):
    im=bpy.data.images.load(os.path.abspath(path))
    w,h=im.size
    a=np.empty(w*h*4,'f')
    im.pixels.foreach_get(a)
    a=a.reshape(h,w,4)[::-1,:,:3]@np.array([61,163,31])
    def sample(x,y):
        x=np.clip(x,0,w-1.01);y=np.clip(y,0,h-1.01)
        ix=x.astype(int);iy=y.astype(int)
        f=x-ix;g=y-iy
        return (1-g)*((1-f)*a[iy,ix]+f*a[iy,ix+1])+g*((1-f)*a[iy+1,ix]+f*a[iy+1,ix+1])
    return sample
def sat(x):return np.clip(x,0,1)
def line(x,points):
    return np.interp(x,*zip(*points))
def edge(d,v,scale=1,ph=0):
    t=v*scale+ph
    grain=.5+.5*sin(151*t+2*sin(86*t)+2.4*sin(22*t))
    width=.76+.21*sin(23*t)+.21*sin(62*t)+grain*.24
    return sat((width-abs(d)) *3)*sat(.71+.33*sin(16*t+3*sin(24*t))+.14*sin(42*t)+grain*.45)
def light(a,t):
    return a+(247-a)*sat(t)
def bake():
    c=source('concept.png');f=source('faces.png');m=source('linen.png')
    braid=source('roots.png')
    tex=np.full((512,512),68.)
    def fill(box,fn):
        x,y,w,h=box;d=4
        yy,xx=np.mgrid[-d:h+d:.25,-d:w+d:.25]+.125
        u=sat(xx/w);v=sat(yy/h)
        a=fn(u,v)
        tex[y-d:y+h+d,x-d:x+w+d]=np.clip(a,6,251).reshape(h+2*d,4,w+2*d,4).mean(axis=(1,3))
    for i in range(3):
        def face(u,v):
            a=abs(u-.5)
            ys=[[26,48,125,195,260,289,337,404,410],[36,53,135,215,286,313,414,425],[18,39,93,112,179,239,306,331,415,447]][i]
            vv=[[0,.069,.257,.433,.61,.689,.81,.925,1],[0,.066,.25,.453,.629,.7,.918,1],[0,.053,.173,.222,.335,.466,.61,.69,.873,1]][i]
            y=np.interp(v,vv,ys)
            shift=[line(v,[(0,269),(.36,289),(.63,299),(.9,301)]),772,1279][i]
            width=[line(v,[(0,69),(.24,105),(.46,128),(.69,124),(.85,108),(1,32)]),
                line(v,[(0,95),(.15,127),(.55,138),(.77,110),(1,50)]),
                line(v,[(0,100),(.23,176),(.47,158),(.7,173),(.88,145),(1,72)])][i]
            ext=[line(v,[(0,0),(.26,35),(.43,78),(.6,35),(.78,110),(.95,45)]),31,34][i]
            x=shift+np.sign(u-.5)*(width*mn(a/.29,1)+sat((a-.29)/.08)*ext)
            val=f(x,y)
            start=[259,761,1280][i]
            end=[408,936,1470][i]
            sy=[546+326*v,562+347*v,541+359*v][i]
            sx=start+(end-start)*sat((a-.288)/.22)
            side=f(sx,sy)
            wt=sat((a-(.335 if i==0 else .325))/.055)
            val=val*(1-wt)+side*wt
            val=val*(1-.42*sat((v-.87)/.12))
            # edge glints, kept off the planes of the face
            rim=edge((a-.37-.044*sat(v*3.7))/.017,v,.86,.8*i)*(.6-sat((v-.18)*3))+.91*edge(v/.089,u,.7,i)
            rim+=.66*edge((a-.358)/.018,v,.89)*sat((.39-v)*7)
            if i==0:
                rim+=edge((a-.36)/.028,v,.66)*sat((v-.33)*4.6)*.72
            if i==2:
                # cap peak and rear seam
                val*=1-.43*sat((a-.4)*13)*sat((.43-v)*12)
                rim+=edge((v-.234)/.014,u,1.0)*.65*sat((.31-a)*9)
            return light((val-128)*1.16+134,rim)
        fill((5+170*i,5,162,94),face)
    def bun(u,v):
        return light(f(897+52*sin((u-.5)*4.3),520+120*v),edge(v/.127,u,.41))
    fill((425,468,82,39),bun)
    for i in range(2):
        def torso(u,v):
            a=abs(u-.5)*2
            y=line(v,[(0,105),(.065,125),(.105,140),(.151,157),(.357,226),(.494,270),(.659,304),(.775,345),(.904,394),(1,436+0)])
            width=line(v,[(0,15),(.065,20),(.105,27),(.151,67),(.357,66),(.494,47),(.659,43),(.775,60),(.904,78),(1,89)])
            x=(1431 if i else 359)+(2*u-1)*width
            if i:y+=sat((v-.66)*3)*26
            else:y-=sat((v-.66)*3)*a*10
            val=c(x,y)
            # sides continue the cloth in the underarm
            val*=1-.36*sat((a-.73)*4)*sat((v-.19)*13)
            val=np.where((v>.425)&(v<.777)&(a>.83)&(val>96),val*.56,val)
            ink=edge((v-.148)/.017,u,.51,.98)*sat((a-.27)*2.6)
            ink+=edge((a-.956)/.053,v,1.36,.11*i)*(.14+.76*sat((v-.32)*14))
            # wide wing collar with two points, dark binding at the tips
            if i==0:
                inner=(v-.074)*1.38+.034
                outer=.78-1.86*(v-.08)
                bib=sat((v-.057)*200)*sat((a-inner)*40)*sat((outer-a)*46)*sat((.205-abs(a-.379)*.29-v)*150)
                val=val*(1-bib)+bib*(234-48*a+13*sin(23*a-7*v))
                
            return light(val*.99+3,ink)
        fill((5+110*i,109,100,152),torso)
        def sleeve(u,v):
            a=2*pi*(u-.5)
            xx=line(v,[(0,280),(.117,274),(.418,234),(.59,206),(.73,180),(.917,139),(1,124)])
            yy=line(v,[(0,175),(.117,198),(.418,254),(.59,284),(.73,313),(.917,350),(1,368)])
            w=line(v,[(0,24),(.11,29),(.25,22),(.48,16),(.59,17),(.73,16),(.922,14),(1,14)])
            d=w*cos(a)
            x=xx-.75*d;y=yy-.66*d
            val=c(x,y)
            alt=c(712-x,y)
            val=val*(1-sat((u-.51)*9))+alt*sat((u-.51)*9)
            if not i:val=val*(1-sat((.44-u)*9))+.92*alt*sat((.44-u)*9)
            val=val*(.81+.19*sat(.85+cos(a)))
            cuff=c(135-9*cos(a)-11*sat((v-.912)/.088),349-9*cos(a)+15*sat((v-.912)/.088))
            val=np.where(v>.912,mx(134,cuff),val)
            val*=.74+.26*sat(v*5)
            # pick up the lapel and back yoke on the two cliffs of the armhole
            vv=.357-.206*sat((mn(u,1-u)-.16667)*6)
            yj=157+69*(vv-.151)/.206
            val0=c(np.where(u<.5,359+(92*i-46),1431-(92*i-46)),yj)
            blend=sat((.118-v)*10)*sat((mn(u,1-u)-.115)*20)*sat((.396-mn(u,1-u))*20)
            val=val*(1-blend)+val0*blend
            return light(val,edge((u-.503)/.053,v,1.36,i+.05))
        fill((225+66*i,109,56,152),sleeve)
        def pant(u,v):
            a=2*pi*(u-.5)
            centre=line(v,[(0,309),(.127,311),(.31,308),(.446,306),(.571,307),(.714,308),(.85,311),(.92,309),(1,299)])
            w=line(v,[(0,38),(.127,38),(.31,39),(.446,46),(.571,37),(.714,24),(.743,14),(.863,11),(.908,16),(.956,31),(1,31)])
            y=line(v,[(0,414),(.127,473),(.31,550),(.446,614),(.571,674),(.714,719),(.743,731),(.863,806),(.908,820),(.956,843),(1,856)])
            x=centre-w*cos(a)
            fr=c(x,y)
            if i:fr=c(714-x,y)
            bk=c(1072+(x if i else 716-x),y+sat((.17-v)*7)*38)
            bk=bk*(.41+.59*sat(v*16))
            w=sat((u-.485)*14)
            val=fr*(1-w)+bk*w
            val*=.78+.27*sat(cos(a)+1)
            val=np.where(v<.738,val*1.09+3,val)
            val=np.where((v>=.743)&(v<.891),mx(119,val),val)
            rim=edge((u-.51+.018*sin(14*v))/.034,v,1.61,.27+i)*(.19+.81*sat((.954-v)*12))*(.52+.51*sat(1.25*sin(21*v)+.58))+edge((v-.715)/.008,u,.7,i)*.44
            return light(val,rim)
        fill((5+102*i,271,92,192),pant)
        fill((12+102*i,473,84,34),lambda u,v:c(277+44*u,853+3*v)*.65)
        def root(u,v):
            # Follow the intertwined roots from the cuff towards the shared crown
            t=2*pi*(u-.5)
            x=(1-v)*(1 if i==0 else -1)
            y=cos(t)
            d=line(1-v,[(0,0),(.313,245),(.7,457),(1,744)])
            height=line(d,[(0,407),(159,392),(274,348),(365,281),(450,183),(530,96),(622,61),(748,41)])
            sx=882+np.sign(x)*d
            sy=448-height*y
            val=braid(sx,sy)
            return light(val*1.055+14,edge((u-.515)/.039,v,.44)*.72)
        fill((357+80*i,109,70,70),root)
        fill((425+46*i,393,36,23),lambda u,v:root(u,v*.3))
        fill((425+46*i,426,36,32),lambda u,v:185+26*sin(19*np.hypot(u-.5,v-.5))+20*u)
    def skirt(u,v):
        a=(u*2)%1
        val=m(642+a*597,13+517*v)
        val*=.74+.37*sat(3*v)
        val+=55*exp(-((v-.052)*90)**2)+23*exp(-((v-.912)*108)**2)
        return light(val,edge((abs(u-.5)-.25+.007*sin(10*v))/.014,v,.94)*(.65+.34*sin(19*v))+edge((v-.981)/.019,u,2.91)*.65)
    fill((209,271,134,112),skirt)
    props(fill,m)
    # A little dry-brush grain survives a one-to-one closeup.
    yy,xx=np.mgrid[0:512,0:512]
    tex+=(4.1*sin(2.5*xx+.55*yy+2*sin(xx*.68+yy*.14))*sin(.81*yy-.48*xx)+np.random.default_rng(237).normal(0,2.8,tex.shape))
    rgb=np.clip(np.stack([tex*1.016+1,tex,tex*.976-1],2),0,255)
    im=bpy.data.images.new('The empty place',width=512,height=512,alpha=False)
    rgba=np.dstack((rgb/255,np.ones_like(tex)))
    im.pixels.foreach_set(rgba[::-1].astype('f').ravel());im.update()
    scene=bpy.context.scene
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=99
    scene.view_settings.view_transform='Standard'
    im.save_render(os.path.abspath('tmp/household.jpg'),scene=scene)
    return bpy.data.images.load(os.path.abspath('tmp/household.jpg'))
def props(fill,m):
    fill((353,271,154,112),lambda u,v:m(12+596*u,8+534*v))
    fill((357,189,92,72),lambda u,v:m(9+591*u,639+602*v))
    fill((333,393,82,82),lambda u,v:m(937+(u-.5)*549,920+(v-.5)*548))
    def wood(u,v):
        a=m(9+591*u,639+602*v)
        grain=(u*4)%1
        bevel=edge(grain/.077,v,.98)*.76+.24*edge((grain-1)/.12,v,.97)
        val= a*(.48+.44*sat(grain*2)+.25*cos(u*4*pi)) + 6
        return light(val,bevel+.66*edge(v/.042,u,1.3))
    fill((357,189,92,72),wood)
    def cloth(u,v):
        a=m(15+582*u,4+533*v)
        a=(a-160)*1.17+173
        val=a*(.77+.25*sat(1.22-1.3*v))
        return light(val,.8*edge(v/.046,u,1.35)+.68*edge((1-v)/.023,u,1.61))
    fill((353,271,154,112),cloth)
    def top(u,v):
        x=2*u-1;y=2*v-1
        a=221+8*sin(11*x+6*y)+6*sin(17*y)+.09*(m(u*599,505+20*v)-201)
        for i in range(6):
            t=i*pi/3
            dx=cos(t)*x+sin(t)*y
            dy=-sin(t)*x+cos(t)*y
            a-=100*sat((.312-np.hypot(dx-.015,dy+.666))*10)
            a-=109*sat((.187-np.hypot(dx-.237,dy+.37))*10)
            a-=19*exp(-((dy+.881)*100)**2)
        return light(a,edge((np.hypot(x,y)-.958)/.033,u,1.7))
    fill((209,393,114,114),top)
    def china(u,v):
        r=np.hypot(u-.5,v-.5)
        plate=m(937+530*(u-.5),920+530*(v-.5))
        val=1.22*plate-4
        return val-111*exp(-((r-.41)*62)**2)-78*exp(-((r-.461)*50)**2)
    fill((333,393,82,82),china)
    fill((333,485,82,21),lambda u,v:203+35*sin(6.28*u)-85*v-35*sat((v-.73)*4))
    def cup(u,v):
        a=163+61*sin(6.28*u-.25)+11*sin(26*u-1.7*v)
        a-=106*exp(-((v-.15)*18)**2)+66*v**3+79*exp(-((v-.793)*28)**2)
        return light(a,edge(v/.071,u,.4)+.68*edge((u-.15)/.069,v,.33))
    fill((459,189,48,31),cup)
    def tea(u,v):
        r=np.hypot(u-.5,v-.5)
        a=34+8*cos(7*u)+45*exp(-((v-.36)*23)**2)
        return a+(244-a)*sat((r-.345)*25)
    fill((459,230,48,31),tea)
