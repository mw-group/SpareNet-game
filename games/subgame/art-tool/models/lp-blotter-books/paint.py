"""Supersampled sRGB painting for a purely unlit game. Brush widths in texels."""
import numpy as np
from layout import *
from math import pi
import subprocess
from numpy import cos,sin,sqrt,maximum as mx,minimum as mn,abs,exp
def sat(a):return np.clip(a,0,1)
def bell(t,w):return exp(-((t/w)**2))
def inside(t):return sat(.5-3*t)
def smooth(t):
    t=sat(t);return t*t*(3-2*t)
def col(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),dtype=np.float32)
    if isinstance(c,(list,tuple)):return np.array(c,dtype=np.float32)
    return c
def ch(a):return np.asarray(a)[...,None]
def mix(a,b,f):return col(a)+(col(b)-col(a))*ch(sat(f))
def mul(c,a):return col(c)*ch(a)
def ds(x,y,w,h,r):
    a=abs(x)-w*.5+r;b=abs(y)-h*.5+r
    return mn(mx(a,b),0)+np.hypot(mx(a,0),mx(b,0))-r
def ramp(t,stops):
    a,b=stops[0];out=col(b)
    for q,p in stops[1:]:
        out=mix(out,p,(t-a)/(q-a));a=q
    return out
def shift(a,x=0,y=0):return np.roll(a,(round(S*y),round(S*x)),axis=(0,1))
def blur(a,r):
    n=max(1,round(r*S))
    for axis in (0,1):
        a=np.add.reduce([np.roll(a,i,axis=axis) for i in range(-n,n+1)])/(2*n+1)
    return a
def grain(size):
    # smooth random gouache variation
    xs=X/size;ys=Y/size
    i=xs.astype(int);j=ys.astype(int)
    colors=rng.normal(size=(j.max()+2,i.max()+2)).astype('f')
    def ix(y):return colors[y,i]+smooth(xs-i)*(colors[y,i+1]-colors[y,i])
    return ix(j)+(ix(j+1)-ix(j))*smooth(ys-j)
def art(key=None):
    return np.fromfile('tmp/'+(key or K)+'.rgba',dtype='uint8').reshape(H*S,W*S,4).astype('f')
def mask(key=None):return art(key)[:,:,3]/255.
def overlay(c):
    a=art()
    return mix(c,a[:,:,:3],a[:,:,3]/255.)
def setup(key):
    global K,W,H,X,Y,U,V,F,G,R,D
    K=key;_,_,W,H=slots[K];W-=10;H-=10
    X,Y=np.meshgrid((np.arange(W*S,dtype='f')+.5)/S,(np.arange(H*S,dtype='f')+.5)/S)
    U=X/W;V=Y/H;F=X-W/2;G=Y-H/2;R=np.hypot(F,G);D=mn(mn(X,W-X),mn(Y,H-Y))
def save(c,wrap=False,noise=1.5):
    c=c+rng.normal(size=X.shape+(1,))*noise
    img=np.uint8(np.clip(c,0,255))
    x,y,w,h=slots[K]
    img=np.pad(img,((0,0),(5*S,5*S),(0,0)),mode='wrap' if wrap else 'edge')
    atlas[S*y:S*(y+h),S*x:S*(x+w)]=np.pad(img,((5*S,5*S),(0,0),(0,0)),mode='edge')
def stamp(c,m,foil,shadow='432137',shine='ffffec',depth=.9):
    md=shift(m,.5,depth)
    c=mix(c,shadow,sat(blur(md,1)*.75+md*.55))
    c=mix(c,shine,shift(m,0,-.65)*.54)
    return mix(c,foil,m)

def earth():
    setup('world')
    a=art();land=a[:,:,3]/255
    t=(U-.5)*2*pi+.541;l=(.5-V)*pi
    x=sin(t)*cos(l)*.934+sin(l)*.358
    z=sin(l)*.934-sin(t)*cos(l)*.358
    y=cos(t)*cos(l)
    L=mx(0,-.42*x+.82*z+.35*abs(y))
    edges=sqrt(mx(0,1-z**2))
    # deep blue, turquoise equatorial wash and a cool reflected band
    c=ramp(z,[(-1,'123660'),(-.84,'18789a'),(-.62,'09648a'),(-.28,'078eab'),(.05,'14b9c6'),(.52,'43d8de'),(1,'118cae')])
    c+=ch(7*grain(12)+grain(4)*2+L*19)
    lat=abs((V*12+.5)%1-.5)*H/12
    lon=abs((U*24+.5)%1-.5)*W/24
    grid=mx(bell(lat,.49),bell(lon,.49))
    c=mix(c,'cffcef',grid*.69)
    c=mix(c,'ffffe6',bell(G,.69)*.76)
    c=mix(c,'edffff',mask('cloud')*.52)
    # Continental shelf, cast relief, gilt coastline
    n=blur(land,2.5);halo=blur(land,6)
    c=mix(c,'3bfbd0',sat(halo*1.7)*.79)
    c=mix(c,'024865',sat(shift(n,.6,2.1)*1.98))
    c=mix(c,'205d64',shift(land,0,1.8))
    c=mix(c,'e99633',shift(land,0,.95))
    c=mix(c,'fff1a1',shift(land,-.33,-.66))
    green=grain(16)*.38+grain(4)*.095+.34+.32*cos(l*4.5)+.29*a[:,:,0]/255
    geo=ramp(green,[(-.24,'ffb840'),(.17,'ffdf68'),(.58,'cce758'),(1,'84cf59'),(1.39,'4db557')])
    geo=mix(geo,'eb9e3a',(1-n)*.97)
    geo+=ch(22*z+18*L+grain(2.4)*4)
    geo=mix(geo,'fffee6',grid*.24)
    geo=mix(geo,'fff49f',sat(1-shift(land,.45,1.1))*.92)
    geo=mix(geo,'bd762e',sat(1-shift(land,-.45,-1))*.80)
    c=mix(c,geo,land)
    # Ambient occlusion of the meridian at right and the pivot caps
    c=mul(c,1-.24*bell(y,.15)*smooth(x*5+.1)-.42*bell(edges,.225)-.22*bell(cos(l),.19))
    for sign in (-1,1):
        for xx,zz,w,h,intensity in [(-.35,.52,.31,.19,.37),(-.39,.54,.102,.061,.82),(-.24,.585,.040,.027,.86),(.66,.29,.085,.28,.22)]:
            u=x-xx;v=z-zz-.23*u
            hl=bell(u,w)*bell(v,h)*sat(y*sign*4)
            c=mix(c,'fffefa',hl*intensity)
    c=mix(c,'72f3ff',sat((abs(x)-.81)/.19)*.35)
    save(c,True)
    setup('wood')
    t=U*2*pi
    spec=bell((U+.32)%1-.5,.036)+bell(U-.76,.076)+.67*bell(U-.38,.043)
    light=.5+.28*cos(t-1.18)+.18*cos(4*t+.36)
    grainline=sin(t*41+sin(t*12)*3+3*sin(9*V+3*sin(t*3)))+sin(t*77+3*cos(t*9-V*4))
    wood=ramp(V,[(0,'4a1f21'),(.16,'732f1c'),(.23,'ffac4c'),(.25,'68232a'),(.28,'89371e'),(.36,'d07135'),(.39,'ffa952'),(.405,'9c4624'),(.5,'fb9b48'),(.515,'ab5325'),(.559,'632527'),(.69,'41202a'),(.747,'672622'),(.767,'ffb866'),(.79,'db7333'),(.88,'a44a25'),(.94,'6b2b24'),(1,'3b1c29')])
    wood=mul(wood,.73+light*.43+grainline*.046)+ch(spec*(18+42*bell(V-.35,.11)+37*bell(V-.83,.06)))
    brass=ramp(light+spec*.52,[(.0,'a84513'),(.33,'ec8c20'),(.8,'ffc340'),(1.15,'ffeb86'),(1.3,'fffac2')])
    bands=mn(abs(V-.619)-.072,abs(V-.152)-.057)
    brass=mul(brass,.74+.28*mn(1,-bands*27)) + ch(bell(bands+.018,.009)*76)
    save(mix(wood,brass,inside(bands*H)),True)
    setup('plate');save(mix('8e4725','44262e',V+.12*sin(R*1.6)))
    for k in ['brass','stud']:
        setup(k)
        shade=sin(11*U+1.21)*.36+.18*cos(U*37)+.44*bell(U-.61,.04)
        c=ramp(V,[(0,'81341a'),(.10,'e48118'),(.13,'fff3a0'),(.22,'ffd048'),(.25,'ffa213'),(.35,'ffee8a'),(.38,'b4500b'),(.41,'ffbf20'),(.45,'fff5a3'),(.49,'c1690c'),(.50,'ffa012'),(.56,'fff0a4'),(.62,'ffdb50'),(.72,'ffc135'),(.76,'ffeda0'),(.86,'de7416'),(.92,'833424'),(1,'7b361e')])
        c+=ch(shade*78+grain(3)*3)
        if k=='brass':
            for a,b in [(.1875,.071),(.685,.07),(.4375,.059)]:
                f=(V-a)/b
                i=np.rint(U*36)
                tick=abs(U*36-i)*W/36
                m=sat((.82+.13*(i%3==0)-tick)*2)*sat((.75-.37*(i%3!=0)-abs(f))*5)
                m=mx(m,sat(4-tick-abs(f)*4)*(i%6==0))
                c=mix(c,'ffffaf',shift(m,1,0)*.9)
                c=mix(c,'944418',m)
        save(c)
def binding():
    colors=['d7433b','339355','255ba1','fca922','7f56b0','ffe3ac','eb6730','15959c']
    for k,hue in enumerate(colors):
        for cover in (False,True):
            setup(('cover' if cover else 'spine')+str(k))
            fibre=grain(1.3)*3+grain(4)*3+grain(9)*3+grain(18)*4
            if cover:
                d=ds(F,G,W,H,4.1)
                v=1.05-.17*V-.093*U+.175*bell(V-.23,.35)-.11*bell(V-.945,.018)
                c=mul(hue,v)+ch(fibre)
                c=mix(c,'362131',.4*bell(d,1.55))
                c+=ch(58*bell(d+2.2,1.14)+25*bell(V-.925,.014)+18*bell(U-.035,.018))
                c=mix(c,'702b20' if k==3 else '182038',.23*bell(R,.28*H))
                scuff=bell(d+1.5,2)*sat(grain(1)*1.6+grain(4)*.7-1)
                c=mix(c,'ffdfa3',.89*scuff)
                foil=ramp(V+.12*sin(U*9),[(0,'ffea86'),(.28,'fff4a8'),(.49,'ffbe32'),(.63,'ffe664'),(.83,'ee9d2f'),(1,'ffdc76')])
                if k in [3,5]:
                    foil=ramp(V+.1*cos(U*6),[(0,'663126'),(.33,'94412b'),(.56,'592632'),(.8,'b74a21'),(1,'793223')])
                c=stamp(c,mask(),foil,depth=1.25)
            else:
                # The long spine uses an asymmetric highlight along the curved
                # linen, ends dimmed under turned-in bands.
                d=mn(X,W-X)
                value=ramp(V,[(0,'583b47'),(.05,'67485a'),(.138,'b1aaa6'),(.26,'fff9ec'),(.42,'ede2d7'),(.72,'ebdcd2'),(.88,'c59284'),(.96,'97655e'),(1,'653744')])/211.
                c=value*col(hue)+ch(fibre)+ch(34*bell(V-.225,.085))
                c=mul(c,.78+.22*smooth(d/14))
                panel=ds(F,G,104 if k%2 else 116,23,6)
                c=mix(c,'241527' if k!=5 else '632535',.42*inside(panel))
                if k in (2,3,5,6):c=mix(c,'332135',.52*inside(ds(F,G,35,26,6)))
                bands=mn(abs(d-(21 if k%2 else 19))-3.6,abs(d-(30 if k%2 else 27))-1.20)
                if k in (1,2,4):bands=mn(bands,abs(d-34)-.77)
                c=mul(c,1-.36*bell(bands-.6,1.7))
                foil=ramp(V,[(0,'8a4223'),(.15,'ffbd34'),(.24,'fffdb4'),(.34,'ffd14d'),(.6,'ec8d20'),(.74,'ffdd6e'),(.92,'bc631f'),(1,'5f2731')])
                if k in (3,5):foil=mul('7d2929',.95+.7*bell(V-.27,.14))
                elif k in (0,4):foil=ramp(V,[(0,'96666c'),(.2,'fff5b8'),(.32,'fffff3'),(.64,'ffd894'),(1,'a35c46')])
                c=mix(c,foil+ch(bell(bands+.72,.65)*42),inside(bands))
                if k in [3,5]:foil=mix(foil,'ffea85',bell(F,20))
                c=stamp(c,mask(),mix(foil,'fff9d3',.19))
                c=mul(c,1.-.19*bell(U,.098)-.11*bell(U-1,.052))
                c=mix(c,'ffe1a3',sat(grain(1)*1.6+grain(5)-1.1)*bell(d-3,6))
            save(c,noise=3.8)
    for (i,l,w,_,a,x,y),(_,L,h,_,A,m,n) in zip(pile,pile[1:]):
        # For a contact shadow only the exposed parts of these maps survive
        # the planar boolean. Reproject into the next binding's coordinates.
        tx,ty,tw,th=slots['cover'+str(i)]
        setup('occlude'+str(i))
        ref=atlas[((ty+5+V*(th-10))*S).astype(int),((tx+5+U*(tw-10))*S).astype(int)].astype('f')
        a*=pi/180;A*=pi/180
        xx=l*(U-.5);yy=w*(.5-V)
        wx=x+cos(a)*xx-sin(a)*yy-m
        wy=y+cos(a)*yy+sin(a)*xx-n
        d=ds(wx*cos(A)+wy*sin(A),-wx*sin(A)+wy*cos(A),L-.3,h-.44,.35)
        shade=.24*bell(mx(0,d),1.52)+.40*bell(mx(0,d),.38)
        save(mix(ref,'351831',shade))
    for k in ['page','page2','page3']:
        setup(k)
        x=np.linspace(0,H*2,H*S)
        z=Y+sin(U*6+2*V)*.26+grain(7)*.22
        strokes=np.interp(z*1.21,x,rng.normal(0,1,len(x)))
        f=sin(z*2.35)+.36*sin(z*6)+strokes
        c=ramp(V,[(0,'743626'),(.045,'bf7849'),(.13,'f7c982'),(.33,'ffe7b4'),(.66,'fff1d3'),(.84,'ffe2ab'),(.96,'c88d55'),(1,'824426')])
        c+=ch(f*6+grain(14)*4+bell(U-.29,.14)*12)
        for i in range(26):
            y=rng.uniform(2,H-2);a=rng.uniform(0,1)
            c-=ch(bell(z-y,.43)*bell(U-a,rng.uniform(.04,.38))*rng.uniform(8,43))
        c=mul(c,1-.23*bell(U,.05)-.16*bell(U-1,.04))
        c=mul(c,1-.24*bell(V,.145)-.13*bell(V-1,.094))
        if k=='page3':c=mul(c,.86)
        save(c)
def paint():
    global atlas,rng
    atlas=np.zeros((1024*S,1024*S,3),np.uint8)+100
    rng=np.random.default_rng(442)
    subprocess.run(['python3','brush.py'],check=True)
    earth();binding()
    devices();paper()
    open('tmp/desk.rgb','wb').write(atlas.tobytes())
    subprocess.run(['python3','brush.py','compress'],check=True)

def recess(c,d,base):
    # Rolled edge of a recessed fitting
    c=mix(c,'fffdf6',bell(d-1.7,1.12))
    c=mul(c,1-.38*bell(d-.52,.89))
    c=mix(c,'182332',inside(d))
    c=mix(c,base,inside(d+1.66))
    return mul(c,1-.43*bell(d+1.35,2.6))

def iron(c,x,y,r=2.4):
    u=X-x;v=Y-y;t=np.hypot(u,v)/r
    c=mix(c,'fffdee',bell(t-1,.34))
    c=mix(c,'30354b',inside((t-.99)*r))
    c=mix(c,mix('637086','fff8e7',(.6-v/r)),inside((t-.79)*r))
    return mix(c,'333141',inside((t-.67)*r)*bell(u+.49*v,.44))
def devicecase(side):
    setup(side)
    mobile=side=='pside'
    calc=side=='cside'
    w,h=(12.6,25) if mobile else (13,20) if calc else (46,17)
    r=1.85 if mobile else 1.24
    # coordinates of case corners on the unrolled sides
    A=(w-2*r);B=(h-2*r);L=pi*r/2;tot=2*(A+B)+4*L
    f=U*tot
    s=f-tot*.5-L-A*.5
    a=f-L-A*.5
    t=f-2*L-A-B*.5
    b=f-4*L-2*A-B*1.5
    reflect=sum(bell((f-u+tot/2)%tot-tot/2,.45) for u in (L*.8,2*L+A-.2,3*L+A+B-.45,tot-B-.75))
    spec=reflect+.4*bell(s-2.3,1)+.55*bell(a+.8,2)+.63*bell(t+4,.85)+.6*bell(b-2,1.5)
    scuff=sat(grain(.98)*1.33+grain(4)*.41-.95)*bell(V-.21,.095)
    if mobile:
        c=ramp(V,[(0,'172441'),(.05,'fff994'),(.118,'ffad1f'),(.16,'632933'),(.216,'fffacc'),(.29,'668097'),(.4,'273652'),(.68,'1e2a44'),(.79,'0c1426'),(.85,'8695b7'),(.905,'edac45'),(1,'28304c')])
        c+=ch(spec*(53+79*bell(V-.3,.12)))
        c=recess(c,ds(s*6.8,G-1,19,8,3),'16101a')
        c=mix(c,'ec9d45',inside(ds(s*6.8,G-.4,9,1.3,.6)))
        for j in (-1,1):
            for i in range(4):
                u=(2+.82*i)*j
                c=recess(c,np.hypot((s-u)*6.8,G-1)-1.98,'050917')
        for q in [b+4,t-4,t-7.3]:
            d=ds(q*6.8,G,18,7,2.8)
            c=recess(c,d,'ffb721')
            c=mix(c,'ffec94',inside(d+1.4)*bell(G+1,.8))
        c=mix(c,'99aec3',bell((abs(s)-4.69)*7,.66))
    else:
        c=ramp(V,[(0,'fff5dc'),(.15,'fffdf3'),(.28,'dbd5c9'),(.43,'aca59f'),(.52,'9191a2'),(.567,'414156'),(.61,'fff5da'),(.66,'bab5ab'),(.72,'8f9198'),(.85,'70778d'),(1,'45445b')] if calc else [(0,'fff8ee'),(.19,'faffff'),(.4,'dbe1e9'),(.54,'9ba8bc'),(.591,'404c64'),(.676,'ecf4ff'),(.76,'8994b3'),(.88,'585f7d'),(1,'424762')])
        c+=ch(spec*(58-38*V))
        c=mul(c,1-.22*bell(t,B*.39)-.16*bell(b,B*.34))
        # charging port and warm metal corner screws
        c=recess(c,ds(a*6.9,G+2,17,7,2.7),'202638')
        c=mix(c,'d8a042',inside(ds(a*6.9,G+2,10,1.15,.55)))
        for xx in (A/2-1,1-A/2):
            c=iron(c,(tot*.5+L+A*.5+xx)*W/tot,H*.38,2.42)
        for j in range(5):
            u=(s-1.1*(j-2))*(6.9 if calc else 4.1)
            d=ds(u,G+3.2,1.88,6,.92)
            c=mix(c,'fffef8',shift(inside(d),.6,.72))
            c=mix(c,'384459',inside(d))
    save(mix(c,'fffbdf',scuff*.6),True)
def keys(calc):
    key='calc' if calc else 'keys'
    setup(key)
    w,h=(13,20) if calc else (46,17)
    L=W/w
    x=U*w;y=V*h
    # housing, scoop and main deck
    c=ramp(V,[(0,'fff6d9'),(.32,'fffae9'),(.6,'efe9de'),(1,'ded2c6')]) if calc else mix('fffdf8','d7dfed',V)
    dd=ds(x-w/2,y-h/2,w-.95,h-.95,.74)*L
    c+=ch(bell(dd+1.2,1.25)*36+grain(4)*1.24)
    if calc:
        d=ds(F,Y-44,190,55,7)
        c=recess(c,d,ramp(Y,[(15,'456c5c'),(28,'8fb182'),(51,'b9d69e'),(70,'94bf94')]))
        c=mix(c,'ffffdb',sat(1.0-abs(.75*Y+X-70)/19)**.13*inside(d+3)*.32)
        c=mix(c,'ffffdb',bell(.75*Y+X-95,2.5)*inside(d+3)*.47)
        for z in [163,175,187]:
            d=ds(X-z,Y-84,9,7,1.2)
            c=recess(c,d,'6c4547')
        c=iron(c,15,310,2.5);c=iron(c,W-15,310,2.5)
    else:
        d=ds(F,G,493,169,7)
        c=recess(c,d,'59647c')
    for u,v,ww,hh,txt,co in (calculator if calc else keyboard)():
        j=slice(max(0,int((v-hh*.5-.3)*S*H/h)),round((v+hh*.5+.3)*S*H/h))
        i=slice(max(0,int((u-ww*.5-.3)*S*W/w)),round((u+ww*.5+.3)*S*W/w))
        c0=c[j,i]
        dx=x[j,i]-u;dy=y[j,i]-v
        a=ww-.23 if calc else ww-.12;b=hh-.23 if calc else hh-.12
        r=.46 if calc else .235
        key=ds(dx,dy,a,b,r)*L
        # Occlusion outside of wells, dark bottom and corners
        shadow=ds(dx-.08,dy-.135,a,b,r)*L
        c0=mix(c0,'252439',sat(.89*bell(shadow,2.88)+.85*bell(key,1.64)))
        hue=(['5b7192','8da0b0','f64b3d','ffb52a'] if calc else ['fffcf2','889aba','ff5040','ffbd27'])[co]
        dark='493447' if co>1 else '232d47'
        grey=dy/b+.5
        lip=(.22 if calc else .286)*L
        face=key+lip
        under=mix(dark,hue,.77-.38*grey)
        under+=ch(bell(abs(dx)-a*.36,.123)*28)
        facecolor=mul(hue,.95-.118*grey+.115*bell(grey-.78,.18))
        facecolor+=ch(32*bell(dy+.58,.48)*bell(dx+.5,.84))
        under=mix(under,facecolor,smooth((1.15-face)/2.6))
        under+=ch((33+41*(1-grey))*bell(face-.06,.82)+12*bell(key+1.42,.78))
        under=mul(under,1-.45*bell(key,1.08))
        c[j,i]=mix(c0,under,inside(key+.13))
    a=art();m=a[:,:,3]/255.
    c=mix(c,'182034' if calc else 'ffffff',shift(m,.36,.6)*.63)
    save(overlay(c),noise=.99)
def phoneglass():
    setup('phone')
    d=ds(F,G,W,H,20)
    c=ramp(V,[(0,'455776'),(.18,'21345d'),(.70,'161e36'),(1,'364462')])
    c+=ch(bell(d+1.1,.57)*83)
    e=ds(F,G-1,W-9,H-9,16)
    c=mix(c,'0e1422',inside(e))
    c=mix(c,ramp(V,[(0,'134789'),(.32,'2267b2'),(.63,'154a98'),(1,'10285a')]),inside(e+1.6))
    # An alpine dusk wallpaper
    for y,hue in [(246,'1c65a8'),(257,'164681'),(265,'102857')]:
        t=Y-y+abs(F*.22)+sin(X*.065+y)*5+5*cos(y+X*.12)+grain(7)*2.4
        c=mix(c,hue,inside(-t)*inside(e+1.8))
    c=mix(c,'70f9ff',bell((X-34)*.52,19)*bell(Y-218,38)*.51)
    c=mix(c,'0b1226',inside(ds(F,Y-8.2,42,20,8)))
    c=mix(c,'3d5675',inside(ds(F+1,Y-12,19,2.6,1.2)))
    c=mix(c,'8fceeb',bell(X-96,1.13)*bell(Y-12,1.23))
    for j,hue in enumerate(['ff4d3f','9863e8','ff7a98','f6faff','13c681','ffad17','ff4736','9661e1','fffaee','4be292','26bced','ff9819']):
        x=26.7+36.9*(j%4);y=50+40*(j//4)
        d=ds(X-x,Y-y,29.6,29.6,7.2)
        c=mix(c,'0a143f',bell(shift(d,0,2),2.53)*.57)
        ic=mul(hue,.94-.009*(Y-y))+ch(23*bell(Y-y+10,6)+32*bell(d+.89,.77))
        c=mix(c,ic,inside(d))
    c=mix(c,'101c4f',bell(ds(F,Y-282,133,24,12),2))
    c=mix(c,'f8fbff',inside(ds(F,Y-281,132,24,12)))
    c=mix(c,'faf8ef',inside(ds(F,Y-306,44,2.26,1.13)))
    c=overlay(c)
    for q,b,a in [(239,19,.21),(271,3,.18),(83,18,.14)]:
        c=mix(c,'a4f8ff',inside(abs(Y+.64*X-q)-b)*a)
    c=mix(c,'bdeeff',bell(e+.93,.58)*.83)
    c+=ch(39*bell(e+2,.79)*bell(Y-27,89))
    save(c,noise=.81)

def devices():
    keys(True);keys(False);phoneglass()
    for k in ['pside','kside','cside']:devicecase(k)
    for k in ['backcalc','backkeys','back']:
        setup(k)
        if k=='back':
            c=mix('132038','3c4863',V)+ch(bell(F-G*.33,15)*11)
            c=overlay(c)
            for x in [13,27]:
                r=np.hypot(X-x,Y-14)
                c=recess(c,r-6.8,'0e1825')
                c+=ch(bell(r-3.6,.76)*68+bell(X-x-1,1.42)*bell(Y-12,1.65)*176)
            c=mix(c,'fff7c0',inside(np.hypot(X-40,Y-14)-3.5))
        else:
            c=mix('a4a6b3','d4d5d7',U*.36+V*.53)
            for x in (11,W-11):
                for y in (9,H-9):
                    c=recess(c,ds(X-x,Y-y,12,6,2.84),'424252')
            if k=='backcalc':
                c=recess(c,ds(F,Y-32,72,37,3),'bdb8b4')
                c=iron(c,W/2,23,3.4)
        save(c)

def paper():
    for k in ['pad0','pad1','under0','under1','leaf0','leaf1']:
        setup(k)
        pink=k.endswith('1')
        hue='ffa7bd' if pink else 'ffec61'
        if k.startswith('pad'):
            # lemon/pink paper warming to a springy rolled corner
            c=mix(hue,'fffbff' if pink else 'fffdd3',.21+.28*bell(V-.42,.47))
            c+=ch(grain(2)*1.3+grain(13)*3+8*cos(U*3+V*6))
            bend=1-V+.45*U**2.5
            c=mix(c,'dc394b' if pink else 'ef8721',.57*bell(bend-1.29,.062))
            c=mix(c,'fffef4',.72*bell(bend-1.41,.06)+bell(V-.1,.04)*.26)
            c+=ch(46*bell(D-1.46,.86))
            c=overlay(c)
        elif k.startswith('leaf'):
            d=((Y/H+.014+.002*sin(U*9+Y*.1))*4)%1.
            c=ramp(d,[(0,'aa5c72'),(.055,'ffeff5'),(.27,'ffbcd2'),(.69,'ff99b9'),(.93,'eb7490'),(1,'a94a6f')] if pink else [(0,'b16a25'),(.055,'fffec4'),(.28,'fff578'),(.68,'ffdc57'),(.93,'f1b02d'),(1,'aa6b27')])
            c+=ch(8*sin(Y*2.3+sin(U*5)*.46)+6*sin(Y*5.2)+grain(3)*2.14)
            c=mul(c,.72+.16*bell(V-.32,.59)+.12*bell(U-.38,.35)-.115*bell(d-.97,.08))
            c+=ch(bell(U-.024,.021)*47+bell(U-.98,.016)*33)
        else:
            c=mul(hue,.50+.46*V**3+.015*grain(12))
            if k.startswith('under'):
                c=mix(c,hue,.85*smooth((V-.90)*16)+bell(D,1.8)*.34)
            else:c=mul(c,.81)
        save(c,noise=2.25)
    setup('edge')
    c=ramp(V,[(0,'ffedbb'),(.25,'fff8d9'),(.4,'eed59f'),(.52,'b97652'),(.6,'ffe4b1'),(.8,'dbad7d'),(1,'b0795b')])
    save(c+ch(grain(6)*4),True)
    for k in ['letter','backenv']:
        setup(k)
        v=V
        c=mix('fffbda','f4c684',V*.86)+ch(grain(6)*2+grain(16)*2)
        if k=='letter':
            # diagonal folds, lower pockets and top flap
            left=mn(X,W-X)
            q=(H-Y-left*.64)*.84
            c=mix(c,'ad572b',.68*bell(q-1,2.5)+.26*bell(q-3,12))
            c=mix(c,'ffe6b7',inside(q))
            c+=ch(44*bell(q+1.51,1.2))
            c=mul(c,1-.23*bell(D,2.3))
            line=(Y-.891*left)*.77
            c=mix(c,'a14f27',.61*bell(line-1,1.8)+.27*bell(line-3,8.7))
            flap=mix('fff8df','ffdf9d',V)
            flap+=ch(35*bell(line+1.45,1.2)+grain(6)*1.3)
            flap=mix(flap,'c67936',.75*bell(line+6,.65))
            c=mix(c,flap,inside(line))
            rim=mn(mn(left,Y),H-Y)
            c=mix(c,'e5a456',bell(rim-4.75,.71)*.81)
            c+=ch(31*bell(rim-2,1.17))
            rr=np.hypot(F,G-18)
            c=mix(c,'874127',.52*bell(rr-22,6)+.54*bell(rr-23,2.6))
            c=mix(c,'b9442a',inside(rr-22.9))
        else:
            c=overlay(c)
        save(c,noise=3.85)
    setup('wax')
    t=np.arctan2(-G,F)
    shade=sin(t-.5)
    c=ramp(R,[(0,'ff5846'),(17,'e33227'),(20,'a31a23'),(21.8,'771220'),(23,'f34431'),(25,'ff6952'),(28,'da1a18'),(31,'851726'),(33,'5d111f')])
    c+=ch(shade*R*1.48+bell(R-24,1.43)*mx(0,sin(t*4+1))*87)
    c=stamp(c,mask(),'ffc24f','71041d','fffbbe',1.6)
    save(c)
