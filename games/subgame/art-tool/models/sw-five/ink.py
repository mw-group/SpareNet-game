"""Unlit diffuse painting. Project the dry ink from the concept onto each
forged face, continue the strokes over each bevel, then draw wear, divisions,
straps, cords and cloth in metric or unrolled surface coordinates."""
import numpy as np
from math import pi

def unit(x):return np.clip(x,0,1)
def mix(a,b,w):return a+(b-a)*unit(w)
def step(a,b,x):return unit((x-a)/(b-a))
def spot(r,d,s=1):return unit(.5+(r-d)/s)
def peak(x):return 1-abs(x%2-1)
def init(src):
    global source,cloud
    source=src
    cloud=np.random.default_rng(311).uniform(-1,1,(512,512)).astype('f')
def bilerp(a,x,y):
    h,w=a.shape
    i=np.floor(x).astype(int);j=np.floor(y).astype(int)
    t=x-i;s=y-j
    return mix(mix(a[j%h,i%w],a[j%h,(i+1)%w],t),
               mix(a[(j+1)%h,i%w],a[(j+1)%h,(i+1)%w],t),s)
def sample(x,y):return bilerp(source,x,y)
def n(x,y,a=1,b=None):
    return bilerp(cloud,x/a+184.7,y/(b or a)+44.31)
def brush(x,y,scale=1):
    x=x/scale;y=y/scale
    z=x-.57*y
    return (n(z,y,17,49)*21+n(z,y,7,26)*11+n(z,y,1.5,13)*7+
            n(x,y,1.65,5)*6+n(x,y,.8)*5)
def rim(v,d,t,width=3,strength=1):
    bristle=n(d,t,1.25,5)
    st=n(d,t,3.8,21)
    dry=n(t,d,7,11)
    w=width*(1+st*.74+bristle*.46)
    val=244+bristle*17+st*17-120*step(.35,.74,dry)
    return mix(v,val,step(w+1,w-1,d)*strength)
def nick(v,d,t,seed=0,amount=1):
    # Dry pulls leaving the paper visible and occasional dark triangular bites
    # where the outer lip has chipped. Noise changes the pressure of a stroke.
    p=t+.75*d+seed*51
    tooth=n(d,p,1.3,3.7)
    pressure=n(p,d,9,13)+.34*tooth
    v=mix(v,245+10*tooth,step(.21,.45,pressure)*step(9+3*tooth,1,d)*amount)
    t0=p/58+.23*n(p,seed+41,79,2)
    loc=np.floor(t0)
    rng=n(loc*23,seed*3.67+2)
    h=abs((t0%1-.47-.31*rng)*55)
    k=1.6+5.0*rng
    fall=d+h*1.15+2.1*tooth
    v=mix(v,244+tooth*11,spot(k+2.5,fall)*amount)
    return mix(v,34+tooth*22,spot(k,fall)*amount)
def half(x,z):
    return np.arctan2(z,x)/(2*pi)%1
def iron_pin(x,y,r,v):
    b=brush(x,y,.45)
    d=np.hypot(x,y)+b*.018
    shadow=np.hypot(x-1.4,y+2)
    v=mix(v,12+b*.3,spot(r+3,shadow,3))
    v=mix(v,28+b*.3,spot(r+1.4,d))
    high=step(.5*r,-.4*r,x-y)
    v=mix(v,46+143*high+b,spot(r,d))
    v=mix(v,103+30*high+b,spot(r*.72,d))
    return mix(v,233+b,spot(.26*r,np.hypot(x+.45*r,y-.53*r)))
def rule(t,x,y,z):
    front='F' in t
    xx=x if front else -x
    w=65-.008*(y-100)
    d=np.minimum(w-abs(x),(1350+150/101*(x+55)-y)*.558)
    # Dry diagonal sweeps from the reverse of the uncut blank
    u=350+xx/w*29
    v=sample(u,722-(y-105)*.461)
    if not front:v=sample(350+xx/w*30,108+(y-105)*.44)
    b=brush(xx,y,1.6)
    v=146+(v-165)*1.27+b*.88+np.where(xx<0,20,-9)
    v+=n(xx,y,28,170)*16
    v=mix(v,v*.45+20,step(198,104,y))
    v=mix(v,v*.75,step(1360,1490,y))
    # Recessed bed with a broken reflected lip
    edge=abs(x)+.27*n(x,y,3,9)
    stop=step(121,132,y)*step(1360,1338,y)
    v=mix(v,np.where(xx<0,53,206)+b,stop*spot(9,edge))
    v=mix(v,32+10*n(x,y,6,80)+b*.36,stop*spot(6,edge))
    v=mix(v,226+b,stop*spot(.84,abs(xx-7.8)))
    v=mix(v,213+13*n(d,y,2.4,40)+b*.67,step(14+n(xx,y,2,12)*3,11,d))
    v=rim(v,d,y+xx*.2,4.9 if front else 4)
    v=nick(v,d,y,1 if front else 2,.97)
    # A hairline of scale left on the right. The two ends fade unevenly.
    v=mix(v,54+b,spot(1.6,abs(w-x-10+.8*n(x,y,2,11)))*.56)
    if front:
        phase=(y-100+.35*n(x,y,6,9))/25
        i=np.floor(phase+.5)
        length=np.where(i%4==0,w-11,np.where(i%2==0,30,19))
        wide=np.where(i%4==0,3.45,np.where(i%2==0,2.12,1.57))
        h=(phase-i)*25
        alpha=spot(length,w-x+n(x,y,2)*1.2)*step(117,143,y)*step(1480,1450,y)*step(1,5,d)
        v=mix(v,247,alpha*spot(wide+2,abs(h+1.55)))
        v=mix(v,18+b*.35,alpha*spot(wide,abs(h)))
    return v

def leaf(t,x,y,z):
    front='F' in t
    w=np.interp(y,[171,192,318,457,552,648,728,806,878,950,1013,1086,1164,1247,1327,1392,1420],
        [30,30,29.6,31.2,36,45,54.5,63,68,70,68.5,63.6,55,42.1,25.7,8.5,0])
    p=x/np.maximum(1,w)
    ty=700-(y-171)*.544
    tw=np.interp(ty,[19,105,210,282,385,506,638,700],[0,15,29,35,28,16,11,12])
    v=sample((562 if front else 779)+np.maximum(tw-4,0)*p,ty)
    b=brush(x if front else -x,y,1.7)
    d=w-abs(x)
    v=36+(v-54)*.98+b*.64+n(x,y,37,118)*13
    v+=step(5,-2,p*50)*9+12*step(.34,.6,n(x-.71*y,y,16,73)+.27*n(x,y,2,15))
    v=mix(v,73+b+13*n(d,y,3,22),spot(9+n(x,y,2,24)*2,d)*.83)
    v=mix(v,20+b*.22,step(212,171,y)*.77)
    return nick(rim(v,d,y,5.2),d,y,4,.59)

def socket(t,x,y,z):
    front=t.endswith('F')
    h=y-100;R=np.hypot(x,h)
    re=np.hypot(x,(y-110)*75/np.where(y>110,67,57))
    a=np.arctan2(h,x)
    b=brush(x,h,.88)
    v=sample((563 if front else 785)+x*.48,740-h*.46)
    v=45+b*.73+n(x,h,22)*14+np.clip(v-55,-22,30)*.87
    shine=step(-42,28,h-x+b*.46)
    v=mix(v,18+110*shine+b,spot(6,75-re))
    v=nick(rim(v,75-re,a*75,4.5,.52+.48*shine),75-re,a*75,2,.71)
    v=mix(v,23+110*(1-shine)+b*.75,spot(6,R-20))
    return mix(v,194-146*shine+b,spot(1.9,abs(R-22)))

def guard(t,x,y,z):
    d=abs(x)
    yt=np.interp(d,[0,70,103,114,120],[105,105,97,81,66])
    yb=np.interp(d,[0,24,69,94,108,118],[76,76,76,70,56,48])
    b=brush(x,y,.75)
    v=sample(125+x*.64,736+(yt-y)*.52)
    v=54+b*.8+np.clip(v-59,-26,42)
    v=mix(v,22+b*.58,step(9,0,y-yb))
    v=mix(v,123+b,spot(6,yt-y))
    return nick(rim(v,np.minimum(yt-y,120-d),x,3),yt-y,x,4,.76)
def wrap(k,x,y,z,u):
    a=2*pi*u
    tx=u*108
    side=abs(np.sin(a))
    rough=n(tx,y,1.25,3.0)
    b=brush(tx,y,.59)
    if k=='minutehand':
        # Underlapping linen. Dark pigment collects under each turn.
        h=y+.45*rough+1.8*n(tx,y,20,33)
        turn=(h+6.7*np.sin(a-.63+h/66)+np.sin(h/15)*1.85)/24
        y0=turn%1
        v=146+21*side+9*np.cos(a+1.2)+b*.52+n(tx,y,19,25)*24
        v-=50*step(.39,0,y0)+18*step(.7,1,y0)
        v=mix(v,79+b,spot(.047,abs(y0-.06),.029))
        v+=24*spot(.066,abs(y0-.88),.04)
        fold=(h-12*np.sin(a+1.4)+3.5*np.cos(a*2.0)+11)/62%1
        v=mix(v,82+37*side+fold*181+b*.67,step(.37,.31,fold))
        v-=34*spot(.012,abs(fold-.31),.022)
        cap=step(-314,-319,y)
        v=mix(v,34+41*side+b+n(tx,y,7,6)*21,cap)
        v=mix(v,158+b,spot(1.8,abs(y+320)))
        v-=38*step(16,38,y)
        return v
    if k=='ropeknife':
        h=y+4.8*np.cos(a-.27)+1.7*np.sin(2*a+y/33)+rough*.36
        turn=(h+.85*n(tx,y,16,21))/10
    else:turn=(y+2.2*np.cos(a+.39)+.54*n(tx,y,10,16)+.32*rough)/10.7
    f=turn%1
    v=27+side*23-10*np.cos(a)+b*.53+9*n(tx,y,18,9)
    v+=25*spot(.13,abs(f-.69),.24)-20*spot(.16,abs(f-.03),.11)
    v+=rough*6+5*np.sin(turn*pi*6)
    if k=='ropeknife':
        r=(y-7.7*np.cos(a)+3.5*np.sin(y/15)+rough*.51)/37%1
        v=mix(v,26+34*side+19*step(0,.29,r)+b+6*rough,spot(.24,r,.03))
        v-=20*spot(.038,abs(r-.24),.035)
        v+=11
    v+=step(.59,.14,side)*step(-.42,.42,n(tx,y,8,27))*131
    if k=='greatrule':
        # Slightly flattened, round peened pommel.
        d=np.hypot(x,y+330)
        metal=sample(129+x*.75,973-(y+331)*.74)
        v0=35+np.clip(metal-45,-21,87)+b*.6
        light=step(-14,15,y+330-x+b*.29)
        v0=mix(v0,24+117*light+b,spot(5,30-d))
        v0=rim(v0,31-d,u*173,2.7,.19+.81*light)
        v=mix(v,v0,step(-298,-301,y))
        v=mix(v,23+49*side+b,step(57,59,y))
        v+=spot(1.6,abs(y-60))*93
    else:
        v=mix(v,30+side*36+b,step(45,48,abs(y+2)))
        v+=spot(1.4,abs(abs(y+2)-49))*76
    return v

def cheek(t,x,y,z):
    # Radial grind. Long dry strokes swing with the cutting arc.
    h=y-495
    r=np.hypot(x-22,h)
    d=148-r
    theta=np.arctan2(h,x-22)
    xx=x-.10*h
    b=brush(xx,h,.7)
    ty=159-h*.931
    tx=1187-d*.98-h*h*.0042
    tex=sample(np.clip(tx,1065,1182),ty)
    tex=np.clip(tex-119,-76,100)
    v=67+tex*.52+b*1.04+15*n(r,theta*140,7,36)
    sweep=step(.0,.23,n(r+h*.07,theta*110,10,38)+n(x,y,2,8)*.33)
    v+=sweep*21-13
    v+=step(.18,.42,n(x-.78*h,h,11,31)+.3*n(x-.8*h,h,2,6))*24
    v+=step(55,2,np.abs(h+48-(x-84)*.8))*21
    v=mix(v,30+b*.38,step(56,23,x)*.85)
    # Broad body of scale gives way to two pale ground bands.
    br=n(r,theta*128,1.6,29)*15+n(r,theta*128,5,19)*21
    v=mix(v,146+br+tex*.35+b*.6,spot(42+4*n(x,y,5),d,8))
    v=mix(v,196+br+tex*.25+b*.42,spot(29+3*n(r,y,4,16),d,4))
    v=mix(v,217+br*.65+b*.4,step(20,8,d))
    top=np.interp(x,[24,47,67,78,82.1,84],[565,566,572,589,595,630])
    low=np.interp(x,[24,47,67,78,82.1,84],[450,448,437,418,395,360])
    v=mix(v,24+b*.53,spot(5,y-low))
    v=rim(v,(top-y)*np.where(x>78,.32,1),x,3.4,.94)
    v=nick(rim(v,d,theta*165,5.4),d,theta*148,8,1)
    return v

def shaft(x,y,z,u):
    a=(u+.0625)*2*pi
    s=u*121
    # Split grain, with a burnished palm at the hand and a dark shoulder.
    phase=s+.017*y+1.4*n(s,y,11,111)+2.2*np.sin(a*4+y*.016)
    g=n(phase,y,4.2,78)
    w=n(phase,y,1.42,45)
    b=brush(s,y,.53)
    face=np.sin(a)
    v=46+16*np.abs(face)-19*np.cos(a)+g*34+w*21+b*.65+6*n(s,y,2.7)
    v+=step(.18,.52,w+g*.22)*26
    v+=step(.76,.98,n(phase,y,3.2,22)+.22*n(s,y,1.7,4))*52
    v-=step(.6,.92,n(phase+32,y,2,112))*35
    v+=27*step(93,14,abs(y))*step(.1,.8,abs(face))
    v-=14*step(325,412,y)
    v=mix(v,17+b*.38,step(-.57,-.95,w)*step(0,.6,g))
    # A broken catch on each arris, the side plane remains dull wood.
    edge=abs(abs(face)-.39)*19
    pressure=.54+.40*n(phase,y,9,44)
    v=rim(v,edge,y,1.85,pressure*(.82+.18*(np.cos(a)<0)))
    v+=step(.12,.48,n(phase,y,5,38))*28*step(.9,.4,abs(face))
    # Iron embraces the socket twice. One nail head on either cheek.
    h=y+1.5*np.sin(a+.3)+1.2*np.sin(a*2)
    for yc,th in [(453,16),(551,16),(-147,10)]:
        d=h-yc
        b1=brush(s,h,.92)
        plate=32+np.abs(face)*36-np.cos(a)*21+b1
        plate+=step(5,0,th-d)*69-14*step(2,0,d+th)
        plate=rim(plate,th-d,s,1.95,.73)
        plate=rim(plate,edge,y,1.65,.64*step(555,390,y))
        v=mix(v,12+b*.23,spot(th+5,abs(d+2),4))
        v=mix(v,plate,spot(th,abs(d)))
        if yc>0:
            v=iron_pin(x*np.sign(face),d,7.9,v)
    return v

def knife(t,x,y,z):
    d=32-x
    spine=np.interp(y,[71,99,126,143,274,328,376,414,447,475,500],
                     [-21,-23,-23,-23.2,-23.6,-21.5,-16.5,-9.5,0,14,32])
    b=brush(x,y,.59)
    v=sample(1081-d/np.maximum(32-spine,.1)*32+np.maximum(spine+18,0)*.25,
               np.clip(786-(y-124)*.554,566,785))
    v=48+np.clip(v-55,-24,24)+b*1.09+n(x,y,13,68)*15+18*step(.1,.38,n(x-.7*y,y,5,24)+.2*n(x,y,1.2,5))
    v+=step(14,4,x-spine)*10
    corner=118+.51*d
    a=step(corner-1,corner+1,y)
    v=mix(v,161+b,spot(17+n(d,y,1.1,10)*.89,d,.8)*a)
    v=mix(v,212+b*.48+12*n(x,y,1.75,27),spot(15,d)*a)
    v=nick(rim(v,d,y,2.8,.46+.54*a),d*1.33,y*1.12,6,.51)
    v=nick(rim(v,x-spine,y,1.8,.96),(x-spine)*1.73,y*1.32,7,.28)
    r=np.hypot(x-4,y-98)
    shine=step(-9,10,x-4-y+98+b*.15)
    v=mix(v,19+b*.23,spot(13,r))
    v=mix(v,32+147*shine+b,spot(11.1,r))
    v=mix(v,220*shine+25+b*.4,spot(9.65,r))
    return v

def paint(m,t,x,y,z,u,h):
    k=m.key
    if t=='grip':return shaft(x,y,z,u) if k=='hookaxe' else wrap(k,x,y,z,u)
    if t.startswith('rule'):return rule(t,x,y,z)
    if t.startswith('leaf'):return leaf(t,x,y,z)
    if t.startswith('guard'):return guard(t,x,y,z)
    if t.startswith('boss'):return socket(t,x,y,z)
    if t.startswith('cheek'):return cheek(t,x,y,z)
    if t.startswith('shear') or t in ('pinF','pinB'):return knife(t,x,y,z)
    b=brush(x,y,.65)+n(z,y,3,7)*7
    if t=='rag':
        v=126+np.cos(4*pi*u)*22+b*.57+14*n(u*60,h,3,4)
        v+=22*n(u*68,h*24,2.3,29)+13*n(u*68,h*24,6,14)
        v-=23*spot(.22,abs(h-3.1-1.2*u),.12)
        return v+18*step(1,4,h)-45*step(4.6,5,h)
    if t=='ragend':return 83+b+20*n(u*14,h*21,3)
    if t=='bow':
        a=u*2*pi-pi/4
        inner=step(.08,-.85,np.sin(a))
        v=38+np.abs(np.cos(a))*26+13*n(u*74,h*19,7,29)+b*.81
        v+=35*inner+14*n(u*82,h*19,6,15)
        v+=step(.85,1,np.sin(a))*39
        v=nick(rim(v,abs(np.cos(a))*13,h*23,4.0,.96),abs(np.cos(a))*14,h*23,3,.46)
        return mix(v,154+b,spot(.17,abs(np.sin(a)+.83),.12)*.85)
    if t=='loop':
        depth=abs(z)
        v=30+6*depth+b*.7+16*step(.4,1,np.cos(2*pi*(u-.17)))
        return nick(rim(v,depth,h*18,3.9,np.where((u<.32),.98,.58)),depth,h*30,2,.3)
    if t=='spine':return rim(74+12*n(z,y,2,24)+b,7-abs(z),y,2.4,.83)
    if t=='over':return rim(126+b,18-abs(z),x,3.6)
    if t in ('left','right'):
        return rim(49+b+(y-110)*.67,10-abs(z),y,3,.76)
    if t in ('eye','pinwall'):return 25+b*.4+41*step(0,-25,y-(100 if t=='eye' else 98))
    if t=='poll':return rim(100+b,10-abs(z),x,2,.74)
    if t=='endgrain':return rim(94+b+9*n(x,z,4),18-np.hypot(x,z),x,3)
    if t in ('neck','throat'):
        return rim(42+b+12*abs(np.sin(u*2*pi)),abs(np.sin(u*2*pi))*15,y,2.6,.6)
    if t in ('hingeL','hingeR','lr','rr','start'):
        return rim(52+b,9-abs(z),y,2.4,.79)
    return 32+b*.69

def bake(m,S=2):
    # Rasterize unrolled charts in surface space, supersample dry-brush
    # coverage, and extend the actual edge colour out into each gutter.
    N=512*S
    value=np.zeros((N,N),dtype='f');occupied=np.zeros_like(value,dtype=bool)
    for t in m.pack:
        batches=[]
        for i in np.where(m.tags==t)[0]:
            uv=m.uv[i]*S
            lo=np.floor(uv.min(0)).astype(int);hi=np.ceil(uv.max(0)).astype(int)
            j,k=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            P=np.array([k.ravel()+.5,j.ravel()+.5]).T
            bar=(P-uv[0])@np.linalg.inv(uv[1:]-uv[0])
            f=np.c_[1-bar.sum(1),bar]
            ii=f.min(1)>=-1e-7
            if ii.any():
                batches.append(np.c_[P[ii],f[ii]@m.v[m.f[i]],f[ii]@m.coord[i]])
        pts=np.concatenate(batches).T
        u,v=pts[:2].astype(int)
        if occupied[v,u].any():raise ValueError(('UV overlap',t))
        value[v,u]=np.clip(paint(m,t,*pts[2:]),13,248)
        occupied[v,u]=1
    for _ in range(S*6):
        total=np.zeros_like(value);c=np.zeros_like(value)
        for a,b in [(0,1),(0,-1),(1,0),(-1,0)]:
            total+=np.roll(value,(a,b),axis=(0,1))
            c+=np.roll(occupied,(a,b),axis=(0,1))
        new=(~occupied)&(c>0)
        value[new]=total[new]/c[new];occupied|=new
    value[~occupied]=52
    value=value.reshape(512,S,512,S).mean((1,3))
    # Warm grey ink over lightly toned paper
    return np.clip(np.stack([value*1.018+.8,value*.994+.55,value*.958+.65],-1),0,255)
if __name__=='__main__':
    from PIL import Image
    import forms
    init(np.array(Image.open('concept.png').convert('L'),dtype='f'))
    for m in forms.build():
        Image.fromarray(bake(m)[::-1].astype('uint8')).save('tmp/'+m.key+'.png')
