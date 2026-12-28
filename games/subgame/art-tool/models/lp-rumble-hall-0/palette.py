"""Pigments, worn edges and local light for the pier. Atlas coordinates start at bottom left."""
import bpy, numpy as np, math
from pathlib import Path
from numpy import sin,cos,exp,sqrt,pi,minimum as mn,maximum as mx
base=Path(__file__).resolve().parent
D=2048
# allocation includes five pixels of bleed on all four sides
boxes=dict(
 east=(0,0,2048,320),west=(0,320,2048,320),foyer=(0,640,976,960),
 girder=(0,1600,1488,136), rail=(0,1736,976,120), bumper=(0,1856,976,96), fascia=(0,1952,976,96),
 post=(976,640,288,960), prop=(1264,640,196,196), chest=(1460,640,196,196), lid=(1656,640,196,196), head=(1852,640,196,196),
 drum=(1264,836,784,284), float=(1264,1120,560,144), cart=(1264,1264,784,200),
 bath=(1264,1464,640,136), end=(1904,1464,144,136),
 cherry=(976,1736,284,156), lagoon=(976,1892,284,156), lemon=(1260,1736,284,156),
 gold=(1260,1892,284,156), 
 arch=(1544,1736,504,168), side=(1712,1904,336,144),
 column=(1544,1904,168,144), dark=(1488,1600,280,136), plain=(1768,1600,280,136), 
 bulb=(1824,1120,112,144), socket=(1936,1120,112,144))
img=np.zeros((D,D,3),np.float32)
rng=np.random.default_rng(1947)
sat=lambda x:np.clip(x,0.,1.)
sq=lambda x:x*x
blur=lambda x:exp(-x*x)
def smooth(x):
    t=sat(x);return t*t*(3-2*t)
def ink(s,width=.006):
    return smooth(.5-s/width)
def a(x):return np.asarray(x,dtype=np.float32)
def rgb(x):
    if isinstance(x,str):return a(list(bytes.fromhex(x)))
    return a(x)
def color(t,col):
    return a(t)[...,None]*rgb(col)
def mix(c,b,t):
    f=sat(a(t))[...,None];return rgb(c)*(1-f)+rgb(b)*f
def darken(c,s):
    return mix(c,'25122a',s)
def gleam(c,s,hue='ffde91'):
    return mix(c,hue,s)
def rim(w):
    return mn(w,1-w)
def mod1(x):return (x+.5)%1-.5
def circ(x,y):return sqrt(x*x+y*y)
def rectangle(x,y,b,h,r=0):
    u=abs(x)-b+r;v=abs(y)-h+r
    return circ(mx(u,0),mx(v,0))+mn(mx(u,v),0)-r
def xy(name):
    global u,v,noise
    x,y,w,h=boxes[name]; u,v=np.meshgrid((np.arange(w,dtype='f')-4.5)/(w-10),(np.arange(h,dtype='f')-4.5)/(h-10))
    u=sat(u);v=sat(v);noise=rng.standard_normal((h,w),dtype=np.float32)
    return u,v
def put(name,c,grain=1.5):
    x,y,w,h=boxes[name]
    cc=np.clip(c+color(noise*grain,(1,.92,.85)),0,255)
    img[y:y+h,x:x+w,:]=np.pad(cc[5:-5,5:-5],((5,5),(5,5),(0,0)),mode='edge')
def uv(name,u,v):
    x,y,w,h=boxes[name]
    return ((x+5+u*(w-10))/D,(y+5+v*(h-10))/D)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*mx(x,0)**(1/2.4)-.055)
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def loadimage(path):
    g=bpy.data.images.load(str(path))
    w,h=g.size
    arr=np.empty(w*h*4,dtype='f');g.pixels.foreach_get(arr)
    bpy.data.images.remove(g)
    return arr.reshape(h,w,4)
def saveimage(path,canvas,jpeg=True):
    sc=bpy.context.scene
    h,w,_=canvas.shape
    # Byte buffers in Blender's image API are stored in sRGB.
    g=bpy.data.images.new('paint',width=w,height=h,alpha=False,float_buffer=False)
    px=np.ones((h,w,4),dtype='f')
    px[:,:,:3]=sat(canvas/255)
    g.pixels.foreach_set(px.ravel())
    g.filepath_raw=str(path); g.file_format='JPEG' if jpeg else 'PNG'
    sc.render.image_settings.quality=97;sc.view_settings.view_transform='Standard'
    if jpeg:
        sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB'
        g.save_render(str(path),scene=sc)
    else:g.save()
    bpy.data.images.remove(g)
def grain_init():
    global timber
    raw=loadimage(base/'oak.png')
    l=raw[:,:,0]*.5+raw[:,:,1]*.5
    timber=(l-l.mean())/l.std()
def wave(x,y):
    h,w=timber.shape
    x=abs(mod1(.5*x))*(2*w-2);y=abs(mod1(.5*y))*(2*h-2)
    i=mn(w-2,x.astype('i'));j=mn(h-2,y.astype('i'))
    f=x-i;g=y-j
    return (timber[j,i]*(1-f)+timber[j,i+1]*f)*(1-g)+(timber[j+1,i]*(1-f)+timber[j+1,i+1]*f)*g
def grain(x,y):
    return wave(x,y)*.8+.27*wave(1.79*x+1,3.46*y)+.14*wave(2.8*x,8.32*y+.3)
def oak(x,y,col,level=1,strength=1):
    g=grain(x,y)*strength
    return color(level,col)+color(g,(15,12,9))
def bolt(c,x,y,r,steel=False):
    x=x/r;y=y/r;d=circ(x,y);s=circ(x+.28,y-.53)
    c=darken(c,.8*ink(circ(x,y+.2)-1.2,.75))
    q=mix('613523' if not steel else '2e2526','ffc354' if not steel else 'adb2aa',.51+.48*y+.19*blur(d*2))
    q=gleam(q,blur(s*2)*1.5,'fffee2')
    return mix(c,q,ink(d-1,.3))
def star(x,y,r):
    x=abs(x);y=abs(y)
    s=mn(mx(x,y)+mn(x,y)*3.8, abs(x-y)*3+mx(x,y)*2.3)
    return (s-r)*.38
def pin(x,y):
    # classic skittle with a weighted foot and a round head, height 2
    t=np.array([-1,-.98,-.92,-.79,-.64,-.51,-.4,-.32,-.2,.06,.18,.3,.42,.52,.6,.7,.78,.84,.9,.95,.98,1])
    w=np.array([.21,.24,.26,.301,.328,.33,.32,.303,.268,.187,.157,.145,.15,.167,.188,.203,.196,.178,.151,.116,.075,0])
    return mx(abs(x)-np.interp(y,t,w),abs(y)-1)
def wings(x,y):
    # tapered flukes cut into the gilt decoration
    x=mx(x,0)
    a=y-.42*(1-(1-x)**4)+.22*x**6
    f=mx(mx(-x,x-1),abs(a)-.104*(1-x**1.5)-.02)
    a=y-.21*(1-(1-x)**4)+.12*x**4
    return mn(f,mx(mx(.1-x,x-.84),abs(a)-.086*(1-x)-.02))
def gild(c,d,t=0,w=.006,cream=False):
    c=darken(c,.52*ink(d-w,w*4))
    g=mix('e89639' if not cream else 'efb976','fff1a1' if not cream else 'fffbe3',.46+t*.46+.35*blur((d+w)/w))
    return mix(c,g,ink(d,w))
def emblem(c,x,y,scale=1):
    x=x/scale;y=y/scale
    c=gild(c,mn(star(abs(x)-.82,y,.43),star(abs(x)-.6,abs(y)-.62,.13)),y,.023)
    d=pin(x,y)
    c=gild(c,d,y,.018,True)
    return mix(c,'bf3728',ink(mx(d,mn(abs(y-.18),abs(y-.38))-.059),.018))
def paw(x,y):
    s=circ(x*.92,y+.22-.13*cos(x*4))-.441
    s=mn(s,circ((abs(x)-.257)*1.36,y-.55)-.272)
    return mn(s,circ((abs(x)-.664)*1.32,y-.23)-.238)
def enamel(x,y,phase=0):
    return oak(x,y,'bc3825',.97+.075*cos(y*6+phase),.56)
def brass(t,s=0):
    k=.58+.42*cos(t*4-3.4)+.21*sin(t*12-.6)
    k=k+.18*sin(s*26)+.14*sin(s*11)+.27*blur(mod1(s*5-.16)*10)
    c=mix('8c4327','ffce63',k)
    return gleam(c,.72*blur((t-.84)*14)+.8*blur((t-.2)*32)+mx(0,k-.97),'fffbd0')
def finish():
    saveimage(base/'tmp/Wharf.jpg',img)
barrels=[(2.2,-5.2),(2.45,-5.9),(-2.35,-9.1),(2.3,-14.2),(-2.2,-15.4)]
crates=[(-2.2,-4.6,0,.5,-.35),(-2.3,-5.2,0,.42,.35),(-2.15,-4.75,.5,.30,-.30),(2.25,-10.6,0,.5,.36),(2.2,-11.2,0,.4,-.38)]
posts=[-.5-3.4*i for i in range(7)]
def floor_paint():
    for key,sg in [('east',1),('west',-1),('foyer',0)]:
        u,v=xy(key)
        if sg:
            y=.005-23.5*u;l=v*3.732;x=sg*(l+.864);w=.34;length=4
            b=l/w;px=23.5/(2048-10)
        else:
            y=.065+v*8.93;x=9.192*u-4.596;w=.272;length=2.60
            b=(x+4.596)/w;px=9.192/966
        row=np.floor(b);start=length*(row%3)/3.+.092*sin(row*4.48)
        q=(y+start)/length;h=np.floor(q)
        t=.5+.5*sin(7.35*row+h*4.9+sg*1.6)
        field=wave(.86*y+.344*row,x*1.345)
        grainrow=b%1
        across=abs(mod1(b))*w
        along=abs(mod1(q))*length
        d=mn(across,along)
        c=oak(y*.483+row*.775+sg,(x+row*1.137)*.766+sg,'d68a4a',.91+.16*t,.8)
        c+=color(.54*field+sin(b*9)*.19,(8,7,6))
        # Light catches splinters at the worn edge, dark joints and nail pairs.
        j=d+.00185*field
        c=darken(c,.15*blur(j/.024)+.56*blur(j/(px*.78)))
        c=gleam(c,blur((j-px)/(.64*px))*(.29+.10*field+.19*sat(mod1(b)*10)))
        nail=circ(abs(mod1(b-.5))*w-w*.302,along-.054)
        c=darken(c,.62*blur(nail/.009))
        c=gleam(c,.54*blur((nail-.011)/.004)*sat(field+.14))
        if sg:
            # painted lane fillet with gilded compass points at each frame
            m=(y+.5+1.7)%3.4-1.7
            line=abs(l-.079)
            band=oak(y*.51,l*1.2,'9e3824',1,.48)
            band=gleam(band,.97*ink(abs(line-.054)-.006,.011))
            band=gild(band,star(l-.079,m*.46,.037),0,.009,True)
            band=gild(band,(abs(m)-.171)**2*1.5+abs(l-.079)-.005,0,.009)
            c=mix(c,band,ink(line-.074,.009))
            # Warm painterly pools of daylight, cast shadows and contact darkening.
            light=.96+.08*cos(1.85*y-.22)+.08*cos(3.6*l-.7)+.11*blur((l-.42)/.62)
            c*=light[...,None]
            c+=color(blur(abs(sin(y*.924+.52))/.56)*blur((l-1.42)/.7),(27,20,9))
            c=darken(c,.34*blur(l/.042)+.15*smooth((l-3)/.73))
            s=abs(x)-2.9
            c=darken(c,.28*blur(s/.23)+.13*blur((s-.16)/.55))
            c=darken(c,.119*blur((m+.32-.145*s)/.281)*blur((s+.18)/2.1))
            c=darken(c,.18*blur((s-.21)/.167))
            c=darken(c,.16*blur((m+.16-s*.52*sg)/.18)*blur((s-.14*sg)/.75))
            def shadow(dx,dy,w,h,angle=0,r=0):
                nonlocal c
                ax=dx*cos(angle)+dy*sin(angle);ay=-dx*sin(angle)+dy*cos(angle)
                d=rectangle(ax,ay,w,h,r)
                e=rectangle(ax-.104,ay+.096,w+.05,h+.018,r)
                c=darken(c,.70*blur(mx(d,0)/.075)+.24*blur(mx(d,0)/.32))
                c=darken(c,.28*ink(e,.225))
            shadow(s,m,.116,.116,0,.025)
            for a0,b0 in barrels:
                if a0*sg>0:shadow(x-a0,y-b0,.245,.245,0,.245)
            for a0,b0,z,w0,ang in crates:
                if a0*sg>0 and not z:shadow(x-a0,y-b0,w0/2,w0/2,ang,.02)
            shadow(l+.046,y+19,.085,1.46)
            shadow(l,y+17.5,.102,.085)
            c=darken(c,.19*blur((y+18.7)/2))
        else:
            c*= (.89+.13*blur((x+.7)/2.5)+.10*cos(y*.79-.87)+.044*sin(x*2+y*.6))[...,None]
            c+=color(blur((x+.85)/1.8)*blur((y-1)/2.3),(20,23,16))
            d=rectangle(x-1.35,y-1.6,.204,.728,.095)
            e=rectangle(x-1.49,y-1.53,.242,.762,.105)
            c=darken(c,.62*blur(mx(d,0)/.066)+.22*blur(mx(d,0)/.27))
            c=darken(c,.29*ink(e,.159)+.23*blur((y-.055)/.04))
            # Inlaid sighting dots for the approach
            for k in [-3,-2,-1,0,1,2,3]:
                for loc in [.52,3.32]:
                    dy=y-loc; dx=x-.16*k
                    dd=circ(dx,dy)-(.021 if k else .036)
                    if k==0:dd=star(dx,dy,.075)
                    c=mix(c,'773220',ink(dd,.012))
                    c=gleam(c,.42*blur((dd-.009)/.006))
        scratch=wave(x*.71,y*3.5)*.85+field*.39
        c=gleam(c,.51*ink(1.33-scratch,.56)*blur((d-px*1.22)/.008),'ffdc89')
        put(key,c,1.7)
def archwood():
    u,v=xy('girder')
    x=(u-.5)*6.41;y=(v-.5)*.62 # front face, bevels and top/bottom in one wrap
    c=oak(x*.5,y*1.32+.82,'934929',1+.2*sin(y*12),1.02)
    c=darken(c,.29*blur((abs(x)-2.89)/.18)*blur((y+.14)/.092)+.35*smooth((-y-.09)/.08))
    c=gleam(c,.28*blur((y-.104)/.013)+.13*blur((y+.101)/.012))
    d=rectangle(x,y,3.13,.088,.055)
    c=darken(c,.49*blur((d+.009)/.008))
    c=gleam(c,.48*blur(d/.004))
    # center scroll inlay
    c=gild(c,mn(star(x,y,.106),mx(wings((abs(x)-.143)/.60,(y+.039)*5.6),.123-abs(x))),y*9,.008)
    for off in (2.84,2.97):c=bolt(c,abs(x)-off,y,.024)
    fleck=wave(x*1.96,2.53*y+.684)+.34*wave(x*4,2.53*y+.18)
    c=gleam(c,.68*ink(1.21-fleck,.32)*blur((abs(y)-.109)/.011),'ffc05f')
    put('girder',c)
    u,v=xy('post')
    z=v*3.50;p=4*u;f=mod1(p);ang=2*pi*u
    light=.92+.195*cos(ang-1.7)+.045*sin(z*4)+.074*v
    c=oak(z*.77+.4,u*1.12+.64,'a6542b',light,1.05)
    c=darken(c,.27*blur((abs(f)-.49)/.09)+.29*blur(z/.36)+.37*blur((z-3.50)/.47))
    c=gleam(c,.39*blur((f+.428)/.033)*(.7+.32*wave(z,u*2)))
    for b,h in [(.14,.134),(3.366,.132)]:
        g=(z-b)/h
        c=darken(c,.59*blur(mx(abs(g)-.94,0)/.28))
        k=.46+.32*cos(ang-1.29)+.125*g+.11*wave(z*3,u*3)+.2*blur((abs(f)-.413)/.05)
        a1=mix('20303d','639696',k)
        a1=gleam(a1,.58*blur((g-.874)*22)+.27*blur((g+.88)*22),'ffe6b1')
        a1=darken(a1,.74*smooth((abs(g)-.85)/.16))
        a1=bolt(a1,(abs(f)-.215)*.231,z-b,.026)
        c=mix(c,a1,ink(abs(g)-1,.039))
    c=darken(c,.32*blur(z/.056))
    # twisted hemp collar, 3 turns
    c=darken(c,.55*blur(mx(0,abs(z-2.784)-.079)/.052))
    b=(z-2.695)/.063
    r=mod1(b-.5)
    cord=mod1(23*u+.61*r)
    k=.77+.21*cos(ang-1.5)+.24*r-.58*sq(2*r)-.26*blur((.5-abs(cord))/.126)+.16*sin(6.28*cord)
    rope=mix('682a18','ffdb82',k)
    rope=gleam(rope,.5*blur((r-.21)*8)*blur(cord*4),'fff4c4')
    c=mix(c,rope,ink(abs(b-1.5)-1.5,.12))
    c=darken(c,.12*blur((z-.28)/.27)+.12*blur((z-3.19)/.13))
    # scuffed corners fade to the colour under the varnish
    w=wave(1.55*z,u*7)
    c=gleam(c,.59*ink(1.37-w,.49)*blur((abs(f)-.391)/.048)*smooth(8*(z-.245))*smooth(7*(2.72-z)),'ffbe68')
    put('post',c)
    u,v=xy('prop')
    x=.614*u;y=.585*v
    # coordinate y grows down from the top corner
    d=mn(x,y)
    dist=circ(x-.64,y-.632)-.56
    c=oak(x*.97-y*.78,y+x,'763822',.78+.29*u+.12*v,.87)
    c=darken(c,.38*blur(d/.055)+.33*blur(dist/.024))
    e=mx(.048-d,.036-dist)
    c=mix(c,enamel(x,y),ink(e,.004))
    c=gild(c,abs(e)-.008,v,.005)
    c=bolt(c,x-.112,y-.106,.032)
    put('prop',c)
    for name in ('rail','bumper','fascia'):
        u,v=xy(name);x=3.25*u
        c=oak(x*.59,v*.46,'a65b31',1,.96)
        c=darken(c,.34*blur(rim(u)/.036)+.34*blur(v/.35))
        c=gleam(c,.48*blur((v-.749)/.039))
        if name=='rail':
            c=darken(c,.44*blur((v-.29)/.022))
            c=gleam(c,.43*blur((v-.825)/.069)*ink(1.045-wave(x*2,v),.54),'ffd37e')
            c=gleam(c,.35*blur((v-.32)/.02))
        if name=='bumper':
            c=mix(c,enamel(x,v*.49),.85)
            c=darken(c,.48*blur(v/.35)+.45*blur(rim(u)/.02))
            c=gleam(c,.91*ink(abs(v-.828)-.035,.015),'fff4c3')
            c=gleam(c,.72*blur((v-.72)/.032))
            c=bolt(c,rim(u)*3-.056,(v-.53)*.21,.014)
        if name=='fascia':
            c=darken(c,.46-.35*blur((v-.9)*12))
        put(name,c)
def tackle():
    # Round porcelain bulbs and blackened brass holders.
    u,v=xy('bulb')
    c=mix('ffa332','ffffdd',.22+.86*sin(pi*v)+.13*sin(2*pi*u))
    c=gleam(c,blur((v-.55)*4)*blur((u-.36)*11),'ffffff')
    put('bulb',c,.55)
    u,v=xy('socket')
    c=mix('321a1b','98542c',.4+.32*cos(6*pi*u+1)+.23*v)
    c=mix(c,brass(v,u),.89*ink(abs(v-.3)-.084))
    put('socket',c)
    # Life rings. Canvas folds, knotted cream tape, a woven golden grab line.
    u,v=xy('float'); a=2*pi*u;b=2*pi*v
    t=mod1(4*u-.5)
    l=.76+.25*sin(a)*cos(b)+.17*sin(b)+.07*cos(a)*cos(b)+.09*blur((cos(b)-.45)*5)
    l-=.22*blur((v-.5)/.16)
    edge=abs(t)
    f=.034*sin(t*76+2*sin(3*b))+.023*wave(u*5,v*3)
    c=color(l+.05+f,'ed402a')
    c=darken(c,.24*blur((edge-.168)/.028))
    stripe=color(l+.13+f,'fff4cf')
    stripe=darken(stripe,.31*blur((edge-.157)/.008))
    stripe=gleam(stripe,.53*blur((edge-.147)/.01))
    c=mix(c,stripe,ink(edge-.16))
    c=gleam(c,.31*blur((v-.21)/.021)*blur(sin(3*a+.42)/.55),'ffdfae')
    c=darken(c,.6*blur((rim(v)-.031)/.033))
    line=mod1(u*87+3*mod1(v))
    rope=mix('854621','ffdf90',.93-.46*sq(line*2)-.41*sq(mod1(v)/.043)+.12*sin(a))
    c=mix(c,rope,ink(rim(v)-.038,.01))
    put('float',c,2.9)
def goods():
    u,v=xy('drum')
    a=2*pi*u;x=1.82*u;y=.68*v
    p=mod1(16*u)
    light=.91+.22*cos(a-1.35)+.18*(v-.5)-.32*blur(v/.158)-.125*blur((v-1)/.124)
    c=oak(y*1.6,x,'b56e37',light+.08*sin(37*np.floor(16*u+.5)),1.05)
    c=mix(c,enamel(y*1.6,x)*light[...,None],ink(abs(y-.34)-.19))
    X=mod1((u-.125)*4)*.46;Y=y-.34
    c=gild(c,mn(star(X,Y,.109),star(abs(X)-.145,Y,.031)),Y*6,.008)
    c=darken(c,.49*blur((.5-abs(p))/.05))
    c=gleam(c,.38*blur((p+.432)/.041))
    for k in [.12,.54]:
        f=(y-k)/.031
        c=darken(c,.47*blur(mx(0,abs(f+.24)-.93)/.42))
        kk=.54+.27*cos(a-1.5)+.22*cos(5*a)+.19*blur(mod1(u*6-.15)*9)+.085*wave(x*2,y*8)
        band=mix('36303b','91a5a0',kk)
        band=gleam(band,.83*blur((abs(f)-.79)*15),'ffcf73')
        band=gleam(band,.34*blur((f-.86)*8),'fff9eb')
        band=darken(band,.42*blur((f+.92)*9))
        band=bolt(band,mod1(u*12)*.15,y-k,.013)
        c=mix(c,band,ink(abs(f)-1,.15))
    for k in [.027,.652]:
        f=(y-k)/.015
        c=darken(c,.52*blur((f+1)/.65))
        c=mix(c,brass(f*.5+.5,u),ink(abs(f)-1,.18))
    c=darken(c,.45*blur(v/.042))
    put('drum',c,2.2)
    u,v=xy('head')
    x=2*u-1;y=2*v-1;r=circ(x,y)
    c=oak(x*.6,y*.54,'c88147',1+.056*sin(np.floor(y*3.2)*43),.84)
    c=darken(c,.38*blur(mod1(y*3.2)/.041))
    c=darken(c,.67*blur((r-.844)/.098))
    c=mix(c,oak(x,y,'d1894f',.95,.88),ink(.857-r))
    c=gleam(c,.53*blur((r-.893)/.031))
    c=darken(c,.76*ink(mn(abs(r-.565)-.02,paw(x*2.06,y*2.06))))
    put('head',c,2)
    for name in ['chest','lid']:
        u,v=xy(name);x=u-.5;y=v-.5
        d=mn(rim(u),rim(v))
        c=oak(v*1.4,u+.7,'c3854f',.94+.19*y+.048*sin(27*np.floor(5*u)),.99)
        k=mod1(u*5)
        c=darken(c,.48*blur(k/.043))
        c=gleam(c,.55*blur((k-.069)/.052))
        if name=='chest':
            g=mx(abs(x)-.16,abs(y-.313)-.045)
            g=mn(g,circ(abs(x)-.16,y-.313)-.045)
            c=gleam(c,.84*blur((g-.012)/.01))
            c=darken(c,ink(g,.012)*.85)
            c=darken(c,.68*ink(mn(pin(x/.226,(y+.061)/.226),star(abs(x)-.207,y+.056,.107))))
            c=darken(c,.62*ink(abs(circ(x,y+.061)-.307)-.008))
        else:
            diag=mn(abs(x+y),abs(x-y))-.071
            c=darken(c,.59*blur(diag/.029))
            c=mix(c,oak((x+y)*.74,(x-y)*.88,'e3aa63'),ink(diag))
            c=gleam(c,.71*blur((diag+.008)/.009))
        c=darken(c,.64*blur((d-.102)/.039))
        b=oak(np.where(abs(y)>abs(x),x,y),d*2,'e0a262',1+.11*y)
        b=darken(b,.36*blur((abs(x)-.394)/.008))
        b=bolt(b,abs(x)-.437,abs(y)-.437,.018,True)
        c=mix(c,b,ink(d-.096))
        c=gleam(c,.54*blur((d-.022)/.013)+.52*blur((d-.086)/.012))
        c=darken(c,.36*blur(d/.023)+.52*blur(v/.159))
        put(name,c,2.4)
def decor():
    tackle();goods()
    bowling()
def ballpaint():
    for i,(name,basecol) in enumerate([('cherry','e72e28'),('lagoon','13868d'),('lemon','fdb41d')]):
        u,v=xy(name)
        theta=2*pi*u-pi;lat=(v-.5)*pi
        x=sin(theta)*cos(lat);y=cos(theta)*cos(lat);z=sin(lat)
        dx=-.46*x+.44*y+.764*z
        p=x*.68+z*.64+.13*y+.45
        h=wave(p*.73,y*.52-z*.35+i)
        l=.73+.30*dx+.29*z-.126*blur((z+.66)/.184)
        f=.25*y+.39*z-.13*x+.43
        pearl=wave(f,p*.75+z*.13+.035*h+.33*i)
        swirl=blur((sin(p*11+.63*h+i)+.68)/.26)
        c=color(l,basecol)
        c+=color((pearl*.57+.21*h+.94*swirl),[[11,8,6],[5,12,13],[11,10,5]][i])
        c=gleam(c,.07+.15*blur((dx-.96)/.32),'ffecd8')
        c=mix(c,['650e1f','0d2638','86271a'][i],.69*smooth((-.19-z)*1.4))
        c=gleam(c,.26*blur((z+.71)*6),'ffbd63')
        c=darken(c,.56*smooth((-z-.73)/.24))
        c=gleam(c,.32*blur((x+.52)*4)*blur((z-.84)*6),'fff2c0')
        c=gleam(c,.44*blur((x-.85)*11)*blur((z-.39)*3)+.28*blur((x+.84)*12)*blur((z-.28)*4),'ffeeab')
        # soft reflection of sky and a pair of small highlights
        for nx,ny,nz in [(-.61,.422,.669),(.34,-.608,.717)]:
            r=sqrt(sq(x-nx)+sq(y-ny)+sq(z-nz))
            c=gleam(c,.37*blur(r/.245)+.42*blur(r/.093),'fff4d9')
            c=gleam(c,ink(r-.063,.036),'fffde9')
        c=gleam(c,.83*blur((x+.419)*23)*blur((y-.52)*19)*blur((z-.746)*20),'fffde9')
        # Hand-painted finger bores in spherical coordinates, oriented toward the rack front
        for xx,yy,rr in [(-.192,.83,.106),(.194,.83,.106),(.014,.432,.126)]:
            ang=xx-.37+i*.211
            zz=yy+.38-i*.019
            nx=sin(ang)*sin(zz);ny=cos(ang)*sin(zz);nz=cos(zz)
            r=circ(circ(x-nx,y-ny),z-nz)/rr
            c=gleam(c,.71*blur((r-1.09)/.175),'ffe6ac')
            c=darken(c,.25*blur((r-.98)/.16))
            c=mix(c,mix('200e1b',basecol,.15+.50*sat((z-nz)*16)*r),ink(r-.945,.155))
        put(name,c,1.2)
def rackpaint():
    for name in ['cart','end']:
        u,v=xy(name)
        l=1.59 if name=='cart' else .217
        x=(u-.5)*l;y=(v-.5)*.395
        field=wave(x*1.56,v*1.07)
        c=enamel(x*1.4+.056*field,v*.74)
        c*= (.84+.235*v+.067*cos(x*11)+.06*field)[...,None]
        c=gleam(c,.23*blur((abs(x)-.725)*31)+.32*blur((v-.93)/.013))
        c=darken(c,.58*blur(v/.144)+.45*blur((1-v)/.087))
        if name=='cart':
            crest=circ(x*.88,y)
            c=gild(c,abs(rectangle(x,y,.713,.16,.063))-.002,y,.005)
            for k in (0,1,2):
                t=sat((abs(x)-.10)/[.50,.417,.355][k])
                e=(y+.046-.046*k)-(.068+.018*k)*t*t
                w=.012*(1-t**2)+.005
                dd=mx(abs(e)-w,abs(x)-[.60,.517,.455][k]+.56*e)
                c=gild(c,dd,y*3,.004,True)
            c=gild(c,crest-.176,y*6,.006)
            c=mix(c,'a7201c',ink(crest-.163,.004))
            c=gleam(c,.39*blur((crest-.152)/.003))
            c=emblem(c,x*.88,y,.110)
            c=bolt(c,abs(x)-.652,abs(y)-.109,.010)
        else:
            # matching enamel on the curved ends
            c=gild(c,star(x,y,.084),y,.005,True)
            c=gild(c,star(x,abs(y)-.112,.024),y,.005)
        edgewear=.4*blur((rim(v)-.048)/.03)*ink(1.17-wave(x*4+.874,v*2),.62)
        c=gleam(c,edgewear,'ffd77f')
        common=color(.855+.19*v,'b13521')
        common=darken(common,.57*blur(v/.15)+.49*blur((1-v)/.095))
        c=mix(c,common,blur(rim(u)*l/.037))
        put(name,c)
    u,v=xy('bath')
    y=(u-.5)*1.462;x=(v-.5)*.328
    c=oak(y*1.2,x*1.5+.23,'663424',.86,.57)
    c=mix(c,brass((abs(x)-.088)/.027,u),ink(abs(abs(x)-.102)-.014,.005))
    c=darken(c,.39*blur((abs(x)-.125)*38)+.29*blur((abs(y)-.61)*17))
    for by in [-.20,.15,.5]:
        r=circ(y-by,x)
        c=darken(c,.74*blur(r/.126)+.44*blur(r/.063))
    c=gleam(c,.58*blur((abs(x)-.122)*205))
    put('bath',c)
    u,v=xy('gold')
    c=brass(v,u)
    c+=color(wave(u*4,v*2)*3,(1,1,1))
    put('gold',c)
def crownheight(x):
    return .382+.074*np.cos(x*2.)+.21*np.exp(-sq(x/.457))+.031*np.cos(x*8.)*np.exp(-sq(x/.8))
def pinpaint():
    u,v=xy('arch')
    x=(u-.5)*2.26;y=v*.6975
    d=mn(crownheight(x)-y,mn(y,1.13-abs(x)))
    c=enamel(x*.86,y*1.4)
    c*= (.89+.13*cos(x*3.14)+.14*sin(y*5))[...,None]
    c=darken(c,.5*blur((d-.055)/.042))
    c=gild(c,abs(d-.083)-.006,y,.006)
    c=gild(c,mn(star(abs(x)-.444,y-.22,.148),star(abs(x)-.645,y-.265,.045)),y,.007,True)
    # logo with side wings
    X=abs(x);Y=y-.338
    c=gild(c,mx(wings((X-.641)/.309,(y-.14)*5.1),.636-X),y,.009)
    c=gild(c,pin(x/.222,Y/.222),y*2,.009,True)
    c=mix(c,'be2b21',ink(mx(pin(x/.222,Y/.222),mn(abs(Y-.091),abs(Y-.046))-.014),.009))
    c=mix(c,brass(1-sat(d/.056),u),ink(d-.055,.007))
    put('arch',c)
    u,v=xy('column')
    c=oak(v*2,u,'f6b953',1,.54)
    c=darken(c,.51*blur(v/.17)+.35*blur((1-v)/.15))
    c=darken(c,.29*blur((abs(u-.5)-.235)/.037))
    c=gleam(c,.69*blur((abs(u-.5)-.32)/.051))
    for y in [.11,.85,.945]:
        c=mix(c,brass((v-y)*17+.5,u),ink(abs(v-y)-.031))
    c=bolt(c,u-.5,(v-.855)*4.62,.089)
    put('column',c)
    u,v=xy('side')
    c=oak(u*1.38,v*.86,'99502b',.78+.24*v,.92)
    c=darken(c,.48*blur(v/.182)+.27*blur(mod1(v*6)*28))
    c=gleam(c,.43*blur((mod1(v*6)-.081)*25))
    c=mix(c,enamel(u*2,v),.9*ink(abs(v-.74)-.172))
    c=gild(c,abs(abs(v-.74)-.15)-.009,v,.012)
    c=gild(c,star(mod1(u*5)*.58,v-.74,.099),v,.009)
    put('side',c)
    u,v=xy('plain')
    c=oak(v*.97+np.floor(u*8)*.55,u*1.29,'703d28',.74+.39*v,.97)
    c=darken(c,.27*blur(mod1(u*8)*19))
    c=gleam(c,.38*blur((mod1(u*8)-.06)*24))
    c=bolt(c,mod1(u*8),abs(v-.5)*6-.5*5,.069)
    y=v-.55;x=1.22*(u-.5)
    c=darken(c,.29*blur((v-.04)*15)+.33*blur((v-.966)*30))
    d=circ(x,y)
    c=mix(c,'973824',ink(d-.29))
    c=gild(c,abs(d-.284)-.009,y,.013)
    c=gild(c,mn(paw(x*3.86,y*3.86),star(abs(x)-.4,y,.086)),y,.011,True)
    put('plain',c)
    u,v=xy('dark')
    c=oak(u,v,'372031',.72+.37*blur((v-.23)/.12)+.11*sin(u*102),.22)
    c=darken(c,.48*blur(rim(u)*6))
    c=mix(c,'533746',.62*ink(abs(v-.268)-.032))
    c=gleam(c,.1*blur((v-.294)*99))
    put('dark',c)
def bowling():
    ballpaint();rackpaint();pinpaint()
