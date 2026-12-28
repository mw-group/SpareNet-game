"""Airbrush the common sRGB atlas. Coordinates use the finished texel size or local metres."""
from layout import tiles
import numpy as np
from math import pi
from numpy import sin,cos,exp,abs,sqrt,maximum as mx,minimum as mn,clip,hypot,arctan2
rng=np.random.default_rng(31)
def col(s):
    if not isinstance(s,str):return np.array(s,dtype='f')
    return np.array(list(bytes.fromhex(s)),dtype='f')
def sat(x):return clip(x,0,1)
def mix(a,b,t):return col(a)+(col(b)-col(a))*sat(t)[...,None]
def G(x,s):return exp(-((x/s)**2))
def E(x,w):return sat(.5-x/w)
def rect(x,y,a,b,r=0):
    u=abs(x)-a+r; v=abs(y)-b+r
    return mn(mx(u,v),0)+hypot(mx(u,0),mx(v,0))-r
def line(x,y,p,q):
    a,b=p; c,d=q
    u=c-a;v=d-b
    t=sat(((x-a)*u+(y-b)*v)/(u*u+v*v))
    return hypot(x-a-u*t,y-b-v*t)
def poly(x,y,pts):
    inpoly=np.zeros(x.shape,bool); dist=1e6
    for i,p in enumerate(pts):
        q=pts[i-1]
        dist=mn(dist,line(x,y,p,q))
        if p[1]!=q[1]:
            inpoly ^= ((y>p[1])!=(y>q[1])) & (x < (q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0])
    return np.where(inpoly,-dist,dist)
def rot(x,y,a):return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
def ramp(x,colors):
    return np.stack([np.interp(x,[t[0] for t in colors],[col(t[1])[i] for t in colors]) for i in range(3)],-1).astype('f')
def tile(name,S):
    global X,Y,W,H,xx,yy,bg,g1,g2,g3,g4
    a,b,w,h=tiles[name]; W=w-10;H=h-10
    xx,yy=np.meshgrid((np.arange(w*S,dtype='f')+.5)/S-5,(np.arange(h*S,dtype='f')+.5)/S-5)
    X=xx/W;Y=yy/H
    def noise(freq,stretch=1):
        u=xx/freq; v=yy/freq/stretch
        i=np.floor(u).astype(int); j=np.floor(v).astype(int)
        p=(u-i).astype('f');q=(v-j).astype('f')
        p=p*p*(3-2*p);q=q*q*(3-2*q)
        n=rng.standard_normal((np.ptp(j)+3,np.ptp(i)+3),dtype='f')
        return (1-q)*(n[j,i]*(1-p)+n[j,i+1]*p)+q*(n[j+1,i]*(1-p)+n[j+1,i+1]*p)
    g1=noise(.65);g2=noise(2.1);g3=noise(6);g4=noise(15)
def put(c,f):
    global bg
    f=sat(f)[...,None]
    bg=bg+(col(c)-bg)*f
def light(f,tint=(1,.91,.72)):
    global bg
    bg+=f[...,None]*col(tint)
def wing(x,y,fill=False):
    # A tiny courier's letter with swept feathers
    u=abs(x)
    d=rect(x,y,.45,.308,.065)
    a=mn(line(u,y,(.395,-.247),(.022,.044)),line(u,y,(.402,.241),(.137,-.04)))
    a=mn(a,line(u,y,(.022,.044),(0,.048)))
    s=mx((d if fill else abs(d)-.037),.033-a) if fill else mn(abs(d)-.038,mx(a-.033,d))
    w=poly(u,y,[(.52,-.164),(.68,-.192),(.84,-.247),(1.04,-.386),(1.031,-.24),(.985,-.144),(.91,-.094),(.95,-.07),(.91,.012),(.815,.071),(.854,.09),(.802,.154),(.712,.187),(.52,.2)])
    if fill:
        cut=mn(line(u,y,(.69,-.074),(.99,-.145)),line(u,y,(.67,.065),(.91,.02)))
        s=mn(s,mx(w,.018-cut))
    else:
        s=mn(s,mn(abs(w)-.035,mn(line(u,y,(.67,-.073),(.946,-.133)),line(u,y,(.67,.065),(.86,.018)))-.03))
    return s
def waves(x,y):
    y=y+.13*sin(x*4.9)
    return mx(abs(x)-1,mn(abs(y),abs(abs(y)-.32))-.068)
def stamp(d,w=1):
    put('ffed99',E(d-w*.49,.9)*.64)
    put('76391e',E(d-.27,.6)*sat(.95+.06*g1+.04*g2))
def paper(m,k):
    global bg
    # Two distinct folds. A flap shadow follows the folded diagonal all the way to the turned edge.
    x=(X-.5)*.70; y=Y; u=abs(x)
    lightpaper=['fff2a7','ffdf7e','f8bb54','b66b34'] if m else ['ffd884','e8a25c','cb8046','884227']
    bg=ramp(y,[(0,lightpaper[0]),(.08,lightpaper[0]),(.22,lightpaper[1]),(.67,lightpaper[2]),(.9,lightpaper[2]),(1,lightpaper[3])])
    light(8*sin(11*x+1.1-3*y)+4*g1+2.4*g2+1.8*g3+1.4*g4)
    if k:put('733525',.14*sat(9*y)*(.79-.33*cos(10*x)))
    light(-17*G(y-.87,.24)-6*G(y-.36,.29)+10*G(y-.12,.08))
    light(16*G(y-.12,.09)*G(x+.16,.22)-16*G(y-.85,.17)+7*G(y-.91,.022))
    light(14*G(u-.265,.032)-14*G(u-.35,.042)+8*G(u-.278,.005))
    U=u+.0007*g3
    d=(.52-1.44*mx(U-.09,0))-y+.0019*g3
    e=(.57+1.49*mx(U-.070,0))-y+.0012*g3
    f=.55+.45*sat((u-.09)/.1)
    if k:
        d=.459-1.32*mx(U-.077,0)-y+.0015*g3
        e=.54+1.47*mx(U-.054,0)-y+.002*g3
    fade=sat((.338-u)*14)
    light((-21*G(e,.027)-21*G(e,.005)+36*G(e+.012,.008))*fade)
    light((-17*G(d,.069)-55*G(d+.007,.022)-34*G(d,.006)+43*G(d-.006,.011))*fade)
    light((6+6*G(d-.05,.05))*sat(80*d)*fade)
    # centre ribbon seats in the paper
    put('803915',.36*G(u-.06,.019)+.32*G(u-.06,.005))
    if m:
        light(-10*G(x,.17)*G(y,.145))
        if not k:
            # penumbra from the loops and both tapered fly ends over the front fold
            p=abs(x-.009)
            df=poly(p,y,[(.022,-.055),(.11,-.03),(.222,.278),(.162,.249),(.098,.325),(.061,.156)])
            put('783017',.44*G(p-.119,.12)*G(y,.109)+.39*E(df-.007,.084)+.21*E(df,.023))
            light(-12*G(df,.038))
        else:light(-7*G(y-.25,.19))
    # rub marks and nicks
    light(sat(.38*g2+.42*g1+.29*g3-.12)*(G(u-.274,.014)+G(y-.097,.019)+G(y-.90,.009))*35)
    if not k:
        a,b=rot((x-.18)/.084,(y-.56)/.134,-.19)
        stamp(wing(a,b)*29)
        a,b=rot((x+.195)/.049,(y-.546)/.079,.14)
        d=abs(rect(a,b,.905,.93,.11))-.075
        holes=mx(abs(abs(a)-.99),abs((b+.19)%.38-.19))
        holes=mn(holes,mx(abs(abs(b)-1),abs((a+.19)%.38-.19)))
        d=mx(d,.082-holes)
        stamp(mn(d,waves(a*1.54,b*1.33))*16)
    else:
        a,b=rot((x+.178)/.056,(y-.541)/.096,-.085)
        r=hypot(a,b)
        h=arctan2(a,b)
        d=abs(r-.87-.043*cos(h*22))-.084
        star=poly(a,b,[(sin(t*pi/5)*(.57 if t%2==0 else .277),-cos(t*pi/5)*(.57 if t%2==0 else .277)) for t in range(10)])
        stamp(mn(star,d)*18)
        stamp(waves((x-.182)/.059,(y-.557)/.086)*17)
    # binding pigment, at the foot
    put('773718',.24*G(y-1,.05))
    # The colour on the lip of the paper is sampled from the same stock as the flat lid.
    put('ffed96' if m else 'ffe195',sat((.058-y)*18)*(.98 if not (m and not k) else sat((u-.19)*17)))
colors=[['550f21','8b1423','ba1b28','ee3032','ff6560','ffb487'],
        ['0b174c','112f74','194fb6','287ee9','5fafff','b2eaff'],
        ['81321b','b4510b','e59000','ffbd0a','ffde44','fff397']]
def dye(k,t):
    return ramp(t,list(zip([-.25,.04,.32,.63,.93,1.25],colors[k])))
def stitch(d,f,k,wide=1):
    dx=abs((f+.5)%1-.5)
    shape=hypot(mx(abs(d)-.08,0),mx(dx-.281,0)*7)-wide*.64
    put(colors[k][0],E(shape-.78,1.05)*.42)
    put('ffda77' if k!=2 else 'fff6ce',E(shape,.72)*.96)
    put('fffada',E(shape+.18,.54)*sat(.3-.4*d))
def strap(k):
    global bg
    u=abs(X-.5)*2
    t=np.interp(Y,[0,.043,.085,.13,.216,.4,.777,.886,.91,.956,1],[.82,.89,1.09,.71,.60,.58,.49,.4,.55,.24,.02]).astype('f')
    t=t+.076*cos(7*X)+.026*g4+.01*g3+.009*g1-.33*u**4+.18*G(u-.87,.063)-.4*G(u-.99,.065)
    bg=dye(k,t)
    light(4*sin(105*X)+1.6*g1+3*g2+1.4*sin(827*Y))
    stitch((u-.679)*27,Y*26+.1,k,1.26)
    light(-52*G(Y,.035)+35*G(Y-.093,.015)*G(u,.8)+18*G(u-.9,.036))
def lid(m):
    global bg
    x=(X-.5)*.534;y=(Y-.5)*.534
    u=abs(x);v=abs(y); r=hypot(x,y)
    bg=mix('ffda83' if not m else 'ffe888','ffe79c' if not m else 'fff3a7',.6-y*2+x)
    light(g1*5+g2*3+g3*2+g4*2-31*G(mn(u,v)-.06,.014)*E(r-.27,.02))
    put('99431e',.6*G(r-.246,.015)+.42*G(r-.244,.004))
    put('bb7136',E(r-.243,.0015))
    put(mix('fffbec','ffedc7',.52+y*1.8+x),E(r-.239,.001))
    light(-47*G(r-.24,.004)+8*G(r-.234,.005)+g1*2+1.2*g2)
    a=arctan2(y,x)
    put('c48645',(.5+.3*sin(a*5))*G(r-.225,.00165))
    put('ce9654',E(hypot(r-.212,((a*48/(2*pi)+.5)%1-.5)*.028)-.0032,.0012)*.82)
    light(-18*G(r-.15,.042)-9*G(r,.165))
    if m:
        put('6d2913',.64*G(y-.2,.066)*G(x,.205)+.45*G(y-.228,.053)*G(x,.145))
def mark(k):
    global bg
    x=(X-.5)*.37;y=(Y-.5)*.39
    if k==0: d=hypot(x,y)-.156
    if k==1: d=rect(x,y,.1365,.1365,.026)
    if k==2: d=poly(x,y,[(0,.197),(.188,-.128),(-.188,-.128)])
    bg=dye(k,.62-1.3*y-.39*x-.44*G(d,.012)+.12*G(d+.016,.007))
    light((17*G(d+.009,.005)+36*G(d+.013,.0035))*sat(.4-3*x-4*y))
    light(37*G(x+.058,.055)*G(y+.085,.024)+2*g1+1.8*g2+2*g3)
    put(colors[k][1],E(d+.002,.004)*.0+.52*G(d,.003))
def mat(k):
    global bg
    x=X-.5;y=Y-.5
    u=abs(x);v=abs(y)
    d=rect(x,y,.499,.499,.04)
    t=.59-.13*y+.045*g4+.016*g1+.01*g2
    bg=dye(k,t-.22*G(d,.028)-.1*G(d+.047,.018)+.14*G(d+.018,.008))
    # narrow braid and four diamond-shaped changes of stitch
    a=mx(u,v);b=mn(u,v)
    stitch((a-.448)*236,b*21,k,1.43)
    put('ffe59a',E(abs(u-.448)+abs(v-.448)-.024,.003))
    put(colors[k][1],E(abs(u-.448)+abs(v-.448)-.009,.003))
    if k==0: z=hypot(x,y)-.282
    if k==1: z=rect(x,y,.246,.246,.027)
    if k==2: z=poly(x,y,[(0,.341),(.33,-.228),(-.33,-.228)])
    put(colors[k][0],.5*G(z-.005,.012))
    put('ffe3a6',G(z-.023,.0026)*.9)
    put('fff7dd',E(z,.003))
    light(-19*G(z,.005)+6*G(z+.013,.009)+5*g1+2*g2+2*g3+1.9*sin(xx*3)*sin(yy*2.6))
    light(-9*G(x-.5,.12)*G(y-.49,.11))
def silk(k):
    global bg
    # Longitude and measured distance from pole, in the same order as the loft
    a=(X-.5)*2*pi; y=sat(Y)
    # broad studio sky and warm reflected ground
    f=.454+.43*cos(y*pi*1.11)+.103*cos(a+.67)*sin(pi*y)+.035*cos(2*a+1.9)*sin(pi*y)
    f+=.234*G(y-.81,.102)*(.7+.3*cos(a-1))-.17*G(y-1,.092)
    f+=.098*sin(a*3+1.4)*G(y-.7,.24)
    f+=.009*g4+.006*g3+.003*g2
    f+=G(y-.12,.22)*.12*G(a+.52,1.13)
    f+=.04*G(y-.89,.13)*sin(a*17+3*sin(a*3)+7*y)
    bg=dye(k,f)
    light(16*G(y-.675,.1)*G(a+1.57,.46)+29*G(y-.38,.25)*G(a-1.42,.27),(.86,.93,1.16))
    light(16*G(y-.65,.086)*G(a-2.12,.5)+1.7*g1+.98*g2+.78*g3)
    for i in [-1,1]:
        d=(a-i*(1.63+.028*sin(10*y)))
        light((9*G(d+.02,.018)-11*G(d,.022))*sin(pi*y))
    for pos,z,r in [(-.62,.255,1.0), (2.48,.272,1.0),(-2.485,.378,.95)]:
        a1=(a-pos+pi)%(2*pi)-pi
        u,v=rot(a1*53,(y-z)*214,.48)
        w=hypot(u/(7*r),v/(10*r))
        put('fffce5',.43*G(w,1.66)+.15*G(w,3.7)+E(w-.94,.37)*.87)
        put('fffdf1',E(hypot(u-1,v-15*r)-2.65*r,1.9)*.98)
    put('fff7cb',G(y-.159-.025*cos(a*3),.026)*G(a-.92,.57)*.49)
    put('fffaf2',G(y-.44,.114)*G(a-1.31,.21)*.17)
    put('ffb568' if k!=1 else '77c5ff',G(y-.797,.037)*G(a+1.03,.38)*.36)
    put('fff7d0',G(y-.211,.05)*G(a+.89,.29)*.25)
    put('ffecd3',G(y-.744,.032)*G(a-.96,.43)*.32)
    # postman's badge, foreshortened around a plump balloon
    x=a*1.28; v=(y-.465)*4.64+.036*x**2
    d=wing(x,v,True)
    put(colors[k][0],.74*E(d-.019,.037)+.25*G(d,.109))
    put('f59b26',E(d,.02))
    if k==2: put('9f481e',E(d+.008,.025))
    put(mix('fff9ac','ffb02c',.4+1.44*v-.18*sin(8*x)),E(d+.029,.026))
    light(39*G(d+.053,.028))
    if k==2:put('fffef4',E(d+.05,.024)*.62)
    for xx1,yy1,r1 in [(.78,-.44,.102),(-.83,.36,.064)]:
        u=abs(x-xx1); w=abs(v-yy1)
        put('fffbbc',E((sqrt(u)+sqrt(w))**2-r1,.032))
    put(colors[k][4],sat((.06-y)*19))
    put(colors[k][0],sat((y-.91)*9)*.77)
def bow(k):
    global bg
    # Outer ribbon goes from knot, over loop, back along bottom.
    f=ramp(X,[(0,'171717'),(.13,'949494'),(.24,'d9d9d9'),(.31,'ededed'),(.42,'a0a0a0'),(.57,'696969'),(.72,'373737'),(.84,'393939'),(1,'080808')])[...,0]/255
    u=abs(Y-.5)*2
    f+=.075*sin(Y*5.1+.61)+.022*g3+.008*g2-.105*cos(Y*12+X*7)*G(X,.2)
    bg=dye(k,f-.16*u**4+.16*G(u-.855,.1)-.27*G(u-.972,.035))
    stitch((u-.665)*33,22*X,k,1.38)
    light(4*sin(176*Y+.4*g2)+3*g1+22*G(X-.258,.052))
def lip(k):
    global bg
    bg=dye(k,.28-.22*X+.35*G(X-.23,.25)-.14*G(Y,.1)-.14*G(Y-1,.18))
    light(11*G(X,.22)+7*G(Y-.33,.2))
def tail(k):
    global bg
    # left of patch is the inner loop and right is the notched fly end
    a=abs(2*X-.438)*2.31
    b=abs(2*X-1.57)*2.31
    bg=dye(k,-.1+.34*a**3+.14*sin(Y*5)-.12*G(Y,.27)-.11*G(Y-1,.15))
    f=.61-.46*G(Y,.25)+.34*G(Y-.54,.093)+.09*cos(7*b+Y)-.25*b**3+.16*G(b-.88,.056)
    put(dye(k,f),E(.5-X,.005))
    stitch((b-.688)*22,10*Y,k,1.07)
    light(-43*G(Y-1,.052)+37*G(Y-.94,.021)+g1*2+g2*2)
    put(colors[k][0],E(.5-X,.005)*.45*G(Y,.16))
def knot(k):
    global bg
    u=abs(X-.5)*2
    t=.47+.44*cos(Y*pi*1.12)-.28*u**3+.19*G(u-.8,.087)+.057*sin(11*X)+.014*g2
    bg=dye(k,t+.044*g3+.13*G(u,.27))
    put('ffcd63' if k!=2 else 'fff7ba',G(u-.626,.042)*.75)
    light(32*G(Y-.25,.082)*G(u,.64)+2*g1)
def hardware(name):
    global bg
    if name=='cord':
        x=X; y=Y
        u=(x+Y*9)%1
        bg=ramp(u,[(0,'b47546'),(.17,'ffda91'),(.36,'fffbe1'),(.78,'f7d287'),(.94,'cd874c'),(1,'b47546')])
        light(10*sin(X*4*pi)+3*g1)
    if name=='gold':
        bg=ramp(Y,[(0,'6f3026'),(.1,'f0902f'),(.21,'fff9bc'),(.32,'ffb843'),(.42,'b75b28'),(.51,'7c3518'),(.56,'d07828'),(.68,'fff7c3'),(.77,'ffc344'),(.92,'b95416'),(1,'6f2c19')])
        light(21*cos(X*4*pi-1)+9*sin(X*6*pi)+3*g1)
        put('fffed2',.83*G(Y-.67,.061)*G(X-.49,.052))
    if name=='fringe':
        x=X+.017*g3+.018*sin(5*Y); y=Y
        bg=ramp(y,[(0,'aa6843'),(.14,'ffd994'),(.28,'ffedc8'),(.43,'e5b475'),(.53,'fff3d0'),(.82,'fff7d9'),(.89,'ffdfa0'),(1,'bb784a')])
        light(-37*(abs(X-.5)*2)**3+10*sin(28*x)+6*sin(51*x)+5*g1)
    if name=='welt':
        bg=ramp(Y,[(0,'ae5629'),(.09,'e1ad6f'),(.32,'ffebaf'),(.50,'fff9de'),(.64,'ffdb95'),(.70,'cb7945'),(.8,'ae4728'),(.89,'e78539'),(1,'76312a')])
        x=(X*17+Y*1.75)%1
        light((-23*G(x-.66,.129)+13*G(x-.42,.21))*G(Y-.37,.28)+3*g1)
    if name in ['underside','bottom']:
        bg=mix('994f29','e49548',.40+.22*cos(4*X)*sin(5*Y))
        light(-25*G(mn(abs(X-.5),abs(Y-.5))-.097,.021)+21*G(abs(X-.5)-abs(Y-.5)-.015,.015)-29*G(abs(X-.5)-abs(Y-.5),.013))
        light(6*g1+3*g2-24*G(mn(mn(X,Y),mn(1-X,1-Y)),.077))
def atlas(S=3):
    global rng
    rng=np.random.default_rng(7923)
    out=np.full((1024,1024,3),[211,127,66],dtype='f')
    for name,(a,b,w,h) in tiles.items():
        tile(name,S)
        if name[-1].isdigit():
            k=int(name[-1])
            if name.startswith('paper'):paper(k//2,k%2)
            else:globals()[name[:-1]](k)
        else:hardware(name)
        out[b:b+h,a:a+w]=np.clip(bg,0,255).reshape(h,S,w,S,3).mean((1,3))
    # Carry the top colour over the rolled edge, including the bow's soft shadow.
    # Both axis and diagonal seams follow the same interpolation as the actual UVs.
    for m in (0,1):
        x,y,w,h=tiles['lid'+str(m)]
        for k in (0,1):
            a,b,W,H=tiles['paper'+str(m*2+k)]
            side=out[b:b+H,a:a+W]
            u=abs((np.arange(W)+.5-5)/(W-10)-.5)*.70
            sx=np.interp(u,[0,.06,.277,.35],[0,.06,.211,.2506])*np.sign(np.arange(W)-128)
            sy=np.interp(u,[0,.277,.35],[.267,.267,.2506])
            if m and not k:sy-=.01*sat((sy-.20)/.065)
            if k:sy*=-1
            xx=np.floor(x+5+(.5+sx/.534)*(w-10)).astype(int)
            yy=np.floor(y+5+(.5+sy/.534)*(h-10)).astype(int)
            colour=out[yy,xx]
            side[:26]=mix(side[:26],colour[None],sat((24-np.arange(26))[:,None]/17)**1.5)
        # adjacent sheets of paper bend around the same corner
        patch=out[0:224,512*m:512*(m+1)].reshape(224,2,256,3)
        edges=np.stack([patch[:,i,0:18] for i in (0,1)]+[patch[:,i,-1:-19:-1] for i in (0,1)]).mean(0)
        weight=sat((18-np.arange(18))/11)[None,:]
        for k in (0,1):
            for c in [patch[:,k,0:18],patch[:,k,-1:-19:-1]]:
                c[:]=mix(c,edges,weight)
    return out
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(atlas().astype('uint8')).save('tmp/atlas.png')
