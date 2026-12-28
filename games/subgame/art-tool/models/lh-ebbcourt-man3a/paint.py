"""Hand-authored surface painting. All coordinates and brush widths in mm, colours in sRGB."""
import numpy as np
from numpy import cos,sin,exp,minimum as low,maximum as high,pi,sqrt,arctan2
def sat(t):return np.clip(t,0,1)
def s(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def g(x,w):return exp(-(x/w)**2)
def dab(x,y,w,h):return g(x,w)*g(y,h)
def rgb(c):return np.asarray(c,'f')
def col(x):return np.asarray(x,'f')[...,None]
def mix(a,b,mask):return rgb(a)+(rgb(b)-rgb(a))*col(mask)
def inside(d,r=1.2):return s(r,-r,d)
def ellipse(x,y,w,h,r=1.2):return inside((sqrt((x/w)**2+(y/h)**2)-1)*min(w,h),r)
def colour(tag,data):
    x,y,z,nx,ny,nz,occ,u,v,t=data.T
    X=abs(x);Y=abs(y)
    # broad sky key, warm sand and cooler contact shadows
    n=1/sqrt(nx*nx+ny*ny+nz*nz)
    nx=nx*n;ny=ny*n;nz=nz*n
    front=s(0,-60,y)
    light=nz*.76-ny*.32-nx*.29
    l=light*.44+.23*nz+.20*abs(ny)-.08
    rim=(abs(nx)**6)*s(-.7,.5,nz)*.6
    skin=rgb((239,160,105))+col(l)*rgb((57,77,71))+col(high(0,light)**3)*rgb((4,13,17))
    skin+=col(rim)*rgb((15,20,25))
    skin=mix(skin,[130,48,65],sat(occ*1.07+.08*s(.2,-.6,nz)))
    if tag=='skin':
        C=portrait(skin,x,y,z,nx,ny,nz,occ)
    elif tag=='ear':
        blush=s(0,1,t)
        C=mix(skin,[236,102,66],blush*.45)
        C=mix(C,[144,53,43],s(2.15,4,t)*.73)
        C+=col(g(t-2,.57))*rgb([23,29,15])
        C+=col(g(t-3.03,.35)*g(u-.1,.68))*rgb([19,20,12])
        C+=col(dab(u-.22,v+.21,.54,.32)*s(2,3,t))*rgb([37,32,21])
    elif tag.startswith('curl') or tag=='hair':
        C=coif(x,y,z,nx,ny,nz,occ,tag,u,v,t)
    elif tag in ['top','hem','collar']:
        C=jersey(x,y,z,l,occ,tag,skin,u)
    elif tag=='short':
        C=trunks(x,y,z,l,occ,u)
    elif tag=='band':
        j=z-(X-286)*.133
        C=rgb([255,228,181])+col(l)*rgb([34,59,68])
        C-=col(s(746,718,j)*.5+g(j-732,3)*.6+g(j-774,2)*.45)*rgb([41,76,60])
        a=arctan2(y+8,X-287+(j-754)*.15)
        C+=col(sin(a*52)*s(735,739,j)*s(770,767,j)*.6+g(j-738,2)+g(j-777,2))*rgb([12,13,14])
    else:
        C=skin
        if tag=='neck':C=mix(C,[129,54,54],s(1318,1365,z)*.49)
        if tag=='arm':
            C+=col(g(z-1239,70)*s(.4,.85,abs(nx)))*rgb([11,14,9])
            C+=col((g(z-1101,49)*s(0,-48,y)+g(z-915,39)*s(-1,-49,y)))*rgb([13,15,12])
            C-=col(g(z-1000,23)*s(-5,-32,y))*rgb([12,16,11])
            C=mix(C,[218,97,62],g(z-980,46)*(.16+.17*s(0,33,y)))
            C-=col(g(z-720,24)+g(z-774,20))*rgb([20,39,32])
        if tag in ('hand','finger'):
            C=mix(C,[226,111,82],.26)
            C+=col(sin(y*.249)*g(z-624,17)*.5)*rgb([19,16,15])
            if tag=='finger':
                C=mix(C,[255,199,161],s(.42,.75,v)*g(t-.82,.14)*.86)
                C-=col(g(t-.49,.06))*rgb([15,20,14])
        if tag=='leg':
            C-=col(s(409,488,z))*rgb([34,54,43])
            C+=col(dab(X-111,z-332,27,57)*s(4,-43,y))*rgb([8,13,12])
            C-=col(g(z-391,19)*s(-2,-47,y))*rgb([8,12,9])
            C+=col(dab(X-127,z-332,36,53)*s(8,54,y))*rgb([9,13,11])
            C+=col(dab(X-111,z-421,38,32)*s(0,-54,y))*rgb([13,17,14])
            C-=col(g(z-405,22)*s(0,41,y))*rgb([13,22,12])
            C=mix(C,[218,100,70],g(z-418,40)*.13)
        if tag in ('foot','sole'):
            C=mix(C,[223,121,75],s(16,0,z)*.52)
            q=X-144+(y+138)*.12
            for i,(center,w) in enumerate([(-43,15),(-16,11),(6,10),(26,9),(44,9)]):
                h=q-center
                length=y+137-i*i*.97
                a=s(22,-17,length)*s(1,10,z)
                C-=col(g(h+w,3.6)*a)*rgb([69,62,48])
                C+=col(g(h,w*.7)*a)*rgb([22,21,19])
                C=mix(C,[255,210,169],ellipse(h,length+13,w*.6,6,2)*s(14,27,z)*.73)
    # delicate dry pigment noise
    return C+col(sin(1.42*x+3.18*z+sin(3.61*y))*cos(4.21*z-2.34*y-1.35*x))*2.1
def portrait(C,x,y,z,nx,ny,nz,occ):
    a=abs(x); m=s(-14,-80,y)
    C=mix(C,[255,192,133],.11*m)
    C+=col(m*dab(a-40,z-1550,100,100))*rgb([9,6,4])
    C+=col(m*dab(a,z-1396,46,18))*rgb([11,23,18])
    C-=col(m*g(z-1620,33))*rgb([19,37,24])
    # rosy cheek pads
    glow=dab(a-98,z-1479,40,28)
    C=mix(C,[255,97,74],m*glow*.7)
    C+=col(m*dab(a-90,z-1493,27,8))*rgb([9,13,8])
    for dx,dz,w in [(83,1482,2.4),(96,1487,2.1),(107,1480,2.25),(92,1476,1.6)]:
        C=mix(C,[179,71,53],ellipse(a-dx,z-dz,w,w,.9)*m*.65)
    # socket and brow
    h=a-68
    q=z-1535-.033*h
    C=mix(C,[155,63,47],m*dab(h,q-15,49,32)*.69)
    C+=col(m*dab(h,q+21,31,10))*rgb([15,18,13])
    arc=1586+10*g(h-11,32)+3.3*np.sign(x)-.0028*(h+3)**2
    b=z-arc
    taper=10.6-5*s(5,45,h)
    brow=(abs((h+1)/43)**5.2+abs(b/taper)**2.6)**.39
    C=mix(C,[134,56,33],s(1.58,.83,brow)*m*.43)
    C=mix(C,[38,23,35],s(1.12,.92,brow)*m)
    C+=col(m*s(.94,.6,brow)*g(b-4,3.2))*rgb([19,14,12])
    # dark tapering lid and warm sclera
    k=h/41.5; top=27*high(0,1-k*k)**.74
    bot=-20*high(0,1-k*k)**.68
    insideX=abs(h)-41.5
    outline=high(insideX-3,high(q-top-6.1,bot-q-2.3))
    C=mix(C,[107,49,42],m*inside(outline-2,3)*s(44,39,abs(h)))
    C=mix(C,[45,24,33],m*inside(outline)*s(44,40,abs(h)))
    C=mix(C,[139,68,48],m*g(q-top-12,1.8)*s(37,19,abs(h+3))*.52)
    C+=col(m*g(q-top-8,2.8)*s(37,20,abs(h)))*rgb([23,14,6])
    eye=inside(high(insideX,high(q-top,bot-q)),1.15)*m
    scl=rgb([255,250,231])-col(s(-16,-1,q-top))*rgb([52,70,69])-col(abs(k).clip(0,1)**3)*rgb([16,34,28])
    C+=col(m*g(q-bot+5,2.8)*s(40,24,abs(h)))*rgb([22,27,12])
    C=mix(C,scl,eye)
    # iris, corneal reflection
    d=h+3.5; e=q-2
    r=sqrt(d*d+e*e)
    iris=mix([63,26,30],[215,111,41],s(10,-20,e))
    iris+=col(g(r-19,3)*s(0,-20,e))*rgb([43,49,13])
    iris+=col(cos(arctan2(e,d)*19)*s(13,21,r))*rgb([6,5,3])
    iris=mix(iris,[32,19,28],s(21,24,r))
    iris=mix(iris,[27,17,30],inside(r-14.7,1))
    iris+=col(g(e-10,8)*s(25,17,r))*rgb([11,9,16])
    C=mix(C,iris,eye*inside(r-25.5))
    C=mix(C,[255,255,244],ellipse(d+8*np.sign(x),e-10,6.7,7,.85)*eye)
    C=mix(C,[255,235,186],ellipse(d-10*np.sign(x),e+10,3,3,1)*eye)
    # little nose bridge, nostrils
    C=mix(C,[246,117,76],m*dab(a,z-1482,26,18)*.55)
    C+=col(m*dab(x+3,z-1498,15,9))*rgb([19,41,25])
    C+=col(m*dab(x+5,z-1497,6,3))*rgb([16,40,36])
    C=mix(C,[143,53,40],m*ellipse(a-13,z-1478-.18*(a-13),5.5,2.9,1.4)*.87)
    C-=col(m*dab(a,z-1472,21,5))*rgb([11,22,16])
    # open grin, upper teeth and tongue
    k=a/63
    T=1451+7*k*k+1.9*g(a-20,17)+x*.016
    B=1408+49*k**2.18+x*.016
    D=high(a-63,high(z-T,B-z))
    C=mix(C,[204,80,60],m*s(17,0,D)*.6)
    C+=col(m*g(z-B+7,3.2)*g(a,27))*rgb([27,44,31])
    C=mix(C,[118,38,35],m*inside(D-2,1.7))
    mouth=m*inside(D,.9)
    C=mix(C,mix([61,19,31],[143,45,46],s(1454,1413,z)),mouth)
    C=mix(C,[243,103,92],mouth*ellipse(x,z-1402,40,19))
    C+=col(mouth*dab(a,z-1417,20,4))*rgb([26,26,24])
    C=mix(C,[85,30,36],mouth*inside(1432+16*k*k-z,4)*.42)
    tooth=inside(high(1436+14*k*k-z+0.75*cos(x*.34),high(z-T+2,a-54)),1.5)
    teeth=rgb([255,250,228])-col(s(-11,-1,z-T))*rgb([47,67,48])-col(s(24,55,a))*rgb([26,35,40])
    C=mix(C,teeth,tooth*mouth)
    C=mix(C,[116,39,35],ellipse(a-60,z-1456-.018*x,5.7,4.7,2)*m)
    C-=col(m*dab(a-63,z-1455,9,8))*rgb([15,19,12])
    # taper to nape
    boundary=np.interp(y,[-200,-155,-130,-94,-72,-59,-47,-35,-5,38,66,112,136,158,190],[1630,1624,1631,1616,1597,1574,1509,1519,1510,1470,1452,1419,1410,1402,1399])
    boundary+=.6*sin(y*.82)+.83*cos(x*.52)+1.1*cos(x*.22)+3*sin(x*.058)
    boundary-=15*g(x+23,19)*m
    boundary+=g(y+2,39)*14
    C-=col(g(z-boundary+3,12))*rgb([17,32,19])
    H=coif(x,y,z,nx,ny,nz,occ,'scalp',None,None,None)
    return mix(C,H,s(-2.1,1.9,z-boundary))
def coif(x,y,z,nx,ny,nz,occ,tag,u,v,t):
    a=arctan2(x,y)
    phase=a*13+(z-1470)*.032+sin(z*.03+a*4)*.43
    if tag.startswith('curl'):
        ang=arctan2(u,-v)
        phase=ang*4+sin(t*5)*.74+u*.5
        grooves=(.5+.5*cos(phase))**2
        streak=(cos(phase*3+.7)+cos(phase*5+v)+sin(phase*8))*.33
        base=s(0,.38,t)
        silk=g(t-.54+.075*sin(phase)+u*.12,.20)
    else:
        grooves=(.5+.5*cos(phase))**2
        streak=(cos(phase*3+.7)+cos(phase*5+cos(a))+sin(phase*9))*.33
        base=.69+.3*s(1490,1570,z)
        silk=g(z-1596+18*cos(a*3+.2),32)
    l=.44+.32*nz-.15*ny-.16*nx+.3*silk
    C=mix([20,15,30],[60,59,79],sat(l))
    C+=col((grooves-.5)*base+streak*.43)*rgb([20,18,18])
    C+=col(silk*base*(.25+grooves+.7*streak)*sat(l))*rgb([34,29,30])
    C+=col(s(.5,.95,nz))*rgb([13,9,7])
    C=mix(C,[13,9,20],sat(occ+.33*(1-base)))
    C+=col(s(1546,1410,z))*rgb([19,6,0])
    if tag=='scalp':
        # shadow at the fade, layered thick brush locks
        fade=s(1553,1452,z+18*cos(a*2))
        C=mix(C,[62,37,45],fade*.52)
        C-=col(g(z-1611+14*cos(a*3),18))*rgb([7,8,9])
        C+=col(g(z-1588-14*cos(a*3),19)*(sin(phase*.72)+.3*sin(phase*6)))*rgb([9,9,9])
        C+=col(cos(phase*8+cos(z*.087)))*rgb([1.7,1.5,1.6])
    return C
def seam(C,h,wide=1):
    d=h/wide
    return C-col(g(d,2)+.38*g(d,7))*rgb([32,30,22])+col(g(d-4,2))*rgb([26,24,22])
def tuck(C,line,w,strength):
    return C+col((g(line-w,w*.95)-.97*g(line+w*.37,w*.72)-.23*g(line+w,w*1.7))*strength)*rgb([35,26,21])
def crest(x,z):
    r=sqrt(x*x+z*z)
    corona=low(inside(r-28),inside(3-z+4*cos(x*.10)-x*.13))
    corona*=s(11,16,r)
    a=arctan2(x,z)
    for i in range(-3,4):
        corona=high(corona,inside(abs(a-.479*i)*42-4.4*(1-abs(r-43)/10)))
    for j in range(2):
        h=x-j*3
        d=z+6+j*12-5*sin((h-2)*.084)
        corona=high(corona,inside(abs(d)-5.6*(1-(h/(49-7*j))**2)))
    return corona
def jersey(x,y,z,l,occ,tag,skin,u):
    a=abs(x)
    ang=arctan2(x,-y)
    C=rgb([248,75,47])+col(l)*rgb([78,62,39])
    C+=col(g(z-1152,96))*rgb([15,19,8])
    C-=col(occ)*rgb([133,84,32])
    C+=col(sin(x*.06-z*.082+sin(x*.027)+1.2*sin(z*.05)))*rgb([3,3.4,1.5])
    C+=col(sin(x*1.95)*sin(z*1.74))*rgb([7,7,7])
    ivory=rgb([255,230,189])+col(l)*rgb([41,59,61])-col(occ)*rgb([89,99,82])
    for j in (-1,1):
        a1=j*x
        C=tuck(C,z-951-j*18+.29*a1-6*cos(x*.041),17,s(-78,113,a1)*.85)
        C=tuck(C,z-883-.155*a1+6*sin(x*.033+j),13,s(-24,123,a1)*.82)
    C=tuck(C,z-914-.23*x+5*cos(x*.03),18,.68*g(x-5,135))
    C=tuck(C,z-1100-(a-92)*.34,12,s(100,198,a)*.48)
    # soft rolls around the borders
    h=z-(1068-16*(sin(ang)**2)+5*sin(ang+.1))
    C-=col(g(h+21,10)+g(u-858,7)+g(u-1324,6))*rgb([44,25,19])
    C=mix(C,ivory,inside(abs(h)-16))
    C+=col(g(h-13,3))*rgb([8,18,21])
    C=seam(C,h+16,.72)
    if tag=='hem' or tag=='collar':
        C=ivory+col(g(u-850,4)-g(u-827,4))*rgb([19,25,23])
    C=mix(C,ivory,s(1317,1323,u))
    C-=col(g(u-1315,3.7))*rgb([38,20,15])
    # scooped openings
    d=a-(117+45*s(1278,1113,z)+47*s(1176,1122,z))
    C-=col(g(d+12,5.6)*s(1319,1300,u))*rgb([46,29,14])
    C=mix(C,ivory,s(-11,-8,d))
    C=mix(C,skin-col(g(d,8))*rgb([23,31,16]),s(-1,1,d))
    C=mix(C,ivory,crest(x,z-1197)*s(0,70,y))
    return C
def wave(x,z):
    # Curled wave and foam cap taper towards the centre seam.
    w=inside(abs(z-(36+17*sin(.029*x+.36)))-11.8*s(-165,0,x))*s(23,4,x)
    for k in range(40):
        u=k/39
        a=u*4.61
        d=42-31*u
        X=32-d*cos(a+.96);Z=13+d*sin(a+.96)+12*s(1,3,a)
        w=high(w,ellipse(x-X,z-Z,12-6*u,12-6*u))
    return w
def trunks(x,y,z,l,occ,u):
    a=abs(x);q=a-111
    C=rgb([131,31,61])+col(l)*rgb([75,42,51])
    C-=col(occ)*rgb([78,32,26])
    C-=col(g(u-820,37))*rgb([57,22,21])
    C+=col(.42*sin(q*.087+.9*sin(z*.032))+.54*cos(y*.059+x*.018))*rgb([15,7,10])
    back=s(-6,7,y)
    # fly, panel stitching and creases
    C-=col(g(x,13)*s(640,700,z))*rgb([22,10,13])
    C+=col(g(a-6,2)*s(642,689,z))*rgb([35,19,13])
    C=tuck(C,z-698-.42*a+14*back,15,.78*g(a-73,64))
    C=tuck(C,z-801+.37*a+17*back,17,.56*g(a-89,83))
    C=tuck(C,z-667-.08*a,9,.45*g(a-32,45))
    D=arctan2(q,abs(y-4))
    coord=D*98
    hem=z-490-7*sin(arctan2(y,q))+q*.03
    C=seam(C,u-500,.93)
    C+=col(g(u-490,4))*rgb([20,9,7])
    # big wave curling towards inside of leg
    A=-coord
    W=wave(A,hem-36)
    W=high(W,ellipse(A-76,hem-71-.7*(A-76),4,6))
    C=mix(C,rgb([247,116,94])+col(l)*rgb([63,57,44])-col(occ)*rgb([63,54,53]),W*.97)
    w=inside(abs(hem-24+6*cos(A*.054+.5)-5*sin(A*.028))-6.1)
    C=mix(C,rgb([232,81,81])+col(l)*rgb([62,42,43]),w*.93)
    y1=y-(5+3*sin(z*.033))
    side=s(127,187,a)
    C-=col(g(y1,20)*side)*rgb([38,16,17])
    C=mix(C,rgb([255,220,169])+col(l)*rgb([34,45,42]),inside(abs(y1)-5.3)*side)
    C=mix(C,rgb([241,115,98])+col(l)*rgb([48,48,35]),inside(abs(abs(y1)-12)-1.9)*side)
    return C
