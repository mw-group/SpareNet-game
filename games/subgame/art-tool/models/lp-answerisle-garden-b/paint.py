"""Paint the single diffuse atlas. Parameters in unwound cloth and carpentry space."""
import numpy as np
from numpy import cos,sin,sqrt,exp,pi,arctan2,abs,minimum as mn,maximum as mx
from PIL import Image
from layout import atlas
from functools import lru_cache
T=pi*2
@lru_cache(None)
def ink(h):
    return np.array(bytes2(h),np.float32)
def bytes2(h):return list(bytes.fromhex(h))
def c(h):return ink(h) if isinstance(h,str) else h
def sat(f):return np.clip(f,0,1)
def sq(x):return np.square(x)
def g(d,r):return exp(-sq(d/r))
def s(d,r=.003):return sat(.5-d/r)
def sm(x):
    t=sat(x);return t*t*(3-2*t)
def mix(a,b,f):return c(a)+(c(b)-c(a))*sat(f)[...,None]
def grad(x,*keys):
    return np.stack([np.interp(x,[k[0] for k in keys],[ink(k[1])[i] for k in keys]) for i in range(3)],axis=-1).astype('f')
def add(a,x):a+=np.asarray(x)[...,None]
def shade(a,x):a*=np.asarray(x)[...,None]
def lay(a,b,f):a+= (c(b)-a)*sat(f)[...,None]
def length(x,y):return np.hypot(x,y)
def dot(a,x,y,r,h,op=1,soft=.004):
    lay(a,h,s(length(x,y)-r,soft)*op)
def turn(x,y,t):return x*cos(t)+y*sin(t),y*cos(t)-x*sin(t)
def seg(x,y,X,Y,U,V):
    dx,dy=U-X,V-Y
    t=sat(((x-X)*dx+(y-Y)*dy)/(dx*dx+dy*dy))
    return length(x-X-t*dx,y-Y-t*dy)
def path(x,y,pts):return np.minimum.reduce([seg(x,y,*a,*b) for a,b in zip(pts,pts[1:])])
def box(x,y,w,h,r=0):
    p=abs(x)-w+r;q=abs(y)-h+r
    return length(mx(0,p),mx(0,q))+mn(0,mx(p,q))-r
def poly(x,y,pts):
    ins=np.zeros_like(x,dtype=bool)
    d=x*0+100
    for a,b in zip(pts,pts[1:]+pts[:1]):
        d=mn(d,seg(x,y,*a,*b))
        ins^=((a[1]>y)!=(b[1]>y))&(x< (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0])
    return np.where(ins,-d,d)
def noise(u,v,w,h,seed=1):
    data=np.random.default_rng(seed).normal(size=(h,w)).astype('f')
    x=u*w;y=v*h
    i=np.floor(x).astype(int);j=np.floor(y).astype(int)
    p=sm(x-i);q=sm(y-j)
    return (data[j%h,i%w]*(1-p)+data[j%h,(i+1)%w]*p)*(1-q)+(data[(j+1)%h,i%w]*(1-p)+data[(j+1)%h,(i+1)%w]*p)*q
def cloth(u,v,w,h):
    x=u*w+.13*sin(v*26+sin(u*32));y=v*h+.09*sin(u*52+v*14)
    return 3.6*(sin(T*x)+sin(T*y))+4*cos(pi*x)*cos(pi*y)+3*noise(u,v,50,21)+2*noise(u,v,w,h,7)
def stitch(a,d,k=1):
    lay(a,'59231b',.75*g(d-.018*k,.038*k))
    lay(a,'efb969',s(d-.027*k,.01*k))
    lay(a,'fff8ca',s(d-.016*k,.01*k))
def applique(a,d,h='fff6d6',k=1):
    lay(a,'4b1b1e',.67*g(d,.044*k))
    lay(a,'ac5728',s(d-.010*k,.012*k))
    lay(a,h,s(d,.012*k))
def daisy(a,x,y,col='fff4db',n=8,sz=1):
    x=x/sz;y=y/sz
    r=length(x,y);ang=arctan2(y,x)
    t=(ang+pi/n)%(T/n)-pi/n
    X=r*sin(t);Y=r*cos(t)
    d=length(X*2.1*(1+.7*(.66-Y)),Y-.58)-.415
    lay(a,'562019',.58*g(mx(d,0),.14))
    lay(a,'a4512b',s(d-.036,.04))
    lay(a,mix('f8ae7b',col,sm((Y-.19)*2)+.23),s(d,.04))
    add(a,(14*g(X-.06,.12)-26*g(X,.038)*g(Y-.5,.23))*s(d,.02))
    jewel(a,x,y,.33)
def jewel(a,x,y,r):
    X=x/r;Y=y/r
    d=length(X,Y)
    lay(a,'48222a',g(mx(0,d-.9),.33)*.6)
    lay(a,grad(d-.27*Y,(0,'ffefa0'),(.48,'ffbd30'),(.88,'cd6014'),(1.12,'7e3015'),(1.22,'f9af33')),s(d-1,.065))
    add(a,99*g(length(X+.33,Y-.39),.22)+38*g(d-.8,.09))
def head(u,v):
    x=(u-.5)*3.72;y=v
    a=grad(v,(0,'97503a'),(.15,'e4aa73'),(.35,'ffe2a7'),(.63,'fff0c9'),(.79,'edbd86'),(1,'945035'))
    shade(a,.9+.095*cos(T*u-pi+.37)+.045*cos(3*T*u-pi))
    add(a,cloth(u,v,154,53))
    # pieced linen, crown shadow and mending
    for side in (.25,.75):
        l=u-side+.002*sin(8*y)
        add(a,-59*g(l,.004)+23*g(l-.006,.004))
        stitch(a,length(l*4,mx(abs((y*13)%1-.5)-.05,0)/13),.54)
    add(a,-22*g(x,.013)+13*g(x+.014,.012))
    add(a,-11*g(abs(x)-.023,.006)*sm((y-.67)*18)*s(sin(86*y)))
    add(a,-10*g(x,.042)*g(y-.2,.3))
    X=abs(x)
    cx=X-.414;cy=(y-.382)*.92
    lay(a,'fc6347',.53*g(length(cx,cy),.161))
    d=length(cx,cy)-.101
    lay(a,'bb5033',s(d-.007))
    lay(a,'ff8058',s(d)*.88)
    add(a,13*g(d+.012,.006)+8*g(cy-.05,.04)*g(cx,.084))
    lay(a,'fff1ad',s(abs(d+.012)-.004,.004)*s(.0+sin(12*arctan2(cy,cx)),.5))
    for t in (0,.035,.07):
        dot(a,cx+.041-t,cy-.015-.01*sin(t*77),.009,'ffd08e')
    ex=(X-.234)*.94;ey=(y-.572)*.794
    r=length(ex,ey)
    lay(a,'874025',.69*g(length(ex,ey+.017),.111))
    dot(a,ex,ey,.092,'612e23')
    lay(a,grad(ey,(-.09,'482127'),(-.06,'261827'),(.015,'302134'),(.08,'714637')),s(r-.083))
    add(a,34*g(r-.073,.005)-22*g(r-.061,.004))
    for t in [-1,1]:
        d=seg(ex,ey,-.029,.029*t,.029,-.029*t)
        lay(a,'120f1d',s(d-.014))
        lay(a,'fbca75',s(d-.008))
    dot(a,ex+.033,ey-.046,.015,'fffbef')
    dot(a,ex+.055,ey-.02,.006,'ffc980')
    # smile
    d=length(mx(X-.145,0),y-.302-3.89*mn(X,.145)**2)
    lay(a,'f3a35a',g(d,.025)*.73)
    lay(a,'762e24',s(d-.012))
    for i in [.064,.119]:
        lay(a,'944225',s(seg(X,y,i+.006,.282+i*i*3.89,i-.006,.327+i*i*3.89)-.006))
    dot(a,X-.146,y-.388,.016,'7d3021')
    for i,j in [(.098,.47),(.151,.451),(.175,.477)]: dot(a,X-i,y-j,.008,'d4794a')
    return a
def smock(u,v,arm=False):
    a=grad(v,*([(0,'15506c'),(.31,'36a7c5'),(.52,'319cbe'),(.63,'18547a'),(.716,'2d92b5'),(.8,'50b9cb'),(.94,'328fb0'),(1,'173a59')] if arm else [(0,'123853'),(.047,'399bb5'),(.1,'3198bb'),(.48,'247caa'),(.7,'33a4c5'),(.86,'2383a6'),(1,'103657')]))
    phi=u*T
    if arm:
        add(a,29*sin(phi)-14*cos(phi)+7*cos(6*phi+v*2)+11*cos(10*phi)*g(v-.62,.2))
        seam=.797
        stitch(a,length(mx(abs((u*20)%1-.5)-.197,0)/9,v-seam),.61)
        add(a,18*g(v-.932,.01)-12*g(v-.87,.01))
    else:
        folds=u*8+.11*sin(4*phi+1.3*v)+.06*cos(phi*3)
        add(a,12*cos(phi*2-.2)+6*cos(phi*3+1.8)+ (11*sin(T*folds)-18*g(sin(pi*folds),.31))*(1+.45*cos(phi*3))*g(v-.16,.51))
        add(a,cloth(u,v,144,64))
        add(a,27*g(v-.047,.009)-17*g(v-.057,.008))
        d=length(mx(abs((u*40)%1-.5)-.206,0)/13,v-.102)
        stitch(a,d,.44)
        X=(u-.5)*2.9
        p,q=turn(X-.177,v-.306,.214)
        p*=1.21;q*=1.23
        d=box(p,q,.153,.143,.021)
        applique(a,d,'ffb818',.85)
        add(a,s(d)*(-9+cloth(p,q,62,56)*1.25+14*cos(37*p)+9*sin(35*q)-22*g(d,.022)))
        lay(a,'ffe37e',s(abs(d+.024)-.004))
        for t in [-.10,0,.10]:
            stitch(a,seg(abs(p),q,.121,t,.177,t+.008),.5)
            stitch(a,seg(p,abs(q),t,.115,t+.007,.172),.5)
        for side in (.5,0,1):
            x=(u-side)*2.9;y=v-(.57 if side==.5 else .39)
            k=1 if side==.5 else .67
            for t in [-1,1]:
                xx,yy=turn(abs(x)/k-.13,y/k-.023*t,.46*t)
                d=length(xx,yy*2)-.064
                applique(a,d,'85ae37',.33)
                add(a,18*g(yy,.005)*s(d))
            daisy(a,x,y,n=8,sz=.115*k)
        # forked kerchief tails
        p,q=turn(abs(X)-.063,v-.914,.59)
        d=length(p*2.25,q)-.148
        applique(a,d,'d63421',.95)
        add(a,s(d)*(44*g(p+.027,.02)-30*g(p,.009)-22*g(d,.02)))
        side=abs((u%0.5)-.25)
        seam=box(side*2.82,v-.78,.163,.184,.052)
        lay(a,"1f7498",.78*sm((.076-seam)*10))
        add(a,-9*g(seam-.038,.018)+14*g(seam-.059,.017))
        add(a,-22*g(v-.987,.14)*g(X,.23))
    if arm:
        # The same shadow wraps around both sides of the set-in sleeve
        add(a,11*sin(phi*7+2*v)*g(v-.519,.119) -24*g(v-.589+.021*cos(7*phi),.027))
        lay(a,"1f7498",.89*sm((.201-v)*4.8))
        add(a,21*g(v-.182-.042*cos(phi*2),.024)-23*g(v-.142-.042*cos(phi*2),.016))
        add(a,cloth(u,v,54,40))
    return a
def kerchief(u,v):
    x=(u-.5)*3.9
    a=grad(v,(0,'641f21'),(.16,'c73523'),(.44,'fc5931'),(.74,'db3620'),(.93,'ff7345'),(1,'902621'))
    add(a,cloth(u,v,106,30)+15*sin(9*u)+13*sin(47*u+6*v)*g(v-.45,.4)-51*g(v-.62-.116*sin(18*u),.065))
    stitch(a,length(mx(abs((u*36)%1-.5)-.17,0)*.095,(v-.19)*.26),.43)
    d=length(x,(v-.45)*.225)-.103
    applique(a,d,'e23d25')
    add(a,s(d)*(23*cos(65*x+2*v)+45*(v-.5)-37*g(d,.018)))
    return a
def straw(u,v):
    # underside, binding, coiled brim, scarlet ribbon and crown
    a=grad(v,(0,'84401a'),(.18,'dc8732'),(.265,'ffcc62'),(.28,'f09b39'),(.335,'ffdf78'),(.4,'ffe07d'),(.58,'e99129'),(.628,'92400e'),(.65,'fc5e31'),(.7,'d12b17'),(.767,'ee4a26'),(.78,'9b3913'),(.8,'eca039'),(1,'ffdd73'))
    add(a,10*cos(T*u*2-.26)+7*sin(44*u+v*2))
    p=2*pi*(v*21+.04*sin(76*u+v*8)+.027*sin(106*u))
    add(a,(11*sin(p)-42*g(sin(p*.5),.31)+9*cos(T*u*136+1.64*sin(p)+.6*cos(33*u))+6*cos(T*u*70+p))*((v<.63)|(v>.784)))
    add(a,cloth(u,v,160,59)*.63)
    add(a,-17*g(v-.307,.009)+31*g(v-.336,.01)-36*g(v-.748,.006))
    # leaves and pressed flower
    x=(u-.608)*3.3
    y=v-.712
    for t in (-1,1):
        l,m=turn(x-.122*t,y-.039*t,.37)
        d=length(l,m*2)-.083
        applique(a,d,'78a22b',.58)
        add(a,s(d)*(24*g(m,.006)+14*sin(l*39)))
    daisy(a,x,y,sz=.124)
    # Tied ribbon at the back, with two short notched tails.
    x=mn(u,1-u)*3.15
    y=v-.693
    p,q=turn(x-.054,y+.081,.644)
    d=mx(box(p,q,.046,.107,.009),-.093-q-abs(p)*.69)
    lay(a,'843714',.69*g(mx(0,d),.021))
    lay(a,grad(p,(-.046,'fc603a'),(-.025,'d6321d'),(.028,'ad1a19'),(.046,'fa6747')),s(d))
    add(a,-39*g(q-.059,.037)*s(d))
    d=box(x-.102,y,.083,.039+x*.122,.022)
    lay(a,'661a19',.8*g(mx(0,d),.017))
    lay(a,grad(y,(-.066,'861422'),(-.039,'e63824'),(0,'ab1c17'),(.025,'e53f25'),(.056,'ff8157')),s(d))
    add(a,(24*g(x-.145,.027)-26*g(y-.016+.19*x,.012))*s(d))
    d=box(x,y,.034,.048,.013)
    lay(a,'78211c',.73*g(mx(d,0),.011))
    lay(a,grad(x,(0,'fb582f'),(.022,'dc3822'),(.033,'a51f16')),s(d))
    return a
def coil(u,v):
    x=u-.5;y=v-.5
    r=length(x,y)
    t=arctan2(y,x)
    p=T*r*10+t
    a=mix('fff098','ffba38',r*1.45)
    add(a,10*cos(t*3)*r+13*sin(p)-45*g(sin(p/2),.28)+8*cos(46*t+sin(p)*2)+5*noise(u,v,45,45))
    return a
def hay(u,v):
    a=grad(v,(0,'7e3a18'),(.22,'ec9522'),(.7,'ffcf4c'),(1,'ffe98c'))
    p=T*(u*15+.145*cos(T*u*4+4*v))
    add(a,(15*sin(p)-65*g(sin(p/2),.31)+7*sin(2*p)+16*sin(u*T*5+v*2))+noise(u,v,48,6)*6)
    return a
def grain(u,v,f=1):
    w=u*f+.016*sin(15*v+u*13)+.012*sin(28*u-8*v)+.006*noise(u,v,11,8)
    for x,y,r in [(.33,.31,.24),(.77,.73,.16)]:
        d=length((u-x)*4,v-y)
        w+=.061*np.sign(u-x)*g(d,r*.68)
    p=w*15*T+sin(22*u+v*17)*.62
    a=(7*sin(p)-22*g(sin(.5*p),.18)+6*sin(p*2.3+.82*sin(13*v))+7*sin(41*w)+8*noise(w,v,74,7)+4*noise(w,v,112,39))
    for x,y,r in [(.33,.31,.24),(.77,.73,.16)]:
        d=length((u-x)*4,v-y)/r
        b=15*sin(d*22)-60*g(d,.33)-17*g(d-.44,.069)
        a=a*(1-g(d,.77))+b*g(d,.77)
    return a
def lash(a,u,v,y,h,n=3):
    p=(v-y)/h+.09*sin(T*u)
    f=(p+.5)*n
    m=f%1-.5
    lay(a,'572621',g(mx(abs(p)-.46,0),.127)*.89)
    b=grad(m,(-.5,'7b3516'),(-.36,'bc641f'),(-.09,'fdb84e'),(.16,'ffe090'),(.4,'dd8732'),(.5,'a94418'))
    add(b,14*cos(u*T*24-m*5)-37*g(sin(u*pi*24-m*2.5),.22)+13*cos(T*u+2.5))
    lay(a,b,s(abs(p)-.5,.038))
def timber(u,v,key):
    if key=='beam':u,v=v,u
    a=grad(u,(0,'955127'),(.1,'bd7237'),(.24,'ffbb61'),(.36,'cd8445'),(.51,'af6230'),(.7,'6e331e'),(.82,'824526'),(1,'955127'))
    add(a,grain(u,v)+11*g((8*u)%1-.03,.065))
    if key=='beam':
        for x in [.319,.681]:
            lash(a,u,v,x,.055)
        for x in np.arange(7)*.127+.119:
            lay(a,'502321',.43*g(length((v-x)*3,u-.42),.128))
        add(a,-35*g(v-.081,.04)-35*g(v-.919,.04)+27*g(abs(v-.5)-.47,.008))
    elif key=='post':
        lash(a,u,v,.832,.073)
        add(a,-33*g(v-1,.081)-39*g(v,.16)+13*g(v-.949,.005))
    elif key=='pole':
        for y in [.455,.619,.784]:
            shade(a,1-.43*sm((.09-abs(v-y))*41)*g(u-.5,.245))
        add(a,-41*g(v,.135)-39*g(v-1,.066)+12*cos(u*T+.71))
    elif key=='leg':
        lay(a,brass(u,v/.145),s(v-.144))
        lay(a,brass(u,(v-.918)/.082),s(.918-v))
        add(a,-23*g(v-.15,.01))
    elif key=='bamboo':
        a=grad(u,(0,'b36421'),(.22,'eda440'),(.39,'ffdc82'),(.61,'ffc160'),(.82,'cc782c'),(1,'b36421'))
        add(a,7*sin(84*u+v*7)+noise(u,v,45,5)*8-44*g(v,.12)-53*g(v-1,.138))
        for y in [.322,.706,.93]:
            d=v-y-.004*cos(T*u)
            add(a,-63*g(d+.006,.009)+36*g(d,.007)-53*g(d-.012,.005)+37*g(d-.019,.005))
    return a
def ends(u,v):
    x=u-.5;y=v-.5
    r=length(x,y)
    p=10*length(x+.053,y-.037)+.13*sin(20*y+2*x)+.08*sin(26*x)
    a=mix('ecab62','c57938',r)
    add(a,12*sin(T*p)-35*g(sin(pi*p),.3)-62*g(r-.47,.02)+6*noise(u,v,41,41))
    return a
def rope(u,v):
    p=v*18-u*2
    k=p%1
    a=grad(k,(0,'95441a'),(.28,'e98e3a'),(.62,'ffdb84'),(.84,'ffedad'),(1,'ba5b1c'))
    add(a,28*cos(T*u-2.23)+8*sin(T*p*4)+4*noise(u,v,18,75))
    for y in [.083,.92]:
        lash(a,u,v,y,.082,2)
    return a
def sign(u,v,key):
    pal={'blue':('175081','288db8','6ad0d8'),'red':('a32724','eb4733','ff8f58'),'yellow':('d36e11','ffb524','ffdf52'),'back':('74301d','b56531','e59b54'),'seat':('a81f22','ed4333','ff8961')}
    lo,mid,hi=pal[key]
    a=grad(v,(0,lo),(.3,mid),(.78,mid),(1,hi))
    add(a,grain(v,u)*.75+7*sin(v*49+u*5))
    if key=='back':
        for q in [.243,.757]:
            d=length((u-.12)*3.24,v-q)
            add(a,-54*g(d,.081)+27*g(d-.069,.018))
            dot(a,(u-.12)*3.24,v-q,.039,'66341f')
        add(a,-18*g(v-.5,.022)+10*g(v-.47,.01)-51*g(u-.134,.134))
        # Carved rosette on the blunt side
        p=(u-.726)*3.2;q=v-.5
        seal=length(p,q)-.169-.022*cos(8*arctan2(q,p))
        add(a,-57*g(seal,.021)+25*g(seal-.027,.025))
        p=p+.008
        add(a,-37*g(length(p,q)-.05,.025))
        add(a,-19*g(mn(v,1-v),.076))
        return a
    x=u*3.22;y=v-.5
    d=mn(mn(x,3.22-x),.5-abs(y))
    if key!='seat':d=mn(d,(3.22-x-abs(y)*1.26)*.685)
    else:d=mn(mn(u,1-u)*2.61,.5-abs(y))
    # chipped finish in two layers
    b=noise(v,u,14,45,12)
    wear=s(d-.014-.023*b-.012*sin(v*28+u*25),.014)
    lay(a,'ffbe6c',wear)
    add(a,-58*g(d,.029)+36*g(d-.051,.018)+32*g(d-.079,.013)*sat(b+1))
    if key=='seat':
        add(a,-36*g(v-.45,.008)+19*g(v-.462,.009))
        for q in (.11,.89):
            x=(u-q)*2.6
            lay(a,'72181e',.59*g(length(x,y),.185))
            jewel(a,x,y,.112)
        return a
    for q in [-.252,.252]:
        jewel(a,x-.32,y-q,.096)
    x=x-1.672
    if key=='blue':
        hull=poly(x,y,[(-.41,-.108),(.42,-.108),(.279,-.251),(-.252,-.251)])
        sails=mn(poly(x,y,[(-.013,.377),(-.037,-.052),(-.361,-.052)]),poly(x,y,[(.038,.332),(.048,-.052),(.367,-.052)]))
        waves=mx(abs(y+.329-.021*cos(x*26))-.019,abs(x)-.489)
        symbol=mn(mn(hull,sails),waves)
    elif key=='red':
        x=-x
        roof=path(x,y,[(-.412,.009),(0,.346),(.412,.009)])-.046
        house=mx(box(x,y+.053,.29,.262,.018),y-.246+abs(x)*.794)
        house=mx(house,-box(abs(x)-.085,abs(y+.083)-.083,.067,.064))
        symbol=mn(roof,house)
    else:
        for i in [-1,1]:
            p,q=turn(abs(x)-.491,y+.013+.11*i,-i*.535)
            applique(a,length(p,q*2.59)-.168,k=.28)
        daisy(a,x,y,sz=.367)
    if key!='yellow':
        applique(a,symbol,k=.42)
        add(a,s(symbol)*(6*noise(u,v,65,54)+7*cos(v*16)))
    for xx in [.889,-.899]:
        f=x-xx
        k=abs(f)*.72+abs(y)*.48
        applique(a,k-.066,k=.27)
        dot(a,f+.148,y,.027,'ffeab5')
        dot(a,f-.15,y,.027,'ffeab5')
    return a
def rail(u,v):
    a=grad(v,(0,'6f2523'),(.19,'ac2724'),(.28,'e03522'),(.68,'e3412d'),(.84,'fa6042'),(1,'ff9c5e'))
    add(a,.68*grain(v,u)-12*g(v-.32,.06))
    n=noise(u,v,37,5)+.8*noise(u,v,87,11)
    lay(a,'ffcc77',.92*sm((v-.94+.089*n)*23))
    add(a,14*g(v-.89,.038))
    return a
def cap(u,v):
    a=grad(v,(0,'702523'),(.22,'bd281d'),(.45,'ff5832'),(.54,'ff9260'),(.6,'dc3821'),(.95,'ff7544'),(1,'ffcc88'))
    add(a,21*cos(T*u-1)+7*grain(u,v)/14+21*g((u*8)%1,.07))
    return a
def brass(u,v):
    a=grad(u,(0,'ba5b19'),(.085,'fead26'),(.125,'ffefa1'),(.19,'ffb52c'),(.26,'e78919'),(.318,'ffd054'),(.36,'fff6c7'),(.49,'ee9228'),(.56,'ad5013'),(.62,'873509'),(.71,'c06813'),(.86,'ffcc50'),(.97,'ed951b'),(1,'ba5b19'))
    add(a,37*g(v-.856,.06)+49*g(v-.098,.045)-58*g(v,.047)-65*g(v-1,.046)+5*noise(u,v,80,24))
    return a
def scope(u,v):
    # leather eyecup, brass drawtube, enameled tube, broad lips
    a=grad(u,(0,'145175'),(.22,'51c6e4'),(.31,'2989b5'),(.48,'175780'),(.65,'0d2346'),(.79,'173259'),(1,'145175'))
    add(a,21*g(u-.292,.023)+3*noise(u,v,75,113)+8*sin(18*v))
    lay(a,'0a1635',.32*s(.724-v))
    for y in [.385,.789]:
        p=(u*5-.5)%1-.5;q=(v-y)*7.3
        k=length(p,q)*(.5+abs(sin(4*arctan2(q,p)))*.78)
        lay(a,'ffce46',s(k-.206))
        dot(a,p,q,.058,'fff5b1')
    for y in [.325,.46,.73,.86]:
        p=(u*5)%1-.5;q=(v-y)*7.3
        lay(a,'ffdb74',s(abs(p)+abs(q)-.108))
    for l,h in [(0,.062),(.086,.229),(.245,.269),(.538,.606),(.629,.658),(.91,1)]:
        lay(a,brass(u,(v-l)/(h-l)),s(l-v)*s(v-h))
        add(a,-27*g(v-l+.007,.008)-26*g(v-h-.005,.009))
    for y in [.286,.513,.682,.891]:
        lay(a,'ffdb60',g(v-y,.004))
    return a
def mount(u,v):
    a=brass(u,v)
    for y in [.178,.694]:
        add(a,-58*g(v-y,.023)+39*g(v-y-.042,.026))
    jewel(a,((u*6)%1-.5)*.62,(v-.438)*.4,.058)
    return a
def lens(u,v):
    x=u-.5;y=v-.5;r=length(x,y)
    a=grad(r,(0,'0c4580'),(.32,'1795bb'),(.41,'88e8ea'),(.425,'237392'),(.452,'0a223a'),(.471,'411e23'),(.484,'e98b1d'),(.5,'ffe489'))
    shade(a,1-.62*sm(y*2.5+.38)*s(r-.422))
    add(a,59*g(r-.386,.03)*sm(-y*4)+19*g(y-x-.05,.083)*s(r-.39))
    p,q=turn(x+.16,y-.193,.615)
    lay(a,'d7fff6',.73*s(length(p,q*2.33)-.157,.025))
    dot(a,x+.244,y-.139,.051,'ffffff')
    dot(a,x+.282,y-.026,.022,'ffffff')
    return a
def rock(u,v,i):
    # v runs from waterline up over stone then down to soil
    n=noise(u,v,9,12,i+2)
    d=abs(u-.5)*2
    a=grad(v,(0,'5d6763'),(.09,'937762'),(.2,'baa484'),(.37,'f6e6c9'),(.52,'fff0d5'),(.68,'e5c89f'),(.79,'bea183'),(.89,'957360'),(1,'654e47'))
    shade(a,[.99,.84,.94,.9][i]-.34*d**5+.022*n)
    fine=noise(u,v,81,90)
    b=noise(u,v,18,28,11)
    add(a,5*noise(u,v,5,7,7)+fine*5+6*b-29*s(n+b+2.36,.44)+24*s(-n-b+2.1,.17))
    add(a,13*g(v-.579-.062*sin(5*u+i)-.016*n,.02)+18*g(v-.216+.022*n,.012))
    if i in (0,1,3):
        l=length((u-[.94,.15,0,.54][i])*.7,(v-[.57,.41,0,.93][i]))
        m=l-n*.026-.026*b-.013*fine
        t=[.204,.16,.0,.147][i]
        lay(a,'564825',.71*s(m-t-.029,.03))
        moss=grad(n+b+fine*.5+1.23*sin(5*v),(-2,'424d26'),(-.4,'66802b'),(1.1,'a3b531'),(3.4,'e4db57'))
        lay(a,moss,s(m-t,.01))
    return a
def pond(u,v):
    x=(u-.5)*1.76;y=(v-.5)*1.46
    r=length(x/.875,y/.727)
    n=noise(u,v,6,7)
    f=noise(u,v,22,21)
    a=grad(r,(0,'35bad1'),(.46,'42c2cd'),(.68,'4dced1'),(.83,'38acae'),(.94,'157780'),(1,'19475c'))
    add(a,6*n+2*f-17*y)
    # sun-caustic cells and rim spray
    j=x+.026*sin(y*34+x*9)+.02*n
    k=y+.021*cos(x*29-y*8)+.026*f
    L=[]
    for ii in range(-1,2):
        for jj in range(-1,2):
            X=np.floor(j*5.2)+ii
            Y=np.floor(k*5.2)+jj
            L.append(length(j*5.2-X-.5-.41*sin(X*23-Y*55),k*5.2-Y-.5-.39*cos(X*34+Y*75)))
    p,q=np.partition(L,1,axis=0)[:2]
    lay(a,'afffe8',(.146*g(q-p,.115)+.13*g(q-p,.04))*sm((.98-r)*6))
    lay(a,'b8ffeb',g(r-.935-.018*f,.009)*sat(n+.49)*.7)
    for X,Y,R in [( .4,-.2,.204),(.1,.35,.169),(-.42,-.1,.189)]:
        d=length(x-X-.025,y-Y+.035)
        lay(a,'0f575d',.87*sm((R+.055-d)*12))
        lay(a,'0a6c67',.9*sm((R+.021-length(x-X,y-Y))*30))
        d=length(x-X,y-Y)
        lay(a,'afffed',.73*(g(d-R-.028-.008*f,.006)+.5*g(d-R-.058,.004))*sm(.21+n+f*.6))
    rng=np.random.default_rng(181)
    for i in range(33):
        X,Y=rng.uniform(-.71,.71),rng.uniform(-.58,.58)
        if length(X/.875,Y/.727)>.907:continue
        rx=rng.uniform(.011,.035)
        dot(a,x-X,(y-Y)*2,rx,'defff9',.38,.005)
    for X,Y in [(-.39,.37),(.1,-.43),(.59,.14),(-.62,.089)]:
        lay(a,'f5fff9',s(sqrt(abs(x-X))+sqrt(abs(y-Y))-.214,.012))
        dot(a,x-X-.049,y-Y-.028,.01,'cffff8')
    return a
def pad(u,v):
    x=u-.5;y=v-.5;r=length(x,y)
    t=arctan2(y,x)
    a=grad(r,(0,'557422'),(.07,'88a921'),(.27,'aed538'),(.4,'93b827'),(.446,'c1db35'),(.46,'f0ee73'),(.475,'829a29'),(.5,'326028'))
    p=6*t+.56*sin(6*r)
    add(a,(9*cos(2*p)-37*g(sin(p),.102)+22*g(sin(p-.128),.135)+5*cos(p*6-31*r))*s(r-.436)+13*y+4*noise(u,v,39,38))
    for X,Y,R in [(-.139,.158,.047),(-.193,.219,.021),(.18,-.106,.022)]:
        dot(a,x-X-.006,y-Y+.009,R,'52671e')
        dot(a,x-X,y-Y,R,'b8ef69')
        dot(a,x-X+.25*R,y-Y-.27*R,R*.34,'ffffef')
    return a
def pollen(u,v):
    x=u-.5;y=v-.5
    r=length(x,y); t=arctan2(x,y)
    a=grad(r,(0,'ffdc2e'),(.26,'ffa217'),(.446,'ed5417'),(.5,'ba2838'))
    add(a,19*cos(12*t)*r+7*noise(u,v,18,18))
    for n,R in [(11,.355),(6,.201)]:
        t1=(t+pi/n)%(T/n)-pi/n
        dot(a,r*sin(t1),r*cos(t1)-R,.072,'fff5a5',.91)
    return a
def petal(u,v):
    a=grad(v,(0,'992354'),(.23,'e1356b'),(.55,'ff6893'),(.8,'ffb4c1'),(1,'ffebda'))
    add(a,11*sin(24*u+v*3)+17*g(u-.5,.055)-8*cos(59*u)-31*g(abs(u-.5)-.5,.089))
    return a
def reed(u,v):
    a=grad(v,(0,'514820'),(.19,'869331'),(.53,'b9bd42'),(.59,'63351c'),(.7,'ad5120'),(.91,'bd6835'),(1,'e0a455'))
    add(a,22*cos(T*u-2.3)+9*noise(u,v,29,55)*sm((v-.55)*31)-16*g(v-.579,.015))
    return a
def leaf(u,v):
    a=grad(v,(0,'254329'),(.32,'5b8318'),(.94,'b7ce31'),(1,'fcde5a'))
    add(a,18*cos(u*T+.5)+5*sin(42*u)+12*g(u-.5,.036))
    return a
def fan(u,v,i):
    cols=[('8f1821','f54730','ffac60'),('ae4c15','ffbf15','fff377'),('0b4476','169ccf','68f4fc'),('a0295a','fc78a0','ffccce'),('8a6070','ffefdf','fffdf4'),('18653e','63be41','d7f657')]
    lo,m,h=cols[i]
    a=grad(u,(0,m),(.11,h),(.41,m),(.73,lo),(.99,m))
    lay(a,m,.21)
    lay(a,lo,.67*sm((.38-v)*3))
    add(a,24*v-12+21*g(u-.26,.088)+5*noise(u,v,29,42))
    d=mn(mn(u,1-u),mn(v,1-v))
    add(a,46*g(d-.032,.017)-31*g(d,.014))
    lay(a,'fff8df',.59*s(abs(v-.912)-.012))
    dot(a,abs(u-.489)-.296,v-.847,.025,'fff7dc',.88)
    lay(a,'fff7d7',.86*s(abs(u-.492)+abs(v-.82)*1.36-.079))
    return a
def flower(u,v,i):
    x=u-.5;y=v-.5;r=length(x,y)
    t=arctan2(y,x)
    p=cos(5*t)
    a=grad(r,(0,'82311c'),(.155,['d62d61','dd986a','d57713'][i]),(.38,['ff86b6','fff6e4','ffcb26'][i]),(.5,['ffdfdc','ffffff','fffa90'][i]))
    add(a,23*p+15*g(p-1,.07)+9*y-64*g(p+1,.19)*sm((r-.18)*7))
    add(a,-42*g(p-1,.02)*g(r-.28,.076)+7*sin(t*20))
    jewel(a,x,y,.176)
    return a
def hub(u,v):
    x=u-.5;y=v-.5
    a=grad(length(x,y),(0,'ffc449'),(.32,'d4650d'),(.37,'ffdb40'),(.415,'ffe9a1'),(.45,'c86613'),(.49,'812d19'))
    jewel(a,x,y,.311)
    return a
def tile(u,v,key):
    if key in ('pole','post','beam','leg','bamboo'):return timber(u,v,key)
    if key in ('blue','red','yellow','back','seat'):return sign(u,v,key)
    if key.startswith('stone'):return rock(u,v,int(key[-1]))
    if key.startswith('fan'):return fan(u,v,int(key[-1]))
    if key.startswith('flower'):return flower(u,v,int(key[-1]))
    return {'face':head,'dress':smock,'sleeve':lambda u,v:smock(u,v,True),'hay':hay,'scarf':kerchief,'straw':straw,'crown':coil,'rings':ends, 'cap':cap, 'mount':mount,'pad':pad,'pollen':pollen,'petal':petal,'rope':rope,'scope':scope,'lens':lens,'hub':hub,'rail':rail,'reed':reed,'leaf':leaf,'pond':pond}[key](u,v)
def draw():
    im=Image.new('RGB',(1024,1024),(94,50,31))
    for key,(x,y,w,h,r) in atlas.items():
        W,H=(h,w) if r else (w,h)
        z=3
        u,v=np.meshgrid((np.arange(W*z,dtype='f')+.5)/(W*z),1-(np.arange(H*z,dtype='f')+.5)/(H*z))
        a=tile(u,v,key)
        t=Image.fromarray(np.clip(a,0,255).astype('uint8')).resize((W,H),Image.Resampling.LANCZOS)
        if r:t=t.transpose(Image.Transpose.ROTATE_270)
        t=Image.fromarray(np.pad(np.asarray(t),((5,5),(5,5),(0,0)),mode='edge'))
        im.paste(t,(int(x-5),int(y-5)))
    im.save('tmp/orchard.jpg',quality=98,subsampling=0,optimize=True)
if __name__=='__main__':draw()
