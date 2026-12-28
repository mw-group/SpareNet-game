# Pigment and brushwork in the local coordinates of each cloth panel and skin feature.
import numpy as np
from numpy import pi,cos,sin,sqrt,arctan2,hypot,exp,maximum as MX,minimum as MN,abs
def clip(t):return np.clip(t,0,1)
def S(t,l=0,h=1):
    w=clip((t-l)/(h-l))
    return w*w*(3-2*w)
def G(t,w=1):return exp(-(t/w)**2)
def sat(t):return np.expand_dims(t,axis=-1)
def C(rgb):return np.array(rgb,dtype='f')
def blend(a,b,f):
    return a+(b-a)*sat(f)
def ink(a,b,f):return blend(a,C(b),f)
def lum(a,t):return a*sat(t)
def noise(x,y):
    # interpolated value noise
    i=x//1;j=y//1
    fx=S(x-i);fy=S(y-j)
    def h(a,b):
        return ((sin(a*132.19+b*71.31)*4593.17)%1)-.5
    return ((1-fx)*h(i,j)+fx*h(i+1,j))*(1-fy)+((1-fx)*h(i,j+1)+fx*h(i+1,j+1))*fy
def box(x,y,a,b,r=0):
    p=abs(x)-a+r;q=abs(y)-b+r
    return hypot(MX(p,0),MX(q,0))+MN(0,MX(p,q))-r
def seg(x,y,a,b,c,d):
    u=c-a;v=d-b
    f=clip(((x-a)*u+(y-b)*v)/(u*u+v*v))
    return hypot(x-a-u*f,y-b-v*f)
def poly(x,y,corners):
    m=0;dist=1.e6
    for (a,b),(c,d) in zip(corners,corners[1:]+corners[:1]):
        dist=MN(dist,seg(x,y,a,b,c,d))
        if d!=b:
            m=m^(((y>b)!=(y>d))&(x<(c-a)*(y-b)/(d-b)+a))
    return dist*(1-2*m)
def seam(base,d,w=1):
    return lum(base,1-.17*G(d,2.7*w)+.125*G(d-4*w,2*w)-.085*G(d,7*w))
def moss(x,y,z,nx,ny,nz,o):
    h=z-1100
    top=S(nz,-.5,.9)
    a=blend(C([92,160,60]),C([160,206,72]),top)
    a=ink(a,[181,209,81],G(h-32,64)*.20)
    a+=sat(8*noise(x*.05+y*.04,z*.06)+5*noise(z*.2,y*.17+x*.14))
    return a
def spots(a,x,z,dots):
    for cx,cz,k in dots:
        r=hypot(x-cx,(z-cz)*.95)
        a=lum(a,1+.08*G(r-k-2,3))
        a=blend(a,a*C([.52,.72,.62]),S(r,k+2,k-1))
    return a
def shade(name,data):
    x,y,z,nx,ny,nz,o,t,u,v=data
    ns=1/np.sqrt(nx**2+ny**2+nz**2+.0001)
    nx*=ns; ny*=ns;nz*=ns
    # Soft overhead key, warm bounce and sky edge
    sun=clip(-.34*nx-.38*ny+.84*nz)
    fill=clip(.56*ny+.67*nz+.24*nx)
    light=.85+.21*sun+.185*nz+.076*fill+.038*nx**2
    light*=1-.71*o
    ax=abs(x); sid=np.sign(x)
    light=MX(.4,light)
    edge=clip((nz*.8-.5*ny-.33*nx))
    a=moss(x,y,z,nx,ny,nz,o)
    if name in ('eye','face','dome'):
        # The little ochre lamps along the lip blend into the lighter throat.
        angle=abs(arctan2(x,-y));p=angle*264
        spots1=[(296,1150,8),(311,1167,10),(331,1133,18),(350,1088,12),(308,1093,7),
              (367,1156,9),(382,1120,16),(404,1083,18),(420,1136,19),(456,1104,13),
              (477,1142,9),(504,1073,10),(445,1165,6),(373,1063,6)]
        a=spots(a,p,z,spots1)
        a+=sat(2*G(z-1312,73))
        a+=sat(12*G(z-1257,109)*G(angle-1.62,.9)*G(nz-.62,.33))
        if name=='dome' or name=='face':
            # rim colour and tight reflected highlight on the little bumps
            boss=(S(y,195,228)*G(z-1120,32)*G(x,40) if name=='face' else S(z,1202,1228)*S(y,60,117))
            a=lum(a,1+boss*(.075*G(nz-.84,.19)-.09*S(nz,.19,-.1)))
        if name=="eye":
            light*=1+.14*G(t-3,2.3)*S(v,0,-60)
        if name=='face':
            m=(t-6)*11
            m=m+S(p,168,219)*2.7
            lip=m+S(p,221,531)*90
            a=ink(a,[216,226,100],G(lip-2,53)*S(p,334,188)*S(t,11,9))
            a=ink(a,[252,225,157],S(lip,6,-4)*S(p,560,353))
            a+=sat(12*G(lip+16,32))
            cheek=hypot((p-239)*.79,z-1118)
            a=ink(a,[248,140,70],.63*G(cheek,44))
            a=ink(a,[252,145,63],.74*S(cheek,38,27))
            a+=sat(24*G(cheek-27,6)*S(z,1117,1146))
            # Smile, shadow and dimple
            end=S(p,221,194)
            a=lum(a,1-.38*G(m,7)*end+.08*G(m+8,5)*end)
            corner=hypot(p-207,(m+1)*1.12)
            a=lum(a,1-.42*G(corner,13))
            a=ink(a,[67,32,23],S(abs(m),4,1.4)*end)
            a=ink(a,[69,39,23],S(corner,8,2))
            a+=sat(18*G(m+11,4)*G(p,136))
            a=lum(a,1-.069*G(m+46,61)*S(p,47,231))
            a+=sat(23*G(m-10,5)*G(p,120))
            # paired teardrop nostrils
            m=ax-41+500*S(y,-110,0);n=z-1153
            r=hypot(m*.88-.45*n,1.45*(n+.48*m))
            a=lum(a,1-.38*G(r,13)+.29*G(r-16,5)*S(n,0,8))
            a=ink(a,[255,230,142],.45*S(hypot(p-238,z-1134),4,2))
            a=ink(a,[255,230,142],.37*S(hypot(p-252,z-1127),3.5,1))
            a+=sat(11*G(z-1133,15)*G(p-238,23))
            a=ink(a,[48,69,20],S(r,12,6)*S(n,-12,-4))
            a=ink(a,[246,251,142],.49*G(ax,58)*G(z-1170,10)*S(y,0,-100)*S(t,11,10))
        if name=='eye':
            # brows live on top of the sculpted lid
            a=lum(a,1+.15*G(t-4,.64)-.22*G(t-5.6,.7))
            phi=arctan2(u,v)
            b=(t-2.97-.21*sid-.18*phi)*22
            brow=hypot(MX(0,abs(phi+.02*sid)-.47)*82,b)
            k=S(t,1.25,2.3)*S(t,4.48,3.5)*S(v,35,64)
            a=lum(a,1-.37*k*G(brow-9,16))
            a=blend(a,blend(C([28,56,24]),C([64,96,32]),S(b,8,-8)),S(brow,14.5,9)*k)
            a=ink(a,[66,39,22],S(t,4.85,5.89))
            a+=sat(13*G(t-4,.29)*G(phi,.76))
            # amber irises with golden lower rim and dark lateral pupils, two catchlights
            uu=u+14;vv=v+1
            R=hypot(u,v*1.08)
            theta=arctan2(vv,uu)
            rr=hypot(uu*.87,vv*1.17)
            eye=blend(C([255,205,75]),C([255,240,151]),S(v,-17,51))
            eye=ink(eye,[240,144,17],.86*G(rr-36,14))
            eye+=sat((3*sin(theta*46+2*sin(theta*13))+4*cos(83*theta))*G(rr-39,13))
            eye=ink(eye,[150,70,13],.73*G(rr-34,5))
            pupil=hypot(uu*.704,vv*1.02)
            pupilColor=blend(C([29,16,16]),C([78,46,21]),S(vv,-19,-26))
            pupilColor=ink(pupilColor,[111,69,43],.67*S(vv,0,3))
            pupilColor=ink(pupilColor,[31,19,20],G(pupil-30,4))
            eye=blend(eye,pupilColor,S(pupil,32,29))
            eye=lum(eye,1-.37*S(t,7.5,5.94)-.21*S(v,32,59))
            eye+=sat(21*G(vv+23,3)*G(uu,31)+9*G(uu*sid+19,7)*G(vv-11,17))
            eye=ink(eye,[255,254,214],S(hypot((uu*sid+16),vv-15),11,8))
            eye=ink(eye,[255,255,248],S(hypot((uu*sid-24),vv-7),5.5,2))
            eye=ink(eye,[255,255,207],.88*G(R-55,3)*S(v,20,48))
            eye+=sat(G(vv-31,8)*G(uu,43)*17)
            a=blend(a,eye,S(t,5.90,6.14))
            light=light+(1-light)*S(t,5.8,6.95)
    elif name in ('arm','finger'):
        a=ink(a,[134,190,55],.43)
        if name=='arm':
            p=(u-.25)*360
            a=spots(a,p,z,[(5,630,17),(40,649,9),(-30,617,10),(29,587,13),(-4,569,8),(-35,646,8),(50,612,6),(-71,608,5),(13,549,6)])
            light*=.65+.35*S(t,0,1.69)
            a+=sat(13*G(t-8.06,.68)*G(u-.21,.135)-9*G(t-9.94,.46))
            a=lum(a,1+.09*G(p+37,19)*G(z-585,72))
        else:
            a=ink(a,[199,210,62],S(t,1.9,3.6))
            a=lum(a,1-.16*G(t-1.94,.29)+.11*G(t-2.39,.32))
            a+=sat(30*S(t,2.45,3.2)*G(t-3.46,.39))
            light+=.48*edge**9*S(t,2,3.5)
            light+=.30*G(t-3.15,.28)*G(u-.19,.053)+.19*G(t-3.23,.3)*G(u-.48,.1)
            light*=1-.12*G(t-2,1)
    elif name in ('shirt','sleeve'):
        a=shirt(name,x,y,z,nx,ny,nz,t,u,v)
    elif name=='pants':
        a=pants(x,y,z,nx,ny,nz,t,u,v)
    elif name=='shoe':
        a=shoes(x,y,z,nx,ny,nz,t,u,v)
    grain=6*noise(.27*x+.15*y,.27*z+.08*y)+4*noise(x*.09-y*.13,z*.13)
    a+=sat(grain)
    return lum(a,light)+sat(clip(1-light))*C([12,1,9])
def pin(x,y,k,line):
    x=x/k;y=y/k
    # club insignia 
    r=np.interp(y,[-80,-54,-51,-40,-27,-14,-3,9,17,23,32,39,45,49,51,52,80],
        [7,11,15,18,20,19,16,10,8,9,11,11,10,7,4,0,0])
    d=MX(abs(x)-r,MX(y-52,-53-y))
    d=MN(d,hypot(x,y-42)-10)
    if line:return MN(abs(d)-3.6,MX(d,MN(abs(y-16)-2.8,abs(y-24)-2.6)))
    return d
def shirt(name,x,y,z,nx,ny,nz,t,u,v):
    if name=='sleeve':
        a=blend(C([112,64,165]),C([149,93,197]),G(t-3,2.4))
        a=lum(a,1-.29*G(t,.26)+.09*G(t-.55,.35))
        a=lum(a,1-.12*G(u-.92,.05)*G(t-1.42,.92)+.065*G(u-.865,.044)*G(t-1.55,1.16))
        a=lum(a,1-.23*G(t-3.87,.25)-.43*S(t,5.0,6.2))
        a=lum(a,1+.095*G(t-4.36,.22)+.048*sin(u*22+1.4)*G(t-1.7,1.3))
        a=ink(a,[255,222,158],S(t,3.43,3.56)*S(t,3.98,3.86))
        return a
    p=(u-.75)*1400
    p=np.where(p<-700,p+1400,p)
    q=(u-.25)*1400
    q=np.where(q>700,q-1400,q)
    t1=cos((p+15)*2*pi/87.5)
    a=blend(C([116,65,165]),C([139,81,185]),S(t1,-.18,.18))
    d=abs(x)
    # short fold shadows at the waist and hem stitch
    r=z-615+13*cos(p*.028)+8*sin(q*.037+.4)
    f=G(abs(y),160)*S(t,1,3)
    a=lum(a,1+f*(.12*G(r-10,9)-.24*G(r+4,9)+.11*G(r+20,8)))
    a=lum(a,.75+.25*S(t,.6,2.2)-.13*G(t-2.24,.113)+.095*G(t-2.43,.106))
    a=lum(a,1-.14*G(abs(p)-225,22)*G(z-759,83)+.045*G(abs(p)-191,17)*G(z-789,76))
    pl=p+12
    a=lum(a,1-.38*G(pl,7)-.22*G(pl+4,15)+.13*G(pl-6,5))
    a=ink(a,[254,218,155],.99*S(abs(pl-2),4,1))
    # scalloped pocket and miniature bowling pin
    px=p-123;py=z-746
    py+=.044*px
    line=pin(px-7,py-59,.8,False)*.7
    a=lum(a,1-.39*G(line,6))
    color=blend(C([211,158,94]),C([255,240,191]),G(px-4,9))
    color=ink(color,[221,52,26],S(abs(py-75),6,3))
    a=blend(a,color,S(line,1.3,-.9))
    pocket=box(px,py-MX(0,-py)*.004*abs(px),53,44,8)
    a=lum(a,1-.44*G(pocket,6)-.12*G(pocket,14))
    a=blend(a,blend(C([112,56,154]),C([156,88,181]),S(py,-52,41)),S(pocket,1,-2))
    a=lum(a,1-.15*G(pocket+6,1.3)+.16*G(pocket+3,2))
    a=ink(a,[252,218,153],S(box(px,py-37,52,7,2),1,-2))
    for z0 in (575,648,721,794):
        m=p-11;n=z-z0
        radius=hypot(m,n)
        a=lum(a,1-.5*G(hypot(m-2,n+3),19))
        col=blend(C([212,153,91]),C([255,236,181]),S(n,-15,6))
        col+=sat(19*G(radius-11,2))
        col=ink(col,[120,73,40],G(radius-8,1)*.58+S(hypot(abs(m)-3,n),3.7,1.3))
        a=blend(a,col,S(radius,16,13))
    # felt back patch with embroidery round its edge
    X=q*.955;Y=z-752
    radius=hypot(x*1.024,Y) + 200*S(abs(q),150,189)
    a=lum(a,1-.47*G(hypot(X-1,Y+5)-110,7)-.15*G(radius-110,18))
    patch=blend(C([249,207,145]),C([255,232,182]),S(Y,-92,67))
    d=pin(X,Y,1.42,True)
    patch=lum(patch,1-.16*G(d-1,1.5))
    patch=ink(patch,[200,45,34],S(d,1.2,-.85))
    patch=lum(patch,1+.08*G(d+2,1.5))
    for cx,cy,k in [(61,3,23),(49,46,12),(49,-43,11)]:
        dx=abs(X)-cx;dy=Y-cy
        star=(abs(dx)**.65+abs(dy)**.65)**(1/.65)
        patch=ink(patch,[217,121,19],S(star,k+3,k-1))
        patch=ink(patch,[255,185,21],S(star,k-1,k-6)*S(dx,7,-9))
    dots=S(sin(arctan2(Y,X)*81),-.7,-.5)
    patch=lum(patch,1-(.18+.22*dots)*G(radius-98,1.8)-.14*G(radius-105,7)+.16*G(radius-104,3))
    a=blend(a,patch,S(radius,111,108))
    # open shirt, folded collar, warm reflected light under the chin
    h=abs(p)
    neck=MX(h-.858*(z-824),z-998)
    a=blend(a,blend(C([238,214,141]),C([199,182,110]),S(z,838,978)),S(neck,4,-.5))
    lapel=poly(h,z,[(0,822),(25,861),(74,913),(117,951),(227,941),(202,886),(121,904),(147,879),(78,858)])
    flap=seg(h,z,122,904,105,913)
    flap=MN(flap,seg(h,z,121,904,147,879))
    band=(11.38-t)*21
    dst=MN(lapel,MX(band,138-h))
    dst=MN(dst,MX((12.1-t)*25,117-h))
    dst=MN(dst,MX((12-t)*28,116-h-.18*(z-920)))
    a=lum(a,1-.47*G(dst-1,7)-.17*G(dst-8,12))
    collar=blend(C([252,224,163]),C([255,235,190]),G(dst+12,16))
    collar=lum(collar,1-.15*G(dst+7,1.6)-.21*G(flap,5)-.28*G(flap,2)+.1*G(dst+3,2))
    a=blend(a,collar,S(dst,1.4,-1.7))
    return a
def pants(x,y,z,nx,ny,nz,t,u,v):
    p=abs(x); a=blend(C([188,131,79]),C([221,163,98]),S(t,2,10))
    a+=sat(6*noise(p/17+y/11,z/12))
    a=lum(a,1-.29*G(t,1.23))
    a=lum(a,1-.17*G((u-.5)*420,2.8)*S(t,4,5))
    a=lum(a,1-.12*G(p-180,16)*G(z-281,81)+.073*G(p-125,42)*G(z-300,86))
    fold=z-386-(p-89)*.39+8*cos(p*.05)
    a=lum(a,1+G(p-75,61)*G(y+120,65)*(-.16*G(fold,10)+.10*G(fold-19,12)))
    # side welt pockets, fly and two rear darts
    d=seg(p,z,184,542,215,474)
    a=lum(a,1-.24*G(d,4)*S(-y,30,89))
    d=MN(seg(p,z,0,547,0,452),seg(p,z,0,452,0,420))
    fly=MN(seg(p,z,34,535,34,479),seg(p,z,34,479,8,460))
    a=lum(a,1-.28*G(d,4)-.16*G(fly,2)*S(-y,19,110))
    slot=seg(p,z,68,485,163,475)
    a=lum(a,1-S(y,50,112)*(.27*G(slot,5)-.1*G(slot-6,3)))
    # softly compressed folds at the knees
    q=z-236+14*sin((p-127)*.031)-.055*y
    a=lum(a,1+G(y+59,107)*(-.16*G(q,8)+.155*G(q-14,9)-.09*G(q+23,6)))
    a=lum(a,1-.34*G(t-10,.28)+.12*G(t-11,.4)-.17*G(t-14.8,.55))
    a=ink(a,[242,181,106],.38*S(t,10.4,11.2))
    a=lum(a,1-.55*G(t-14.85,1.01)-.08*G(t-12.13,.115))
    a+=sat(11*G(t-11.8,.13))
    return a
def shoes(x,y,z,nx,ny,nz,t,u,v):
    dx=abs(x)-128+.077*y
    p=(u-.25)*560
    # Two-tone leather, heel counter, saddle, piping, lacing and stacked rubber sole
    red=blend(C([178,40,32]),C([246,68,46]),S(z,23,72))
    ivory=blend(C([218,174,117]),C([255,233,183]),S(z,22,78))
    d=MN(y+139-.003*dx*dx,43-y+.30*(z-27))
    a=blend(ivory,red,S(d,2,-2))
    a=lum(a,1-.29*G(d,3)+.13*G(d+5,2))
    a=lum(a,1-.19*G(t-5.88,.32)+.135*G(t-5.48,.29))
    a+=sat(54*G(y-80,21)*G(t-3.26,.44)+32*G(y+34,39)*G(t-3.84,1.04))
    a=ink(a,[250,210,144],G(d+6,1.45)*S(cos(z*.6),-.6,-.4)*.95)
    a=lum(a,1-.21*G(dx,2.3)*S(y,-130,-171))
    a+=sat(117*G(p+19,20)*G(t-4.47,.34)+28*G(p-29,26)*G(t-4.32,.39))
    # tongue and red eyestays
    d=box(p,t*29-79,56,29,11)
    a=lum(a,1-.31*G(d,4))
    a=blend(a,red,S(d,3,0))
    a=blend(a,ivory,S(d+18,3,0))
    for k in (2.28,2.87,3.48):
        dy=(t-k)*29+.0034*p*p
        eye=hypot(abs(p)-42,dy)
        a=ink(a,[81,39,20],S(eye,8,4))
        dd=hypot(MX(abs(p)-42,0),dy)
        a=lum(a,1-.46*G(dd,10))
        a=blend(a,blend(C([213,161,90]),C([255,243,209]),S(dy,4,-3)),S(dd,6,3))
    a=ink(a,[97,128,49],S(t,1.31,.95))
    a=lum(a,1-.38*G(t-1.18,.19))
    a=ink(a,[246,196,126],S(t,6.41,6.82))
    a=lum(a,1-.37*G(t-6.35,.23))
    a=lum(a,1+.21*G(t-7.08,.36))
    a=ink(a,[85,47,34],S(t,7.75,8.25))
    return a
