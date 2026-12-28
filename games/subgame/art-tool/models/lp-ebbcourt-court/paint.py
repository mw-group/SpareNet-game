"""UV paint. Coordinates within each panel run from the bottom left upwards.
Each swatch owns its own bleed, included in the dimensions below."""
import numpy as np
import bpy
from math import pi
from numpy import sin,cos,exp,sqrt,arctan2,maximum as mx,minimum as mn
T=2*pi
tiles={
'ball': (0,0,556,352), 'shell':(556,0,468,190),
'eye':(556,190,176,162), 'hand':(732,190,164,162),'leg':(896,190,128,162),
'star':(0,352,268,268), 'red':(268,352,174,268),'teal':(442,352,174,268),'cream':(616,352,174,268),'light':(790,352,234,268),
'log':(0,620,502,198),'end':(502,620,156,156),'rim':(502,776,156,42),'pad':(658,620,176,198),'bucket':(834,620,190,198),
'palm':(0,818,448,116),'ivory':(0,934,372,90),'cord':(372,934,220,45),'twine':(372,979,220,45),
'band':(448,818,266,70),'sash':(448,888,266,46),'knot':(592,934,90,90),'metal':(682,934,136,90),
'mat0':(818,818,103,206),'mat1':(921,818,103,206),'wrap':(714,818,104,116)
}
def uv(tile,a,b):
    x,y,w,h=tiles[tile]
    return ((x+6.5+(w-13)*a)/1024.,(y+6.5+(h-13)*b)/1024.)
def sat(x):return np.clip(x,0.,1.)
def smooth(x):
    x=sat(x)
    return x*x*(3.-2.*x)
def S(d,w=.01):return smooth(.5+d/(2*w))
def g(d):return exp(-d*d)
def dot(x,y,w,h=None):return exp(-(x/w)**2-(y/(h or w))**2)
def rad(x,y):return sqrt(x*x+y*y+1e-12)
def col(k):
    return np.array(list(bytes.fromhex(k)),dtype=np.float32) if isinstance(k,str) else np.asarray(k)
def mix(a,b,t):return col(a)+(col(b)-col(a))*sat(t)[...,None]
def shade(a,v):return col(a)*np.asarray(v)[...,None]
def tint(c,k,v):return c+col(k)*np.asarray(v)[...,None]
def ramp(t,*keys):
    c=col(keys[0][1])
    for (x,a),(y,b) in zip(keys,keys[1:]):
        c=mix(c,b,smooth((t-x)/(y-x)))
    return c
def stripe(d,r,w=.006):return S(r-abs(d),w)
def disk(x,y,w,h=None,aa=.025):return S(1-rad(x/w,y/(h or w)),aa)
def segment(x,y,x1,y1,x2,y2):
    t=sat(((x-x1)*(x2-x1)+(y-y1)*(y2-y1))/((x2-x1)**2+(y2-y1)**2))
    return rad(x-x1-t*(x2-x1),y-y1-t*(y2-y1))
def flower(c,x,y,a=0,leaves=True,aa=.03):
    # Five curling plumeria petals, including throat, rim light and overlapping leaflets
    if leaves:
        for ang in [a+.92,a-1.45,a-1.98]:
            u=x*cos(ang)+y*sin(ang)
            v=-x*sin(ang)+y*cos(ang)
            m=(1-((u-.69)/.65)**2)*.26-abs(v-.07*sin(4*u))
            l=mix('337967','a4c44c',.55*u+.2+v)
            l=mix(l,'e9e78e',.6*g((v-.07*sin(4*u))/.031))
            c=mix(c,l,S(m,aa))
    d=rad(x,y)
    a=arctan2(y,x)-a-.33*d
    b=(a+pi/5)%(T/5)-pi/5
    u=d*cos(b)
    v=d*sin(b)
    r=rad((u-.43)/.61,v/(.355+.1*u))
    m=1-r
    c=mix(c,'812e36',.54*S(m+.06-y*.045,aa*2))
    p=mix('ff9523','fff0b7',smooth((d-.07)*1.52+.36*v))
    p=mix(p,'fffef1',.85*smooth(d+v*2-.1))
    p=mix(p,'ef9739',(.36+.45*sat(-v*4))*g((r-1)/.145))
    p=mix(p,'ffffff',.75*g((v-.18)/.13)*g((u-.68)/.34))
    p=mix(p,'c64b12',g(d/.22))
    p=mix(p,'fff675',dot(x+.025,y-.04,.115))
    return mix(c,p,S(m,aa*1.8))
def sunset(c,x,y,aa=.03):
    # match jersey's sun and curling breakers
    for angle in np.linspace(.12,pi-.12,7):
        u=cos(angle);v=sin(angle)
        d=segment(x,y,.78*u,.78*v,.9*u,.9*v)
        c=mix(c,'fa9c20',S(.046-d,aa))
    d=rad(x,y)
    wav=.087*sin(5*x-.7)
    sun=mix('ff7a24','ffdc34',y*1.7)
    sun=mix(sun,'fff898',.65*g((d-.57)/.036))
    c=mix(c,sun,S(.62-d,aa)*S(y-wav-.035,aa))
    for i,yy in enumerate([.12,.405]):
        l=1-abs(x)*(1+i*.17)
        w=.123*sat(l*3.6)
        d=y+yy-wav
        ink=mix('116181' if i else '15899a','2ad3cd' if not i else '41babc',.5+d*4)
        ink=mix(ink,'bbfff2',.6*g((d-w+.026)/.032))
        c=mix(c,ink,S(w-abs(d),aa)*S(l,aa))
    return c
def ball(u,v):
    lat=(v-.5)*pi
    # flutter through a quarter turn between pole patches
    q=(u-.5)*6-.71*sin(lat)
    p=(q+.5)%1-.5
    d=(.5-abs(p))*mx(.05,cos(lat))
    yellow=(np.floor(q+.5)%2)==0
    c=mix('ffe02b','ac2167',np.logical_not(yellow))
    c=mix(c,'fffc92',.23*yellow*g(p/.33))
    c=mix(c,'ed407e',.5*(1-yellow)*g(p/.37))
    for n in [1]:
        dx=(u-.5*n+.5)%1-.5
        # cream painted sash on a single gore
        x=(dx*T-.71*pi/3*sin(lat))/.46
        y=lat/.45
        a=.115*sin(x*3+.3)
        m=(1.49-abs(y-.17-a))-.34*x*x
        c=mix(c,'ea782a',S(m+.06,.025)*S(.5-abs(x*.5),.03)*.7)
        c=mix(c,'fff1c1',S(m,.027)*S(1.04-abs(x),.04))
        c=sunset(c,dx*T/.368-.27,(lat-.129)/.375,.034)
        c=flower(c,(dx*T+.196)/.266,(lat+.242)/.27,1.2,aa=.044)
    c=flower(c,((u+.5)%1-.5)*T/.33,lat/.35,1.11,aa=.035)
    # 3D sun wrap, band of cool sand bounce at the bottom
    l=cos(lat)*cos(T*(u-.408))*.41+sin(lat)*.78
    c=shade(c,.76+.26*smooth((l+.78)/1.35))
    c=mix(c,'6d1546',.28*smooth(-l+.07))
    c=tint(c,[27,17,22],g((lat+1.28)/.28))
    c=shade(c,1-.09*g(d/.072)-.32*g(d/.014))
    c=tint(c,[38,35,25],g((d-.028)/.016)*(.7+.26*np.sign(p)))
    # pearl lacquer glare, curved and broken into dabs
    for uu,k in [(.405,1),(.885,.68)]:
        x=(u-uu)*T
        y=lat-.70+.28*x+.4*x*x
        c=mix(c,'fff8ec',k*(.28*dot(x,y,.43,.27)+.44*dot(x,y,.216,.073)+.63*dot(x+.22,y-.015,.049,.043)+.42*dot(x-.258,y+.02,.053,.031)))
    c=mix(c,'fff5e8',.16*dot((u-.612)*T,lat+.19,.05,.34))
    r=(.5-abs(v-.5))*pi
    c=shade(c,1-.24*g((r-.258)/.026))
    patch=mix('e7aa91','fff7dc',.32+v+.22*cos(T*u)*r/.26)
    patch=mix(patch,'a55757',.45*g((r-.251)/.012))
    patch=mix(patch,'ffffff',.8*g((r-.222)/.018))
    patch=mix(patch,'b35d50',.5*g((r-.178)/.009))
    c=mix(c,patch,S(.248-r,.01))
    return c
def shell(u,v):
    a=(u-.5)*T
    x=a
    # carapace with a wavy raised lip and a buttery underbelly
    y=v
    edge=.570+.03*cos(7*a)-.03*cos(3*a)+.052*g(x/.40)
    d=y-edge
    lower=ramp(v,(0,'95253b'),(.18,'de5030'),(.4,'ff9951'),(.54,'ffd07c'),(.68,'ffa642'))
    lower=mix(lower,'ffe4a1',.66*dot(x,y-.4,.75,.29))
    lower=mix(lower,'b74028',.3*g((abs(a)-.33-y*.84)/.024)*g((v-.18)/.16))
    upper=ramp(d,(0.,'e53623'),(.045,'ff7640'),(.12,'fb3d31'),(.34,'ff6851'),(.54,'ff9260'))
    c=mix(lower,upper,S(d,.009))
    c=shade(c,.95+.055*cos(a)-.25*g((d+.012)/.037))
    c=mix(c,'ffb65b',.93*g((d-.033)/.019))
    c=mix(c,'9b203d',.62*dot(abs(x)-.468,y-.742,.135,.084))
    for i in range(18):
        xx=.9+i*.128
        yy=.76+.077*sin(23*i)
        c=mix(c,'ffb955',(.35+.38*cos(36*i))*disk(abs(x)-xx,y-yy,.046+.03*sin(4*i),.029+.012*sin(3*i),.18))
    c=mix(c,'ffceb1',.77*dot(abs(a)-1.18,y-.862,.156,.046)+.72*dot(abs(a)-1.42,y-.824,.045,.025))
    # dimpled cheeks
    c=mix(c,'ff5a39',.87*dot(abs(x)-.505,v-.451,.19,.087))
    for xx,yy in [(.42,.47),(.52,.488),(.59,.443)]:
        c=mix(c,'bd3531',.8*disk(abs(x)-xx,v-yy,.024,.017,.19))
    # open laughing crescent
    w=abs(x)/.353
    hi=.49+.039*w*w
    lo=.31+.22*w*w
    d=mn(hi-v,v-lo)
    c=mix(c,'fff4bd',.82*g((d+.037)/.032)*S(.47-v,.03))
    c=mix(c,'b53f27',S(d+.024,.019))
    mouth=mix('431229','972441',sat((hi-v)*5))
    mouth=mix(mouth,'ff6866',S(.365-.55*(x-.04)**2-v,.009))
    mouth=mix(mouth,'ffaaa0',.62*dot(x-.046,v-.354,.075,.012))
    mouth=mix(mouth,'fff3d2',S(v-hi+.049-.44*x*x,.007))
    c=mix(c,mouth,S(d,.009))
    c=mix(c,'8c2e22',.88*disk(abs(x)-.345,v-.541,.028,.023,.29))
    return c
def eye(u,v):
    x=(u-.5)*T
    y=(v-.58)*3
    c=ramp(v,(0,'842535'),(.3,'ee3021'),(.7,'ff6745'),(1,'ffab54'))
    r=rad(x/1.07,y/.874)
    c=mix(c,'a4222a',.9*S(1.2-r,.045))
    c=mix(c,'ffe4ac',S(1.09-r,.04))
    c=mix(c,'fffbe5',S(.972-r,.04))
    r=rad((x+.05)/.817,(y+.014)/.747)
    iris=ramp(y,(-.95,'ffe296'),(-.70,'d56420'),(-.35,'772e20'),(.03,'391726'),(.84,'37142e'))
    iris=mix(iris,'220f23',S(.737-r,.03))
    iris=mix(iris,'664764',.44*dot(x,y-.55,.9,.32))
    iris=mix(iris,'230c21',S(r-.922,.04))
    c=mix(c,iris,S(1-r,.035))
    c=mix(c,'ffffff',disk(x+.31,y-.37,.286,.244,.083)+disk(x-.34,y+.245,.113,.104,.17))
    return c
def hand(u,v):
    x=u-.5
    y=v
    d=y-(.58+.047*cos(19*x)-.034*sin(38*x))
    c=ramp(y,(0,'832146'),(.22,'db2436'),(.45,'ff4930'),(.69,'ff8640'),(.99,'ffc56b'))
    c=mix(c,ramp(y,(.52,'ff9a40'),(.85,'ffdb81'),(1,'fff6d8')),S(d,.015))
    c=shade(c,1-.24*(abs(x)*2)**2-.33*g((x+.035)/.07)*smooth((y-.33)*3))
    c=mix(c,'ffbe74',.64*dot(x-.18,y-.51,.122,.16))
    c=mix(c,'fff8d5',.8*dot(x-.21,y-.62,.085,.055)+.82*dot(x-.34,y-.66,.026))
    c=mix(c,'ff7441',.97*disk(x-.29,y-.775,.031,.036,.2))
    c=mix(c,'fff5b8',.74*dot(x+.35,y-.65,.083,.106))
    return c
def leg(u,v):
    c=ramp(v,(0,'902038'),(.16,'ec3927'),(.39,'ff6030'),(.48,'ff7540'),(.504,'ce3026'),(.6,'f34b2d'),(.79,'ff6d35'),(.94,'ff9240'),(1,'d54c25'))
    c=shade(c,.67+.33*sat(sin(u*pi))**1.6)
    c=mix(c,'a41733',.61*g((v-.49)/.046))
    c=mix(c,'ff9d47',.41*g((v-.437)/.022))
    c=mix(c,'ffb477',.57*g((u-.65)/.081)*g((v-.35)/.43))
    c=mix(c,'ffd58b',.6*dot(u-.41,v-.369,.083,.071)+.64*dot(u-.46,v-.719,.085,.097))
    return c
def star(u,v):
    x=(u-.5)*2.06
    y=(v-.5)*2.06
    ang=arctan2(y,x)
    r=rad(x,y)
    a=(ang+pi/5)%(T/5)-pi/5
    s,t=r*cos(a),r*sin(a)
    edge=abs(t)+mx(0,s-.368)*.15+mx(0,s-.84)**2*4
    c=ramp(edge,(0,'ffb35c'),(.052,'ff9748'),(.148,'ff7840'),(.204,'fb5936'),(.29,'be3938'),(.35,'8d3046'))
    c=mix(c,'ffb74a',.6*g((r-.81)/.17)*g(t/.18))
    c=mix(c,'ff7635',.76*smooth((.4-r)*5))
    c=mix(c,'9b3542',.47*smooth((r-.922)*14))
    c=shade(c,.96+.052*y-.054*x)
    def pearl(c,x,y,w,h,light):
        d=rad(x/w,y/h)
        c=mix(c,'b43425',.73*g(rad(x/w,(y+.022)/h)/1.12))
        c=mix(c,'fff6aa',.48*g((d-1.06)/.142))
        p=mix('f57d27',light,sat(.88-.55*d+.65*y/h-.33*x/w))
        p=mix(p,'fff9bb',.96*dot(x+.25*w,y-.38*h,w*.5,h*.37))
        return mix(c,p,S(1.-d,.12))
    c=pearl(c,x,y,.059,.059,'ffe989')
    for i,(s0,w) in enumerate([(.152,.078),(.365,.061),(.536,.058),(.69,.049),(.817,.034)]):
        u0,v0=(s-s0),t
        c=pearl(c,u0,v0,w*(1.24 if not i else 1),w*(.85 if not i else .94),'fff299')
    for j in range(9):
        w=.009+.007*(.5+.5*cos(j*5))
        a=.26+j*.072
        dy=.146-a*.069+.012*sin(j*8)
        c=mix(c,'ffe984',.8*disk(s-a,abs(t)-dy,w,w,.41))
    sx,sy=(u-.864)/.109,(v-.849)/.109
    dist=rad(sx,sy)
    groove=dist*sin((arctan2(sy,sx)+pi/5)%(T/5)-pi/5)
    under=mix('ab3c34','ec7641',.9-.5*dist)
    under=mix(under,'ffc869',.77*g(groove/.112))
    under=mix(under,'8b2933',.64*g(groove/.037))
    c=mix(c,under,S(1.14-dist,.034))
    return c
swatches={k:globals()[k] for k in ['ball','shell','eye','leg','hand','star']}
def atlas():
    rng=np.random.default_rng(26)
    buf=np.zeros((1024,1024,4),np.float32)
    buf[:]=[.6,.38,.29,1.]
    ss=2
    for name,(x,y,w,h) in tiles.items():
        if name not in swatches:continue
        v,u=np.mgrid[:h*ss,:w*ss].astype(np.float32)
        u=sat(((u+.5)/ss-6.5)/(w-13))
        v=sat(((v+.5)/ss-6.5)/(h-13))
        rgb=swatches[name](u,v).reshape(h,ss,w,ss,3).mean(axis=(1,3))
        rgb+=rng.normal(0,1.38 if name not in ['twine','band','ivory','mat0','mat1','shell','red','teal','cream','pad'] else 2.36,size=(h,w,1))
        buf[y:y+h,x:x+w,:3]=sat(rgb/255.)
    img=bpy.data.images.new('Tidelands',1024,1024,alpha=False)
    img.pixels.foreach_set(buf.ravel())
    img.update()
    import os
    img.filepath_raw=os.path.abspath('tmp/tide.jpg')
    img.file_format='JPEG'
    img.save(quality=99)
    return img

def grain(u,v,dark,light,knots):
    t=v+.012*sin(u*18+sin(v*22))+ .004*sin(39*u-8*v)+.006*sin(v*42+u*10)
    for a,b,r in knots:
        x,y=(u-a)/r,(v-b)/(r*1.5)
        t+=.042*y*exp(-.14*x*x-y*y*.64)
    phase=t*T*10+sin(11*t+17*u)*.76+1.8*sin(8*t)+.53*sin(37*t)
    val=(.065*cos(phase+.9)+.023*sin(phase*3+.35*sin(47*t+9*u))+.032*sin(t*T*31+sin(u*23+t*8)))
    c=mix(dark,light,.56+.26*sin(phase*.41)+val*2.12)
    c=shade(c,1+.129*cos(phase)-.126*g(sin(phase+.5)/.29)+.055*sin(phase*3.4+15*t))
    for a,b,r in knots:
        x,y=(u-a)/r,(v-b)/(r*1.36)+.16*sin((u-a)/r*1.65)
        d=rad(x,y)
        c=shade(c,1+.21*g((d-1.14)/.18)-.35*g((d-.914)/.21)-.38*g(d/.52)+.087*g((d-1.68)/.22))
        c=mix(c,'643443',.75*g((y+.075*sin(x*4))/.073)*g(x/1.6))
    for i in range(29):
        x=.5+.46*sin(i*81.8)
        y=.5+.48*cos(i*9.372)
        off=v-y+.011*sin(u*23+v*11)+.004*sin(u*54)
        width=.014+.065*(.5+.5*cos(89*i))
        c=shade(c,1+(.24*g((off-.011)/.005)-.26*g(off/.005))*g((u-x)/width))
    return c
def log(u,v):
    c=grain(u,v,'b56a37','ffd084',[(.634,.71,.04),(.17,.28,.022),(.781,.352,.031),(.893,.602,.019),(.473,.462,.016),(.123,.679,.014)])
    c=mix(c,'ffdaa1',.46*g((v-.496)/.195))
    c=shade(c,1-.4*smooth((abs(v-.5)-.15)*3.3))
    c=mix(c,'653039',.35*smooth((abs(v-.5)-.2)*5.1))
    # occlusion at the seam of the folded pad and the saddle joints
    c=shade(c,1-.4*S(.104-abs(u-.302),.028)*S(.201-abs(v-.5),.054))
    for k in [.165,.78]:
        c=shade(c,1-.24*g((u-k)/.077)*g((abs(v-.5)-.1)/.108))
    d=mn(u,1-u)
    c=mix(c,'724034',.5*g(d/.008))
    c=mix(c,'ffe2a0',.71*g((d-.019)/.011))
    return c
def end(u,v):
    x=u-.47;y=v-.53
    r=rad(x,y)
    a=arctan2(y,x)
    t=r+.012*sin(a*3+12*r)+.006*cos(a*6)+.004*sin(16*a+21*r)
    ph=t*88+a
    c=mix('ba6838','ffcb7e',.65-.24*sin(ph)-.26*g((sin(ph)+.63)/.29)+.1*sin(2*ph))
    c=mix(c,'88422c',.57*g(r/.066))
    c=shade(c,1-.38*g((r-.46)/.031)+.13*g((r-.412)/.024)+.095*y)
    for a in [1.,3.8,5.36]:
        d=abs(x*sin(a)-y*cos(a)+.006*cos(51*r))
        c=mix(c,'70332a',S(.007-d,.004)*S(x*cos(a)+y*sin(a)-(.245+.06*cos(8*a)),.05))
    return c
def pad(u,v):
    z=v+.021*sin(T*u+.65)
    d=mn(mn(1-u,u),mn(v,1-v))
    c=ramp(d,(0,'762041'),(.026,'cc2931'),(.063,'ff8b5c'),(.088,'ed3a2b'),(.185,'ff6041'),(.38,'ff7851'))
    c=mix(c,'fff0c1',.92*stripe(d-.057,.014))
    c=mix(c,'ffbf81',.74*stripe(d-.089,.005)*S(sin(128*(u+v)),.27))
    for h in [.17,.83]:
        c=mix(c,'ffcb85',.95*stripe(z-h,.02)*S(d-.09,.007))
    c=flower(c,(u-.502)/.295,(v-.51)/.235,1.11,False)
    return shade(c,1-.24*abs(2*v-1)**2-.061*cos(17*v+2*sin(u*6)))
def palm(u,v):
    c=grain(u,v,'8f4229','dc8a44',[(.29,.28,.024),(.52,.73,.027),(.62,.32,.014)])
    c=shade(c,.77+.29*sin(v*2*pi)**2-.19*g(u/.17))
    c=mix(c,'ffe294',.38*g((v-.306)/.031)+.19*g((v-.774)/.034))
    for x in [.154,.365,.568,.733,.929]:
        d=u-x+.004*cos(T*v)
        c=mix(c,'663028',.64*stripe(d,.011,.004))
        c=mix(c,'f9b261',.75*g((d-.006)/.005))
        c=mix(c,'ffdd8b',.64*g((d+.012)/.003))
    return c
def ivory(u,v):
    c=mix('d2874a','ffeab1',.52-.38*cos(2*T*v)+.08*cos(6*v*T))
    c=mix(c,'fffcde',.62*g((v-.198)/.052)+.53*g((v-.733)/.062))
    for x in [.14,.39,.65,.87]:
        d=u-x-.003*sin(v*T*2)
        c=shade(c,1-.26*g((d+.008)/.007)-.28*g((d-.008)/.003)+.24*g(d/.005))
    return shade(c,1-.25*g((1-u)/.16))
def rope(u,v,dark,light,n):
    t=(n*u+.39*v+.075*sin(pi*v))%1
    braid=1-.42*g((t-.05)/.151)-.21*g((1-t)/.13)+.13*g((t-.34)/.1)+.035*sin(T*t*4)
    c=mix(dark,light,braid*(.23+.77*sin(pi*v)))
    return shade(c,braid*.68+.32)
def rim(u,v):
    c=mix('6e2b27','ffc675',.34+.57*sin(v*pi))
    return shade(c,.91+.15*sin(2*u*T)**2-.12*g((v-.22)/.073)+.18*g((v-.78)/.074))
def wrap(u,v):
    r=(v*4)%1
    t=(7*u+1.35*v+.048*sin(v*T*4))%1
    c=mix('5e2b29','ffdb89',(.27+.73*sin(pi*r))*(.32+.68*sin(T*u)**2))
    c=shade(c,1-.34*g((t-.05)/.144)+.12*g((t-.39)/.21))
    return shade(c,1-.25*g(v/.07)-.14*g((v-1)/.033))
def metal(u,v):
    c=mix('351c31','a4492b',.5-.42*cos(T*u*2-.85))
    c=mix(c,'e39541',.47*g(sin(T*u-.92)/.075))
    c=mix(c,'ffc352',.92*stripe(abs(v-.5)-.227,.046,.02))
    return shade(c,1-.36*cos(T*v))
def band(u,v):
    d=mn(v,1-v)
    c=ramp(d,(0,'b87a6e'),(.11,'ffedcb'),(.177,'fffbea'),(.216,'f3d7b8'),(.32,'fff8dc'),(.47,'fffded'))
    c=mix(c,'bd7b61',.7*g((d-.211)/.025)*S(sin(40*u*T),.3))
    return shade(c,.981+.014*sin(9*u+5*v)+.012*sin(122*u*T))
def sash(u,v):
    c=mix('af2140','ff5f30',sat(sin(v*pi))**.7)
    c=mix(c,'ffe9c4',.97*stripe(abs(v-.5)-.312,.049,.03))
    c=mix(c,'ffaf4e',.75*stripe(abs(u-.5)-.41,.016,.008))
    return c
def knot(u,v):
    c=mix('152239','547189',.5+.4*cos(T*(u+v)))
    c=mix(c,'7696a1',.85*g((u+v-1.16)/.12))
    return shade(c,1-.48*g((u+v-.68)/.099))
swatches.update({k:globals()[k] for k in ['log','end','pad','palm','ivory','wrap','metal','band','sash','rim','knot']})
swatches['cord']=lambda u,v:rope(u,v,'9d4126','ffe2a1',13)
swatches['twine']=lambda u,v:rope(u,v,'142239','36586c',11)
def canopy(u,v,key):
    # Reserve the short band below the welt for the darker bounced light inside.
    base,edge,lite,shadow={
       'red':('ff573b','a62337','ff9570','93273a'),
       'teal':('20b3b4','08506e','70e6d4','144265'),
       'cream':('ffedc4','c77a43','ffffec','b86841')}[key]
    h=sat((v-.17)/.83)
    x=u-.5
    width=.5*mn(1,(1-h)*1.47+.083)
    d=width-abs(x)
    norm=x/mx(.06,width)
    c=mix(base,lite,.64*g((norm+.3)/.6)+.123*g((norm-.69)/.18))
    c=mix(c,edge,.31*g(d/.098)+.12*g((h-.158)/.05))
    c=mix(c,edge,.6*g(d/.013))
    c=mix(c,'fff9c5',.56*g((d-.027)/.01))
    c=mix(c,'ffea9e',.39*stripe(d-.058,.003,.004)*S(sin(376*h),.23))
    if key=='cream':
        c=sunset(c,x/.278,(h-.434)/.195,.023)
    else:
        c=flower(c,x/.219,(h-.431)/.175,1.02,True,.023)
    y=h-.054+.032*cos(pi*x*2)
    c=mix(c,'ffd684',.86*stripe(y-.061,.009,.004))
    c=mix(c,edge,.92*S(.038-y,.008))
    border=ramp(h,(0,'a84a2c'),(.016,'ffc06b'),(.039,'fff2b2'),(.056,'fffbe0'),(.1,'ffd483'))
    c=mix(c,border,S(.048+.035*x*x-h,.005))
    c=mix(c,shadow,.4*g((1-h)/.052))
    z=v/.146
    inner=mix(shadow,base,.74-.58*z+.17*cos(x*T))
    inner=shade(inner,1-.32*g((abs(x)-.48)/.029)-.23*g((1-z)/.12)+.15*g((abs(x)-.43)/.02))
    return mix(c,inner,S(.157-v,.004))
def matcloth(u,v,k):
    x=abs(u-.5)
    y=mn(v,1-v)
    base='f44b37' if not k else '1caaae'
    shade1='b1263f' if not k else '09607a'
    c=mix('f9d1a0','fff5d2',.56+.36*cos(u*T*2))
    dye=mix(shade1,base,.8-.23*cos(u*T*3))
    c=mix(c,dye,stripe(x-.289,.097)+stripe(x-.43,.012)+stripe(x-.15,.017))
    c=mix(c,base,.97*stripe(y-.087,.009))
    c=mix(c,'ffb551',.82*stripe(y-.117,.007))
    c=mix(c,mix('bc7544','fff0b4',.65+.35*sin(23*T*u)),S(.056-y))
    c=shade(c,1-.13*g((y-.051)/.016)-.33*g(y/.016)-.37*g((.5-x)/.029)-.059*sin(u*40+3*v)*cos(15*v))
    return c
def bucket(u,v):
    x=(u-.5)*2
    c=mix('0d526d','22b8b7',.59+.4*cos(x*pi*2+.7))
    c=shade(c,.79+.23*sin(pi*v)+.16*g((x+.197)/.052)+.11*g((x-.781)/.077))
    c=flower(c,x/.276,(v-.41)/.242,1.1,False)
    c=mix(c,'ffc55a',.94*stripe(v-.106,.023))
    c=shade(c,1-.37*g((v-.719)/.045)-.24*g(v/.048))
    c=mix(c,'71f1d6',.8*g((v-.797)/.023))
    c=mix(c,'126075',.92*S(v-.85,.006))
    c=mix(c,'08293e',.8*smooth((v-.87)/.127))
    # Painted bail with brass rivets
    for sg in (-1,1):
        dx=x-sg*.454
        d=rad(dx/.048,(v-.642)/.064)
        c=mix(c,'734335',S(1.16-d,.07))
        c=mix(c,'ffcb52',S(.86-d,.08))
    xx=(1-abs(x))/.546
    y=v-.643+.39*sqrt(sat(1-xx**2))
    return mix(c,'ffbd58',stripe(y,.025,.009)*S(1-xx,.015))
def light(u,v):
    x=(u-.5)*T
    y=(v-.5)*2
    c=ramp(abs(y),(0,'fffcc1'),(.33,'fff592'),(.61,'ffd756'),(.86,'ff9734'),(1,'ce4923'))
    c=tint(c,[7,10,17],cos(x*6))
    c=mix(c,'ffe097',.23*stripe(abs(y)-.58,.071))
    c=mix(c,'e86521',.6*stripe(abs(y)-.66,.028)+.42*stripe(abs(y)-.754,.013))
    d=(v*13+.5)%1-.5
    c=shade(c,1-.139*g(d/.068)+.064*g((d-.102)/.057))
    c=mix(c,'e87921',.18*g(sin(x*5)/.093))
    xx=((u*2+.5)%1-.5)*pi
    motif=flower(c,xx/.602,y/.438,.9,False,.042)
    c=mix(c,motif,.53)
    return c
swatches['mat0']=lambda u,v:matcloth(u,v,0)
swatches['mat1']=lambda u,v:matcloth(u,v,1)
for key in ['cream','red','teal']:swatches[key]=lambda u,v,k=key:canopy(u,v,k)
swatches.update(bucket=bucket,light=light)
