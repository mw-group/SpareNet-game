"""Surface painting. Dimensions are in mm, except u and v (chart coordinates).
All shading is in the atlas, including cavity, bounce light and embroidered edges.
"""
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,absolute as abs,minimum as mn,maximum as mx
def sat(x):return np.clip(x,0,1)
def smooth(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def g(x,w=1):return exp(-((x/w)**2))
def oval(x,z,r,h):
    return sqrt((x/r)**2+(z/h)**2)
def dot(x,z,r,h=None,b=1):
    h=h or r
    return smooth(1+b/r,1-b/r,oval(x,z,r,h))
def step(x,b=1):return smooth(-b,b,x)
def mix(x,y,t):
    t=np.asarray(t)
    if t.ndim:t=t[:,None]
    return (1-t)*np.asarray(x)+t*np.asarray(y)
def mul(x,t):return np.asarray(x)*np.asarray(t)[:,None]
def add(c,light,t):return c+mul(light,t)
def ramp(a,b,x):return mix(a,b,sat(x))
def illuminate(c,light):
    return mul(c,light)
def color(tag,p,n,uv,oc):
    x,y,z=p.T;u,v=uv.T
    nx,ny,nz=n.T
    A=abs(x);D=np.sign(x)
    # warm top light, lavender shadow, honey reflected from floor
    shade=.83+.16*nz-.075*nx-.08*ny+.067*abs(nx)**4
    brush=sin(x*.78+z*.2+sin(y))*.8+sin(y*1.24-z*.84)+.43*sin(x*2.7-y*1.9+z)
    c=mul([255,202,139],.95+.14*nz-.055*nx-.063*ny+.045*abs(nx))
    c=add(c,[7,-36,-27],sat(.21-nz))
    c=add(c,[5,-23,-15],oc)
    ambient=.43
    if tag=='face' or tag=='nose':
        # fade redness through the forehead, rose across the apple of the cheek
        gate=step(-y-85,20)
        c=add(c,[4,4,3],g(z-1103,112)*gate)
        c=add(c,[0,-53,-23],g(z-1095,36)*gate*g(A-117,86))
        c=add(c,[10,-42,-19],g(z-1086,32)*gate*g(A-133,38))
        c=add(c,[12,-40,-24],g(z-1101,20)*gate*g(x,29))
        c=add(c,[-2,-22,-12],g(z-1079,6)*gate*g(x-2,15))
        c=add(c,[36,48,33],g(z-1108,9)*gate*g(x+5,9))
        if tag=='nose':
            c=mix(c,[255,246,189],dot(x+5,z-1108,3.4,2.6)*step(-y-212))
        else:
            c=add(c,[1,-11,-3],g(z-1005,33))
            c=mix(c,mul([255,187,127],.89+.11*shade+.06*g(x,46)-.106*g(z-966,17)),smooth(989,969,z))
            c=mix(c,[255,251,207],gate*(.87*dot(A-126,z-1090,6.8,4.6)+.63*dot(A-138,z-1092,2.4,2)))
            for i in range(3):c=add(c,[1,-22,-14],gate*g(A-112-i*8-(z-1079)*.39,1.45)*g(z-1078,6))
            # eyes: cocoa lash, lifted outer tip, peach bounce on lower lid
            a=A-76-(z-1134)*.071; b=z-1134+.008*x
            r=((abs(a)/26)**2.2+(abs(b)/44.5)**2.2)**(1/2.2)
            c=add(c,[-48,-86,-42],gate*g(r,1.28)*.88)
            c=add(c,[0,-36,-24],gate*g(r-1.04,.113)*.78)
            c=add(c,[39,38,28],gate*g(r-1.104,.09)*step(-b-25,7))
            inner=ramp([27,14,27],[106,46,26],-b/38+.15)
            inner=add(inner,[108,64,12],g(r-.79,.166)*step(-b-14,16))
            inner=add(inner,[42,18,18],g(a+4,19)*g(b-23,14))
            inner=mix(inner,[28,13,28],dot(a,b-2,18,28,.75)*.88)
            inner=mix(inner,[41,16,22],smooth(.80,.99,r))
            inner=add(inner,[67,41,14],dot(a-10,b+25,4,6)*.8+dot(a+9,b+27,3,4)*.65)
            inner=add(inner,[56,58,73],g(a+D*7,14)*g(b-17,18))
            inner=mix(inner,[255,253,229],dot(a+D*6.5,b-16,7.4,9.6))
            inner=mix(inner,[255,234,187],dot(a-D*7.5,b-6,2.8,3.5)*.72)
            c=mix(c,inner,gate*smooth(1.027,.979,r))
            # tapered winged upper eyelid
            t=(A-54)/77
            h=1164+8*sin(2*pi*(t-.05))+15*t**5
            wing=step(z-h+6*sin(pi*sat(t))**.6,1)*step(h+9*sin(pi*sat(t))**.6-z,1)*step(1-t,.015)*step(t,.02)
            c=mix(c,[48,19,24],gate*mx(wing,smooth(1.04,.99,r)*step(b-29,5)))
            # different lift on each brow
            t=(A-29)/87
            h=1188+23*smooth(.05,.82,t)-8*sat((t-.78)/.22)**2+4*D
            w=9.6*sat(1-t)**.55*smooth(-.016,.09,t)**.42
            f=abs(z-h)-w
            c=add(c,[-36,-66,-36],g(z-h+4,10)*step(t,.03)*step(1-t,.06)*gate)
            brow=add([54,24,25],[46,20,10],g(z-h-2,3))
            c=mix(c,brow,step(-f,1.12)*step(t,.02)*step(1-t,.035)*gate)
            # smile, gently upturned on her left
            t=(x-6)/44
            mid=1058+6*t+14*t*t
            bottom=mid-36*sat(1-t*t)**.95
            mask=step(mid-z,1.2)*step(z-bottom,1.2)*step(1-abs(t),.03)
            c=add(c,[0,-49,-25],g(z-mid+5,10)*g(t,.98)*gate)
            c=add(c,[16,30,17],g(z-bottom+5,4)*g(t,.73)*gate)
            mouth=ramp([64,19,27],[145,38,44],(mid-z)/30)
            tongue=ramp([221,68,55],[255,137,99],(1038-z)/16)
            mouth=mix(mouth,tongue,dot(x-14,z-1023-5*t,34,16,1.4))
            tooth=step(mid-z,1)*step(z-mid+8-3*t*t,1.5)*smooth(.60,.49,abs(t+.08))
            mouth=mix(mouth,[255,235,189],tooth)
            mouth=mix(mouth,[87,22,29],step(bottom+2-z,1.2))
            c=mix(c,mouth,gate*mask)
            c=mix(c,[92,24,24],gate*(dot(x-49,z-1077,3,3.8)+dot(x+37,z-1066,2.1,2.5))*.89)
    elif tag=='ear':
        c=add(c,[3,-34,-21],(.65+g(z-1086,37)*.34)*smooth(0,.41,v))
        c=mix(c,[177,67,39],smooth(.53,.99,v)*.85)
        c=add(c,[12,20,15],g(v-.52,.12))
    elif tag in ('hair','tail','lock'):
        # brushed ribbons. Flow and sheen painted across each broad lock
        a=(u-.5)*2*pi
        if tag=='hair':
            t=a+.115*sin(a*3+v*5)+.20*sin(a*2+1+v*4)+.14*sin(a+2*v)
            t=t*8/(2*pi)
            # swept forelock cuts across the front
            bang=smooth(1.51,1.04,abs(a+.16))*smooth(.65,.28,v)
            t=mix1(t, (a-.38+.92*v+.18*sin(v*8+a*1.8))*1.62,bang)
            shine=.35+.059*sin(a*3+.7)-.13*cos(a-.4)+.012*sin(a*8)
            band=v-shine
            weight=.78+.3*smooth(.04,.32,v)-.16*smooth(.71,1,v)
            weight+=.13*g(v-.14,.06)*g(a+.5,1.3)
            groove=g(v-.058,.028)+g(v-.966,.06)*.48
            # soft shadow at the part
            groove+=g(a-.388+.39*v,.045+.11*v)*g(v,.52)*.86
        if tag=='tail':
            t=(a+.35*sin(v*7-.9)+.15*sin(2*a+v*4))*5/(2*pi)
            band=v-.331-.07*cos(a+.3)-.021*sin(a*3+1)
            weight=.91+.15*cos(v*5-1.5)+.08*sin(v*12)
            groove=.82*g(v-.102,.077)
        if tag=='lock':
            t=a*3/(2*pi)+.12*sin(v*6)
            band=v-.40-.093*sin(a-.8)
            weight=.89+.09*sin(v*8-2)
            groove=.54*g(v-.07,.115)
        b=t+.032*sin(t*5+v*5.2)
        r=abs((b+.5)%1-.5)
        sh=(.12*cos(b*6.28)+.06*sin(b*13+.3)+.03*sin(b*23.7)-.25*g(r-.492,.091))
        fibers=(sin(b*38+1.3*sin(t*4+v*7))+sin(b*73+sin(v*12+t*4))*.66+sin(b*112+v*9)*.54+sin(b*168+v*12)*.33)
        st=g(band,.137)*(.88+.19*cos(t*13))+g(band,.045)*(.58+.2*sin(t*18))
        st+=g(band-.31,.055)*.17
        sheen=g(band+.005*sin(t*65),.025)*sat(.36+.48*cos(t*16+.1)+.17*fibers)
        c=mul([105,51,38],(.94+.24*nz-.115*nx-.063*ny)*weight+sh+.031*fibers-.34*groove)
        c=add(c,[65,40,20],(.66-.24*nx+.1*nz)*(st*(.68+.097*fibers+sh)+sheen*.64))
        c=add(c,[-11,-6,1],1+sat(-nz)*.26)
        c=add(c,[18,6,3],g(r-.344,.055)*.76)
        c=mx(c,[39,18,24])
        if tag=='hair':
            # Small lock turning across the main sweep, from temple to part.
            swept=smooth(-1.78,-1.12,a)*smooth(.42,.16,a)
            strand=v-.067-.183*(a+.47)**2+.019*sin(4*a-.3)
            c=add(c,[-25,-14,-9],g(strand-.09,.023)*swept)
            c=add(c,[24,14,8],g(strand-.034,.036)*swept)
            c=add(c,[34,20,11],g(strand-.053,.008)*swept*g(a+.72,.47))
            c=add(c,[9,4,1],sin(strand*305+sin(a*7))*swept*g(strand,.094))
        if tag=='tail':
            q=v/.089
            c=mix(c,gold(.89+.15*nz+.19*sin(q*pi)+.23*g(q-.42,.23)+.05*sin(a*6),q),step(.09-v,.003))
    else:
        c,ambient=cloth(tag,x,y,z,A,nx,ny,nz,shade,u,v,c,oc)
    c=add(c,[1,.82,.65],brush*.60)
    return np.clip(mul(c,1-ambient*oc),0,255)
def mix1(x,y,t):return x*(1-t)+y*t
def gold(t,q):
    c=ramp([143,62,20],[255,182,43],(t-.43)/.54)
    c=add(c,[58,88,124],sat((t-.96)/.39))
    c=add(c,[18,30,29],g(q-.78,.06))
    c=add(c,[-24,-26,-13],g(q-.03,.054)+.68*g(q-.972,.042))
    return c
def wave(u,d,count,rows=2):
    # nested seigaiha scallops
    q=0.
    for i in range(rows-1,-1,-1):
        a=abs((u*count+.5*(i+1))%1-.5)
        b=d+.19-i*.32
        r=sqrt(a*a+b*b)
        mask=step(.529-r,.016)*step(b,.015)
        q=mix1(q,.88*g(r-.478,.037)+.84*g(r-.32,.037)+.76*g(r-.157,.035),mask)
    return q
def fan(x,z):
    # three elongated ginkgo lobes with a shared root
    h=z-671
    mask=0
    for k in (-1,0,1):
        ang=k*.484;radius=28-4*abs(k);length=155-27*abs(k)
        q=x*cos(ang)-h*sin(ang)
        l=x*sin(ang)+h*cos(ang)
        shaft=mn(radius*l/length-abs(q),length-l)
        mask=mx(mask,step(mx(shaft,radius-sqrt(q*q+(l-length)**2)),1.7))
    return mask
def tab(c,sh,q):
    edge=abs(q)
    r=mul([252,237,202],sh+.042*g(edge-12,6)-.057*g(edge-18,2)-.18*g(edge-21,3))
    r=mix(r,mul([11,63,46],sh),step(edge-22,1))
    c=mul(c,1-.45*g(q-28,9)-.39*g(q+28,7))
    return mix(c,r,step(29-edge,1.2))
def cloth(tag,x,y,z,A,nx,ny,nz,shade,u,v,c,oc):
    if tag=='thumb':
        return add(c,[6,-20,-16],g(v-.77,.33)*.5),.53
    if tag=='hand':
        # Four pads. Lines curl over the knuckles and trail off on the back of the fist.
        a=(u*16+4)*pi/8
        for i in range(3):
            q=y-(-25+i*25)-4*cos(a-.2)+3*sin(a*2)
            val=smooth(1.45,2.6,a)*smooth(5.02,4.29,a)*step(v-.14,.08)*step(.85-v,.05)
            c=add(c,[-53,-83,-47],(g(q,1.62)+g(q,4.4)*.39)*val)
            c=add(c,[22,14,10],(g(q-6,3)+g(q+5,3))*val)
        t=step(311-A,6)
        r=oval(y+43+(z-438)*.23,z-453,30,32)
        c=add(c,[-48,-80,-46],g(r-1,.16)*t*step(468-z,10)*step(y+49,12))
        c=add(c,[21,20,17],g(r-.73,.22)*t)
        c=add(c,[-45,-79,-45],g(z-449-.19*y,2.4)*step(y+12,8)*step(285-A,5)*step(43-y,6))
        c=add(c,[0,-14,-11],g(z-404,29))
        c=add(c,[-39,-65,-38],g((z-440)-(A-328)*.72,2.75)*g(A-317,17)*step(-y-44,5)*step(x))
        c=add(c,[-18,-36,-23],g(z-443,5)*g(A-324,14)*step(y-38,6)*step(x))
        return c,.60
    if tag=='sole':
        return add([121,62,35],[25,16,5],sin(30*u+v*5)),.25
    if tag=='foot':
        # geta with rounded wood rim and woven ochre strap
        s=(A-120+.06*y)
        for k in (-22,1,20,37):
            q=s-k+.12*(z-63)
            val=smooth(-110,-132,y)*step(71-z-.09*(y+140),4)
            c=add(c,[-88,-106,-63],g(q,1.9)*val)
            c=add(c,[18,25,9],g(q-5,3)*val)
        c=add(c,[-16,-28,-11],g(z-46,4)*step(-y-59,8))
        q=(y+116-.96*abs(s+16))
        mask=step(-10-y,15)*step(z-54,7)*step(.58-v,.08)
        c=add(c,[-51,-58,-37],g(q+8,9)*mask)
        strap=gold(.95+.21*g(q,7)+nz*.06+.05*cos(s*.4),sat(.5+q/23))
        c=mix(c,strap,step(15-abs(q),1.55)*mask)
        grain=z+1.4*sin(y*.087+x*.06)+.9*cos(x*.274+y*.051)
        wood=mul([201,125,65],shade+.09*sin(grain*1.23)+.075*sin(grain*.68)+.044*sin(grain*2.4))
        wood=add(wood,[65,69,49],g(z-38,5)+.69*g(z-42,3))
        wood=add(wood,[-57,-29,-18],g(z-34,1.45)+g(z-16,3))
        return mix(c,wood,step(v-.57,.006)),.36
    if tag=='wrist':return c,.44
    indigo=[21,135,90] if tag!='leg' else [16,107,75]
    # hand-painted folds and contact shadows
    light=shade.copy()
    if tag=='coat':
        a=np.arctan2(x,-y)
        light+=.092*cos(10*a+.9*v)*g(z-435,72)
        light-=.20*g(z-513,18)+.19*g(z-580,17)
        light+=.035*sin(12*a-z*.022)*g(z-620,160)
        for k,r in enumerate((1,-1,1)):
            line=604+31*k+.23*r*(A-91)+15*sin(3*a+1.2*k)+4*cos(.038*x+k)
            t=g(A-125,76)*(.98-.21*k)
            light+=(.161*g(z-line,10)-.147*g(z-line+12,8))*t
        q=z-748-.47*(A-130)
        light-=.12*g(q,24)*g(A-150,47)
        light+=.069*g(q+33,17)*g(A-123,54)
        light+=.10*g(z-813,64)*g(A-80,70)
        light-=.13*g(z-932,37)*g(x,116)
        light+=.05*g(z-477,26)*g(x,54)
        c=mul(indigo,light)
        # deep teal in the shadows, spring green glazes in the light
        c=add(c,[26,14,6],sat((light-.84)/.24))
        c=add(c,[4,0,9],sat((.86-light)*2.1))
        d=(v-.043)*615
        c=add(c,[116,90,28],wave(u,d/88,14,2)*.43*light)
        c=mix(c,gold(light+.05,(d+11)/11),step(d+11,1)*step(-d+1,1))
        c=mul(c,1-.22*step(.023-v,.006))
        # overlapped hem
        seam=x+105-.214*(z-377)
        c=mul(c,1+(.095*g(seam-6,4)-.36*g(seam,3))*step(530-z,3)*step(-y,10))
        # White fan on the back
        shadow=fan(x-1,z+3)*step(y,10)
        c=mul(c,1-.49*shadow)
        c=mix(c,mul([255,241,207],light*.83+.28),fan(x,z)*step(y,10))
        # Cream bands and selvages. Change over to a curved collar around the nape.
        qt=.491*(z-744)
        left=(-x-qt)*.912
        right=(x-qt)*.912
        sh=.84+shade*.175+.022*sin(a*11)
        # The nape and upper V share a continuous distance field.
        upper=mix1((A-qt)*.912,(930-z)*1.33+.085*A,smooth(-87,-14,y))
        wrap=tab(c,sh-.04,left)
        wrap=mix(c,wrap,step(z-740,4)*step(2-x,3))
        wrap=tab(wrap,sh,right)
        low=mix(c,wrap,step(z-565,15)*step(-y-79,7))
        c=mix(low,tab(c,sh,upper),step(z-839,8))
        skin=mul([255,187,127],.89+.11*shade+.06*g(x,46)-.106*g(z-966,17))
        neck=step(-upper-28,1)*step(z-765,13)
        c=mix(c,skin,neck)
        # yellow obi
        k=(v-.245)/.096
        band=gold(.9+.117*cos(2*a)+.069*sin(6*a+6*k)+.045*cos(a*11-k*5)+.118*g(k-.56,.34)+.068*nz,k)
        thread=k-.49-.26*sin(4*a+1.4)-.11*sin(8*a-1)
        band=add(band,[19,26,13],g(thread,.129))
        band=add(band,[-13,-18,-8],g(thread+.159,.087))
        c=mix(c,band,step(k,.024)*step(1-k,.024))
        return c,.50
    if tag=='arm':
        a=u*2*pi
        light+=.081*sin(5*a-2*v)+.054*sin(3*a+6*v)
        light-=.2*g(v-.134-.039*cos(2*a+1),.049)*g(u-.21,.142)
        light-=.13*g(u-.22-.059*sin(v*9),.02)*g(v-.33,.14)
        light+=.106*g(u-.27-.047*sin(v*9),.022)*g(v-.33,.14)
        light-=.16*g(u-.08,.041)*g(v-.346,.124)
        light+=.082*g(v-.234,.066)*g(u-.45,.129)
        c=mul(indigo,light)
        c=add(c,[21,12,7],sat((light-.84)/.25))
        d=(.493-v)*498
        c=add(c,[128,95,32],.55*wave(u,d/91,8,3)*light)
        c=mul(c,1-.28*g(d-1,3))
        c=mix(c,gold(light+.08,1+d/16),step(d+16,1)*step(-d,1))
        c=mix(c,mul([9,55,49],.7+.2*shade),step(v-.534,.004))
        # shadow cast onto arms by sleeves
        skin=mul([255,199,135],.97+.103*nz-.05*nx-.055*ny+.046*abs(nx))
        skin=add(skin,[-33,-63,-38],g(v-.675,.076))
        skin=add(skin,[2,-16,-9],g(z-542,29))
        return mix(c,skin,step(v-.656,.009)),.52
    if tag=='leg':
        a=u*2*pi
        light+=.075*sin(a*5+1.6*v)+.057*cos(a*7-4*v)
        light-=.23*g(v-.096,.095)+.15*g(v-.12-.08*cos(a),.07)
        light+=.081*g(v-.28,.098)
        light-=.13*g(v-.552,.024)+.11*g(v-.619,.029)
        c=mul(indigo,light)
        d=(.536-v)*303
        c=add(c,[108,83,33],.5*wave(u,d/78,8,2)*light)
        c=mix(c,gold(light+.226,1+d/19),step(d+19,1)*step(-d,1))
        skin=add(c*0+[255,198,137],[-32,-54,-39],g(v-.76,.078))
        skin=mul(skin,.978-.044*nx-.069*ny+.105*nz)
        return mix(c,skin,step(v-.747,.005)),.55
    raise ValueError(tag)
