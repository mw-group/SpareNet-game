"""Bake the cabin art and the enamel, metals and insignia in unlit sRGB."""
import numpy as np
from PIL import Image
from math import pi
from layout import *
rng=np.random.default_rng(97)
S=4
def clamp(x):return np.clip(x,0,1)
def ramp(x,a,b):return clamp((x-a)/(b-a))
def rr(x,y,w,h,r):
    a,b=abs(x)-w+r,abs(y)-h+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def g(x,s):return np.exp(-(x/s)**2)
def rgb(x):
    if isinstance(x,str):return np.asarray(list(bytes.fromhex(x)),np.float32)
    return x
def mix(a,b,t):return rgb(a)+(rgb(b)-rgb(a))*clamp(t)[...,None]
def scale(a,v):return rgb(a)*v[...,None]
def rand(w,h):
    return np.asarray(Image.fromarray(rng.normal(size=(h,w)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
def noise():
    return rand(W,H)
def setgrid(w,h):
    global X,Y,U,V,W,H,T
    W,H=w*S,h*S
    Y,X=(np.indices((H,W),dtype='f')+.5)/S
    U,V=X/w,Y/h
    T=rand(14,9)*.015+rand(w//3,h//3)*.012+rand(w//10,h)*.012+noise()*.012
def grad(t,colors):
    return np.stack([np.interp(t,[x[0] for x in colors],[rgb(x[1])[j] for x in colors]) for j in range(3)],axis=-1).astype('f')
def bevel(a,d,w=1,alpha=.6):
    a=scale(a,1-alpha*.34*g(d-w*.65,1.65*w)-alpha*.58*g(d,w*.47))
    return mix(a,'fff6d4',alpha*.75*g(d+w*.72,w*.45))
def rivets(a,x,y,r=1):
    d=np.hypot(x,y)/r
    a=scale(a,1-.49*g(d,1.10))
    a=mix(a,'fff4d9',g(d-1,.44)*clamp(.28+.28*y/r))
    return mix(a,'fffcdf',g((x+.22*r)/r,.52)*g((y+.29*r)/r,.45)*.72)
def repeat(x,w):return (x+w/2)%w-w/2
def logo(a,x,y,r,color):
    # Ivory post wings, navy keyline and a vermilion seal
    x=x/r;y=y/r
    d=np.hypot(x,y)
    a=mix(a,color,ramp(d,1.02,.994))
    a=mix(a,'f7dda1',ramp(abs(d-.924),.020,.008)*.85)
    a=mix(a,'132e34',g(d-.865,.026)*.42)
    def symbol(x,y):
        x=np.abs(x)
        dist=rr(x,y,.43,.313,.04)
        for i in range(3):
            dist=np.minimum(dist,rr(x-.55+i*.042,y+.205-i*.18+.02*x,.267-i*.039,.088,.075))
        return dist
    a=mix(a,'162933',ramp(symbol(x,y-.025),.048,.024))
    a=mix(a,'fff5cf',ramp(symbol(x,y),0,-.018))
    a=mix(a,'243037',ramp(abs(rr(x,y,.432,.31,.032)),.034,.016))
    d1=abs(y-.042+.78*abs(x))
    d2=abs(y+.024-.755*abs(x))+(abs(x)<.08)
    a=mix(a,'28333b',ramp(np.minimum(d1,d2),.04,.012)*ramp(rr(x,y,.43,.31,.03),.012,-.012))
    a=mix(a,'19313b',((abs(x)>.42)&(abs(x)<.79+y*(-.22))&(abs(y+.025)<.252)&(abs(repeat(y+.115+.025*abs(x),.182))<.019)).astype('f'))
    a=mix(a,'a53223',ramp(np.hypot(x,y),.102,.08))
    a=mix(a,'ff6132',ramp(np.hypot(x+.02,y+.025),.079,.048))
    return a
gold='ffbb31';red='ef4734';cream='ffe5ad';green='1c8760';blue='3388a2';ivory='fff4d5'
base=[gold,red,cream,blue]; accent=[green,ivory,blue,cream];dark=['125741','822c27','22566e']
def wing(i):
    # Along the surface from the trailing edge, over the leading lip and back underneath
    x=U*548;y=V*248
    t=[.784,.733,.827][i]
    tip=U-t
    col=mix(base[i],accent[i],ramp(tip,-.001,.001))
    col=mix(col,[ivory,red,ivory][i],ramp(abs(tip-.016),.0165,.015))
    col=mix(col,[ivory,red,ivory][i],ramp(abs(tip-.053),.008,.006))
    if i==1:
        col=mix(col,ivory,ramp(abs(tip+.021),.011,.009))
        col=mix(col,'ea4333',ramp(abs(tip-.147),.02,.017))
    if i==2:
        col=mix(col,blue,ramp(abs(tip+.032),.009,.007))
    light=np.interp(V,[0,.015,.05,.29,.387,.43,.474,.50,.527,.56,.60,.73,.94,1],
                        [.74,1.02,1.025,1.05,1.016,.985,.937,.866,.77,.708,.706,.752,.803,.62]).astype('f')
    light+=.035*U-.19*g(U,.048)-.165*g(U-1,.022)
    if i==2:
        light-=.32*g(U-.17,.085)*g(V-.65,.25)+.15*g(U-.17,.06)*g(V-.49,.08)
    a=logo(col,(x-[276,245,303][i])*[.79,.76,.85][i],y-64,[30,30,29][i],dark[i])
    a=logo(a,(x-[285,258,303][i])*.81,y-184,26,dark[i])
    a=scale(a,light+T+.012*rand(7,197)+.01*np.sin(2*pi*(U*18+.5)))
    # Folded aileron with lip, hinges and two rows of flush screws
    h=np.minimum(y,248-y)
    d=rr(x-346,h+2,143,32,3.4)
    a=bevel(a,d,1.6,.85)
    a=scale(a,1-.092*ramp(d,.4,-1.6)-.23*g(h-1.3,1.4))
    a=mix(a,rivets(a,repeat(x-4,12),h-26.3,.78),ramp(d,.1,-.1))
    for j in [220,344,470]:
        a=bevel(a,rr(x-j,h-30,4.6,2.55,1.2),.9,.64)
        a=rivets(a,abs(x-j)-2,h-30,.89)
    for j in [12,81,166,199,363,548*t,504]:
        d=abs(x-j)
        if j==199: f=.51
        elif j==12:f=.84
        else:f=.36
        seam=bevel(a,x-j,.96,f)
        seam=rivets(seam,d-2.55,repeat(h,10),.7)
        a=mix(a,seam,1-(ramp(h,31,30)*float(205<j<489)))
    a=bevel(a,x-5,1.3,.56)
    a=bevel(a,h-98,1.0,.37)
    a=rivets(a,repeat(x,11),h-96,.76)
    # enamel broad reflection with chipped, broken hot edge
    shine= (.24*g(y-101,11)+.38*g(y-105.2,2.15)+.19*g(y-107,1)
            +.18*g(y-3,1.35)+.145*g(y-239,5)+.164*g(x-540,4))
    a=mix(a,'fff9d9',shine*clamp(.78+rand(8,7)*.15+T*2))
    p=(g(y-104,3)+.95*g(x-544,2)+.44*g(h-3,1.3)+.31*g(y-117,6))
    a=mix(a,'fff2c6',clamp(1.45*rand(141,116)-1.6)*p)
    return a
def root(i):
    x=U*188;y=V*32
    a=scale(base[i],.6+.17*g(y-10,8)+T)
    d=rr(x-87,y-16,39,7.5,6)
    a=bevel(a,d,1.1,.82)
    a=mix(a,'382b2d',ramp(d,-1,-2))
    a=mix(a,'785344',g(y-12,1.2)*ramp(d,-2,-4))
    a=rivets(a,abs(x-87)-44,y-16,1.45)
    return a
def motor(i):
    x,y=X,Y
    # Upper seam to keel. Pod 3 uses same angular unwrap as the hoods.
    a=mix(base[i],accent[i],ramp(V,.416,.423))
    if i==0:
        a=mix(a,ivory,ramp(V,.64,.645))
        a=mix(a,ivory,ramp(abs(V-.41),.017,.012))
    elif i==1:
        a=mix(base[i],ivory,ramp(V,.573,.585))
        a=mix(a,'a62f25',ramp(abs(V-.535),.014,.01))
        a=mix(a,ivory,ramp(abs(V-.1),.025,.021))
    elif i==2:
        a=mix(a,base[i],ramp(V,.58,.59))
        a=mix(a,blue,ramp(abs(V-.36),.016,.012))
    else:
        a=mix(base[i],cream,ramp(abs(V-.416),.025,.021))
        a=mix(a,'18536a',ramp(abs(V-.468),.014,.009))
        a=mix(a,cream,ramp(abs(U-.821),.053,.047))
        a=mix(a,base[i],ramp(abs(U-.81),.009,.006))
    a=scale(a,np.interp(V,[0,.18,.38,.525,.69,.88,1],[1.035,1.03,.936,.79,.70,.65,.68]).astype('f')+T-.195*g(U,.09)-.16*g(U-1,.038))
    if i==3:a=scale(a,1-.27*g(U-.43,.29)*g(V,.32))
    a=bevel(a,x-28,1.4,.68)
    a=bevel(a,x-194,1.2,.6)
    a=bevel(a,x-238,1.1,.47)
    a=bevel(a,y-.4,.79,.34)
    a=rivets(a,repeat(x,17),y-3.75,.92)
    a=rivets(a,abs(x-194)-3.5,repeat(y,11),.87)
    a=rivets(a,x-24,repeat(y,11),1.1)
    a=bevel(a,rr(x-89,y-92,32,11,4.6),1.2,.59)
    a=rivets(a,abs(x-89)-26,abs(y-92)-6.5,1)
    if i!=2:
        for j in range(3):
            if i==3:d=rr(x-(138+15*j)+(y-49)*.18,y-49,3.25,6.8,3)
            else:d=rr(x-(140+14*j)+(y-44)*.26,y-44,3.25,10,3)
            a=bevel(a,d,2,-.25)
            a=mix(a,'ffdb9a',ramp(d,2.6,1.2))
            a=mix(a,'341f28',ramp(d,.85,-.83))
            a=mix(a,'693731',ramp(d,-.8,-1.6)*ramp(y,44,53))
    if i==2:
        a=bevel(a,rr(x-97,y-38,32,11,4.4),1,.64)
        a=rivets(a,abs(x-97)-25,y-38,1.2)
    a=mix(a,'fffbdc',(.28*g(y-22,10)+.35*g(y-24.6,2.35)+.24*g(x-231,3)+.16*g(y-121,4))*(.86+T*4+rand(13,6)*.12))
    a=mix(a,'fff1ba',clamp(1.85*rand(117,72)-2.26)*(g(x-243,5)+g(y-23,4)))
    return a
def cap(i):
    x,y=U*2-1,V*2-1
    d=np.hypot(x,y)
    a=mix(base[i],accent[i],ramp(y,-.1,-.06))
    if i==0:a=mix(a,ivory,ramp(y,.46,.50))
    if i==1:a=mix(base[i],ivory,ramp(y,.25,.29))
    if i==2:a=mix(a,cream,ramp(y,.2,.24))
    a=scale(a,.88-.155*y-.22*g(d-1,.07)+T)
    a=mix(a,'fff4cf',.24*g(d-.9,.05)*ramp(y,0,-.91))
    if i==2:
        a=logo(a,x*2,y,.708,dark[2])
    else:
        D=np.hypot(x*1.96,y)
        a=mix(a,'352732',ramp(D,.76,.7))
        a=mix(a,'7c5442',g(D-.625,.046))
        a=mix(a,'151923',ramp(D,.521,.5))
        a=mix(a,scale([green,red][i],.84-.5*y+T),ramp(D,.378,.35))
        a=mix(a,'ffeed7',g(x+.04,.05)*g(y+.152,.069)*.83)
        a=bevel(a,rr(abs(x)-.6,y-.115,.132,.208,.10)*19,1.19,.78)
        a=mix(a,'28212b',ramp(rr(abs(x)-.6,y-.115,.118,.175,.1),.03,-.018))
    return a
def fan(back=False):
    x,y=U*2-1,V*2-1
    d=np.hypot(x,y)
    angle=np.arctan2(x,y)
    a=scale(blue,.79-.23*y+T-.24*g(d-1,.1))
    if back:
        a=mix(a,'efdeaa',g(d-.77,.053))
        a=logo(a,x,y,.67,'1a4150')
    else:
        a=mix(a,'d59a61',g(d-.849,.027))
        a=mix(a,'17202b',ramp(d,.784,.758))
        a=mix(a,'080f1d',ramp(d,.69,.66))
        sp=abs(repeat(angle,2*pi/9))
        a=mix(a,scale('70625d',.42+.46*g(sp-.107,.058)+T),ramp(sp,.24,.176)*ramp(d,.68,.56))
        a=mix(a,'ffdb91',g(d-.706,.012)*.5)
        a=mix(a,'261e2b',ramp(d,.41,.39))
        a=mix(a,scale(blue,.96-.77*y+T),ramp(d,.33,.30))
        a=mix(a,'ffefcc',.84*g(x+.05,.114)*g(y+.143,.049))
        a=rivets(a,(d-.899)*44,repeat(angle,pi/6)*42,1.35)
    return a
def rail(i):
    # lacquer over each aircraft's metal, turned-down sleeve at the corner
    y=Y*188/248
    a=grad(U,[(0,'38252b'),(.112,'895245'),(.168,'c89064'),(.24,'ffdb99'),(.265,'ffe3aa'),
              (.32,'af7956'),(.5,'6f4539'),(.68,'422b2b'),(.79,'905b43'),(.90,'614139'),(1,'38252b')])
    colour=['235642','343342','27546a'][i]
    d=abs(U-.49)
    coat=scale(colour,.54+1.01*g(U-.24,.25)+.6*g(U-.868,.06)+T)
    coat=mix(coat,['faeeae','ffeaeb','ffe9cf'][i],.52*g(U-.21,.047)+.21*g(U-.862,.02))
    a=mix(a,coat,ramp(y,23.2,24.3)*ramp(y,176,175))
    a=scale(a,1+2.4*T-.22*g(y,7)+.12*g(y-18,2))
    a=mix(a,'fce8b3',g(U-.718,.024)*.36)
    a=bevel(a,y-25,1.5,.6)
    a=bevel(a,y-29,1,.48)
    a=bevel(a,y-175,1.4,.69)
    a=bevel(a,y-172,1.3,.31)
    a=mix(a,'ffe4a0',g(y-24,1.04)*.75)
    a=mix(a,'f9dfaa',g(y-175,1.11)*.67)
    a=scale(a,1-.25*g(y-5,4))
    return a
def hinge(i):
    x,y=X,Y
    d=rr(x-13,y-38,12.4,37.3,3)
    a=grad(U,[(0,'45252a'),(.051,'ad6432'),(.124,'ffe0a1'),(.195,'d8934c'),(.57,'a5592f'),(.87,'784027'),(.94,'d5984f'),(1,'4e2c28')])
    a=scale(a,1+T*1.5+.21*g(y-19,10)-.21*g(y-70,19))
    a=bevel(a,d,1.05,.86)
    plate=rr(x-13,y-38,7.4,18.4,7)
    a=bevel(a,plate,1.25,.71)
    a=mix(a,scale([green,'c1382a','296583'][i],1.01+T+.24*g(x-9,2.2)-.27*g(y-51,8)),ramp(plate,-.25,-1.35))
    a=mix(a,'fff4db',ramp(rr(abs(x-13),abs(y-38)-4.2,3.5,1.21,1),.62,-.11))
    a=rivets(a,x-13,(abs(y-38)-27)*.76,4.8)
    return a
def trim(name):
    def palette(*p):
        return grad(V,list(zip(np.linspace(0,1,len(p)),p)))
    if name=='leather':
        a=palette('311d20','784033','975337','cc8762','975c44','713723','4e2621','341e20')
        a=scale(a,1+3*T+.026*rand(105,10))
        a=bevel(a,Y-31,1.55,.83)
        a=mix(a,'f2bc76',ramp(rr(repeat(X,7),Y-28.5,2.2,.52,.39),.45,-.13))
    if name=='bronze':
        a=palette('271826','543338','874837','a74c37','884335','5e2b2c','462329','241523','241622')
        a=scale(a,1+1.9*T)
        a=bevel(a,Y-31,1.55,.73)
        a=mix(a,'f2bc76',ramp(rr(repeat(X,7),Y-28.5,2.2,.52,.39),.45,-.13))
    if name=='cream':
        a=palette('958467','ffefcb','fff8de','f3ebcc','b8a487','8f806d','6e635b','958467')
        a=mix(a,scale(green,.8+.2*np.sin(V*6.28)+T),ramp(abs(U-.5),.39,.398))
        a=bevel(a,abs(X-94)-74,1.2,.75)
        a=rivets(a,abs(X-94)-82,repeat(Y,9.3),1.25)
    if name=='wood':
        a=palette('351e25','613023','884626','a65a2e','774029','452325')
        a=scale(a,1+T*2+.047*rand(9,42)+.043*np.sin(.91*Y+np.sin(.043*X)+np.sin(.042*X+Y*.5)*.78))
        a=bevel(a,Y-10,.84,.53)
        a=scale(a,1-.34*ramp(Y,53,74))
    return a
def bake():
    atlas=Image.new('RGB',(1024,1024))
    art=Image.open('concept.png').convert('RGB')
    door=Image.open('doors.png').convert('RGB')
    for tag,(l,t,w,h) in cells.items():
        w-=2*padding;h-=2*padding
        if tag in ['dash','oak','crank','map']:
            crop={'dash':(278,150,1258,580),'oak':(4,764,1370,1143),'crank':(4,382,1370,761),'map':(4,1,1370,380)}
            image=art if tag=='dash' else door
            a=image.resize((w,h),Image.Resampling.LANCZOS,box=crop[tag])
        else:
            setgrid(w,h)
            if tag[-1].isdigit():colors=globals()[tag[:-1]](int(tag[-1]))
            elif tag in ('fan','tail'):colors=fan(tag=='tail')
            else:colors=trim(tag)
            a=Image.fromarray(np.clip(colors+.5,0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
        atlas.paste(Image.fromarray(np.pad(np.asarray(a),[(padding,padding),(padding,padding),(0,0)],mode='edge')),(l,t))
    atlas.save('tmp/atlas.jpg',quality=97,subsampling=0,optimize=True)
    with Image.open('tmp/atlas.jpg') as img:
        assert img.mode=='RGB' and img.size==(1024,1024)
if __name__=='__main__':bake()
