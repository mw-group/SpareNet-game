"""Paint the atlas in sRGB, supersampling the brushwork before the JPEG encode."""
import bpy, os
import numpy as np
from numpy import sin,cos,exp,sqrt,pi,abs
from cottage import charts,beam
def source(name):
    im=bpy.data.images.load(os.path.abspath(name+'.png'),check_existing=False)
    w,h=im.size;raw=np.empty(w*h*4,'f')
    im.pixels.foreach_get(raw)
    rgba=raw.reshape(h,w,4)[::-1]
    bpy.data.images.remove(im)
    return rgba[:,:,:3].copy()*255
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.01);y=np.clip(y,0,im.shape[0]-1.01)
    i=x.astype('i');j=y.astype('i')
    return mix(mix(im[j,i],im[j,i+1],x-i),mix(im[j+1,i],im[j+1,i+1],x-i),y-j)
def sat(a):return np.clip(a,0,1)
def ch(a):return np.asarray(a)[...,None]
def mix(a,b,t):
    t=ch(sat(t))
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def ramp(x,*pts):
    return np.interp(x,pts[::2],pts[1::2])
def bell(t):return exp(-t*t)
def rect(x,y,w,h,r=.02):
    a=abs(x)-w+r;b=abs(y)-h+r
    return sqrt(np.maximum(0,a)**2+np.maximum(0,b)**2)+np.minimum(np.maximum(a,b),0)-r
def wood(u,v):
    return sample(sw,6+610*sat(u),6+613*sat(v))
def oak(u,v):
    return mix([197,115,50],wood(u,v),.64)
def pale(u,v):
    return sample(sw,633+613*sat(u),5+614*sat(v))
def blue(u,v):
    return sample(sw,5+615*sat(u),634+614*sat(v))
def brush(u,v):
    return .46*sin(u*170+5*cos(v*6))+.28*sin(u*345+3*cos(v*17+u*6))+.33*cos(u*562+3*sin(v*13)+2*sin(u*144))+.22*cos(u*854+3*v)
def tex(k,u,v):
    if k in ('front','side','back'):return walls(k,u,v)
    if k in ('glass','window','trim','arch','door'):return opening(k,u,v)
    if k in ('roof','roofside','ridge','end','fascia','soffit'):return tiles(k,u,v)
    if k in ('tent','tentback'):return cloth(k,u,v)
    if k in ('lamp','lantern'):return lighting(k,u,v)
    if k=='bush':return plants(u,v)
    if k=='green':return plants(u,v,True)
    if k=='awningside':
        c=mix([221,56,44],[141,31,26],v*.78)
        return c*ch(1-.37*(1-u)**5+.14*bell((v-.066)/.049)+.17*u**7)+ch(3*brush(v,u))
    return timbers(k,u,v)
def timbers(k,u,v):
    if k=='base':
        x=(u*2.5)%1
        # Two continuous courses with stone-to-stone hue variation
        c=sample(sw,630+615*x,627+302*(v-.036)*1.038)
        l=ramp(v,0,.85,.105,.72,.159,.74,.213,.9,.39,1,.671,.96,.839,.84,.96,.62,1,.48)
        return c*ch(l)+[4,5,6]
    if k=='bottoms':return oak(u,v)*.37+[10,5,8]
    if k=='corner':
        c=oak(u,.18+.55*v)
        # sun on the outer bevel
        l=ramp(v,0,.5,.113,.76,.167,.86,.195,1.06,.23,1.04,.324,1,.41,.99,.435,1.1,.545,1.16,.58,1.09,.60,.93,.74,.9,.807,.92,.826,.8,.89,.62,1,.45)
        l*=.98-.436*u**6-.263*(1-u)**11
        return c*ch(l)+ch(brush(v,u)*6.3)+[6,1,3]
    if k=='post':
        a=(u*4)%1
        c=mix([207,121,45],oak(v,u),.57)
        l=ramp(v,0,.34,.095,.6,.11,.78,.124,.89,.172,.947,.189,.71,.205,.67,.22,.58,.263,.73,.37,.88,.569,1,.687,.97,.739,.79,.756,.53,.78,1.1,.8,1.21,.82,1.04,.916,.94,.959,.76,.984,.57,1,.44)
        l*=ramp(a,0,.75,.055,.96,.229,1.08,.5,1,.7,.94,.82,.8,.91,.76,1,.75)
        l*=.899+.109*cos(2*pi*u-.53)
        l+=.201*bell((v-.171)/.009)+.145*bell((v-.831)/.01)
        return c*ch(l)+ch(3.6*brush(u,v))+[6,2,4]
    if k=='deck':
        c=boards(u,v,5,mix([238,156,74],wood(u,v*.711+.06),.64),.32)
        d=abs(u-.5)
        l=.966-.31*exp(-v*5.7)+.094*v
        l-=.21*sat((.41-d)*19)*(1-v)**1.6
        l-=.39*bell((d-.461)/.05)*bell((v-.85)/.159)
        l-=.19*bell((d-.457)/.075)*bell((v-.57)/.32)
        l+=.157*bell((v-.984)/.019)+.19*bell((d-.493)/.008)
        l+=.19*bell((u-.781)/.087)*bell((v-.77)/.242)
        return c*ch(l)+ch(1.8*brush(v,u))
    if k=='deckside':
        c=mix([213,124,48],oak(u,v*.61),.59)
        l=ramp(v,0,1.19,.085,1.11,.18,1.03,.37,.97,.48,.875,.54,.73,.606,.55,.662,.42,.813,.66,.91,.61,1,.43)
        l*=ramp(u,0,.58,.2,.91,.24,.84,.266,1.06,.27,1.09,.36,1,.722,.99,.75,1.04,.76,.83,.84,.94,1,.51)
        l+=.09*bell((v-.22)/.026)+.045*bell((v-.42)/.018)
        return c*ch(l)+ch(3*brush(v,u))+[3,2,3]
    if k=='pot':
        c=oak(u,.33+.56*v)
        l=ramp(v,0,.45,.195,.49,.23,.74,.29,.97,.369,.96,.401,.86,.446,.53,.625,.951,.815,.92,.851,.96,.92,.68,1,.39)
        l*=1-.27*abs(2*u-1)**4
        l+=.082*bell((v-.813)/.017)
        c=c*ch(l)+ch(brush(v,u)*4.6)
        return knob(c,(abs(u-.5)-.358)*2.64,(v-.637),.084,(201,120,44))
def plants(u,v,end=False):
    # Individual painted leaves arranged along the drooping outer roll.
    c=mix([36,74,21],[111,156,34],sat(.72+.21*cos(2*pi*u*6.2)-.48*v))
    def add(x,y,w,h,angle,m=2,tone=1):
        pts=(abs(u-x)<w*.55+h*.21)&(abs(v-y)<h*.69+w*.61)
        jj,ii=np.where(pts);idx=np.s_[min(jj):max(jj)+1,min(ii):max(ii)+1]
        a=(u[idx]-x);b=(v[idx]-y)*.416
        p=.5+(a*cos(angle)+b*sin(angle))/w
        q=.5+(b*cos(angle)-a*sin(angle))/(h*.416)
        shadow=max(1,u.shape[1]//341)
        c[idx]=stamp(c[idx],p,q,m,shadow,.78,tone)
    for j in range(9):
        add(.068+j*.111,.191+.02*cos(3.1*j),.163,.348,.68*sin(j*7.7),tone=[.83,.86,.91])
    for j in range(9):
        add(.032+j*.117,.332+.048*sin(j*1.7),.167,.461,1.08*cos(j*1.55),tone=[.97,.98,1.13])
    for j in range(9):
        add(.052+j*.112,.735+.045*sin(2.31*j),.175,.472,pi+.43*cos(j*2.31),tone=[.78,.906,1.31])
    for j in range(9):
        add(.012+j*.122,.559+.04*cos(j*3.61),.148,.386,1.36 if j%2 else -1.37,tone=[.87,.98,1.1])
    if end:
        return c*ch(.558+.483*bell((v-.33)/.4))
    for a,b,d,e in [(.201,.605,.174,.12),(.503,.555,.215,-.2),(.812,.625,.177,.27)]:
        add(a,b,d,d*2.29,e,3,[1.039,.99,.88])
    return c*ch(.67+.365*sat(v*5)-.472*sat((v-.635)*2.71)) + [4,4,5]
def cloth(k,u,v):
    i=np.floor(u*13)
    f=u*13-i
    t=.5-.5*cos(2*pi*f)
    white=i%2
    c=mix([230,62,47],[255,229,184],white)
    c+=ch(2.1*brush(u,v)+2.7*cos(u*338+sin(11*v))+3.6*sin(u*47))
    # Broad lighting over folds, darker at the wall and inside the turned hem.
    l=ramp(v,0,.625,.063,.896,.225,1.01,.51,1.024,.703,.987,.749,1.111,.775,1.126,.8,.96,.865,.92,.932,.954,.964,.938,.987,.77,1,.578)
    l-=.067*bell(f/.086)+.066*bell((1-f)/.073)
    l+=.079*bell((f-.093)/.033)+.062*bell((f-.886)/.056)
    l+=.067*sin(f*5.1+v*2.4+i*8)*(.29+.72*bell((v-.14)/.189))
    l+=.067*bell((v-.788)/.014)
    l*=1-.11*sat((v-.8)*8)*cos(2*pi*f)
    l-=.197*abs(u*2-1)**42
    c=c*ch(l)
    line=bell((v-.956)/.012)*.94
    c=mix(c,[255,220,162],line)
    c+=ch(25*bell((v-.94)/.006))
    c+=ch(10*bell((v-.664)/.007)*sat(sin(177*pi*u)*9))
    if k=='tentback':
        c=c*ch(.757-.25*(1-v)**2-.25*bell((abs(u-.5)-.425)/.044)*bell((v-.81)/.149))
    return c+[4,1,1]
def lighting(k,u,v):
    # Thin brass ribs, hot centre and amber glass.
    if k=='lantern':
        t=(u*5)%1
        c=mix([248,130,25],[255,252,175],1.47*bell((v-.492)/.37)*bell((t-.5)/.51))
        c+=ch(23*bell((t-.26)/.062)+30*bell((t-.712)/.078))
        c=mix(c,[112,49,12],.47*abs(2*v-1)**5)
        d=np.minimum(t,1-t)
        d=np.minimum(d,abs(v-.53)*1.32)
        return mix(c,mix([142,65,11],[255,168,47],bell((d-.035)/.018)),sat((.064-d)*69))
    light=ramp(v,0,.35,.134,.67,.199,.71,.263,.48,.33,.74,.416,1,.441,.62,.485,1.14,.511,.84,.552,.493,.58,.6,.63,1,.68,1.23,.74,.75,.84,.61,.881,1,.927,1.09,.977,.59,1,.44)
    l=light*(.804+.32*sin(u*5*pi)+.23*bell(((u*5)%1-.49)/.16))
    return ch(l)*[171,91,29]+ch(.88*bell((v-.478)/.024)+.57*bell((v-.721)/.014))*[134,86,28]+[24,10,9]
def blur(a,r):
    if not r:return a
    for dim in [0,1]:
        cs=np.cumsum(np.pad(a,((r+1,r),(0,0)),mode='edge'),axis=0)
        a=((cs[2*r+1:]-cs[:-2*r-1])/(2*r+1)).T
    return a
def stamp(c,x,y,m,shadow=0,opacity=.66,tint=1):
    x0,y0,x1,y1=[(0,0,644,630),(646,0,1246,624),(64,628,568,1234),(592,627,1196,1202)][m]
    if isinstance(x,np.ndarray) and x.shape!=c.shape[:2]:x,y=np.broadcast_arrays(x,y)
    d=sample(mo,x0+(x1-x0)*sat(x),y0+(y1-y0)*sat(y))
    mask=sat((249-d[:,:,2])/29)*((x>=0)&(y>=0)&(x<=1)&(y<=1))
    if m in (3,0):mask=sat((250-np.min(d,axis=2))/16)*((x>=0)&(y>=0)&(x<=1)&(y<=1))
    if shadow:
        cast=blur(blur(mask,shadow),shadow)
        c=mix(c,[69,26,20],opacity*np.roll(cast,(int(1.65*shadow),int(.55*shadow)),(0,1)))
    return mix(c,d*tint,mask)
def contact(light,d,amount,width=.14):
    r=np.maximum(0,d)
    return light*(1-amount*(.61*exp(-r/width)+.39*exp(-r/.024)))
def boards(u,v,n,base,a=.22):
    h=(v*n+.033*sin(5*u+3*v)+.018*sin(13*u+24*v)+.004*sin(41*u+v*21))%1
    t=1-.034*cos(2*pi*h)+.026*cos(np.floor(v*n+.01)*3.57)
    t=t*(1-a*exp(-h*9))*(1-.9*a*bell((h-.976)/.033))
    t=t+.084*bell((h-.903)/.042)+.042*bell((h-.84)/.08)
    return base*ch(t)
def walls(k,u,v):
    side=k=='side';front=k=='front'
    x=(u-.5)*(2.66 if side else 4.86)
    z=.27+(1-v)*((beam(2.6) if side else 3.32)-.27)
    e=(beam(2.6) if side else 3.32-.56*abs(x)+.052*x*x)-z
    base=mix([255,222,166],pale(u,v),.39)
    base=boards(u,(3.32-z)/3.05,10,base,.177)
    base+=ch(2.6*brush(v,u))
    light=1.028+.012*sin(6*u)-.04*(1-u)**5
    light=contact(light,e,.5,.31)
    light=contact(light,z-.27,.26,.19)
    light=contact(light,np.minimum(u,1-u)*(2.66 if side else 4.86),.44,.145)
    if front:
        # Lantern pool, awning shadow, and occlusion where the wood meets the siding.
        mask=sat((1.96-abs(x+.058))/.32)
        light=contact(light,rect(x,z-2,1.822,.035),.37,.105)
        light*=1-.29*mask*sat((1.99-z)*9)*sat((z-.51)*1.15)
        d=rect(abs(x)-1.70,z-.54,.493,.159,.045)
        light=contact(light,d,.48,.14)
        light*=1-.215*sat((.69-abs(abs(x)-1.70))/.19)*bell((z-.38)/.15)
        d=sqrt(x*x+np.maximum(0,z-1.247)**2)-.625
        light=contact(light,d,.47,.18)
        light=contact(light,rect(x,z-2.696,.351,.297),.46,.153)
        d=rect(abs(x)-1.7,z-1.23,.536,.5,.055)
        light=contact(light,d,.51,.123)
        light+=.073*bell((x-.97)/.38)*bell((z-1.3)/.51)
    if side:
        d=rect(x,z-1.224,.47,.493,.036)
        light=contact(light,d,.49,.145)
        light-=.15*bell((z-.723)/.116)*sat((.68-abs(x))/.16)
        light*=.978
    if k=='back':
        # Painted-on climbing sea bindweed
        base=stamp(base,(x-.045)/2.277,(2.22-z)/2.002,0,max(1,u.shape[1]//198),.52,[.94,1,1.16])
    return base*ch(light)+ch(1-light)*[56,10,19]
def knob(c,x,y,r,colour=(248,171,51)):
    a=x/r;b=y/r
    d=sqrt(a*a+b*b)
    c=mix(c,[80,31,13],.6*bell(sqrt((a-.17)**2+(b-.33)**2)/1.09))
    metal=ramp(d,0,1,.55,.96,.76,.76,.821,.51,.936,.7,1,.37)-.36*b+.057*a
    dot=ch(metal)*colour+ch(bell((a+.29)/.255)*bell((b+.33)/.21))*[96,147,187]
    dot+=ch(.74*bell((d-.84)/.075)*sat(.5-b))*[132,98,40]
    return mix(c,dot,sat((1.032-d)*13))
def opening(k,u,v):
    if k=='glass':
        x,y=u-.5,v-.5
        r=abs(x)-.034;t=abs(y)-.034
        pane=np.minimum(.5-abs(x),r)
        depth=np.minimum(.5-abs(y),t)
        c=mix([255,173,42],[255,240,130],.8*bell(x/.43)*bell((y-.1)/.55)+v*.16)
        # edge amber and a faint diagonal reflection
        mask=sat((x+y*.64+.55)*8)*sat((-.16-x-y*.64)*11)
        c+=ch(15*mask+15*bell((x+y*.64+.083)/.018))
        c+=ch(brush(u+.33*v,v)*5)
        c=mix(c,[203,80,15],.55*exp(-np.maximum(pane,0)*28)+.39*exp(-np.maximum(depth,0)*24))
        c=mix(c,[132,49,15],.30*exp(-np.maximum(np.minimum(pane,depth),0)*104))
        edge=np.where(t<0,y,x)/.034
        l=ramp(edge,-1,.72,-.75,1.12,-.44,1.12,.31,.95,.64,.87,1,.46)
        bar=ch(l)*[220,125,38]+ch(10*brush(u,v))
        return mix(c,bar,sat((.003-np.minimum(r,t))*198))
    if k=='window':
        x=(u-.5)*3.15;y=(v-.5)*3.24
        w=abs(x);h=abs(y)
        across=h>w
        d=np.maximum(w,h)-np.where(across,.035,0)
        # grain turns through the mitred surround
        grain=oak(np.where(across,u,v),np.where(across,v,u))
        cornice=sat((h-1.036)*12)
        c=mix([193,102,37],grain,.51)
        l=ramp(d,.98,.41,1,.48,1.078,.8,1.108,1.17,1.153,1.09,1.20,1.0,1.244,1.03,1.31,1.08,1.357,1.09,1.43,.79,1.49,.66,1.52,.53,1.59,.34)
        l+=np.where(across,np.sign(y),np.sign(x))*(.196*bell((d-1.062)/.058)-.24*bell((d-1.397)/.075))
        l+=.069*bell((w-1.235)/.096)*(1-cornice)
        l-=.21*bell((h-1.064)/.033)*sat((w-1.04)*22)
        l-=.08*bell((h-.992)/.117)*(1-cornice)
        return c*ch(l)+ch(5*brush(np.where(across,v,u),d))+[5,2,3]
    if k=='arch' or k=='trim':
        c=oak(u,.25+v*.46)
        l=ramp(v,0,.38,.126,.57,.21,.8,.35,1.085,.39,1.20,.48,1.01,.58,1.03,.66,1.08,.74,.77,.84,.6,1,.4)
        l-=.19*bell((u-.5)/.19)+.13*sat((abs(u-.5)-.384)*10)
        l+=.13*bell((v-.59)/.022)
        return c*ch(l)+ch(brush(v,u)*6)
    if k=='door':
        x=u-.5;y=v*1.409
        plank=(u*4+.017*sin(7*v+u*7)+.001)%1
        d=.5-sqrt(x*x+np.minimum(0,y-.5)**2)
        c=wood(v,u)
        c=mix([215,55,41],c*[1,.40,.57],.51)
        c+=ch(4.3*brush(u,v))
        c+=ch(5*sin(np.floor(u*4)*6.91)+3*sin(plank*4))
        l=.814+.238*sat(v*1.53)-.1*bell((v-1)/.07)-.18*bell((v-.04)/.26)
        l-=.397*exp(-np.maximum(d,.0)*14)
        l+=.108*bell((plank-.076)/.052)-.242*bell((plank-.992)/.045)-.161*bell(plank/.029)
        c=c*ch(l)+[6,4,8]
        c=stamp(c,(x+.232)/.464,(y-.297)/.464,1,max(1,u.shape[1]//103),.79,[1,1.08,1.36])
        c=knob(c,x-.328,(y-.84)*.991,.083,[171,83,21])
        c=knob(c,x-.322,y-.825,.065)
        return c
def tiles(k,u,v):
    if k=='fascia':
        pat=oak(u,v*.39+.26)
        c=mix([225,144,61],pat,.58)
        z=ramp(v,0,.39,.081,.58,.177,.85,.228,1.05,.257,.97,.48,1.04,.78,1.14,.81,1.23,.88,.91,.963,.63,1,.56)
        z-=.18*exp(-u*42)+.32*sat((u-.971)*33)
        c=c*ch(z)+ch(brush(v,u)*6)
        # raised cream and celadon surf line
        axis=.5+.106*sin(u*33-.69)+.027*sin(66*u-.14)
        f=(v-axis)/(.148*sat((.946-u)*16)+.001)
        d=abs(f)
        c=mix(c,[116,55,19],.7*bell((f-.62)*.75)*sat((.95-u)*70))
        crest=mix([255,245,173],[139,189,143],ramp(f,-1,0,.22,.13,.69,.48,1,.9))+ch(brush(u,v)*5)
        c=mix(c,crest,(1-sat((d-.83)*4))*sat((.946-u)*260))
        return c
    if k=='soffit':
        return oak(u,v)*ch(.37+.23*abs(2*v-1)**4)+[9,3,5]
    if k=='ridge':
        c=blue(v,u)*[.92,.72,.80]
        l=ramp(v,0,.48,.13,.8,.24,1.06,.29,1.15,.302,1.32,.36,1.25,.52,1.29,.58,1.4,.63,1.26,.732,1.03,.85,.83,1,.47)
        l+=.10*bell((v-.313-.022*cos(u*10))/.025)+.07*bell((v-.79-.017*sin(u*12))/.015)
        l+=.17*bell((abs(u-.5)-.481)/.014)
        return c*ch(l)+[5,6,17]+ch(brush(v,u)*5)
    if k=='end':
        x=(u-.5)*1.16;y=v-.528
        r=sqrt(x*x+y*y)
        t=np.arctan2(y,x)
        curl=(r*12-t+.64*sin(t))
        q=cos(curl)
        a=.77+.24*q-.30*y+.27*bell((r-.485)/.034)-.36*sat((r-.513)*17)
        return (blue(.74*v,.8*u)*[.86,.75,.87]+[4,6,18])*ch(a)+ch(4*cos(4*curl))
    if k=='roofside':
        l=ramp(v,0,.99,.134,1.03,.24,.86,.33,.78,.65,.72,.74,.78,.795,.85,.845,.71,1,.48)
        c=blue(.5*u+.01*sin(28*u),.35+.3*v)*[.82,.85,.9]+[4,2,9]
        return c*ch(l)+ch(3*brush(v,u))
    # Colour of each tile is biased independently along the azure/turquoise scale.
    a=u*7;b=v*5
    i=np.floor(a);j=np.floor(b);x=a-i;y=b-j
    seed=i*1.71+j*2.23
    q=sin(seed*52.23+3.43)
    p=cos(seed*6.17+.87)
    r=abs(x-.5)*2
    # tuck at the corners with a dark crescent just beneath it
    w=x+.023*(.5-y)+.015*sin(4.4*y+q*7)+.019*sin(seed+4*y)
    f=np.minimum(w,1-w)
    lip=.015+.109*r**4
    d=(.88-y)-lip
    axis=abs(f)
    tex=.035+.14*i+.11*(w+.24*(w-.5)*cos(4*y+seed))
    raw=blue(tex,.14+.66*y+.03*j)
    body=([.84,1,1.03]+ch(np.choose(j.astype('i'),[.49,.02,.16,.64,.09])+.073*q+.079*p)*[.44,.22,.08])
    c=mix([52,143,186],raw,.46)*body
    c+=ch(np.choose(j.astype('i'),[.52,.04,.20,.82,.03]))*[14,24,-9]
    c+=ch(9*brush(tex*1.6+.012*sin(w*8)*sin(4*y+q),y)+6*sin(3*w+q*2)+4*p)
    shade=.89+.143*sin(2.62*y)+.065*sin(seed*2.78)
    shade-=.37*exp(-5.7*y)+.095*exp(-18*y)
    shade-=.105*r**3
    shade+=.074*bell((y-.63+.15*r**2)/.17)
    c=c*ch(shade)+[2,5,8]
    # inset brush ridges that turn the corner of the shingle
    ink=np.minimum(f,d*.73)
    c+=ch(17*bell((ink-.092)/.022)*(.64+.31*sin(w*23+y*34+p*6)))
    c+=ch(32*bell((d-.053)/.023)*(.6+.4*cos(w*17-q)))
    c+=ch(20*bell((f-.049)/.029))
    c+=ch(29*bell((d-.028)/.019)*bell((x-.32-.104*p)/.138))
    c+=ch(7*bell((d-.195)/.08))
    # roll and underside
    side=mix([19,70,111],[38,122,160],.32+.6*(j%3==0)+q*.095)+ch(brush(v,u)*3.6)
    side=side*ch(.97-.24*r**3+.21*bell((d+.025)/.037)-.26*sat((-d-.114)*13))
    c=mix(side,c,sat((d+.021)*29))
    c+=ch(39*bell(d/.017))
    c+=ch(25*bell((d-.037)/.027)*bell((x-.68-.171*p)/.104))
    c+=ch(17*bell((f-.082)/.028)*bell((y-.56-.18*q)/.2))
    c+=ch(13*brush(tex*1.2+.017*cos(2.44*y+seed),y)*bell((d-.27)/.287))
    c=mix(c,[7,47,78],.26*(j==0)*exp(-7*y))
    c=mix(c,[21,61,96],.54*exp(-27*axis)+.35*exp(-88*axis))
    c=mix(c,[18,52,86],.61*sat(-d*6)*r**6)
    c=mix(c,[18,51,87],.29*sat((y-.967)*33))
    return c
def generate(test=False):
    global sw,mo
    sw=source('swatches');mo=source('motifs')
    screen=np.zeros((1024,1024,4),'f');screen[:,:,3]=1
    n=1 if test else 3
    for k,(x,y,w,h) in charts.items():
        yy,xx=np.indices((h*n,w*n),dtype='f')
        u=(xx+.5)/(n*w);v=(yy+.5)/(n*h)
        a=tex(k,u,v)
        b=a.reshape(h,n,w,n,3).mean(axis=(1,3))
        screen[y-5:y+h+5,x-5:x+w+5,:3]=np.pad(np.clip(b/255,0,1),((5,5),(5,5),(0,0)),mode='edge')
    paint=bpy.data.images.new('Sunlit',width=1024,height=1024,alpha=False)
    paint.pixels.foreach_set(screen[::-1].ravel())
    paint.file_format='JPEG'
    paint.filepath_raw=os.path.abspath('tmp/sunlit.jpg')
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=100
    paint.save_render(paint.filepath_raw,scene=sc)
    sc.render.image_settings.file_format='PNG'
    return bpy.data.images.load(paint.filepath_raw,check_existing=False)
