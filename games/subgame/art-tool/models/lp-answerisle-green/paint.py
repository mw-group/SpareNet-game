"""Orchard paint. Local coordinates on the charts are in [-1,1], Y up."""
import numpy as np, math, random
from math import pi, sin, cos, tau
import bpy
S=1024
# square charts, and a bank of smaller charts for the undersides
tiles={}
for s in range(4):
    for j,name in enumerate(['a','b','cap'] if s<3 else ['fir','frost','shade']):
        tiles[name+str(s)]=(j*192,s*192,192,192)
    for j,name in enumerate(['flora','tuft']):
        tiles[name+str(s)]=(576+144*j,192*s,144,192)
    if s<3:tiles[['a4','b4','cap4'][s]]=(864,s*192,160,192)
for j in range(12):tiles['u'+str(j)]=(864+40*(j%4),576+64*(j//4),40,64)
tiles.update(wood=(0,768,336,256),arm=(336,768,160,256),leader=(496,768,144,256),
             twig=(640,768,112,256),snow=(752,768,144,144),bark=(896,768,128,256),ice=(752,912,144,112))
def uv(tile,x,y,turn=0):
    l,b,w,h=tiles[tile]
    return ((l+w*.5+(cos(turn)*x-sin(turn)*y)*(w*.5-6))/S,(b+h*.5+(sin(turn)*x+cos(turn)*y)*(h*.5-6))/S)

def col(s):return np.array([int(s[i:i+2],16) for i in (0,2,4)],dtype='f')
def ramp(s):return np.array([col(c) for c in s.split()])
def sat(x):return np.clip(x,0,1)
def smooth(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3.-2*t)
def mix(a,b,t):
    return a+(b-a)*np.asarray(t)[...,None]
def color(p,t):
    r=sat(t)*(len(p)-1)
    i=np.minimum(r.astype('i'),len(p)-2)
    return mix(p[i],p[i+1],r-i)
def sq(x):return x*x
def ga(x):return np.exp(-sq(x))
def wave(x,y):
    return (.48*np.sin(9*x+6*y+1.8*np.cos(y*11-x*5))+.26*np.sin(22*y-7*x+2*np.sin(16*x))+.16*np.cos(35*y+27*x)+.1*np.sin(63*x-58*y))
# Curated values, including the reflected light and the sunlit tips
pal=[
ramp('6c304c a23f69 dc5988 f982aa ff9fbd ffb6ce ffcfdf ffe5eb fff6ed'),
ramp('103837 13533e 196544 2b8049 459c4b 6bb64c 92ce50 bfe764 ecf784'),
ramp('6d2931 983633 c14728 dd6026 f58227 ff9f30 ffb844 ffd85d fff399'),
ramp('443454 625781 818bb5 9cb7d7 b8d7f0 dcf0ff f5fcff fffefa fffdf4'),
ramp('122f34 153f38 185544 216949 308154 4b9957 7fb660 afd471 d8e781'),
ramp('172b37 183942 1a4e4b 206457 288064 3f9671 64ad79 8dc887 cbe69a')]
def tilegrid(name,aa=2):
    l,b,w,h=tiles[name]; y,x=np.mgrid[:h*aa,:w*aa].astype('f')
    return ((x+.5)/aa-w/2)/(w/2-6),((y+.5)/aa-h/2)/(h/2-6)

class Paint:
    def __init__(self,name,aa=2):
        self.name=name; self.x,self.y=tilegrid(name,aa); self.aa=aa
        self.r=np.hypot(self.x,self.y);self.theta=np.arctan2(self.y,self.x)
        self.warp=wave(self.x*1.3,self.y*1.3)
        self.noise=wave(self.x*4,self.y*4)
    def put(self,canvas):
        l,b,w,h=tiles[self.name]; a=self.aa
        canvas[b:b+h,l:l+w]=self.im.reshape(h,a,w,a,3).mean(axis=(1,3))
    def disc(self,c,r,c0,c1,edge=.08,alpha=1):
        x,y=c
        dx=(self.x-x)/r;dy=(self.y-y)/r
        if np.ndim(c0)==1 and np.all(c0==c1):ink=c0
        else:ink=mix(c0,c1,sat(.5+.6*dy-.22*dx))
        self.im=mix(self.im,ink,alpha*smooth(1+edge,1-edge,np.hypot(dx,dy)))
    def leaf(self,base,tip,width,light,p,bend=0,accent=0,needle=0,soft=0,shadow=.28):
        # One pressure stroke. Cut down to the local brush rectangle before shading.
        x0,y0=base; x1,y1=tip
        x,y=self.x,self.y; margin=width*1.65+.045
        box=(slice(max(0,np.searchsorted(y[:,0],min(y0,y1)-margin)),np.searchsorted(y[:,0],max(y0,y1)+margin)),
             slice(max(0,np.searchsorted(x[0],min(x0,x1)-margin)),np.searchsorted(x[0],max(x0,x1)+margin)))
        dx,dy=x1-x0,y1-y0;length=math.hypot(dx,dy)
        a,b=dx/length,dy/length
        u,v=x[box]-x0,y[box]-y0
        arr=self.im[box]
        n=self.warp[box]; noise=self.noise[box]
        t=(a*u+b*v)/length
        f=(v*a-u*b)/width-bend*4*sat(t)*(1-sat(t))
        powr=.49+.24*accent+.19*needle
        def edgeval(t,f):
            k=sat(t);r=(4*k*(1-k))**powr*(1+(.42-.62*accent-.96*needle)*(k-.5))
            return np.maximum(abs(f)-r,np.maximum(-t,t-1)*length/width)
        d=edgeval(t,f)+(.024*noise+.016*n)*(1-accent)
        blur=.035+.12*soft+.0035/width
        if shadow:
            dd=edgeval(t+(.085*b-.035*a)*width/length,f+.10*a+.06*b)
            arr=mix(arr,p[0]*.64,shadow*smooth(.44+soft*.25,-.12,dd))
        # Tint breaks along the central fold and again along the feathered rim
        hot=smooth(-.05,.06,f*np.sign(-b+.22*a))
        vein=ga(f*(14-6*needle))
        h=.065*np.sin((f+.78*t*np.sign(f))*20+noise)*(.65*needle+.24)+.022*noise
        h+=.016*np.cos(31*abs(f)+6*t+2*n)
        z=(light-.085+.123*t-.065*sq(f)+h+.033*n+.035*hot+.03*vein*ga((t-.45)*2.6))
        z+=accent*(.098*hot+.09*vein*ga((t-.47)*2.3)-.042+.08*ga((d+.08)*13))
        z+=.036*ga((d+.115)*8)*sat(-.3*u+.6*v+.5)
        z+=.042*ga((t-.79)*5)
        c=color(p,z)
        if accent:
            c=mix(c,p[-1],accent*(.52*ga((f+.01)*25)*smooth(.96,.38,t)*smooth(-.05,.13,t)+.36*ga((d+.035)*25)))
        self.im[box]=mix(arr,c,smooth(blur,-blur,d))
    def flower(self,c,R,rot,kind):
        # Carved five-petal rosette with a pinched end and pollen
        x,y=(self.x-c[0])/R,(self.y-c[1])/R
        r=np.hypot(x,y); a=np.arctan2(y,x)-rot
        b=(a+pi/5)%(2*pi/5)-pi/5
        w=np.cos(b*5)
        edge=.78+.244*w-.113*ga(b*10)
        d=r-edge
        p=[ramp('97294c e45575 ff8da0 ffb1c4 fff3e9 fffbfa'),ramp('912858 c03565 fe7599 ffb8ca ffe6eb fffcf1'),ramp('954323 df6816 ffa70e ffdd42 fff491 fffff5')][kind]
        self.im=mix(self.im,col('6d2742') if kind==0 else col('351c34'),(.52 if kind==0 else .58)*smooth(.58,.02,d+y*.12))
        val=.26+.72*sat(r)+.042*y-.08*ga(b*7)+.04*np.sin(a*30)*ga((r-.45)*4)
        self.im=mix(self.im,color(p,val),smooth(.055,-.055,d))
        for i in range(7):
            a=i*2*pi/7+rot; rad=R*(.30+.04*sin(i*6.8))
            self.disc((c[0]+rad*cos(a),c[1]+rad*sin(a)),R*.056,col('f78832'),col('fff39c'),.39)
        self.disc(c,R*.202,col('cc4c17'),col('ffdf2a'),.13)
        self.disc((c[0]-.045*R,c[1]+.055*R),.122*R,col('ffc83b'),col('fffdb8'),.26)
    def berry(self,c,R):
        x,y=(self.x-c[0])/R,(self.y-c[1])/R
        r=np.hypot(x,y)
        self.im=mix(self.im,col('471635'),smooth(1.55,.7,np.hypot(x-.11,y+.18))*.72)
        light=.16+.64*ga(np.hypot(x+.22,y-.42)*1.12)+.22*ga((r-.83)*5)*sat(-y)
        hot=color(ramp('6d1238 a70f2b e51e24 ff4430 ff9470 ffd58e'),light)
        self.im=mix(self.im,hot,smooth(1.07,.935,r))
        self.disc((c[0]-.4*R,c[1]+.51*R),.177*R,col('ffe6b3'),col('fffad4'),.21)
        self.disc((c[0]-.125*R,c[1]+.63*R),.067*R,col('fffad4'),col('fffad4'),.32)

def foliage(canvas,name,s,top,bush,variant):
    t=Paint(name,2);x,y,r=t.x,t.y,t.r
    p=pal[s if not bush or s>1 else (1 if s==0 else 4)]
    rng=random.Random(411+s*4+variant+int(top)*7+12*int(bush)); rand=rng.uniform
    lift=-.03 if bush else .035 if s==1 else -.039 if s==2 else -.02 if s==4 else .002
    snow=s==3
    def lit(x,y):
        R=np.hypot(x,y)
        return (.742-.375*R**1.45+.074*y-.043*x if top else .497+.336*y-.119*R**2-.048*x)+lift
    base=lit(x,y)+.035*t.warp+.016*t.noise
    t.im=color(p,base)
    # Large and small leaf fans; overlapping outer leaves first
    def fan(center,rx,ry,num,amin,amax,offset,baseval,wid):
        cx,cy=center
        for k in range(num):
            a=amin+(amax-amin)*(k+.5+rand(-.17,.17))/num+offset
            rr=rand(.84,1.1); dx=cos(a)*rx*rr;dy=sin(a)*ry*rr
            tx=cx+dx;ty=cy+dy
            if math.hypot(tx,ty)>1.17:continue
            w=wid*rand(.86,1.12)
            b=rand(-.19,.29)
            z=float(lit(cx+dx*.66,cy+dy*.63))+baseval+rand(-.068,.051)
            t.leaf((cx+dx*.19,cy+dy*.19),(tx,ty),w,z,p,b,.06,soft=.53,shadow=.28)
    if top:
        for k,(rad,n,val) in enumerate([(1.03,22,-.07),(.89,18,-.005),(.68,14,.03),(.45,9,.07),(.245,6,.106)]):
            fan((-.035,.048),rad,rad,n,0,2*pi,k*1.65,val,.139 if k<3 else .116 if k==3 else .085)
    else:
        for k in range(6):
            cy=-.55+k*.282
            for j in [-1,0,1]:
                cx=.713*j+rand(-.16,.16)+.062*sin(variant*3+k)
                fan((cx,cy+rand(-.06,.068)+.066*j*j),.48,.416,6,-2.89,-.22,.20*j,-.052 if k==0 else .01,.126)
    def sprig(cx,cy,a,sz,bright,q=p):
        for d,L in [(-.96,.78),(1.07,.75),(0,1)]:
            e=a+d;u=sz*L
            t.leaf((cx,cy),(cx+u*cos(e),cy+u*sin(e)),sz*L*.30,bright+rand(-.09,.083),q,rand(-.26,.26),1,shadow=.61)
    if not snow:
        if top:
            locations=[(-.38,-.14,-1.87,.31,.61),(.42,.34,.28,.29,.74),(-.36,.56,3.41,.19,.76),(.24,-.57,-.77,.216,.52)]
        elif variant==0:
            locations=[(.204,.11,-1.06,.325,.647),(-.50,-.14,-2.12,.246,.463),(-.19,.564,-2.58,.246,.845)]
        else:
            locations=[(-.152,.01,-1.93,.33,.636),(.268,.329,-.81,.279,.767),(.29,-.40,-1.29,.17,.48),(-.319,.386,1.9,.221,.763)]
        for cx,cy,a,sz,z in locations:
            sprig(cx,cy,a,sz,z,pal[1] if s==4 else p)
        if not bush and s>0:
            if top:
                sprig(.067,.136,1.271,.214,.862)
            elif variant==1:
                sprig(-.46,-.217,-1.91,.154,.47)
            else:
                sprig(.442,.363,.806,.173,.717)
        for k in range(12):
            a=rand(0,6.28);rr=rand(.23,.76)
            xx=rr*cos(a);yy=rr*sin(a)
            t.disc((xx,yy),rand(.007,.018),p[-1],p[-1],.52,.69)
        if s==0 and not bush:
            flowers=([(-.43,.19,.164),(-.188,.043,.118),(.29,-.37,.142),(.32,.34,.125),(-.48,-.48,.078)] if top else
                    [(-.32,.06,.184),(-.093,-.106,.125),(.41,.36,.109),(-.24,-.425,.075)] if variant==0 else
                    [(.25,-.116,.177),(.41,.084,.117),(-.356,.313,.136)])
            for cx,cy,R in flowers:t.flower((cx,cy),R,rand(0,5),0)
    else:
        # Snow, with soft blue bounce light around dimples
        a=t.theta
        bright=.76-.30*r**2+(.18 if not top else .067)*y-.079*x+.032*t.warp+.012*t.noise
        t.im=mix(t.im,color(p,bright),.927)
        # Shallow wind scoops with a bright lip in the snow
        for i in range(13):
            a=rand(-pi,pi); rr=rand(.46,.84); sz=rand(.032,.081)
            xx=rr*cos(a); yy=rr*sin(a)
            e=(x-xx)/sz;h=(y-yy)/sz
            t.im+=((ga(e)*ga(h*1.48)*(-12*h+2))[:,:,None]*np.array([1.5,1.15,.74]))
        for j in range(3):
            a=rand(-pi,pi); rr=rand(.34,.72)
            ex=(x-rr*cos(a))/.059;ey=(y-rr*sin(a))/.059
            t.im=mix(t.im,col('fffeef'),.87*(ga(ex*7)*ga(ey)+ga(ey*7)*ga(ex)))
        for i in range(24):
            a=rand(-pi,pi); rr=rand(.18,.84); sz=rand(.008,.037)
            t.disc((rr*cos(a),rr*sin(a)),sz,col('c6ddef'),col('ffffff'),.37,.87)
    if bush:
        loc=([(-.26,.19),(.385,-.24)] if top else [(.03,.084)])
        for k,(cx,cy) in enumerate(loc):
            F=.84 if top else 1.
            sprig(cx-.04,cy+.024,2.6 if k==1 else -2.47,.4*F,.58,pal[1 if s<2 else 4])
            if s>=2:
                t.leaf((cx+.04,cy+.03),(cx+.303*F,cy+.229*F),.087*F,.604,pal[4],-.11,1,shadow=.55)
            if s<2:
                t.flower((cx+.175*F,cy+.154*F),.142*F,1.14,s+1)
                t.flower((cx-.025*F,cy-.039*F),.218*F,-.33,s+1)
            else:
                t.berry((cx+.111*F,cy+.063*F),.131*F)
                t.berry((cx-.085*F,cy+.096*F),.132*F)
                t.berry((cx-.006*F,cy-.107*F),.144*F)
    # Blend into the crease. Color at the seam belongs to both neighbouring charts.
    dark=.108 if s!=3 else .32
    edge=dark+.23*sat(y+.19)*(not top)+.084*top
    t.im=mix(t.im,color(p,edge+.025*t.warp),smooth(.756,.998,r)*.91)
    t.put(canvas)

def conifer(canvas,name,ice=False,under=False):
    t=Paint(name); x,y,r,a=t.x,t.y,t.r,t.theta
    rng=random.Random(864);rand=rng.uniform
    p=pal[5]
    light=.746-.377*r+.096*y-.064*x
    if under:light=.06+.186*r+.041*y
    t.im=color(p,light+.03*t.warp)
    for row,(R,n) in enumerate([(1.04,30),(.865,25),(.645,19),(.428,14),(.245,9)]):
        for j in range(n):
            A=(j+rand(-.28,.28))*pi*2/n+row*.51
            dx,dy=cos(A),sin(A)
            L=R*rand(.88,1.08)
            for k in [1,-1,0]:
                oo=k*.095; h=L-.073*abs(k)
                z=(.123+.124*L if under else .821-.464*L-.081*abs(k)) +rand(-.052,.063)+(.01 if under else .07)*(dy-dx*.65)
                t.leaf((dx*R*.395,dy*R*.395),(dx*h-dy*oo,dy*h+dx*oo),min(.083,R*.175),z,p,.15*k,.24,1,shadow=.35)
    t.im=mix(t.im,color(p,.24+.03*t.warp),smooth(.812,.978,r))
    if ice:
        rr=r+.055*np.cos(7*a+.4)+.035*np.sin(12*a)+.027*t.warp
        t.im=mix(t.im,col('0e2332'),.74*smooth(.93,.76,rr))
        z=.82-.29*r*r+.116*y-.058*x+.032*t.warp+.015*t.noise-.32*smooth(.685,.806,rr)+.073*ga((rr-.63)*16)
        t.im=mix(t.im,color(pal[3],z),smooth(.813,.777,rr))
        for j in range(43):
            R=rand(.08,.714);A=rand(-pi,pi)
            t.disc((R*cos(A),R*sin(A)),rand(.008,.036),col('d5eaf6'),col('ffffff'),.31,.81)
    t.put(canvas)
def timber(canvas,name):
    t=Paint(name); x,y=t.x,t.y; u=(x+1)*.5;v=(y+1)*.5
    main=name=='wood'; arm=name=='arm'; rough=name in ('leader','bark')
    N=6 if main else 4 if rough else 3
    # The growth lines separate around each knot and curve into the root flutes.
    knots=[(.565,.635,.098,.122),(.224,.422,.037,.087),(.901,.71,.055,.103)] if main else [(.42,.53,.07,.071)] if name=='leader' else []
    w=u.copy()
    for xx,yy,wx,wy in knots:
        dx=(u-xx)/wx;dy=(v-yy)/wy
        w-=.782*wx*dx*ga(np.hypot(dx*.825,dy*.782))
    a=2*pi*w
    q=(w+(.024*np.sin(8*v+2*np.sin(2*a)+.4)+.025*np.sin(3*v+3*a+1.5*v)+.038*(v-.54))*smooth(.0,.67,v)
       +.004*np.sin(5*a+11*v)+.002*np.sin(9*a+21*v))
    # Grain, amber ridges beside dark fissures, soft cast under the canopy
    grain=2*pi*q*N
    def stripe(n):
        return np.cos(grain*n+.84*np.sin(v*(6+1.7*n)+4*a)+.49*np.sin(3*a+11*v))
    ridges=np.cos(grain)
    roots=ga((v-.313)*4)
    lit=.48-.083*np.cos(a-.335)-.022*np.sin(2*a+v*3.41)
    lit+=.139*ridges*roots-.067*roots+.054*stripe(1)+.032*stripe(2)+.022*stripe(4)+.014*stripe(7)+.014*stripe(12)
    lit+=.021*wave(16*np.sin(q*6.283),v*.86)+.017*wave(11*np.cos(q*6.283),v*1.2)
    lit+=.015*t.noise
    for i in range(N*4):
        rng=random.Random(i+78);rand=rng.uniform
        yy=rand(.10,1.);hh=rand(.06,.4)
        du=((q-(i+rand(-.32,.32))/(N*4)+.5)%1-.5)*N
        dv=(v-yy)/hh
        f=du+.023*np.sin(3*dv+i)
        lit+=ga(dv*1.42)*(.063*ga((f+.038)*28)-.149*ga(f*53)-.045*ga(f*18))
    if main:lit+=.056*ga((v-.56)*4)-.26*smooth(.68,1.05,v)-.27*smooth(.28,.0,v)
    elif rough:lit-=.087+.125*smooth(.8,1,v)+.09*smooth(.21,0,v)
    else:lit+=-.20*smooth(.52,1.,v)-.156*smooth(.48,0.,v)+.073*ga((v-.385)*5)
    bark=ramp('361d2b 502738 683437 824330 a15832 bd703a d88a43 f2ad57 fbd078')
    # The warm midtone continues past the branching saddles.
    if main:
        lit=lit*(1-smooth(.892,1,v))+.345*smooth(.892,1,v)
    else:
        blend=smooth(.116,.007,v)+smooth(.874,.985,v)
        lit=lit*(1-blend)+.345*blend
    lit+=.046*np.cos((q-.475)*tau)*ga((v-.621)*3.6)
    t.im=color(bark,lit)
    for xx,yy,wx,wy in knots:
        dx=(u-xx)/wx;dy=(v-yy)/wy
        dx+=dy*.193
        a=np.arctan2(dy,dx);r=np.hypot(dx,dy)*(1+.044*np.sin(3*a+.64)+.021*np.cos(4*a))
        k=r+.07*a
        light=.57+.093*dy-.109*dx+.032*t.warp+.014*t.noise
        light+=.119*np.sin(14.2857*k)+.039*np.sin(29*k)-.25*ga((r-1)*12)-.32*ga(r*5.7)+.126*ga((r-.77)*15)
        t.im=mix(t.im,color(bark,light),smooth(1.23,.96,r))
    # Blend the periodic grain smoothly across its back seam.
    bx=smooth(.87,1,abs(x))
    t.im=mix(t.im,(t.im+t.im[:,::-1,:])*.5,bx)
    if name=='twig':
        # Cold reflected light and powder catching on the bare tips
        frost=ga((v-.815)*7)*ga((u-.46)*3)*(.52+.33*t.warp+.19*t.noise)
        t.im=mix(t.im,col('afcff3'),.56*frost)
    t.put(canvas)

def atlas():
    a=np.zeros((S,S,3),'f')
    for i in range(5):
        if i!=3:
            for k,n in enumerate(('a','b','cap')):foliage(a,n+str(i),i,k==2,False,k)
        if i==4:continue
        for k,n in enumerate(('flora','tuft')):foliage(a,n+str(i),i,k==1,True,k)
    conifer(a,'fir3')
    conifer(a,'frost3',True)
    conifer(a,'shade3',False,True)
    for n in ['wood','arm','leader','twig','bark']:timber(a,n)
    for j in range(12):
        t=Paint('u'+str(j))
        p=(pal[j] if j<3 else pal[[1,4,2,3][j-3]] if j<7 else pal[4] if j==7 else ramp('3c2530 713634 914d2f ba7337'))
        z=.043+.092*t.r+.031*t.warp+.023*np.sin(9*t.theta+t.warp) if j<8 else .085+.18*t.r+.064*t.warp+.023*np.sin(6*t.theta+t.warp)
        if j==6:z+=.146
        t.im=color(p,z)
        t.put(a)
    for n in ('snow','ice'):
        t=Paint(n)
        t.im=color(pal[3],(.853-.443*t.r**2 if n=='snow' else .257+.16*t.r)+.081*t.y-.043*t.x+.033*t.warp+.014*t.noise)
        t.put(a)
    a+=np.random.default_rng(38).normal(0,1.19,(S,S,1))
    image=bpy.data.images.new('Orchard',width=S,height=S,alpha=False)
    image.pixels.foreach_set(np.dstack([sat(a/255.),np.ones_like(a[:,:,0])]).astype('f').ravel())
    image.update()
    from pathlib import Path
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB'
    image.save_render(str(Path('tmp/orchard.jpg').resolve()),scene=sc)
    return image
