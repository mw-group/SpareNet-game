"""Pattern painting. Values are on the paper (sRGB) scale, before warm stock tint."""
import numpy as np
pi=np.pi
tau=pi*2
sin,cos,abs,exp=np.sin,np.cos,np.abs,np.exp
def clamp(x):return np.clip(x,0,1)
def step(x,w=1):return clamp(x/w+.5)
def fade(x,a,b):
    t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,p):return a+p*(b-a)
def ink(x,r=1):return exp(-(x/r)**2)
def ramp(x,a,b):return np.clip((x-a)/(b-a),0,1)
def fmod(x,t):return (x+.5*t)%t-.5*t
grain=np.random.default_rng(541).standard_normal((383,383))
def noise(x,y):
    a=np.floor(x).astype(int);b=np.floor(y).astype(int)
    s=x-a;t=y-b
    def read(i,j):return grain[(a+i)%383,(b+j)%383]
    return mix(mix(read(0,0),read(1,0),s),mix(read(0,1),read(1,1),s),t)
def daub(x,y):
    # Broad washes under a broken fan of bristles.
    n0=noise(x*.067,y*.042)
    x=x+2.1*n0+2.4*noise(x*.033,y*.054)+.094*y
    n1=noise(x*.19,y*.076)
    n2=noise(x*.57,y*.18)
    n3=noise(x*1.15,y*1.04)
    return n0*.56+n1*.68+n2*.54+n3*.37
def light(col,q,w,s,amount=1):
    d=q+w*(.24*s+.17*noise(q*.15,s))
    edge=fade(d,1.38*w,.45*w)
    return mix(col,240+11*s,amount*edge*(.20+.8*fade(s+.5*noise(q*.09,s*1.3),-.8,.21)))
def strap(bg,d,h,b=19,lum=1,stud=0):
    x=abs(d)-b
    c=52+26*lum+11*sin(h*.043)+12*cos(d*.13)-.75*d
    c=c-38*ink(x+3,1.7)+93*ink(x+1.2,1.7)+21*ink(x+5,2.4)
    if stud:
        r=np.hypot(fmod(h,stud),d)
        c=c-63*ink(r,3.9)+57*ink(r-3.6,1.8)
    return mix(bg*(1-.78*fade(x,10,0)),c,step(-x,2))
def buckle(bg,x,y,w=25,h=25):
    a=abs(x)-w;b=abs(y)-h
    d=np.maximum(a,b)
    c=bg*(1-.64*ink(d-3,5))
    c=mix(c,146+51*step(y-x)+44*ink(d,1.6)-56*step(d-2),step(3.8-abs(d)))
    c=mix(c,173-4*x,step(2.55-abs(x))*step(y)*step(h-y))
    return c
def shirt(u,z,src):
    t=(u-.5)*tau
    x=sin(t)*np.interp(z,[841,894,1000,1041,1174,1255,1323,1388,1429,1445],[178,184,159,142,160,176,177,171,163,104])
    l=cos(t);a=abs(x)
    r=abs(t)*151
    front=l>=0
    side=abs(sin(t))
    q=x*.92+z*.16+18*sin(t*3+z*.012)
    s=daub(q,z);e=noise(z*.23,q*.45)
    # underpainting drawn from the jacket and shoulder study
    j=src(1463-x*.85,178+(1435-z)*.44)
    v=48+12*sin(.031*q)+13*sin(.085*q)+13*sin(18*t+z*.008)+s*10+17*side
    back=mix(v,j*.85+9,.82*fade(l,-.11,-.44)*fade(z,1004,1143))
    # stretched apron bib
    centre=1-fade(r,131+(z-1080)*.106,138+(z-1080)*.106)
    bib=26+12*cos(t*8+sin(t*4)+z*.011)+8*s+9*sin(z*.036+t*3)
    for h,b,angle in [(1004,16,.24),(1063,31,.32),(1148,14,.13),(1294,24,-.24)]:
        d=z-h-angle*a-7*sin(t*5)+2*s
        bib+=25*ink(d,b*.54)-23*ink(d+b*.72,b*.51)
    c=mix(back,bib,centre*fade(z+.28*a,1280,1271))
    # apron braces laid over rolled shoulders, crossed on back
    for sign in (-1,1):
        p=x*sign
        d=p-113-.045*(z-1234)+.00044*(z-1342)**2+.91*e
        bb=strap(c,d,z,17,.9,35)
        bb=buckle(bb,d,z-1347,21,16)
        c=mix(c,bb,step(l)*step(z-1220))
        rr=strap(c,(p-.564*(z-1215))*.87+e,z,17,.93)
        c=mix(c,rr,step(-l)*step(z-989))
    # stacked cast shadows at the belt
    h=z-974-(8*sin(t*2+.5)+10*cos(t*3))+1.2*e
    c=strap(c,h,x,26,1,45)
    c=mix(c,buckle(c,x+38,h,39,29),step(l))
    c=mix(c,buckle(c,a-94,h,22,28),step(-l))
    c*=1-.57*fade(z,964,854)
    # Sling keeper stamped into the belt at the rope seat
    br=np.maximum(abs(x)*.89-24,abs(z-973)-31)
    c=mix(c,55+25*s+148*ink(br+2,3)+39*ink(x,10),step(-br+3)*step(-l))
    # five stone marking pegs, black slits between the leather sockets
    for i in range(5):
        dx=x-(i-2)*39
        y=z-1135-.0025*x*x
        dx+=y*(i-2)*-.064+.48*e
        cy=y-[8,1,0,-9,-4][i];width=10+.028*cy
        a1=abs(dx)-width
        edge=np.maximum(a1,np.maximum(cy-56,-cy-66))
        c*=1-step(l)*.85*ink(np.maximum(edge+3,0),9)
        m=94+55*step(dx+5)+38*step(dx-6)+.64*cy+11*s
        m=mix(m,221+16*s,step(cy-48-.22*dx))
        m*=1-.5*fade(y,-9,-46)
        c=mix(c,m,step(-edge)*step(l))
        h=y-.011*dx*dx
        sock=24+11*cos(.176*dx)+34*ink(h+2,2.2)+27*ink(abs(dx)-16,2.5)
        c=mix(c,sock,step(-h)*step(35+h)*step(18.5-abs(dx))*step(l))
    # enamel time dial without a hand, worn metal rolled rim
    dx=(x+82)*1.22;dy=(z-1261+.22*dx)*.86
    d=np.hypot(dx,dy)
    th=np.arctan2(dx,dy)
    dial=175+.72*dy+14*s-44*ink(d-26,1.45)-76*ink(d-31,1.7)+54*ink(d-34,2)
    dial-=131*(step(d-17)*step(24-d)*step(1.42-abs(fmod(th,pi/6)*d))+ink(d,2.45))
    c*=1-.86*step(l)*ink(np.maximum(d-34,0),7)
    c=mix(c,dial,step(l)*step(35-d))
    # reflected light and the chalk scattered at the collar
    c+=6*s+4*e+9*fade(z,1050,1390)
    c*=1-.68*fade(z+.76*a,1344,1469)*fade(a,154,66)
    c+=fade(z+16*s+19*e+.17*a,1385,1470)*(70+41*s)
    c=light(c,(1443-z)+.36*(157-a),19,s,.95)
    return light(c,(1-side)*298,11,s,fade(z,1134,951)*.77+fade(z,1197,1340)*.53)
def head(u,z,src):
    t=(u-.5)*tau;l=cos(t);x=sin(t)*90
    arc=abs(t)*90
    s=daub(t*86,z);e=noise(t*43,z*.48)
    # Skin and worn brow, frontal study; cool dark side planes
    c=147+21*cos(t-.8)+18*sin(t*4)+18*s
    brow=src(345-.496*x,179-(z-1590)*.67)
    c=mix(c,brow*1.08,fade(l,.28,.6)*fade(z,1570,1589))
    c*=1-.43*ink(z-1574,22)
    # goggle strap and folded ear
    d=z-1576-.13*(arc-55)
    c=mix(c,strap(c,d,arc,10,.4),step(arc-53))
    ear=np.hypot((arc-141-.19*(z-1584))*.84,(z-1584)*.54)
    c=mix(c,94+58*ink(ear-11,3)-69*ink(ear-6,3)+21*s+.91*(z-1572),step(16-ear))
    c=mix(c,strap(c,z-1572,x,7,0),step(24-arc))
    # Kerchief falls to a crooked point across the chin
    b=z-1559+.33*arc-.0024*arc**2-10*cos(t*3)+5*sin(t)+s
    cloth=84+18*sin(b*.078)+9*s+12*cos(t)+.38*(z-1500)
    f=src(345-.52*x,208+(1556-z)*.674-3*sin(t))
    cloth=mix(cloth,f*1.08,fade(l,.19,.71)*fade(z,1445,1472)*fade(z,1561,1544))
    for h,sl in [(1543,-.29),(1506,-.61),(1483,.44),(1453,-.32)]:
        d=z-h-sl*x+3.2*s-.12*arc
        cloth+=31*ink(d,8)-38*ink(d+8,5)
    cloth+=58*ink(b+3,3)-41*ink(b+9,2)
    c=mix(c*(1-.7*ink(b-4,7)),cloth,step(-b))
    # turban over the dome
    scalp=191+33*cos(t-.65)+16*s+11*e
    c=mix(c,scalp,fade(z,1619,1653))
    q=z-1633-3*sin(3*t)
    wrap=56+14*sin(3*t)+15*s
    for sh in (0,17,-11):
        h=q-sh+9*sin(2*t-.081*sh)+2*s
        wrap+=32*ink(h,6)-31*ink(h+6,4)
    wrap=mix(wrap,src(344-.5*x,145-(q)*.64),.58*fade(l,.2,.72))
    c=mix(c*(1-.68*ink(abs(q)-21,7)),wrap,step(21-abs(q)))
    c+=6*s+6*e
    c=light(c,1690-z,18,s)
    c+=33*ink(z-1493+24*sin(2*t),4)
    return light(c,abs(cos(t+.15*sin(z*.053)))*95,11,s,.85*fade(ink(z-1586,22),1,0))
def lens(u,z,side):
    a=(u-.5)*2;b=(z-.5)*2
    r=np.hypot(a,b)/.748
    s=daub(a*47,b*38)
    lit=side*a+b
    metal=36+13*lit+10*s+72*ink(r-.75,.05)+35*ink(r-.887,.033)+103*ink(r-.742,.023)*step(lit)
    metal-=31*ink(r-.615,.052)+24*ink(r-.81,.021)
    lens=232+11*s+4*lit-50*fade(r,.37,.58)-26*ink(r-.52,.04)+43*ink(r-.46,.022)*step(-lit)
    # The outer annulus returns from the hard cup onto the painted temple
    surround=100+27*b+12*s+17*sin(b*21+a*4)-34*ink(b+.32,.1)
    surround=mix(surround,57+11*s+39*ink(abs(b)-.156,.036),step(.152-abs(b),.014))
    metal+=37*ink(r-.82,.023)+23*ink(r-.858,.016)
    c=mix(metal,lens,step(.543-r,.029))
    return mix(c,surround,step(r-.936,.064))
def pants(u,z,src,side):
    t=tau*u-pi
    o=cos(t);l=sin(t)
    x=t*71
    s=daub(x+sin(z*.019+t)*14,z)
    e=noise(x*.38,z*.38)
    # angular scrapes of light on the ridges of the trousers
    c=46+17*o+18*l+13*cos(5*t+z*.008)+10*s+6*e
    c=mix(c,src(844-55*l-48*o,396+(841-z)*.256)*.95,.45*fade(z,838,756))
    for h,sl,b in [(784,-49,21),(703,60,26),(593,-36,18),(506,44,34),(456,-37,21),(417,15,15)]:
        d=z-h-sl*(l+.3*o)-18*sin(t*2+z*.006)+2.8*s
        c+=32*ink(d,b)-36*ink(d+b,b*.88)+17*ink(d-b*.24,b*.29)
    c*=.65+.31*o+.16*l
    c+=21*fade(l,-.5,.91)+8*s
    # seat webbing
    h=z-686-55*l+41*o+3*sin(t*4)+1.2*e
    c=strap(c,h,x,21,.97,43)
    c=buckle(c,x-26,h,25,25)
    d=x+53+(.23*(z-742))
    c=mix(c,strap(c,d,z,17,.87),step(h-17))
    c+=8*s
    c=light(c,abs(fmod(t-.37*cos(z*.017),tau))*76,12,s,fade(z,726,589)+fade(z,735,842))
    c=light(c,abs(t-1.32)*72+abs(z-507)*.48,24,s,.84)
    # spiral puttees catching limestone in the seams
    d=fmod(z+29*u+6*sin(t*2+z*.046)+1.45*s,29)
    band=131+23*o+18*l+20*sin(t*3+z*.03)+19*s+7*e+15*side
    band+=1.8*d-69*ink(d+11,2.96)+46*ink(d-10,3)
    band*=1-.39*ink(z-388-9*l,16)
    band=light(band,abs(fmod(t-.33,tau))*46,9,s,.88)
    if side<0:band=light(band,abs(fmod(t+1.56,tau))*43,8,s,.75)
    c=mix(c,band,step(397-z+8*sin(2*t)+s))
    # boots
    a=t*48
    shoe=44+22*l+12*o+11*s+5*e+8*sin(t*5)
    for h,sl in [(142,17),(117,-13),(88,-8),(68,7)]:
        d=z-h-sl*o-2*s
        shoe+=18*ink(d,7)-32*ink(d-7,5)
    toe=fade(l,.28,.90)
    shoe+=toe*(44*ink(z-51,17)+16*e)
    shoe=strap(shoe,z-153-6*l+e,a,11,.41)
    shoe=buckle(shoe,a,z-153-6*l,11,14)
    shoe=mix(shoe,18+5*s+61*ink(z-20,2)+20*ink(z-10,1.5),step(23-z))
    shoe=light(shoe,abs(t-.45)*44,7,s,.88)
    shoe=light(shoe,abs(z-64)+35*(1-l),5,s,.92)
    return mix(c,shoe,step(170-z+6*l+e))
def fingers(x,b,lit,s):
    h=b+1.6*sin(.072*x)+.037*x+.67*s
    d=fmod(h+10,24)
    c=191+24*lit+13*s-24*(d/10)**2
    c+=27*ink(d-4,4)-91*ink(d+10,2)-54*ink(d-11,1.7)
    c+=36*ink(x,11)*ink(d,6)-17*ink(x+10,5)
    c-=27*ink(abs(x)-16,2.6)
    return c
def sleeve(u,z,src,side):
    t=u*tau
    a=-cos(t);l=sin(t);x=t*66
    s=daub(x+9*sin(.028*z-t),z)
    e=noise(x*.49,z*.33)
    c=52+17*a+13*l+9*sin(t*4-z*.024)+10*s
    c=mix(c,src(896+46*abs(l)+32*a+z*.163,199+.474*z),.58)
    for k,h in [(21,104),(-24,193),(19,213)]:
        d=z-h+k*l+7*sin(t*3)+2*s
        c+=24*ink(d,10)-28*ink(d-14,9)
    # stone flour streaked across the shoulder
    q=51-z+61*a+12*l+19*s+12*e
    c+=fade(q,-60,30)*(62+52*a+24*s)
    c+=6*e+8*s
    c=light(c,(1-a)*96,11,s)
    # cuff
    h=z-248+8*l+5*sin(t*2)+1.6*s
    roll=111+22*a+19*l+16*s+6*e+27*cos(h*.068-1.26*l)
    for k in (-11,16):
        d=h-k+8*sin(t+k)+s
        roll+=48*ink(d,8)-62*ink(d-9,5)
    roll+=38*ink(h+31,3)-29*ink(h-32,4)
    roll=light(roll,abs(h+33),6,s,.76)
    c=mix(c*.56,roll,step(36-abs(h)))+c*.44*step(abs(h)-44,17)
    # Chalk-white meaty ridge of the forearm, tendon strands clear of it
    q=t+.67*(z-337)/300
    skin=190+32*a+15*l+12*cos(t*3+.004*z)+12*s+7*e
    skin+=16*ink(cos(q*2),.42)-24*ink(cos(q*2+.48),.27)
    skin+=21*ink(sin(t*3-1.3),.36)*fade(z,449,561)
    skin-=94*ink(h-33,26)+39*ink(z-336+27*l,11)*step(l)
    skin+=21*ink(z-326-19*l,10)*step(-l)
    skin=light(skin,abs(t-pi)*46,18,s)
    skin-=22*ink(z-631+16*sin(t),5)
    # closed hand, edge of thumb, four overlapping fingers
    b=l*54
    finger=fingers((z-747)*.67,b,.66+a*.7,s)
    skin=mix(skin,finger,fade(z+24*cos(t),683,734))
    # Thumb curls round the heel of the haft
    thumb=np.hypot((z-695-.18*b)*.75, (fmod(t-1.16,tau)*43+.52*(z-695)))
    skin=mix(skin*(1-.67*ink(thumb-21,4)),203+23*s+22*l-31*ink(z-716,2),step(20-thumb,6))
    skin-=49*ink(z-698-26*a,3.7)*fade(l,.25,.81)
    skin+=28*ink(z-690-26*a,7)*fade(l,.25,.81)
    return mix(c,skin,step(h-37))
def paint(tag,u,z,src):
    side=-1 if tag.endswith('L') else 1
    if tag=='coat':return shirt(u,z,src)
    if tag=='face':return head(u,z,src)
    if tag.startswith('lens'):return lens(u,z,side)
    if tag.startswith('leg'):return pants(u,z,src,side)
    if tag.startswith('arm'):return sleeve(u,z,src,side)
    if tag.startswith('fist'):return fingers(17+11*ink(u-.5,.18),(z-.5)*54/.49,.9,daub(u*44,z*59))
    s=daub(u*154,z if z.max()>2 else z*120)
    t=tau*u
    if tag=='tab':
        h=1-z+.09*cos(8*u)
        c=27+18*sin(t*2.45+z*2)+8*s+7*sin(t*4.25+z*3)
        d=abs(u-.5)-.47
        c+=17*ink(d+.035,.017)+32*ink(d+.09,.012)
        c+=fade(z+.044*s,.57,1)*(53+16*s)
        c+=37*ink(z-.77+.58*abs(u-.55)+.02*s,.056)-17*ink(z-.71+.58*abs(u-.55),.067)
        return light(c,h*190,8,s,.78)
    if tag.startswith('tie'):return 59+21*sin(t+z*4)+15*s+38*ink(u-.14,.042)
    if tag=='iron':
        a=fmod(u,1/6)*6
        c=27+18*cos(t)+7*s+38*ink(a,.08)+36*ink(u-.83,.055)
        c+=35*ink(z+221,11)+108*ink(z+243,4)+26*ink(z+173,6)
        c+=27*fade(z,830,1100)+92*ink(z-1091,8)
        c+=fade(z+14*s,1087,1214)*(139+46*sin(3*t)+25*s)+65*ink(z-1241,9)
        return light(c,abs(fmod(u-.02,.5))*155,3,s,.92)
    if tag=='wood':
        return 82+21*s+21*cos(t)+17*cos(5*t+.02*z)+45*ink(z+99,7)-36*ink(z-140,18)
    if tag=='maul':
        c=181+35*cos(t)+16*s+12*sin(5*t+.01*z)
        c+=22*ink(fmod(u,1/8),.011)
        c-=65*ink(abs(z)-60,5)+41*ink(abs(z)-71,3)+35*fade(abs(z),73,96)
        c+=34*ink(abs(z)-54,2)
        return light(c,abs(fmod(u-.117,1))*196,14,s)
    if tag in ('rope','end'):
        d=fmod(3*u-z/(94 if tag=='rope' else 64)+s*.02,1)
        c=127+36*sin(t)+14*s+54*d-72*ink(d+.37,.142)+44*ink(d-.29,.13)
        if tag=='end':c+=fade(z,303,380)*64
        return c
    if tag.startswith('sole'):return 19+9*s+9*sin(23*z)
    if tag=='crown':return 233+11*s
    if tag in ('strike','butt'):
        r=np.hypot(u-.5,z-.5)
        return 162+21*s+24*cos(t)+25*sin(36*r)-31*ink(r-.39,.026)+64*ink(r-.462,.023)
    return (239 if tag=='edge' else 156)+15*s
