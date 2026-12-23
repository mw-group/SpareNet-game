"""Analytic colour bake. All painting in sRGB, in atlas pixel coordinates."""
from forms import *
def sat(t):
    return np.clip(t,0.,1.)
def lerp(a,b,t):
    f=sat(t)[...,None]
    return (1-f)*np.asarray(a)+f*np.asarray(b)
def col(c):
    return np.array(c,float)
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)
def gauss(x):
    return np.exp(-x*x)
def ramp(t,colors):
    p=sat(t)*(len(colors)-1)
    i=np.minimum(p.astype(int),len(colors)-2)
    return lerp(col(colors)[i],col(colors)[i+1],p-i)
def noise(x,y,k=0):
    i=np.floor(x);j=np.floor(y)
    u=smooth(x-i);v=smooth(y-j)
    def h(a,b):
        r=np.sin(a*35.123+b*53.434+27.831*k)*43275.017
        return (r-np.floor(r))*2-1
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
def grid(w,h,q):
    y,x=np.mgrid[0:h*q,0:w*q]+.5
    return x/q,y/q
def reduce(c,q):
    h,w,_=c.shape
    return c.reshape(h//q,q,w//q,q,3).mean((1,3))
def add(c,x,v=(1,1,1)):
    return c+x[...,None]*col(v)
def grain(x,y):
    return noise(x*.51,y*.46)*3.7+noise(.138*x,.11*y,3)*4.+noise(x*1.19,y*1.14)*3.
def scratches(u,v):
    # A broken, directional brush. The tip splits on the tooth of the paper.
    a=noise(u*.156,v*.052,8)
    b=noise(u*.39,v*.069,7)
    c=noise(u*.846,v*.21,5)
    return a*6+b*7+c*5+smooth((b-.32)*7)*4+smooth((a-.38)*5)*6
plum=[[38,12,35],[60,20,51],[91,30,71],[130,45,88],[168,67,107],[201,101,132],[228,134,147],[255,186,137]]
def socket(u):
    # common colour on both sides of the UV split
    a=(u-1/6)*TAU-pi/2
    return ramp(.48+.291*np.sin(a-.38)-.09*np.sin(a*3+.3),[[64,20,57],[100,34,74],[149,53,89],[198,93,112],[245,150,122]])
def bark(x,y):
    pair=np.minimum(3,(x/128).astype(int))
    u=np.clip(x-128*pair-5,0,118)/59.
    k=pair*2+np.minimum(1,np.floor(u).astype(int))
    t=u-(k%2)
    a=abs(u-1)
    z=np.interp(y,V,Z)
    h=np.interp(y,V,R)
    s=np.interp(y,V,S)
    gap=np.interp(y,V,G)
    theta=(k+.5)*pi/4+s+(1-2*(k%2))*gap*col(W)[pair]*.52
    # broaden the high planes and bend the flutes with the rising sap
    phase=2.7*k+z*4.86
    w=t+.082*np.sin(t*pi)*np.sin(phase)+.033*np.sin(t*pi)*np.sin(phase*1.76+.6)
    xx=59*(k+w)
    und=noise(xx/13.,y/31.,2)
    X=xx+.93*und+.43*noise(xx/5,y/13,2)+.19*noise(xx*1.1,y*.4)
    slope=np.interp(y,V,np.gradient(R,Z))
    lift=.23*np.cos(theta+.91)+.26*np.clip(-slope,-1,1)
    key=.5+.5*np.cos(theta+1.03+np.sin((t-.5)*pi)*1.21)
    crown=smooth((z-1.53)*1.17)
    toe=gauss((z-.105)/.128)
    edge=sat(np.sin(t*pi))**.53
    v=.012+.456*edge+.19*(key-.5)+lift*.39+.102*crown+.065*np.sin(phase+.7)
    v+=.12*gauss((w-.417)/.186)*(.47+.53*key)+.049*und
    v-=.157*gauss((z-.36)/.155)+.155*smooth((.106-z)*12)+.14*smooth((.235-a)*5)
    v+=.066*toe*edge
    # wide interleaved ribbons cut with fine paired light and dark strokes
    for j,pos in enumerate([.118,.246,.331,.578,.752,.878]):
        offset=(.044*np.sin((z*4.31+k*3.567+j*.986))+.019*np.sin(z*9.3+j*3.7+k))
        d=X-59*(k+pos+offset)
        weight=.35+.65*smooth(.45+.61*np.sin(j*14.23+z*(5.81+j*.34)+k*1.8)+.29*und)
        v+=weight*(.11*gauss((d-2.14)/2.54)-.143*gauss((d+.26)/1.16)-.056*gauss((d+1.43)/2.9)+.053*gauss((d-1.12)/.59))
    v+=.074*noise(.173*X,.038*y,3)
    v+=.095*gauss((w-.20)/.088)*key*sat(slope*-1.2+.41)
    # localized nicks and lenticels
    for j in range(3):
        dx=X-(k+.26+j*.24)*59
        dy=y-46-((k*37+j*73)%161)
        d=np.hypot(dx+.203*dy,.32*dy)
        v+=.135*gauss((d-2.53)/.7)-.213*gauss((d-1.44)/.86)+.078*gauss((dx+dy*.26)/.7)*gauss((dy-6)/4)
    # contact shadow and raised collar around the extruded thorns
    ty=col([(V[i]+V[i+1])*.5 for _,i,*_ in THORNS])[k]
    rr=np.hypot((t-.5)*3.68,(y-ty)/12)
    v-=.238*gauss((rr-.86)/.49)*sat(.61+(ty-y)/16)
    v+=.137*gauss((rr-1.27)/.31)*sat((y-ty)*.19)
    rgb=ramp(v,plum)
    rgb=add(rgb,1.35*scratches(X,y)+1.25*grain(x,y),[1,.73,.81])
    rgb=add(rgb,noise(X*.092,y*.048,4),[6,-2,-5])
    # light projected from within, concentrated on the bevel and scattered underneath
    glow=smooth((a-.39)*1.8)*sat(gap*2.35)*(.87+.16*np.sin(k*4))
    rgb=lerp(rgb,[255,86,66],glow*(.45+.15*und+.15*(1-edge)))
    rgb=add(rgb,glow*gauss((a-.855)/.069)*(.81+.32*und),[139,127,76])
    rgb=add(rgb,glow*gauss((a-.951)/.036),[36,19,5])
    rgb=add(rgb,glow*(.42+.31*und)*gauss((a-.777)/.21),[54,11,4])
    wash=gauss((w-.168)/.066)*sat((key-.57)*3.2)*(.35+.65*crown)*(.6+.48*und)
    rgb=add(rgb,wash,[79,46,9])
    # little groups of warm points, sunk into the bark
    for j in range(5):
        px=59*(.266+.53*np.mod(.478*k+1.543,.96))+2.86*np.sin(j*4.1)
        py=54+(k*53)%139+3.36*j
        d=np.hypot((t*59-px)*1.39,y-py)
        rgb=lerp(rgb,[255,195,106],gauss(d/(1.83 if j==1 else 1.25))*.97)
    # Ease the broad grain onto the thorns, matching the six edges to the collar.
    x1=(t-.5)*6
    y1=(y-ty)/col([(V[i+1]-V[i])*.5 for _,i,*_ in THORNS])[k]
    s1=np.maximum(abs(x1),abs(y1))
    f1=np.where(abs(x1)>abs(y1),np.where(x1>0,2.5+.5*y1,5.5-.5*y1),
                np.where(y1>0,4-x1,1+x1))/6
    rgb=lerp(rgb,socket(f1),smooth((1.62-s1)*1.87))
    # converge the many strands at the base of the crook
    return lerp(rgb,[133,53,94],smooth((y-213)/26)*.96)
def hook(x,y):
    u=(x-5)/118
    t=(y-5)/60
    theta=u*TAU+1.42+t*.75
    xp=x+2.36*np.sin(y*.125)
    v=.47+.132*np.cos(theta)-.19*np.sin(theta)-.105*np.cos(6.28*t)
    v+=.084*np.cos(.38*xp)+.048*np.sin(xp*.74)+.048*noise(xp/6,y/19,1)
    rgb=ramp(v,plum)
    rgb=add(rgb,scratches(xp,y)+grain(x,y),[1,.73,.81])
    return lerp([133,53,94],add(rgb,gauss((np.sin(theta)+.91)/.23)*gauss((t-.33)/.37),[72,40,4]),smooth(t*5.))
def claw(x,y):
    u=(x-5)/118
    t=(y-5)/63
    a=(u-1/6)*TAU-pi/2
    c=np.sin(a+.41)
    s=x+3*np.sin(t*5+a)+1.4*noise(x*.061,y*.031)
    v=.277+.517*t+.231*c+.04*np.sin(s*.32)+.065*noise(s*.16,y*.04)
    rgb=ramp(v,[[87,23,58],[142,47,77],[193,69,95],[232,108,113],[247,146,128],[255,203,151]])
    rgb=lerp(rgb,[86,27,63],smooth((.219-t)*4.82)*(.32-.23*c))
    rgb=add(rgb,.56*scratches(s,y)+grain(x,y),[1,.72,.68])
    rgb=lerp(socket(u),rgb,smooth(t*4.36))
    return add(rgb,gauss((c-.918)/.11)*gauss((t-.535)/.325),[49,58,40])
def seal(c,x,y,r,emblem=True):
    u=x/r;v=y/r
    a=np.arctan2(v,u)
    dist=np.hypot(u,v)
    d=dist+.028*np.sin(5*a)+.026*np.sin(7*a+.1)+.012*np.sin(13*a)
    l=(v-u)*.72
    rgb=ramp(.55+.22*l+.055*np.cos(a*6),[[88,15,34],[149,28,39],[200,44,42],[226,64,40],[247,108,58]])
    rgb=add(rgb,gauss((d-.91)/.1)*l,[51,85,64])
    rgb=add(rgb,gauss((d-.989)/.07),[-53,-37,-27])
    rgb=add(rgb,gauss((dist-.68)/.084),[-79,-37,-22])
    rgb=add(rgb,gauss((dist-.58)/.071)*(-l),[50,105,69])
    if emblem:
        t=np.maximum(abs(u)*.83+v*.47,.001)
        f=np.minimum(abs(v-abs(u)*.64+.09)+np.maximum(abs(u)-.36,0),abs(np.maximum(abs(u)-.372,abs(v)-.235)))
        rgb=add(rgb,gauss(f/.051),[-65,-38,-15])
        rgb=add(rgb,gauss((f-.084)/.04)*sat(-v+.54),[41,39,21])
    c=lerp(c,[92,20,27],.65*smooth((1.36-np.hypot(u-.057,v+.178))*3))
    return lerp(c,rgb,smooth((1.055-d)*r+.25))
def envelope(c,x,y,w,h,angle,shade=1,hero=False):
    y=y*1.12
    u=x*cos(angle)+y*sin(angle);v=y*cos(angle)-x*sin(angle)
    # Signed distance to a deckled rectangle
    a=abs(u)-w/2+1.6;b=abs(v)-h/2+1.6
    d=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-1.6
    c=lerp(c,[140,31,37],smooth((5.3-d)/6)*.65)
    paper=ramp(.55+v/h*.23-u/w*.13,[[223,102,66],[255,171,99],[255,224,159],[255,247,199]])
    f=v+h*.089-abs(u)*h/w*1.168
    g=v-h*.163+abs(u)*h/w*1.31
    paper=add(paper,gauss((g+.62)/1.04),[-51,-64,-39])
    paper=add(paper,gauss((g+1.85)/.696),[17,30,20])
    paper=add(paper,gauss((f+1.25)/2.45),[-43,-76,-60])
    flap=ramp(.71+.4*v/h-.25*u/w,[[239,137,71],[255,193,122],[255,224,164],[255,250,208]])
    paper=lerp(paper,flap,smooth(f+.42))
    paper=add(paper,gauss((f-1.)/.78),[22,24,32])
    paper=add(paper,gauss((d+1.)/.7)*(v/h-u/w+.375),[32,33,39])
    paper=add(paper,gauss(d/.62),[-21,-38,-28])
    paper=lerp([196,55,54],paper,shade)
    c=lerp(c,paper,smooth(.5-d))
    if hero:c=seal(c,u,(v+h*.054)*1.087,h*.232)
    return c
def mail(x,y):
    l=(x-5)/93.5
    side=np.clip(l,0,3.999).astype(int)
    dx=(l-side-.50)*93.5
    dy=y-69
    rgb=ramp(1-np.hypot(dx/60,dy/71),[[92,23,51],[173,39,46],[230,71,50],[255,131,60]])
    for a,b,w,h,t,f in [(-16,7,53,32,-.48,.65),(9,-24,49,37,.36,.62),(17,19,48,30,.39,.72),(-13,24,36,27,-.62,.86),(4,-7,55,34,.37,.74),(-23,-11,35,27,-.21,.66),(21,2,30,38,-.23,.72)]:
        rgb=envelope(rgb,dx-a,dy-b,w,h,t,f)
    for j,(w,h,t) in enumerate([(58,34,.215),(40,25,-.36),(46,27,-.31),(41,27,.4)]):
        rgb=np.where((side==j)[...,None],envelope(rgb,dx+[0,9,-4,-12][j],dy+[2,-3,4,6][j],w,h,t,[1,.74,.93,.73][j],j%2==0),rgb)
    d=np.hypot(dx/col([45,22,35,22])[side],dy/54)
    rgb=lerp(rgb,[117,22,51],smooth((d-.449)*1.43)*.87)
    rgb=add(rgb,gauss((d-.673)/.221),[17,-5,-4])
    return add(rgb,grain(x,y)+scratches(x-.38*y,y)*.34,[.78,1,.88])
def atlas(q=1):
    a=np.zeros((512,512,3))+[97,34,65]
    def slot(fn,left,bot,w,h):
        a[bot:bot+h,left:left+w]=reduce(fn(*grid(w,h,q)),q)
    slot(bark,0,0,512,248)
    slot(hook,384,248,128,70)
    slot(claw,384,318,128,74)
    slot(mail,0,248,384,144)
    slot(bird_art,0,392,214,78)
    slot(trim,0,470,214,42)
    slot(feathers,214,392,152,120)
    # Restore the edge of the dry strokes at the final texel density.
    s=(np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))*.25
    return a+np.clip(a-s,-24,24)*.64

def crease(c,u,v,x1,y1,x2,y2,depth=1,span=3.7):
    # directed fold with a soft occluded side and a thin rim on the light side
    dx=x2-x1;dy=y2-y1
    l=np.hypot(dx,dy)
    d=((v-y1)*dx-(u-x1)*dy)/l
    t=((v-y1)*dy+(u-x1)*dx)/l
    w=smooth((t+1)/2)*smooth((l+1-t)/2)*depth
    c=add(c,w*gauss((d+span*.63)/(span*1.19)),[-50,-63,-54])
    c=add(c,w*gauss((d+.31)/.63),[-32,-42,-27])
    c=add(c,w*gauss((d-1.7)/(span*.68)),[19,27,24])
    return add(c,w*gauss((d-.91)/.56),[14,29,29])
def paper(v):
    return ramp(v,[[139,72,40],[178,105,61],[217,150,90],[241,186,121],[255,215,156],[255,233,186],[255,247,217]])
def parchment(c,x,y):
    return add(c,grain(x,y)+.61*scratches(x*.84+y*.31,y),[.52,.9,1.05])
def bird_art(x,y):
    s=(x-6)/282-.36
    z=(y-11)/282-.07
    x=s*282;y=z*282
    def curve(i):return 282*np.interp(s,sections[:,0],sections[:,i])
    up=curve(2)-y;dn=y-curve(1)
    v=.39+.41*sat(dn/(dn+up))+.064*np.sin(s*16.3+.5)+.043*noise(x/13,y/11,1)
    v+=.092*gauss((up-1.23)/1.5)-.076*gauss((dn-.68)/2.1)
    v+=.125*smooth((s-.139)/.114)
    c=paper(v)
    # pleated tail, breast pocket and raised neck
    c=crease(c,x,y,-106,26,-32,-1,.82)
    c=crease(c,x,y,-106,35,-38,1,.74)
    c=crease(c,x,y,-39,1,-63,-5,.5,2)
    c=crease(c,x,y,-40,1,27,-2,.83)
    c=crease(c,x,y,-48,20,25,-2,.98)
    c=crease(c,x,y,25,-2,60,39,.92)
    c=crease(c,x,y,45,-13,24,-2,.5)
    c=crease(c,x,y,-14,-18,26,-1,.58)
    c=crease(c,x,y,45,26,69,38,.53,2)
    c=add(c,gauss((up-1)/.59)+.6*gauss((dn-1)/.71),[32,37,34])
    c=add(c,gauss((x-63)/6)*gauss((y-23)/4),[7,-34,-37])
    # little liquid dot of ink
    u=x-69.73;v=y-29.35
    r=np.hypot(u,v)
    c=add(c,gauss((r-3.46)/1.7),[-32,-47,-41])
    c=add(c,gauss((r-3.86)/.65)*sat(-v*.58),[39,55,53])
    eye=ramp(.39-.16*v,[[39,19,30],[67,32,29],[120,63,41]])
    c=lerp(c,eye,smooth((3.52-r)*1.8))
    c=lerp(c,[255,253,228],smooth(1.54-np.hypot(u+.98,v-1.1)))
    c=lerp(c,[255,195,107],smooth(.94-np.hypot(u-1.5,v+1.34))*.72)
    # ochre folded beak
    lip=x-82.+.39*abs(y-26)
    c=add(c,gauss((lip+1.14)/1.37),[-66,-83,-54])
    dy=y-25.85+.032*(x-87)
    bill=ramp(.57+.096*dy,[[150,62,30],[207,99,22],[250,166,30],[255,209,78],[255,237,141]])
    bill=add(bill,gauss((dy+.36)/.53),[-65,-52,-22])
    bill=add(bill,gauss((dy-1.72)/.65),[28,22,7])
    c=lerp(c,bill,smooth(lip+.53))
    c=seal(c,x-25.36,y+.22,12.95)
    return parchment(c,x,y)
def stamp(c,x,y):
    a=.255
    u=x*cos(a)+y*sin(a);v=y*cos(a)-x*sin(a)
    ax=abs(u)-19;ay=abs(v)-14
    d=np.maximum(ax,ay)
    teeth=np.minimum(np.hypot(ax-.45,(v+2)%4-2),np.hypot(ay-.45,(u+2)%4-2))
    c=lerp(c,[148,80,50],smooth((-np.maximum(abs(u-1.3)-23,abs(v+2)-17))/4)*.68)
    edge=np.maximum(d,1.24-teeth)
    c=lerp(c,[255,243,202],smooth(.47-edge))
    c=add(c,gauss(edge/.61)*.91,[-23,-38,-31])
    f=np.maximum(abs(u)-15.8,abs(v)-10.97)
    ink=ramp(.56+.021*v+.09*noise(x/5,y/4),[[27,69,84],[38,103,122],[69,140,145],[112,175,164]])
    ink=add(ink,gauss((f+1.21)/.43),[102,77,39])
    # small gilt flying letter, like the courier's badge
    letter=np.maximum(abs(u)-6,abs(v)-4.34)
    wingmark=np.minimum(abs(v-.56*abs(u)+3.51),abs(v-.64*abs(u)+6.65))
    ink=lerp(ink,[255,207,105],smooth((1.66-wingmark)*1.5)*smooth(abs(u)-6.04)*smooth(12.62-abs(u)))
    ink=lerp(ink,[255,225,139],smooth(.48-letter))
    ink=lerp(ink,[155,82,39],smooth(.96-abs(v-.69*abs(u)+.46))*smooth(.49-letter))
    c=lerp(c,ink,smooth(.55-f))
    # postmark
    r=np.hypot(u+27.32,v-1.33)
    mark=gauss((r-11)/.61)+.56*gauss((r-9)/.65)
    for off in (-4,0,4):
        mark+=smooth((u+57)/4)*smooth((-u-38)/2)*gauss((v-off-1.6*np.cos((u+34)*.47)-1.4)/.79)
    return lerp(c,[68,65,68],mark*.63)
def feathers(x,y):
    u=x-7;v=y-64
    # warm and cool planes, three radiating accordion folds
    t=np.arctan2(v+17,u+9)
    light=.642+.113*np.cos(13*t-.4)+.09*u/138+.052*noise(u*.055,v*.081)
    c=paper(light)
    c=crease(c,u,v,-3,-17,41,-56,.69,4.41)
    c=crease(c,u,v,-3,-17,104,-16,1,5.83)
    c=crease(c,u,v,-3,-17,120,26,1.0,4.7)
    c=crease(c,u,v,-3,-17,74,48,.74,6.8)
    # scuffed gilt edges, reflected warm underfold
    d=np.full(x.shape,1.e4)
    for a,b in zip(wing_plan*300,np.roll(wing_plan*300,-1,axis=0)):
        dx,dy=b-a
        p=sat(((u-a[0])*dx+(v-a[1])*dy)/(dx*dx+dy*dy))
        d=np.minimum(d,np.hypot(u-a[0]-p*dx,v-a[1]-p*dy))
    c=add(c,gauss((d-1.61)/.91),[22,34,37])
    c=add(c,gauss((d-.04)/.8),[-22,-49,-45])
    c=add(c,gauss(u/14)*gauss((v+12)/26),[-40,-49,-46])
    c=stamp(c,u-92,v-.21)
    return parchment(c,x,y)
def trim(x,y):
    c=paper(.51+.23*gauss((y-33)/4)-.12*gauss((y-14)/6)+.045*noise(x/13,y/7))
    return parchment(c,x,y)
