"""Analytical gouache brushes, sampled on the surface in object and chart space.
Colors specified as display RGB, for the game's unlit pass."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt,arctan2 as arg
tau=2*pi
def clip(a):return np.clip(a,0,1)
def ramp(a,b,v):
    f=clip((v-a)/(b-a));return f*f*(3-2*f)
def blur(v,r):return exp(-(v/r)**2)
def col(v):return v[...,None]
def blend(a,b,f):return np.asarray(a)+(np.asarray(b)-np.asarray(a))*col(f)
def rgb(r,g,b):return np.stack(np.broadcast_arrays(r,g,b),axis=-1)
def unit(x):return x/np.maximum(.0001,np.linalg.norm(x,axis=-1,keepdims=True))
def field(x,y):
    return .35*sin(3.51*x-1.27*y)+.29*sin(2.12*y+3.1*x)+.27*cos(3.1*y-1.65*x)+.18*cos(5.11*x+1.7*y)
def strokes(x,y):
    return field(x,y)*.45+field(x*2.9,y*2.7)*.32+field(x*6.45,y*7.08)*.23
def noise(x,y,z):
    return strokes(x+z*.683,y-z*.794)
def shine(n):
    return clip(-.406*n[:,0]-.594*n[:,1]+.695*n[:,2])
def light(n):
    x,y,z=n.T
    return clip(.42+.57*(-.515*x-.38*y+.769*z))
def envelope(x,y):
    # xy centered, width and height = 1
    x=x+.004*field(x*15,y*14)
    paper=blend([211,149,84],[255,234,184],clip(.88+.21*y-.28*x))
    d=.5-np.maximum(abs(x),abs(y))
    paper+=col(blur(d-.024,.014))*[17,22,24]
    paper-=col(blur(d,.017))*[63,81,59]
    fold=y+.098-1.07*abs(x)
    back=y+.022+abs(x)*.905
    paper-=col((blur(back,.024)*.72+blur(back,.062)*.25)*ramp(0,-.04,fold))*[68,75,54]
    paper+=col(blur(back+.039,.025))*[13,16,17]
    paper-=col(blur(fold+.027,.048)*.48+blur(fold+.018,.018)*.76)*[80,89,66]
    paper+=col(blur(fold-.028,.019))*[25,27,24]
    X=x*1.5;Y=y+.081
    a=arg(Y,X)
    r=np.hypot(X,Y)*(1+.046*sin(5*a)+.024*cos(7*a+.6))
    paper-=col(blur(np.hypot(X-.016,Y+.045),.271))*[112,108,87]
    wax=blend([125,16,22],[225,54,30],clip(.53+Y*1.81-X*1.44+.36*blur(r-.183,.026)))
    wax+=col(blur(r-.178,.017)*clip(.65-X*2+Y*1.8))*[66,75,45]
    wax-=col(blur(r-.139,.013)+.55*blur(r-.213,.012))*[68,38,22]
    petal=np.minimum(abs(X),abs(Y))
    drop=abs(np.hypot(abs(X)-.044,abs(Y)-.042)-.039)
    wax+=col(blur(drop,.012))*[53,53,23]
    wax+=col(blur(X+.123,.029)*blur(Y-.131,.025))*[76,113,85]
    return blend(paper,wax,ramp(.226,.212,r))
def eye(u,v,sgn):
    X=u*2-1;Y=v*2-1
    r=np.hypot(X,Y)
    # pupils cant both inward a little, upper lid carries the shadow of the brow
    a=X+.134
    b=Y-.008
    rad=np.hypot(a,b)
    ang=arg(b,a)
    c=blend([229,91,12],[255,202,46],clip(.54-.79*Y+.28*blur(rad-.555,.198)-.22*r**3))
    c+=col(blur(rad-.543,.14)*(sin(ang*31+.54*sin(ang*19))*7+cos(ang*19)*6))*[.43,1,.48]
    c+=col(blur(rad-.51,.046))*[26,31,31]
    c+=col(blur(rad-.72,.129)*ramp(-.14,-.6,Y))*[25,36,41]
    c-=col(blur(r-.995,.146))*[92,104,46]
    c-=col(blur(rad-.41,.066))*[76,83,30]
    pup=blend([26,9,22],[100,37,16],clip(.2-b*1.93))
    pup+=col(blur(b-.16,.127))*[25,15,17]
    c=blend(c,pup,ramp(.448,.414,rad))
    lid=Y-(.252-.27*X+.082*cos(X*2.78))
    c*=1-col(ramp(-.39,.003,lid))*.44
    c=blend(c,[52,13,31],ramp(-.025,.044,lid))
    c=blend(c,blend([71,19,44],[165,55,57],clip(.84-.59*Y-.34*X)),ramp(.068,.086,lid))
    c+=col(blur(lid-.116,.034))*[56,25,10]
    c=blend(c,[34,9,28],ramp(.917,.986,r))
    for x,y,rr in [(-.165*sgn,.137,.116),(.20*sgn,-.17,.049)]:
        glint=np.hypot(a-x,b-y)
        c+=col(blur(glint,rr*1.4))*[35,35,29]
        c=blend(c,[255,255,226],ramp(rr+.016,rr-.015,glint))
    return c

def bark(t,y,k,lightness,occl,threads=1):
    # rounded strokes across the stem leave a narrow wine-dark cleft
    h=t%1
    plump=np.maximum(0,sin(pi*h))**.58
    line=blur(h-.045,.06)+blur(h-1.045,.06)
    stroke=blur(h-.326-.094*sin(y*12+t*3),.116)
    grain=strokes(t*12+sin(16*y),y*4)
    thin=sin(t*tau*6+.6*sin(47*y+t*7)+1.39*sin(9*t-17*y))
    hot=clip((.46+.54*lightness)*(.275+.76*plump)-.24*line-.41*occl+k)
    c=blend([42,11,38],[156,46,70],hot)
    c+=col((lightness**1.6)*plump*(.47+.63*stroke)*(1-occl))*[58,44,26]
    c+=col((.72*grain+.14*thin+.22*stroke-.12*line)*threads*plump)*[45,28,19]
    c+=col(blur(h-.204+.035*sin(31*y),.023)*blur(sin(t*13+y*21),.48)*lightness)*[38,24,12]
    c*=1-col(line)*[.28,.25,.12]
    return c

def woven(x,y,z,n,L,ao,dust):
    a=arg(x,-y)
    colr=strokes(a*4,z*8)
    flow=4.87*z+.41*cos(a*4+z*5)+.21*sin(a*7-z*4)
    h=flow+.172*sin(z*8+2*a)
    h+=.194*sin(6*x+z*4)+.022*colr
    c=bark(h,a,-.087,L,ao)
    # Interleaved diagonal runners laid over the softer core
    for sign,idx,w in [(1,.74,.149),(-1,.603,.104),(1,.996,.112)]:
        zline=idx-.17*cos(3*a+sign*2.9*z)+.198*sin(4*a*sign+2*idx)
        dist=(z-zline)/w
        amp=clip(.6+.4*cos(a*5+idx*7))*ramp(1.13,.9,abs(dist))
        patch=bark(.5+.47*dist,a,-.03,L,ao)
        c*=1-.32*col(blur(abs(dist)-1.03,.34))
        c=blend(c,patch,amp)
    # A short, drooping mouth. Keep the corners clear of the chest slate.
    b=abs(x)
    d=z-(.863-.065*(b/.17)**1.71+.005*sin(x*17))
    around=ramp(.255,.155,b)*ramp(-.595,-.72,y)
    c=accent(c,x,y,z,n,L,ao)
    c=blend(c,bark(.48+d*2.55,x,-.046,L,ao),around*blur(d,.168)*.68)
    w=np.hypot(d/.039,(x/.173)**3)
    c-=col(around*blur(d,.057))*[40,24,20]
    c+=col(around*blur(d+.056,.024))*[62,23,13]
    return blend(c,[29,6,24],ramp(1.25,.6,w)*around)

def petals(u,v,x,y,z,n,L,ao,dust):
    import rose
    c=woven(x,y,z,n,L,ao,dust)
    X=(u-.5)*2.1
    Y=(v-.498)*1.735
    a=arg(X,Y)
    r=np.hypot(X,Y)
    # A gradient toward the rolled lip, strokes swept along the petal.
    # Work outwards from the tucked, wine-dark heart.
    heart=clip(.49+.38*cos(a-4.35)-4.8*r)
    face=blend([141,28,59],[240,96,112],heart)
    lightness=clip(.692+.29*X-.147*Y+.12*(z-1.3)+.09*L+.025*sin(2*a+7*r))
    for i in reversed(range(len(rose.PETALS))):
        grad=rose.crest(a,i)
        w=rose.WIDTHS[i]
        h=r-grad
        t=h/w
        # Very slight warm/cool hue changes, broad shadow at the root.
        value=clip(lightness*1.05+.17-.59*t-.33*ramp(.69,.94,r)+.037*cos(a*3+1.2*i))
        grain=strokes(t*6.9+a*2.7+.71*sin(t*3+a*2),a*1.46)
        line=field(t*15+a*6.6+.94*sin(8*a+3*t),a*2.32+sin(4*t))
        value=clip(value+.066*grain+.038*line)
        f=blend([112,19,56],[212,63,89],ramp(0,.79,value))
        f+=col(ramp(.46,1,value))*[29,51,37]
        f+=col(blur(t-.172,.38)*(.49+.49*lightness))*[19,29,19]
        f+=col(blur(t-.008,.107)*(.66+.47*lightness))*[24,54,36]
        f+=col(blur(h-.009,.010)*(.7+.21*line))*[14,26,21]
        f-=col(blur(t-.98,.42))*[10,5,5]
        streak=blur(sin(31*t+14*a+1.46*cos(a*3+7*t)),.28)*blur(t-.31,.27)
        f+=col(.55*grain+.56*line+streak*.75)*[24,19,15]
        if i==0:
            # The envelope disappears beneath the overhanging first petal.
            dx=X-.212
            dy=.558-Y
            U=(dx*.978-dy*.208)/.365
            W=(dx*.208+dy*.978)/.245
            edge=edge_letter=.5-np.maximum(abs(U),abs(W))
            f-=col(blur(np.minimum(0,edge),.074))*[74,39,39]
            f=blend(f,envelope(U,W),ramp(-.017,.012,edge))
            f*=col(1-.46*blur(h-.051,.048))
            # The small turned-back lip casts a shadow over the folded paper.
            width=.071*blur(a-.171,1.09)*ramp(.82,.566,r)
            arc=h-width
            lip=blend([196,52,76],[255,161,145],clip(.64+.18*cos(a*4)-4*arc+.066*grain+.039*line))
            lip+=col(blur(arc+.011,.014)*lightness)*[50,46,26]
            lip+=col(blur(h-.01,.016))*[32,34,23]
            f=blend(f,lip,ramp(.008,-.007,arc)*ramp(.006,.03,width))
        if i==7:
            # The final rim curls under, tapering into deep rose.
            f=blend(face,f,ramp(.003,.047,r)*ramp(.001,.024,grad))
        # Cast shadow where one cup catches the next
        shade=(.41-.09*lightness)*blur(np.minimum(0,t),.246)
        face*=col(1-shade*(ramp(.0,.04,grad) if i==7 else 1))
        face=blend(face,f,ramp(-.006,.006,h))
    # Let the folded corner stay crisp even where the body darkens.
    foot=1.046+.086*abs(x)-.029*sin(8*x)+.46*ramp(.001,-.468,y)
    edge=z-foot
    # Warm light fades out before the upper eye socket.
    vine=ramp(.06,-.27,y)
    falloff=vine*ramp(.239,.018,edge)
    face=blend(face,face*[.54,.23,.46]+[4,0,11],falloff)
    face*=col(1-.23*blur(edge-.058,.052)*vine)
    blend_at=ramp(.017,.116,edge)*(1-vine)+ramp(.03,.128,edge)*vine
    corner=ramp(-.18,-.035,edge_letter)*ramp(.3,.45,Y)
    c=blend(c,face,np.maximum(corner,blend_at))
    # Short curved sepal nestling into the side of the bud.
    c=foliage(c,X+.648,.521-Y,.402,.089,1.881,ramp(.015,.091,edge))
    c=foliage(c,X+.65,.521-Y,.265,.065,1.356,ramp(.015,.091,edge))
    return c

def moss(c,x,y,z,L,q=0):
    X=x+.37*z;Y=y+.73*z
    spore=.61*strokes(X*28,Y*28)+.54*strokes((x-.4*z)*32,(y-.9*z)*32)
    patch=field(X*5.12+.8,Y*4.33)+.18*field(X*18,Y*19)+.168*spore+q+.31*field(x*9-z*6,y*8-.7*z)
    dots=.82*field(X*41,Y*41)+.55*field(x*41-z*29,y*40-z*31)
    shade=clip(.16+.49*L+.56*spore+.27*dots+.26*ramp(.62,.94,patch))
    green=blend([46,57,31],[157,169,41],shade)
    green+=col(clip(dots-.2)*L)*[96,75,23]
    green+=col(blur(patch-.53,.094))*[23,15,12]
    c*=1-.34*col(blur(patch-.468,.17))
    c=blend(c,green,ramp(.47,.62,patch))
    speck=ramp(.46,.64,dots+.27*spore)*ramp(.15,.44,patch)
    return blend(c,[204,205,91],speck*.77)

def slate(name,u,v,x,y,z,n,f,L,S,ao,dust):
    tag=name.split('_')[0]
    sn=unit(.78*n+.22*f)
    illum=light(sn)
    warm=shine(sn)
    scuff=noise(14*x,14*y,14*z)
    stroke=strokes((x*1.3+.3*z+y)*23,(z-y)*5)
    val=clip(.17+.78*illum-.44*ao+.054*scuff+.03*stroke)
    blue=blend([35,32,60],[123,151,192],val)
    blue+=col(warm**8)*[21,21,20]
    pale=blend([61,52,82],[177,193,210],val)
    pale+=col(warm**6)*[35,30,16]
    edge=blend([114,96,110],[255,230,182],clip(.163+.85*illum+.15*scuff+.083*stroke))
    if tag in ['jaw','talon','bib','underbib']:
        if tag=='underbib':return pale*.7
        if tag=='bib':
            t=v-.355
            rim=blur(t,.084)+.42*blur(t,.124)
            val2=ramp(.19,.33,v)
        else:
            a=u*tau
            inner=clip(-sin(a)*.77+cos(a)*(.69 if tag=='jaw' else .523)) # u=.75 on inside seam, opposite to bulk
            t=(abs(n[:,0])+.4*n[:,2])
            rim=clip(ramp(.5,.97,inner)+ramp(.61,.96,v)+.29*blur(t-.88,.1))
            if tag=='jaw':rim=clip(rim+.67*ramp(-.22,-.68,n[:,2])*ramp(.1,.35,v))
            val2=ramp(.016,.25,v)
        t=rim+.21*scuff+.27*stroke
        c=pale*col(.7+.3*val2)
        c=blend(c,edge,ramp(.48,.76,t)*.91)
        c+=col(blur(t-.72,.079)*val2)*[42,36,27]
        # chipped laminae with one light side
        fine=(z*4.3-abs(x)*2.44+y*2.24+.136*scuff+.041*stroke)%1
        c+=col((blur(fine-.236,.029)*.84-blur(fine-.29,.052))*(.37+.6*val2))*[46,40,34]
        return c+col(stroke)*[10,10,8]
    if tag=='stone':
        top=ramp(.727,.874,v+.041*scuff)
        base=ramp(.41,.02,v)
        face=blue*[.94,.888,.878]+col(stroke)*[12,13,10]
        face=blend(face,edge,top*.79)
        seam=(u*4+.082*field(x*12,z*14)+.058*scuff)%1
        face+=col(blur(seam-.52,.044)-blur(seam-.605,.059))*[38,32,31]
        return moss(face,x,y,z,illum,.74*base-.64*v)
    if tag in ['shingle','slope','crown']:
        a=arg(x/1.133,-y/.937)
        row=int(name[-1]) if tag!='crown' else 3
        if tag!='shingle':row-=1
        count=[14,12,9][row];shift=[-.48,.11,-.46][row]
        t=(a/tau*count-shift)%count
        k=np.floor(t)
        u1=t%1
        h=v if tag=='shingle' else v+1
        groove=np.minimum(u1,1-u1)
        fine=strokes(t*11,h*2)
        dif=light(f)
        face=blue+col(.44*sin(k*7.7+row*13)+.6*cos(k*9.154)+fine*.67)*[16,16,19]
        face*=col(.596+.456*ramp(.47,.956,h))
        face*=col(1-.55*ramp(1.33,1.989,h))
        face*=col(1-.42*ramp(.163,.014,groove))
        face=blend(face,[24,21,47],ramp(.032,.005,groove)*.88)
        face+=col(blur(u1-.058,.026)*ramp(1.8,1.2,h))*[30,32,37]
        # fractured warm leading edge of every slate
        w=h-1+.108*scuff+.042*fine
        trim=blur(w,.117)*ramp(.018,.11,groove)
        face=blend(face,edge,.98*trim)
        face+=col(blur(w-.024,.041)*ramp(.08,.21,groove))*[44,39,27]
        scratches=(t*5+.244*scuff+.07*fine)%1
        face+=col(blur(scratches-.5,.045)*ramp(.66,.93,h)*ramp(1.8,.99,h))*[52,47,36]
        q=-.14+.462*ramp(1.61,2.06,z)+.23*sin(a*3+2.22)-.16*ramp(.86,.16,h)
        return moss(face,x,y,z,illum,q)
    return blue

def shade(name,st,d,f):
    u,v=st.T;x,y,z=d[:,:3].T;n=unit(d[:,3:6]);ao=d[:,6]
    L=light(n);S=shine(n)
    tag=name.split('_')[0]
    dust=noise(57*x,66*y,70*z)
    if tag=='gaze':return eye(u,v,1 if name.endswith('R') else -1)
    if tag=='woven':c=woven(x,y,z,n,L,ao,dust)
    elif tag=='rose':c=petals(u,v,x,y,z,n,L,ao,dust)
    elif tag=='brow':
        t=v*2.54+.127*sin(u*7+.3)
        c=bark(t,u,.038,L,ao)
        c+=col(blur(v-.39,.235)*blur(u-.43,.37))*[33,17,10]
        c+=col(blur(v-.366-.053*sin(u*7),.018)*blur(u-.42,.228))*[58,34,11]
        c-=col(ramp(.23,.035,u))*[25,18,8]
    elif tag=='stalk':
        c=bark(v*.86+.02*sin(6*tau*u),u,-.087,L,ao)
        c+=col(blur(v-.752,.1))*[57,17,14]
        c=blend(c,[42,9,31],ramp(.83,1,v))
        c=blend(woven(x,y,z,n,L,ao,dust),c,ramp(.035,.416,v))
    elif tag in ['sleeve','twist']:
        arm=tag=='sleeve'
        k=(0 if arm else int(name[-1]))
        h=2*u+3.082*v+.19*sin(7*v+.44)+k*.39
        h+=.097*sin(13*v+u*tau)
        c=bark(h,v,-.067,L,ao)
        c*=col(.62+.38*ramp(.07,.36,v))
        c=blend(woven(x,y,z,n,L,ao,dust),c,ramp(.006,.251,v))
        if arm:
            t=v-.778+.034*sin(2*tau*u+.3)
            wrap=bark(.49+t*3.01,u,-.039,L,ao)
            wrap+=col(blur(t+.063,.014)*L)*[41,17,7]
            c=blend(c,wrap,ramp(.205,.174,abs(t)))
            c=blend(c,[51,14,44],ramp(.865,1,v))
        else:
            c+=col(blur(v-.412,.135)*S)*[41,21,16]
            c+=col(blur(h%1-.33,.041)*L)*[41,24,14]
            c*=col(1-.48*ramp(.75,1,v))
    elif tag=='thorn':
        q=clip(.05+.65*L+.42*v-.43*ao+.19*sin(tau*(u-.23)))
        c=blend([144,50,18],[255,180,39],q)
        c+=col(.59*S**7+.47*blur(u-.4,.049)+.56*v**3)*[89,85,61]
        c*=col(.68+.32*ramp(.295,.622,v))
        c+=col(blur(v-.379,.041)*L)*[79,65,28]
        c+=col(blur(v-.76,.164)*blur(u-.548,.111))*[68,71,36]
        c=blend(bark(u+.1*v,v,-.076,L,ao),c,ramp(.25,.365,v-.022*cos(8*pi*u)))
    elif tag=='leaf':
        c=blend([46,74,35],[144,181,44],clip(.04+.66*L+.46*v))
        c+=col(blur(sin(tau*(u+.13)),.16))*[65,67,27]
        c+=col(blur(sin(12*v+2*cos(tau*u)),.26))*[28,27,5]
        c=blend(bark(u+.1*v,v,-.076,L,ao),c,ramp(.16,.28,v-.087*cos(4*pi*u)))
    elif tag=='post':return envelope(u-.5,v-.5)*.962
    elif tag in ('paper','crease'):c=blend([129,69,33],[241,208,137],.11+.81*L)
    elif tag=='copper':
        t=np.minimum.reduce([abs(v-j) for j in (.126,.525,.794,.895)])
        metal=clip(.1+.72*L+S**5*.39-.4*ao+.27*blur(t,.014)-.29*blur(t-.027,.008))
        c=blend([76,28,32],[232,130,58],metal)
        c+=col(blur(t,.012)+S**16*.68)*[66,66,54]
        c=blend(c,[51,122,106],ramp(.248,.54,noise(x*20,y*26,z*23))*.91)
        c=blend(c,[44,15,24],ramp(.938,.971,v)+ramp(.064,.031,v))
    else:c=slate(name,u,v,x,y,z,n,f,L,S,ao,dust)
    if tag in ('stalk','woven','twist','sleeve','brow'):
        warm=S**4*clip(.52+n[:,2]*.64)
        c+=col(warm)*[23,11,1]
        c*=col(1-.28*ao)
        c+=col(blur(abs(x)-.237,.156)*blur(z-1.192,.172)*ramp(-.81,-1,y))*[40,14,3]
    return np.clip(c+col(dust)*[9,8,7],2,255)
def foliage(c,u,v,length,width,angle,w):
    # folded, two-tone rose leaves and midrib
    p=(cos(angle)*u+sin(angle)*v)/length
    h=(-sin(angle)*u+cos(angle)*v)/width
    h-=.20*sin(p*pi)
    r=np.maximum(0,sin(pi*clip(p)))**.815
    d=r-abs(h)
    active=ramp(-.03,.075,p)*ramp(1.03,.93,p)*w
    c=c*(1-.46*col(blur(np.minimum(0,d),.34)*active))
    g=blend([47,74,36],[155,178,34],clip(.32+p*.43+h*.29+.31*ramp(-.08,.05,h)))
    g+=col(blur(h,.068)+.4*blur(d-.09,.08))*[73,69,17]
    g+=col(blur(sin((p-.22*abs(h))*10),.26))*[21,23,10]
    return blend(c,g,ramp(-.079,.09,d)*active)

def accent(c,x,y,z,n,L,ao):
    X=abs(x)
    # Interlocked loops below the eaves, rising toward the shoulders
    for sign,offset,r in [(-1,.64,.118),(1,.802,.092)]:
        d=(z-(offset+.43*(x-.078*sign)**2+.04*sin(7*x*sign)))/r
        a=ramp(.19,.46,y)*ramp(1.37,.95,abs(d))*ramp(.66,.537,X)
        c-=col(blur(abs(d)-1,.36)*a)*[45,23,24]
        c=blend(c,bark(.5+.455*d,x,-.067,L,ao),ramp(1.035,.85,abs(d))*a)
    sides=ramp(.22,.43,y)
    c=foliage(c,x-.181,z-.74,.212,.056,.19,sides)
    c=foliage(c,x-.181,z-.74,.151,.05,-.68,sides)
    c=foliage(c,x-.181,z-.74,.133,.047,.99,sides)
    c=foliage(c,-x-.515,z-.99,.139,.042,.485,ramp(-.03,-.355,y))
    c=foliage(c,-x-.515,z-.99,.113,.041,1.48,ramp(-.03,-.355,y))
    return c
