"""Original colour painting for the festival kit. Coordinates go up from bottom left.
All shading in sRGB, downfiltered from 3x. No lighting required by the engine."""
import numpy as np
from numpy import sin,cos,pi,hypot,maximum as mx,minimum as mn,exp,sqrt
from PIL import Image
from layout import cells
S=3
rng=np.random.default_rng(1815)
out=Image.new('RGB',(1024,1024))
def saturate(v):return np.clip(v,0,1)
def rgb(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),float)
    return np.asarray(c)
def a(v):return np.asarray(v)[...,None]
def mix(c,b,v):return rgb(c)+(rgb(b)-rgb(c))*a(saturate(v))
def shade(c,v,tint=(1,.90,.78)):return rgb(c)+a(v)*np.array(tint)
def G(x,w):return exp(-(x/w)**2)
def ramp(x,a,b):
    u=saturate((x-a)/(b-a))
    return u*u*(3-2*u)
def grad(t,*stops):
    c=stops[0][1]
    for (l,_),(h,b) in zip(stops,stops[1:]):c=mix(c,b,(t-l)/(h-l))
    return c
def noise(n,m):
    return np.asarray(Image.fromarray(rng.standard_normal((m,n)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
def bevel(t,width=.04):return 46*G(t-width*.45,width*.42)-65*G(t,width*.25)-23*G(t,width*1.45)
def box(x,y,w,h,r):
    p,q=abs(x)-w+r,abs(y)-h+r
    return hypot(mx(p,0),mx(q,0))+mn(mx(p,q),0)-r
def grain(x,y,seed=0):
    # longitudinal ribbons bent around knots
    k=0
    q=y+.012*sin(x*15+seed+y*12)+.026*sin(x*9+seed+sin(y*7))+.04*sin(x*4+seed*2+y*6)
    for i in range(3):
        u=(x-(.125+.38*i+.07*sin(21*seed+i)))
        v=(y-(.52+.32*sin(3.8*i+1.3*seed)))*1.1
        t=hypot(u*.45,v)
        q+=v*1.8*G(t,.10)
        k+=(-49*G(t,.032)-22*G(t-.051,.009)+22*G(t-.064,.012)-18*G(t-.091,.012))*G(t,.14)
    p=q*34+seed+1.4*sin(25*q+2.2*x)
    streak=sin(p*2.4+sin(p*.9)+.4*sin(x*15))
    return k+9*sin(p)+6*sin(2*p+1.7*x)+5*sin(4*p+3*x)+4*sin(9*p+.3*sin(x*18))-19*mx(0,streak)**6+6*cloud+3*fine
def rivet(c,x,y,r,steel=False):
    x/=r;y/=r
    d=hypot(x,y)
    rim=grad(d,(0,'fff9b2'),(.69,'ffb225'),(.81,'ffdf74'),(.96,'78401f'),(1.05,'4b2219'))
    b=grad(.6*y-.25*x+.5,(0,'7e3b19'),(.17,'9a4d13'),(.48,'ea9827'),(.8,'ffe688'),(1,'fffdb4'))
    if steel:b=grad(.62*y-.34*x+.5,(0,'281829'),(.31,'60372a'),(.6,'ad6e33'),(1,'ffdd86'))
    b=shade(b,60*G(hypot(x+.26,y-.39),.3)-53*G(d-.8,.14))
    c=shade(c,-78*G(hypot(x-.06,y+.23),1.06)+42*G(d-1.08,.11)*(-y))
    return mix(c,mix(b,rim,ramp(d,.75,.83)),ramp(d,1.06,.98))
def plank(x,y):
    t=x*5+.5+.014*sin(10*y+11*x)+.012*sin(y*21+x*6)
    u=t%1
    col=shade(mix('8e4123','ce7432',.62+.19*sin(np.floor(t)*22)+.26*sin(y*4)),grain(y,x*1.2,3.1))
    col=shade(col,bevel(mn(u,1-u),.075)-13*G(u-.9,.13)+7*sin(t*4))
    return mix(col,'4b201d',ramp(mn(u,1-u),.038,.003))
def chest(front):
    X,Y=x-.5,y-.5
    p=abs(X);q=abs(Y)
    c=plank(x,y)
    if not front:
        u=(Y-X*.88)*.76
        t=.086-abs(u)
        c=shade(c,-80*G(t,.044)*(.7-.3*np.sign(u)))
        b=shade('e99440',grain((x+y)*.61,u*3,1)+bevel(t,.024)+21*sin(11*u)+25*G(u-.065,.011))
        c=mix(c,b,ramp(t,-.002,.003))
    else:c=shade(c,-89*G(hypot(1.22*X,Y+.02)-.298,.04))
    # outside stiles, lacquered straps, rounded corner blocks
    d=.332-p+.002*sin(22*y+5)
    e=.32-q
    c=shade(c,-60*G(e,.04)-44*G(d,.036)-12*G(e,.1))
    beam=shade('e89238',grain(y,x*2.5,4)+bevel(-d,.022)+19*G(d+.04,.032)-20*G(p-.49,.023))
    c=mix(c,beam,ramp(d,.002,-.002))
    t=mn(-e,.5-q)
    band=shade(mix('a11f24','ec4c28',.45+.49*sin((Y%1)*34)),.28*grain(x,y*2,2)+bevel(t,.024)+25*G(t-.015,.01))
    band=mix(band,'ffdb83',ramp(abs(t-.032),.009,.0045))
    for i in [-1,0,1]:
        d1=abs(X-.221*i)*.72+abs(q-.412)
        s=.034-abs(i)*.009
        band=shade(band,-45*G(d1-s,.009))
        band=mix(band,mix('ffbc59','fff4c4',.6+Y*3-15*(q-.412)),ramp(d1,s+.002,s-.002))
    c=mix(c,band,ramp(e,.002,-.002))
    t=-box(p-.416,q-.413,.104,.099,.026)
    b=shade('f3a347',grain(y,x*2,6)*.83+bevel(t,.024)+20*G(t-.018,.009)-32*G(q-.5,.023)-13*G(p-.484,.014))
    b=rivet(b,p-.401,(q-.402)*.84,.037,True)
    c=mix(shade(c,-48*G(t,.024)),b,ramp(t,-.002,.003))
    c=shade(c,-54*G(q-.5,.018)-29*G(p-.5,.021)-72*G(y-.992,.064)-24*G(y,.07))
    return c
def badge(go):
    X,Y=x*2-1,y*2-1
    d=hypot(X,Y)
    m=.5+Y*.44-X*.26
    ring=grad(m,(-.1,'773016'),(.19,'b4531b'),(.36,'ffaf1e'),(.6,'fff286'),(.77,'fba027'),(1,'fff397'))
    ring=shade(ring,-54*G(d-1,.047)+50*G(d-.945,.022)-95*G(d-.855,.027)+25*G(d-.89,.021))
    c=mix(ring,shade(mix('fecf9c','fffdf5',.53+Y*.54),-28*G(d-.84,.043)+18*G(d-.779,.02)),ramp(d,.862,.827))
    if go:
        f=d-.60
        col=mix('039e74','5df649',.46+Y*.78-X*.25)
    else:
        f=box(X,Y,.644,.204,.068)
        col=mix('d60a29','ff4124',.48+1.8*Y)
    c=shade(c,-67*G(f,.038)+30*G(f-.05,.022))
    c=mix(c,shade(col,43*G(f+.048,.023)-40*G(f,.025)+18*G(Y-.12,.032)),ramp(f,.009,-.012))
    for i,j in [(0,1),(0,-1),(1,0),(-1,0)]:c=rivet(c,X-.887*i,Y-.887*j,.087)
    return c
def snow():
    v=y+.016*cloud+.042*sin(x*43+3*y)+.006*fine
    c=grad(v,(-.1,'504f81'),(.05,'777db6'),(.19,'afbeed'),(.36,'dce6ff'),(.6,'faf9ff'),(.8,'fffdf9'),(1,'fcfbfa'))
    return shade(c,1.6*fine+2*cloud+3*G(v-.45,.12))
def metal():
    return shade(grad(x,(0,'c26a17'),(.09,'fbb733'),(.17,'fff6b2'),(.24,'ffc73e'),(.36,'d47b15'),(.48,'ffc53c'),(.55,'fffcc4'),(.62,'ffc538'),(.77,'e68316'),(.91,'9f4319'),(1,'c26a17')),8*cloud-55*G(y,.16)+57*G(y-.84,.11))
def the_ice(i):
    # Transparent-looking ice painted as several depths of prismatic blue
    X=x if i%2==0 else 1-x
    Y=y+.06*X+.025*cloud
    c=grad(Y,(0,'404888'),(.135,'5085c4'),(.32,'4aa9e2'),(.65,'5bcff8'),(.93,'affbff'),(1.07,'58a8eb'))
    for j in range(19):
        px,py=rng.uniform(-.2,1.2,2)
        dx,dy=X-px,y-py
        h=dx*rng.uniform(-.6,.6)+dy
        c=shade(c,ramp(h,.001,-.002)*rng.uniform(-36,41)*G(h,.13)*G(dx,.36),(1,.65,.38))
    ed=mn(x,1-x)
    c=shade(c,3*cloud+1.4*fine-51*G(ed,.038)+43*G(ed-.068,.035)+52*G(ed-.119,.009)*(.5+.5*sin(y*21))*(.8+x)-50*G(y-1,.065))
    # angular layers and frosty peaks at the foot
    for j in range(11):
        p=rng.uniform(0,1)
        t=y+(X-p)*rng.uniform(-.18,.18)
        d=abs(X-p-y*rng.uniform(-.46,.46))*.95+t*.46-rng.uniform(.02,.18)
        c=shade(c,(26*G(d,.009)+ramp(d,.003,-.003)*rng.uniform(-25,46))*ramp(y,0,.14),(1,.81,.55))
    # branching fissures
    def crack(c,points):
        for (u,v),(s,t) in zip(points,points[1:]):
            l=(X-u)*(s-u)+(y-v)*(t-v)
            l=saturate(l/((s-u)**2+(t-v)**2))
            k=hypot(X-u-l*(s-u),2*(y-v-l*(t-v)))
            c=shade(c,(86*G(k,.006)+18*G(k,.021))*(1-.7*abs(l-.5)))
        return c
    cy=.45+i*.116
    c=crack(c,[(0,cy+.21),(.184,cy+.08),(.297,cy+.077),(.266,cy),(.54,cy-.124),(.575,cy-.184)])
    c=crack(c,[(.266,cy),(.154,cy-.052),(.117,cy-.15)])
    c=crack(c,[(.93,.24),(.68,.416),(.62,.408),(.54,.47)])
    # long sliced highlights
    x0=X-(y-.53)*.32+.04*sin(i*8)
    for u,w,v,h in [(.14,.012,.74,.096)]:
        g=mx(abs(x0-u)-w,abs(y-v)-h)
        c=mix(c,'f1ffff',ramp(g,.009,-.004)*(.49+.41*G(y-.58,.18)))
    for j in range(22):
        u,v=rng.uniform([.08,.12],[.92,.93]);r=rng.uniform(.004,.015)
        c=shade(c,66*G(hypot(x-u,2*(y-v))-r,r*.54))
    for u,v in [(.59,.68),(.19,.31),(.79,.35)]:
        v+=sin(i*2+u*3)*.075
        c=shade(c,139*G(sqrt(abs(X-u))+sqrt(abs(y-v)*1.55),.19)**2+110*ramp(sqrt(abs(X-u))+sqrt(abs(y-v)*1.55),.24,.17))
    if i==3:c=shade(c,-36,(1,.95,.39))
    return c
def flag(go):
    edge=mn(y,1-y)
    t=.5+.41*sin((x-.06)*8.6+sin(4*y)*.37)+.22*y
    c=grad(t,(-.1,'007363' if go else '981538'),(.48,'00be6a' if go else 'ef2333'),(1,'6df752' if go else 'ff5833'))
    c=shade(c,-47*G(x,.067)-23*G(edge,.045)+3*cloud+3.4*sin(y*290+x*50)*sin(x*246))
    c=mix(c,'ffe487',ramp(abs(x-.084),.014,.006))
    c=mix(c,'ffdf93',ramp(abs(edge-.055),.016,.006)*(.78+.21*sin(151*x)))
    if go:d=hypot((x-.31)*1.235,(y-.5)*(1-x*.97))-.156
    else:d=box((x-.431)*1.47,y-.5,.324,.113,.03)
    c=shade(c,-55*G(d,.028))
    return mix(c,mix('ffe4a8','fffffc',t),ramp(d,.008,-.008))
def rail(i):
    k=mn(y,1-y)
    c=shade(['ce6929','ea973c','d88030'][i],grain(x*1.12,y*.48,i)+bevel(k,.086)+29*(y-.44)+9*sin(x*7))
    c=shade(c,-65*G(x,.058)-57*G(x-1,.09))
    if i==2:
        c=shade(c,-55*G(y-1,.133))
    if i==1:
        t=abs(x-.5)*4+abs(y-.5)
        c=mix(c,'a5381d',ramp(t,.3,.27))
        c=mix(c,'ffe789',ramp(abs(t-.18),.046,.025))
        c=mix(c,'b34421',ramp(abs(k-.162),.033,.015))
    return c
def posts():
    c=shade('bf672c',grain(y,x*.69,1)+bevel(mn(x,1-x),.12)+24*sin(y*3.8)-48*G(y,.228)-54*G(y-1,.093))
    t=abs(y-.887)
    c=mix(c,shade('b4271e',9*cloud+20*sin(x*3)),ramp(t,.047,.043))
    c=mix(c,'ffcf58',ramp(abs(t-.036),.008,.003))
    for i in [.355,.57,.787]:
        c=rivet(c,x-.5,(y-i)*4.9,.186,True)
    return c
def rock(i):
    # broad brush patches, inset chipped edge, cool reflected light
    d=mn(1.9*mn(x,1-x),mn(y,1-y))
    v=d+.009*cloud+.007*fine
    c=shade(['9293b1','a8a8c0','9e98af','8286a6','999bb9'][i],cloud*5+2.5*fine+21*(y-.5)-8*x)
    for j in range(15):
        dx=x-rng.random()
        dy=y-rng.random()+dx*rng.uniform(-1,1)
        c=shade(c,ramp(dy,.009,-.006)*G(dx,.17)*G(dy,.18)*rng.uniform(-25,22))
    c=shade(c,-60*G(v,.066)-45*G(v,.019)+G(v-.114,.043)*(30*y+10-10*x)+21*G(y-.84,.09)-18*G(y-.1,.08))
    for j in range(23):
        px,py=rng.random(2);p=rng.uniform(.001,.015)
        c=shade(c,27*G(hypot(1.65*(x-px),y-py+p),p)-35*G(hypot(1.65*(x-px),y-py),p))
    # Chisel marks and a narrow broken shelf of frost catch the daylight
    for j in range(4):
        xx=x-[.82,.17,.36,.64][j]
        yy=y-(.7+.11*sin(i*.89+3.61*j))+.58*xx
        w=mx(abs(yy)-.003,mx(abs(xx)-.028,abs(yy+xx*.093)-.01))
        c=shade(c,29*G(w,.008)-18*G(yy+.015,.008)*G(xx,.025))
    if i in [0,2]:
        u=x if i==2 else 1-x
        crest=.91-.052*G(u-.32,.18)-.03*G(u-.46,.07)+.006*cloud
        mask=ramp(u,.70,.44)*ramp(u,.032,.134)
        c=shade(c,-39*G(y-crest+.019,.031)*mask)
        c=mix(c,shade('ecf3ff',cloud*3-36*G(y-crest,.021)),mask*ramp(y,crest-.01,crest+.009)*ramp(y,.957,.904))
    if i==4:
        t=abs(x-.5)*1.94+abs(y-.5)
        c=shade(c,-42*G(t-.248,.018)+31*G(t-.214,.02))
        c=shade(c,-38*G(y-1,.135))
    return c
def pole():
    c=shade('292345',22*cos(2*pi*(x-.25))+37*G(x-.18,.083)+20*G(x-.73,.085))
    t=mn(y,1-y)
    c=mix(c,'ac241c',ramp(abs(t-.167),.057,.05))
    return mix(c,metal(),ramp(t,.069,.06)+ramp(abs(abs(t-.164)-.054),.013,.005))
def candy():
    t=(y*5.5-x)%1
    c=mix('dc2924','fff2c8',ramp(abs(t-.56),.21,.2))
    c=mix(c,'f9b247',ramp(abs(t-.84),.024,.014))
    c=shade(c,24*sin(x*2*pi)+65*G(x-.18,.035)+26*G(x-.23,.019)+39*G(x-.48,.035)-53*G(x-.76,.16)+15*G(x-.92,.03)+2*cloud-36*G(mn(y,1-y),.08))
    return c
def trim():
    t=mn(y,1-y)
    c=shade('ca2e1c',29*sin(y*3)+3*cloud+.23*grain(x,y,1)-45*G(t-.13,.05))
    d=abs(x-.5)*1.65+abs(y-.5)
    c=mix(c,'ffe093',ramp(abs(d-.225),.042,.03)+ramp(d,.089,.078))
    return mix(c,shade('ffb12a',43*G(t-.065,.025)-42*G(t,.04)),ramp(t,.141,.129))
def beam():
    t=mn(y,1-y)
    c=shade('d32b23',.29*grain(x,y*.6)+22*sin(y*3.1)-52*G(t,.13)-22*G(y,.14)+10*sin(x*9))
    c=mix(c,'ffcc70',ramp(abs(t-.094),.012,.006)*(.66+.34*sin(240*x)))
    c=mix(c,'ffe199',ramp(abs(t-.06),.016,.01))
    # shadow of the enamel stars
    for u in [1/6,.5,5/6]:
        ang=np.arctan2(6*(x-u),y-.465)
        d=hypot(6*(x-u),y-.465)
        c=shade(c,-58*G(d-.246-.058*cos(5*ang),.122))
    for u in [1/3,2/3]:c=shade(c,-66*G(hypot(6*(x-u),y-.446)-.14,.099))
    return c
def gem(star):
    dx,dy=x-.5,y-.5
    theta=np.arctan2(dx,dy)
    r=hypot(dx,dy)
    if not star:
        return shade(mix('ffa844','ffffe7',.6+.72*dy-.34*dx),-78*G(r-.51,.069)+39*G(r-.385,.016))
    phi=(theta+pi*.2)%(pi*.4)-pi*.2
    p=(np.floor(theta/pi*5)+.5)*pi*.2
    t=r*(cos(phi)+1.94*abs(sin(phi)))
    c=shade(mix('ff9c16','fff377',.44+dy-.37*dx),23*cos(p+.87)+24*cos(theta*5)+50*G(phi,.066))
    return shade(c,-81*G(t-.51,.041)+47*G(t-.447,.028)+32*G(r,.15))
def bunt(i):
    t=mn(y,1-y)
    c=shade(['3086ec','fff8cd','ffb321','16c8a6'][i],20*sin(6*x)+17*sin(4*y)-47*G(y-.98,.11)+2*fine)
    c=mix(c,'fffae4',ramp(abs(y-.854),.025,.011)*.86)
    return c
def pick(n):
    if n=='box' or n=='brace':return chest(n=='box')
    if n=='stop' or n=='go':return badge(n=='go')
    if n=='gold':return metal()
    if n=='snow':return snow()
    if n.startswith('ice'):return the_ice(int(n[-1]))
    if n=='edge':return the_ice(3)
    if n in ['red','green']:return flag(n=='green')
    if n.startswith('rail'):return rail(int(n[-1]))
    if n=='pole':return pole()
    if n=='candy':return candy()
    if n=='post':return posts()
    if n=='trim':return trim()
    if n=='beam':return beam()
    if n.startswith('rock'):return rock(int(n[-1]))
    if n=='foot':return rock(4)
    if n in ['star','pearl']:return gem(n=='star')
    if n=='brass':return shade(grad(y,(0,'74311a'),(.14,'bd621a'),(.28,'ffad1d'),(.45,'ffe875'),(.53,'fffeb6'),(.61,'ffd937'),(.88,'dd6b13'),(1,'89281d')),12*sin(x*9)+2*cloud)
    if n=='cord':return shade('f2a72f',36*sin(y*4.21)-43*G(y,.17)+6*sin(x*31+y*8))
    if n=='boards':return shade(plank(x,y),-31)
    if n=='wood':return shade('ae5824',grain(x,y,2)+42*(y-.5))
    if n=='powder':return shade('fdfcfa',cloud*2+1.6*fine-3*G(y,.14)-2*G(y-1,.12))
    return bunt(['blue','white','yellow','teal'].index(n))
for name,(xx,yy,w,h) in cells.items():
    W,H=(w-12)*S,(h-12)*S
    y,x=np.mgrid[1:0:H*1j,0:1:W*1j]
    fine=noise(w,h)
    cloud=.7*noise(w//19,h//16)+.34*noise(w//7,h//7)+.22*noise(w//4,h//4)
    color=pick(name)
    im=Image.fromarray(np.uint8(np.clip(color+a(1.65*fine),0,255))).resize((w-12,h-12),Image.Resampling.LANCZOS)
    out.paste(Image.fromarray(np.pad(np.array(im),((6,6),(6,6),(0,0)),mode='edge')),(xx,yy))
out.save('tmp/Solstice.jpg',quality=97,subsampling=0,optimize=True)
