"""The garden's shared diffuse atlas. All functions paint in local UV space, in display colours."""
import numpy as np
from numpy import pi,sin,cos,exp,sqrt,maximum as mx,minimum as mn,abs
tau=pi*2
tiles={}
def row(y,h,items):
    x=0
    for name,w in items:
        tiles[name]=x+6,y+6,w-12,h-12
        x+=w
    assert x==1024
row(0,216,[('pumpkin',404),('melon',356),('stalk',116),('cane',148)])
row(216,216,[('head',368),('cap',328),('tomato',328)])
row(432,208,[('berry',268),('radish',252),('yam',240),('pickle',128),('pod',136)])
row(640,192,[(i,144) for i in ['lime','jade','honey','forest','ivy','crisp']]+[('white',160)])
row(832,192,[(i,144) for i in ['chard','ice','spear','pea','vine','heart']]+[('trim',56),('flower',104)])
def uv(label,u,v):
    x,y,w,h=tiles[label]
    return ((x+.5+u*(w-1))/1024,(y+.5+v*(h-1))/1024)
def C(c):
    return np.array(list(bytes.fromhex(c)),float) if isinstance(c,str) else np.asarray(c)
def sat(x):return np.clip(x,0,1)
def sm(x):
    x=sat(x)
    return x*x*(3-2*x)
def step(a,b,x):return sm((x-a)/(b-a))
def mul(x):return np.asarray(x)[...,None]
def mix(a,b,f):return C(a)+mul(sat(f))*(C(b)-C(a))
def grad(x,*pal):
    c=C(pal[0])
    for i,p in enumerate(pal[1:]):
        c=mix(c,p,x*(len(pal)-1)-i)
    return c
def g(x):return exp(-x*x)
def du(x):return (x+.5)%1-.5
def mark(x,y,w,h,s=0):
    a=du(u-x)
    return exp(-((a/w)**2+((v-y+a*s)/h)**2))
def flecks(c,n,tint,lo=.1,hi=.9,scale=.006,aspect=1.5):
    for i in range(n):
        x,y=rng.random(),rng.uniform(lo,hi)
        d=scale*rng.uniform(.3,1.4)
        c=mix(c,tint,step(.12,.63,mark(x,y,d,d*aspect,rng.uniform(-1,1)))*rng.uniform(.24,.8))
    return c
def glint(c,x,y,a,b,sl=0,power=.65):
    c=mix(c,'ffdc93',.32*power*mark(x,y,a*2.2,b*2.6,sl))
    c=mix(c,'fff6c9',step(.12,.81,mark(x,y,a,b,sl)+.1*brush)*power)
    c=mix(c,'ffffec',step(.2,.8,mark(x+1.43*a,y-.66*b,a*.39,b*.58,sl))*power)
    return c
def noise(w,h):
    # wrap at longitudinal seam
    t=rng.normal(size=(h+2,w))
    X=u*w;Y=sat(v)*h
    i=np.floor(X).astype(int);j=np.floor(Y).astype(int)
    a=sm(X-i);b=sm(Y-j)
    return (1-b)*((1-a)*t[j,i%w]+a*t[j,(i+1)%w])+b*((1-a)*t[j+1,i%w]+a*t[j+1,(i+1)%w])
def fruit(name):
    # Rounded shoulder, bounce off the ground, and a recessed crown.
    pumpkin=name=='pumpkin'
    a=u*tau
    l=(u*7+.5)%1-.5
    hill=cos(l*pi)
    key=cos(a-2.48)
    c=grad(v,*('6a2216 9a2d0e e7500b ff7f0e ff9923 dc560f 6a1e14' if pumpkin else '102f29 124734 379137 78b535 99d440 589430 203927').split())
    c=c+mul(18*key+5*noise(21,6)+3*noise(60,10)+7*sin(7*a+.8)+6*hill)
    ridge=l+noise(25,15)*.005
    if pumpkin:
        d=.5-abs(ridge)
        c=mix(c,'9e270c',(.47*g(d/.186)+.51*g(d/.046))*(.89+.11*cos(v*tau)))
        c+=mul(9*g((l+.31)/.10)*sin(pi*v)-13*g((l-.29)/.14))
        c+=mul(noise(95,6)*2.3+brush*2)
        for k in range(7):
            x=(k-.114)/7
            c=glint(c,x,.622+.036*cos(k*2.8),.017,.043,1.2,.49+.22*cos(tau*x-2.44))
        c=flecks(c,150,'ffe280',.2,.88,.003,2.5)
    else:
        # Broken-edged dark stripes along the rind.
        d=.5-abs(ridge+.038*noise(44,25)+.04*sin(a*14+v*27))
        stripe=step(.162,.052,d+.045*brush)*(.7+.22*noise(58,10))
        c=mix(c,grad(v,'0c3d34','156435','358237','659833','245129'),stripe)
        c+=mul(12*g((d-.2)/.06)+5*noise(84,8)+7*g((l-.03)/.045))
        for k in range(7):
            c=glint(c,(k-.12)/7,.625+sin(k*3)*.033,.012,.036,.6,.30)
        c=flecks(c,240,'ddeb7d',.18,.87,.0028,3)
    c=mix(c,'911522' if pumpkin else '0c4336',step(.51,.16,v)*.39)
    return c
leafcolors={
'lime':'395522 689522 96c62f badf47 e9ee71','jade':'133c2d 216438 438f33 73b737 afda47',
'honey':'274a24 457c24 79a428 9aca34 cce457','forest':'0d362d 195533 288144 52a238 89c643',
'ivy':'143b2c 2e692e 56852b 88ac39 b8c84a','crisp':'274a1c 538129 7eb32a 9cce37 c7df4b',
'chard':'10332c 155338 257343 329447 6ebd47','ice':'215942 478a52 7ab958 a2d761 d5e986',
'spear':'285731 256d40 238042 429b4c 83be52','pea':'1c502d 358031 68a82e 9dcd3f d6eb65',
'vine':'20482a 2b7136 519a38 7ebe39 a7cc40','heart':'233932 375b35 558637 7db13f a3cc48'}
def leaf(name):
    # A stylised relief cut into each blade. Splay venation with growth.
    pal=leafcolors[name].split()
    mid=.026*sin(6*v)*sin(v*pi)
    x=u*2-1-mid
    d=abs(x)
    k=1 if name!='spear' else .45
    veins=3 if name in ('lime','pea') else 4 if name not in ['ice','vine'] else 5
    t=veins*(v-(.19*d+.087*d*d+.046*mx(v-.3,0)*d)+.048*x)+.22+.16*sin(5*x+v*10)
    q=du(t)
    w=step(.10,.33,v)*step(1.03,.8,v)*step(.96,.58,d)*k
    edge=step(.9,1,d)
    c=grad(v*.85+.09+.073*sin(v*4.3)+.028*noise(6,8)-.116*d,*pal)
    c+=mul(19*sin((d-.16)*pi*1.5)+10*signside(x)-16*g(d/.14)+4*noise(16,4))
    c+=mul(w*(15*sin(2*pi*q-.7)-16*g((q+.052)/.104)+16*g(q/.057))+brush*1.8)
    c=mix(c,'e2ef7b',w*.41*g(q/.049))
    c=mix(c,pal[0],.32*g((d-.1)/.041)*(1-v))
    veinwidth=.064*(1.15-v*.88)
    vein=step(veinwidth+.018,veinwidth-.014,d)
    if name=='spear':
        c+=mul(7*noise(35,3)+5*sin(d*18))
        c=mix(c,'c7e48a',.14*g((d-.6)/.032))
        c=mix(c,'aed476',step(.42,0,v)*.9)
    else:
        c=mix(c,grad(v,'799433','dce875','fbf6af'),(.48+.27*k)*vein)
    c+=mul(20*g((d-.56)/.32)*g((v-.73)/.18)+10*g((d-.23)/.085)*g((v-.64)/.22))
    c=mix(c,'f5e078' if name in ('ivy','honey','heart') else 'e7f899',(.21+.48*v)*edge+.47*step(.94,1,v))
    if name not in ('spear','ice'):
        c=mix(c,'153931',.42*step(.43,.1,v)*step(.13,.46,d))
        c+=mul(7*sin(8*d+v*2)+5*g((t%1-.39)/.14))
    if name in ('lime','honey','pea','crisp','vine','chard','jade'):
        c=glint(c,.29,.75,.049,.022,-.18,.37)
        c=flecks(c,10,'fbf69a',.47,.89,.009)
    return c
def signside(x):return -np.tanh(x*9)
def cap():
    # stem to underside, through the rolled rim and up the cap
    A=2*pi*u;lit=cos(A-2.58)
    c=grad(v/.365,'956141','eab874','ffe1ad','c9905c','78391f')
    c+=mul(16*lit+6*noise(50,4)+3*noise(82,6))
    rib=sin(38*A+sin(A*13)+v*3)
    c=mix(c,grad((v-.34)/.17,'733621','c17a46','e2a561','834021')+mul(14*rib+lit*8),step(.327,.35,v))
    m=grad((v-.48)/.52,'712716','b45023','df803e','ab4821','923a1a')
    m+=mul((17*lit+5*noise(19,5)+4*noise(69,7)+3*noise(116,13))*step(1,.87,v))
    m+=mul(19*g((v-.55)/.016))
    c=mix(c,m,step(.477,.5,v))
    for i,(x,y) in enumerate([(.052,.722),(.087,.748),(.156,.835),(.23,.624),(.393,.89),(.43,.861),(.45,.911),(.583,.692),(.669,.804),(.716,.828),(.776,.923),(.826,.711),(.92,.789),(.961,.818)]):
        rng.uniform(.624,.911)  # keep the random brush sequence stable
        w=rng.uniform(.009,.026)
        c=mix(c,'742411',.42*step(.1,.5,mark(x,y-.009,w*1.17,w*1.4)))
        c=mix(c,'ffcd77',rng.uniform(.66,.94)*step(.12,.57,mark(x,y,w,w*1.2)))
    c=flecks(c,80,'ffd781',.57,.92,.0035)
    return glint(glint(c,.377,.744,.031,.033,-.48,.83),.72,.741,.016,.018,.6,.59)
def red(name):
    berry=name=='berry';root=name=='radish'
    c=grad(v,*({'tomato':'6a1625 95101c cc1612 f92b11 ff5431 dc351b 781b16','berry':'791324 aa0f22 d81424 fb2731 ff5233 ec2e18 941416','radish':'f4c881 ffe9b7 ff94a1 b5123c d91641 f8374d fb485c a21c3e'}[name].split()))
    lit=cos(tau*(u-.394))
    c+=mul((lit*21+noise(13,6)*5+noise(42,22)*2+brush*1.6)*step(1,.9,v))
    if root:
        c=glint(c,.833,.616,.023,.029,-.7,.83)
        c=flecks(c,45,'ffb787',.28,.84,.005,1.6)
        for i in range(10):
            x,y=rng.random(),rng.uniform(.24,.45)
            c=mix(c,'9d2338',.46*mark(x,y,.014,.006))
            c=mix(c,'ffe3a1',.57*mark(x,y-.009,.018,.006))
        c=mix(c,'831634',step(.89,.99,v)*.8)
    else:
        # a star of raised sepals, with a painted contact shadow
        t=du(u*5+v*.31)
        sep=.712+.19*abs(t*2)**1.23+.023*sin(6*pi*u)
        c=mix(c,'821a18',.74*step(-.072,.005,v-sep))
        calyx=grad((v-.75)*4,'e7ef65','9cc737','629327','24491a')
        calyx+=mul(12*cos(t*tau)+21*g(t/.052)+16*g((v-sep)/.014))
        c=mix(c,calyx,step(-.006,.006,v-sep))
    c=glint(glint(c,.368,.67,.032,.039,-.88,.85),.702,.613,.013,.02,.72,.51)
    c=mix(c,'ffedac',.26*mark(.314,.58,.012,.05,-1.6))
    if berry:
        for j,n in enumerate((4,6,8,9,9)):
            for i in range(n):
                x=(i+.45*(j%2)+rng.uniform(-.08,.08))/n;y=.125+.146*j+rng.uniform(-.017,.017)
                w=.134/n
                c=mix(c,'ffe18e',.65*mark(x,y-.024,w*1.8,.037))
                c=mix(c,'a1091d',.91*step(.07,.77,mark(x,y,w*1.87,.047)))
                c=mix(c,'ffad32',step(.24,.63,mark(x,y,w,.028,-.24)))
                c=mix(c,'fff3ad',step(.15,.71,mark(x-.002,y+.008,w*.61,.013)))
    else:c=flecks(c,22,'ffd091',.37,.72,.0039)
    return c
def greens(name):
    p=name=='pod'
    x=du(u*2) if p else (u*2)%1-.5
    a=abs(x)
    c=grad(v,*('558026 689821 84c324 a7cf2b 7e9c1d 43711f' if p else 'aabe40 67a933 348c32 1a7b38 0e522f 263f21').split())
    c+=mul(15*cos(tau*(u-.42))+9*noise(12,5)+4*noise(31,6))
    if p:
        for y in (.206,.392,.578,.759):
            e=((x/.40)**2+((v-y)/.097)**2)
            c=mix(c,'346d16',.91*g(e*.71))
            c=mix(c,grad((v-y)*5+.44,'51851c','b2e636','f6fb6b'),.95*step(1.01,.52,e))
            c=mix(c,'fffba6',.8*g((v-y-.037)/.017)*g((x+.13)/.096))
        c=mix(c,'48821d',step(.33,.49,a))
        c=mix(c,'f4fd97',.83*g((a-.425)/.035))
    else:
        c+=mul((6+9*(1-v))*cos(7*tau*u+sin(v*14)*.28))
        c=flecks(c,78,'d5ec70',.11,.92,.007,1.4)
        c=mix(c,'cbef8e',.31*g((x+.16)/.07)*g((v-.56)/.34))
    return c
def head():
    # concentric folded leaves, slightly overlapping, converging towards a pale centre
    c=grad(v,'25523c','518f4c','a3d06c','dff38c','e2ef97')
    for i,(n,top) in enumerate([(3,.926),(4,.819),(5,.69),(5,.537)]):
        x=du(n*u+.54*i+.55*sin(4*v+i)+.86*v+.016*noise(21,14))*2
        d=abs(x)
        h=top+.035*sin(tau*u*2+3*i)-.145*d*d+.014*sin(x*10)+.006*noise(29,6);r=v-h
        c=mix(c,'508348',.63*g((r+.003)/.032))
        veins=du(9*r-1.3*d+.41*d*d)
        m=grad((v-.14)*1.19+.11*(.6-d),'286f46','91c368','c9e88b','e0f6a1','fffbc3')
        m+=mul(26*g(r/.019)+8*sin(veins*tau)+14*g(veins/.084)+33*g(x/.089))
        c=mix(c,m,step(.007,-.002,r))
    # painted shadow where the raised outside leaves wrap the heart
    wrap=.59+.103*cos(tau*3*(u-.049))+.024*sin(tau*6*u+.81)
    c=mix(c,'1a5937',.41*step(wrap+.11,wrap-.08,v))
    c+=mul(9*cos(u*tau-2.5)+5*noise(8,12)+brush)
    bud=grad((v-.78)*4.5,'e2f5ae','f1f7bb','d3ec94','c7dd87')
    return mix(c,bud,step(.787,.923,v))
def yam():
    c=grad(v,'6b2945','a84059','c94960','ae364f','78273e')
    c+=mul(32*cos(tau*(u-.93))+noise(19,5)*6+noise(40,20)*4)
    c=flecks(c,130,'ffbc75',.09,.91,.004)
    for i in range(25):
        x,y=rng.uniform(.09,.95),rng.uniform(.12,.85)
        c=mix(c,'f89677',.85*mark(x,y-.014,.024,.009,.16))
        c=mix(c,'681639',.82*mark(x,y,.023,.011,.22))
    return glint(c,.954,.362,.018,.034,.92,.31)
def stalk(name):
    a=tau*u
    if name=='white':
        c=grad(v,'a37843','fae5ad','fff4d9','eff2c1','afd879','548f38')
        c+=mul(11*cos(a-2.3)+3*noise(33,6)+1.5*noise(82,4))
        r=v-(.78-.32*cos(a*2)+.045*sin(a))
        c=mix(c,'6b8a3f',.51*g(r/.023))
        c+=mul(25*g((r+.024)/.013))
        return c
    if name=='cane':
        c=grad(v,'794122','ba7943','d4954d','c88140','eeb668')
        x=u+.01*sin(v*24+sin(13*a))
        c+=mul(12*cos(a-2.5)+7*noise(33,4)+6*noise(80,4)+7*sin(19*tau*x)+5*sin(38*tau*x))
        t=du(u-2.55*v+.065*sin(19*v)+.17)
        c=mix(c,'6c2a18',.66*g((t-.046)/.126))
        c=mix(c,grad(.53-t*5,'466121','8eb132','d2df50','658a26'),step(.094,.064,abs(t))*step(.14,.19,v))
        for y in (.225,.873):
            z=abs(v-y-.008*sin(a))
            c=mix(c,'8a411c',.62*g(z/.034))
            c=mix(c,grad(z*58,'974820','ffdd87','da873b'),step(.022,.014,z))
        c=mix(c,'ffdb83',step(.937,.954,v))
        return c
    if name=='stalk':
        c=grad(v,'23361b','4a661c','879822','b8b639','84a51f')
        c+=mul(16*cos(7*a+1.64*v)+11*cos(a-2)+noise(54,3)*6+8*noise(16,2))
        c=mix(c,'694715',step(.78,.862,v)*.76)
        c=mix(c,grad((v-.85)*6.6,'fff4aa','ffc552','b97430')+mul(24*sin(v*129+sin(a*3))),step(.835,.85,v))
        return c
    if name=='flower':
        x=u-.5;y=v-.5
        a=np.arctan2(y,x)
        r=sqrt(x*x+y*y)
        d=cos(a*6)
        p=grad(r*2,'efb566','faeed1','fffdf0','fdedc7','eda566')
        p+=mul(14*d+4*cos(a*12)+2*noise(28,40)-83*g((d+1)/.26)*step(.17,.42,r))
        p=mix(p,'bc621d',.61*g((r-.177)/.04))
        p=mix(p,grad(r*5.4,'fff095','ffca10','ef9816','b9590e'),step(.19,.157,r+.013*sin(8*a)))
        for i in range(8):
            p=mix(p,'fffbb3',.96*mark(.5+.121*cos(i*tau/8),.525+.121*sin(i*tau/8),.032,.035))
        return p
    return grad(u,'416324','6c9625','c1df4a','fbf587','7f9d24','4d7024','416324')+mul(5*noise(23,4))
def atlas():
    global rng,u,v,brush
    rng=np.random.default_rng(794)
    out=np.zeros((1024,1024,4),np.float32)
    for name,(X,Y,W,H) in tiles.items():
        v,u=np.mgrid[-6:H+6,-6:W+6]
        v=sat(v/(H-1));u=u/(W-1)
        if name in leafcolors:u=sat(u)
        brush=.8*noise(W//4,H//6)+.35*noise(W//2,H//2)
        if name in leafcolors:c=leaf(name)
        elif name in ('pumpkin','melon'):c=fruit(name)
        elif name in ('berry','tomato','radish'):c=red(name)
        elif name=='cap':c=cap()
        elif name=='head':c=head()
        elif name=='yam':c=yam()
        elif name in ('pickle','pod'):c=greens(name)
        else:c=stalk(name)
        c+=mul(2.6*brush+1.63*rng.normal(size=v.shape))
        out[Y-6:Y+H+6,X-6:X+W+6,:3]=sat(c/255)
    out[:,:,3]=1
    return out
