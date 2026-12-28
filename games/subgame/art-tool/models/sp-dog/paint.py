"""Colour layers in sRGB. Fur follows local comb fields, with occlusion and coloured bounce baked in."""
import numpy as np
from numpy import sin,cos,exp,pi,sqrt,abs,maximum,minimum,arctan2
tau=pi*2
def sat(x):return np.clip(x,0,1)
def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(c,d,t):
    t=np.asarray(t)[...,None];return np.asarray(c)*(1-t)+np.asarray(d)*t
def fract(a):return a-np.floor(a)
def hash(x,y):return fract(sin(17.139*x+71.123*y)*43758.543)
def noise(x,y):
    i=np.floor(x);j=np.floor(y);a=fract(x);b=fract(y)
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    return ((1-a)*hash(i,j)+a*hash(i+1,j))*(1-b)+((1-a)*hash(i,j+1)+a*hash(i+1,j+1))*b-.5
def rr(x,y,a,b,r):
    x=abs(x)-a+r;y=abs(y)-b+r
    return sqrt(maximum(x,0)**2+maximum(y,0)**2)+minimum(maximum(x,y),0)-r
def comb(s,h):
    s=s+11*noise(s/45,h/60)+4*noise(s/12,h/34)+2*sin(h/11+s/8)
    t=h+17*noise(s/24,h/34)
    lock=noise(s/11,t/23);ridge=noise((s+1.5*sin(t/8))/3.4,t/14)
    hairs=noise(s/1.85,t/7.5)
    return (lock*19+ridge*31+hairs*26+13*smooth(.22,.48,ridge)),lock*9+ridge*14+hairs*5
def wool(u,v):
    # Twisted yarn, mirrored loops, soft rib valleys
    r=abs(fract(u)-.5)*2
    angle=tau*(v+.43*r)
    return .9*cos(angle)+.34*sin(angle*2)-.4*cos(tau*u)-1.1*smooth(.75,1,r)-.32*smooth(.28,0,r)+.29*cos(angle*3)
def paint(key,p,n,uv,occl):
    x,y,z=p;A=abs(x);s=np.sign(x);u,v=uv;nx,ny,nz=n;ao,contact=occl
    k=key.split('.')[0]
    X=x*s
    a=x-.51*y+13*sin(y/60);b=z+.24*y
    grain=noise(x*1.45+y*2.2,z*1.13)*14+noise(x*.43-y*.58,z*.501)*13
    if k in ['face','nape','topjoin','crown']:
        # Comb away from the bridge and over the apple of each cheek
        a=x-.28*y*s+smooth(75,-68,y)*s*34*np.tanh((z-863)/98)*smooth(10,160,A)+.22*x*(z-960)/200
        a+=y*.32*smooth(-20,160,y)
        b=z-.36*y
    if k in ['arm','socket','thumb']:
        a=.74*A+.66*z+.62*y;b=.7*A-.7*z
    if k in ['flop','prick']:a=680*u+18*sin(v*6+u*14);b=v*490
    if k=='tail':a=445*u+14*cos(v*15+u*20);b=520*v
    fur,edge=comb(a,b)
    nd=-.43*nx-.36*ny+.825*nz
    sky=sat(nz*.55+.55)
    sun=smooth(-.7,1,nd)
    oc=sat(ao*1.25+contact*.52)
    lit=sat(.13+.31*sky+.58*sun-.73*oc)
    def shade(low,mid,high):
        return mix(mix(low,mid,sat(lit*1.86)),high,sat(lit*2.15-1.15))
    cream=shade([154,83,78],[255,207,162],[255,248,221])
    tan=shade([112,42,34],[212,108,40],[255,192,89])
    brown=shade([64,21,26],[144,54,22],[224,116,39])
    # luminous back-rim and warm bounce on shadow planes
    light=(smooth(.35,.93,ny)*(.4+.6*sky)+smooth(-.52,-1,nx)*.32)*sat(1-oc)*.76
    extra=(np.array([26,33,19])*light[:,None]+np.array([22,6,23])*(1-sky[:,None])**3)
    extra-=(oc**1.5*39)[:,None]
    extra+=(fur+grain)[:,None]
    white=cream+extra
    honey=tan+extra
    def put(c,m):
        nonlocal col
        col=mix(col,c,m)
    def blob(dx,dy,w,h):return exp(-((dx/w)**2+(dy/h)**2))
    def ellipse(dx,dy,w,h):
        return smooth(1.075,.94,(dx/w)**2+(dy/h)**2)
    col=honey
    if k in ['face','nape','topjoin','crown']:
        # broken ivory blaze and cheek ruff
        bridge=37+25*exp(-((z-934)/40)**2)+10*sin((z-990)/47)
        blaze=smooth(5,-4,abs(x-10*sin(z/31))-bridge+edge)*smooth(1163,1074,z)*smooth(-135,-225,y)
        mask=smooth(-5,6,894-z-36*smooth(199,300,A)+edge+18*exp(-(x/80)**2))*smooth(32,-105,y)
        put(white,maximum(mask,blaze))
        if k=='face':
            # shaded corners under the cheeks, warm freckles
            put([242,105,73],blob(A-192,z-867,69,33)*.72)
            put([255,133,92],blob(A-199,z-869,60,24)*.31)
            for x0,h,r in [(177,864,4.2),(200,874,4.5),(208,857,3.7),(222,867,2.9)]:
                put([180,55,36],ellipse(A-x0,z-h,r,r*.94)*.8)
            for x0,h,r in [(57,846,3.5),(72,856,4.5),(85,844,3.1),(70,833,2.8)]:
                put([149,71,35],ellipse(A-x0,z-h,r,r)*.89)
            put([122,43,30],blob(x,z-824,3,24)*.89)
            # smile dimples
            put([111,38,27],blob(A-122,z-832,11,7)*.8)
            put([114,33,35],blob(A-121,z-825,7,10)*.75)
            # eyebrow, high-arched with soft tapered edge
            bx=(A-122)/56
            by=z-(1052-14*bx-16*bx**2)
            e=bx**2+(by/(12.5-3*bx))**2
            put([135,50,16],exp(-e*.62)*.74)
            put(np.array([87,33,21])+(fur*.66+by*.38)[:,None],smooth(1.16,.83,e))
            # milk-glass eyes with cocoa rims, amber irises and a pair of window lights
            ex=A-115;ez=z-954
            r=sqrt((ex/47.5)**2+(ez/42)**2)
            put([135,55,24],smooth(1.56,.91,r)*.82)
            put([255,179,87],smooth(1.27,1.05,r)*.47)
            put([54,20,18],smooth(1.12,1.048,r-.05*ez/47))
            put([34,12,13],smooth(1.16,1.05,r)*smooth(-8,12,ez))
            sclera=mix([255,243,205],[184,100,64],sat(.37*r**3+smooth(21,49,ez)*.75))
            put(sclera,smooth(.992,.925,r+.107*ez/47))
            ix=ex+9;iz=(ez+3)*1.10
            iris=sqrt((ix/35.5)**2+(iz/39)**2)
            put([56,19,14],smooth(1.045,.98,iris))
            ring=mix([88,33,19],[205,102,29],smooth(4,-38,iz))
            ring+=(sin(arctan2(ix,iz)*35)*7)[:,None]
            put(ring,smooth(.93,.84,iris))
            put([38,13,15],ellipse(ix+1,iz-3,26,30))
            put([255,195,107],blob(ix-19,iz+22,9,6)*.61)
            put([255,246,208],ellipse(ix+13*s,iz-17,10,11))
            put([255,255,250],ellipse(ix+14*s,iz-18,8,8.6))
            put([255,234,192],ellipse(ix-15*s,iz+7,3.5,3.8))
            # nose leather, broad at top and tapered toward cleft
            h=z-877;w=53+.28*h
            r=(abs(x)/np.maximum(w,23))**2.4+abs(h/32)**2.4
            put([118,47,34],smooth(2,.82,r)*.63)
            c=mix([53,21,21],[112,60,43],sat(.33+h*.022-x*.002))
            c+=grain[:,None]*.55
            c+=np.array([76,61,49])*blob(x+15,h-18,28,7)[:,None]
            c+=np.array([98,89,67])*blob(x+25,h-19,9,3)[:,None]
            c-=blob(x,h+22,2,11)[:,None]*23
            c=mix(c,[29,10,11],ellipse(A-30,h+2-.43*(A-30),10,7))
            put(c,smooth(1.09,.91,r))
    elif k in ['mouth','palate']:
        col=mix([87,21,29],[38,9,21],smooth(.02,.54,v))
        col+=np.array([87,24,21])*smooth(798,756,z)[:,None]
        put([255,232,189],ellipse(A-66,v-.01,10,.14)*smooth(797,806,z))
    elif k=='tongue':
        q=(u-.5)*tau
        col=mix([132,24,40],[255,105,84],smooth(.1,.55,v)*(.77+.22*cos(q)))
        col+=np.array([23,36,30])*(blob(u-.42,v-.71,.09,.16)+blob(u-.58,v-.71,.07,.15))[:,None]
        col-=np.array([72,57,46])*blob(u-.5,v-.56,.014,.22)[:,None]
        col+=np.array([25,60,61])*blob(u-.41,v-.73,.023,.039)[:,None]
    elif k=='prick':
        col=mix(honey,brown+extra,smooth(.007,.09,v))
        d=(u-10/14+.5)%1-.5
        r=sqrt((d/.18)**2+((v-.616)/.28)**2)
        put([88,26,15],smooth(1.25,.94,r)*.69)
        put(mix([178,54,38],[255,148,109],sat(1.15-r*.91))+extra*.6,smooth(1.03,.91,r+edge*.005))
        fold=sin(tau*(v-.09)/.12)
        band=mix([8,55,60],[45,149,136],sat(lit+.084*wool(29*u,6*v)+.18*fold))
        put(band+grain[:,None],smooth(.048,.073,v)*smooth(.339,.318,v))
        put([252,183,61],smooth(.06,.025,abs(v-.18))*(abs(fract(22*u)-.5)<.21)*.83)
    elif k=='flop':
        col=mix(honey,brown+extra+np.array([7,2,3]),smooth(.015,.154,v))
        col-=np.array([25,18,9])*smooth(.48,.88,v)[:,None]
        col+=(sin(55*u+1.5*sin(v*11))*5+7*cos(u*37+v*8))[:,None]
    elif k=='tail':
        put(white,smooth(.57,.603,v+edge*.004+.052*cos(tau*u*3)))
    elif k=='body':
        q=sqrt((x/136)**2+((z-409)/181)**2)
        put(white,smooth(1.03,.96,q+edge*.006)*smooth(-22,-105,y))
        col-=np.array([27,27,15])*smooth(484,555,z)[:,None]
    elif k in ['arm','thumb','socket']:
        if k=='arm':put(white,smooth(.38,.5,v+.026*sin(u*18)+edge*.004))
        if k=='thumb':col=white
        if k=='arm':
            # grooves in the cream mitten
            groove=exp(-((abs(y+18)-34)/5.4)**2)*smooth(.59,.83,v)
            put([115,44,31],groove*.6)
            pad=ellipse(u-.25,v-.646,.102,.07)
            for xx in [.106,.239,.393]:
                pad=maximum(pad,ellipse(u-xx,v-.802,.039,.049))
            put([231,121,92],pad*.85)
    elif k in ['ankle','foot']:
        col=white
        dx=A-136
        if k=='foot':
            c=abs(dx)-40+.04*(z-25)
            g=exp(-(c/6)**2)*smooth(-137,-192,y)
            put([92,28,21],g*.57)
            col-=np.array([21,23,23])*(exp(-(c/15)**2)*smooth(-149,-182,y))[:,None]
            pad=ellipse(dx,y+38,61,45)
            for a,b in [(0,-159),(-57,-132),(57,-132)]:
                pad=maximum(pad,ellipse(dx-a,y-b,23,28))
            put(mix([193,73,63],[255,153,113],sat(.75-.006*dx+.15*cos(y/12))),pad*smooth(28,7,z))
        else:col-=np.array([38,31,26])*(1-v[:,None])**2
    elif k=='leg':
        t=v+.009*sin(u*25)
        teal=shade([9,46,50],[19,103,105],[75,178,145])
        stripe=smooth(.52,.542,t)*smooth(.83,.81,t)
        woolc=cream.copy()
        woolc=mix(woolc,teal,stripe)
        # miniature star stitch
        dx=abs(fract(10*u)-.5);dy=abs(t-.68)*3
        stars=maximum(dx,dy)*.54+minimum(dx,dy)
        woolc=mix(woolc,[255,186,51],smooth(.23,.18,stars))
        woolc=mix(woolc,[255,239,185],smooth(.12,.075,dx+dy))
        woolc=mix(woolc,[255,219,129],smooth(.08,.03,abs(.49-dx)+abs(.125-dy)))
        woolc+=(wool(u*24,v*9)*15+grain+12*cos(tau*u*24))[:,None]
        woolc-=np.array([36,35,25])*(exp(-((t-.54)/.025)**2)+exp(-((t-.81)/.024)**2))[:,None]
        put(woolc,smooth(.358,.398,v))
    elif k=='leather':
        # saddle leather and brass, worn edge, saddle stitch and belt holes
        col=mix([66,22,19],[150,69,29],sat(lit*1.25))
        col+=(grain*1.63+15*noise(u*110,v*12))[:,None]
        put([50,16,15],(smooth(.28,.18,v)+smooth(.88,.95,v))*.85)
        put([255,186,87],(smooth(.029,.012,abs(v-.29))+smooth(.03,.01,abs(v-.84)))*(fract(u*82)<.6)*.87)
        dx=(u-.5)*1000;dy=(v-.555)*81
        for xx in [-148,-102,107,151,194]:
            put([44,16,16],ellipse(dx-xx,dy,6,6))
        b=rr(dx,dy,56,26,10)
        put([43,15,12],smooth(17,6,abs(b)))
        gold=mix([176,79,14],[255,217,86],sat(.62+.31*sin(b*.53)+dy*.012+.1*cos(dx*.27)))
        put(gold,smooth(7,5,abs(b)))
        put([255,203,59],smooth(2,-1,rr(dx+39,dy,23,5,4)))
    elif k=='keeper':
        col=mix([61,22,18],[168,83,38],sat(.41+.44*lit+.14*sin(tau*v)))
        col+=(grain+.6*fur)[:,None]
        put([49,19,17],smooth(.18,.05,minimum(u,1-u)))
        put([255,182,95],smooth(.04,.015,abs(abs(u-.5)-.34))*(fract(v*13)<.58))
        d=sqrt(((u-.5)/.26)**2+((v-.51)/.148)**2)
        put([75,22,10],smooth(1.06,.98,d))
        put(mix([158,62,15],[255,207,77],sat(.65+(v-.52)*3+sin(d*6)*.28)),smooth(.97,.8,d))
        put([255,244,178],ellipse(u-.56,v-.588,.06,.025))
    elif k=='throat':col=brown+extra
    elif k in ['scarf','streamer','puff']:
        t=v+sin(u*18)*.017
        if k=='scarf':
            # twin braids, each with alternating dipped strands
            q=fract(2*t+.04)
            du=abs(q-.5)*2
            knit=wool(t*2,u*24)*19+cos(tau*q+pi)*10+grain*.81
            knit+=cos(tau*(u*72+du*1.29))*4
        elif k=='puff':
            knit=1.25*fur+grain+10*sin(u*57+v*18)-30*smooth(.5,.83,abs(u-.5)*1.64)
        elif k=='streamer':
            knit=wool(u*11,v*6)*15+grain
            knit+=smooth(.73,.81,v)*14*cos(u*23*tau)
        else:knit=grain
        val=221+29*nd-21*ao+knit
        col=np.repeat(np.clip(val,145,255)[:,None],3,axis=1)
    return col
