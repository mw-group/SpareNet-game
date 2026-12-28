"""Spatial colour bake for the flat renderer. Dimensions in mm, colours in sRGB."""
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,arctan2 as atan,maximum as mx,minimum as mn,hypot as hyp
def clip(x):return np.clip(x,0,1)
def ease(a,b,t):
    w=clip((t-a)/(b-a))
    return w*w*(3-2*w)
def soft(x,s=1.35):return ease(-s,s,x)
def ga(x):return exp(-x*x)
def rgb(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),dtype='f')
    return np.asarray(c,dtype='f')
def mix(a,b,f):
    f=clip(np.asarray(f))[...,None]
    return rgb(a)*(1-f)+rgb(b)*f
def add(a,b,f):return rgb(a)+rgb(b)*np.asarray(f)[...,None]
def oval(a,b,rx,ry,s=1):return soft((1-hyp(a/rx,b/ry))*min(rx,ry),s)
def fog(x,y,r,h):return ga(x/r)*ga(y/h)
def seg(x,y,a,b,c,d,w=1,s=1):
    t=clip(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2))
    return soft(w-hyp(x-a-t*(c-a),y-b-t*(d-b)),s)
def shine(nx,ny,nz,u=-.38,v=-.72,w=.6,power=15):
    return clip((nx*u+ny*v+nz*w)/hyp(hyp(u,v),w))**power
def surface(tag,g,p):
    x,y,z,nx,ny,nz,ao=p.T
    h=abs(x)
    nx,ny,nz=np.array([nx,ny,nz])/mx(hyp(hyp(nx,ny),nz),.01)
    # broad painted top light, warm sand bounce, cool fill
    L=clip(.53+.42*nz-.16*nx-.135*ny+.16*abs(ny))
    occ=1-ao
    shade=clip(L-.68*occ)
    amb=clip(.47+.63*L-.59*occ)
    spec=shine(nx,ny,nz,power=19)+shine(nx,ny,nz,.6,.7,.42,22)*.78
    rim=shine(nx,ny,nz,.88,.12,.43,14)
    noise=sin(x*12.9898+y*78.233+z*1.761)*43758.545
    noise=(noise-np.floor(noise)-.5)
    skin=mix('532332','a75635',ease(-.17,.66,L-.84*occ))
    skin=mix(skin,'dc8852',.9*ease(.5,1.2,L-.84*occ))
    skin=add(skin,[38,30,22],spec*.62+rim*.52+noise*.134+shine(nx,ny,nz,-.73,.46,.4,23)*.6)
    skin=mix(skin,'521f2b',.65*occ)
    if tag=='skin':
        col=complexion(skin,x,h,y,z,nx,ny,nz)
        # shaped hairline and temple curls
        v=atan(h,-y)
        line=np.interp(v,[0,.38,.60,.82,.95,1.02,1.13,1.22,1.43,1.68,2.05,2.58,3.14],[1612,1618,1613,1595,1570,1541,1510,1463,1462,1432,1399,1383,1372])
        line+=4*sin(v*17)+3*sin(v*23+x*.02)
        d=z-line
        col=mix(col,'5c241f',.55*ga((d+1)/10))
        col=mix(col,hair(tag,g,x,y,z,nx,ny,nz,L,occ,noise),soft(d,1.6))
    elif tag in ('bang','puff'):col=hair(tag,g,x,y,z,nx,ny,nz,L,occ,noise)
    elif tag=='flower':
        r=(x-148)*.722+(y+101)*.692
        v=(z-1559)*.935-.355*((x-148)*.692-(y+101)*.722)
        l=hyp(r,v);a=atan(v,r)
        t=sin((a-.58)*5+.022*l)
        u=l+5*t
        col=mix('c3320b','ffa406',ease(7,30,u))
        col=mix(col,'fff87a',ease(24,52,u))
        col=mix(col,'fffde2',ease(38,58,u))
        col=add(col,[15,28,12],.52*t+.22*cos(a*24+l*.05)+.2*cos(a*35)-1.1*occ)
        col=mix(col,'ffce23',soft(11-l))
        col=add(col,[30,63,91],fog(r+2,v-4,6,4))
    elif tag=='ear':
        u=(h-181)*.61+(y+48)*.79
        v=z-1457
        col=mix(skin,'c96240',.32)
        k=hyp((u-.22*v)/17,v/29)
        col=mix(col,'8a3327',.87*ease(1.1,.67,k))
        col=mix(col,'ffa46d',.66*ga((k-1.22)/.24))
        col=mix(col,'e0714c',.86*fog(u+10,v+7,13,16))
        col=mix(skin,col,ease(157,182,h))
    else:
        col=kit(tag,g,skin,x,h,y,z,nx,ny,nz,L,occ,noise,spec)
    return col
def complexion(skin,x,h,y,z,nx,ny,nz):
    # luminous central face planes, under-chin occlusion, sun on cheekbones
    c=skin.copy()
    c=mix(c,'cf6f40',.29*fog(h,y+160,120,60))
    c=add(c,[21,17,9],fog(h-85,z-1479,43,22)+fog(h,z-1370,49,15)+fog(h,z-1559,36,51))
    c=mix(c,'d34537',.45*fog(h-102,z-1459,43,25))
    c=mix(c,'ff9960',.56*fog(h-101,z-1473,25,7))
    for a,b,r in [(84,1463,2.4),(94,1456,2.9),(105,1462,2.3),(111,1453,2.2),(75,1454,2)]:
        c=mix(c,'8b3826',.62*oval(h-a,z-b,r,r,1.1))
    # lids, lashes, sclera
    u=h-67;v=z-1507-.075*u
    c=mix(c,'7d3026',.75*fog(u,v-21,52,25))
    a=u/39
    top=30*mx(0,1-a*a)**.67
    bot=-21*mx(0,1-a*a)**.65
    c=mix(c,'752c23',.66*ga((v-top-13)/2)*ease(1,.6,abs(a)))
    c=mix(c,'ffb46e',.6*ga((v-top-16)/3)*ease(1,.55,abs(a)))
    c=mix(c,'863226',.6*ga((v-bot+3)/5)*ease(1.16,.63,abs(a)))
    c=mix(c,'ffbc80',.52*ga((v-bot+7)/3)*ease(1.04,.64,abs(a)))
    white=soft(mn(39-abs(u),mn(top-v,v-bot)),1.3)
    eye=mix('fff7de','cb998d',.76*ease(13,0,top-v)+.36*ease(25,39,abs(u)))
    # caramel irises with dark limbal ring
    ix=u+7;iy=v-1
    rad=hyp(ix,iy);theta=atan(iy,ix)
    iris=mix('2d1318','a74b20',ease(8,-21,iy))
    iris=add(iris,[72,53,20],ga((rad-18)/4)*ease(0,-18,iy)*(.8+.12*sin(23*theta)))
    iris=mix(iris,'27141b',ease(20,23,rad))
    iris=mix(iris,'170f19',soft(14-rad,.8))
    iris=mix(iris,'190c13',.52*ease(1,18,iy))
    eye=mix(eye,iris,soft(25-rad,1))
    eye=mix(eye,'76576a',.44*fog(ix+np.sign(x)*10,iy-10,10,7))
    eye=mix(eye,'fffef8',oval(ix+np.sign(x)*8,iy-11,6,6))
    eye=mix(eye,'fff9d8',oval(ix-np.sign(x)*10,iy+8,2.8,2.8))
    c=mix(c,eye,white)
    w=4+ease(-39,25,u)*6
    top2=34*mx(0,1-(u/42)**2)**.63
    lash=soft(mn(42-abs(u),mn(v-top+2,top2+w*.55-v)))
    for j in range(3):
        q=clip((u-(22+j*5))/(17+j*2))
        edge=26-j*7+q*2+q*q*(17-j*1.6)
        lash=mx(lash,soft(mn((u-24-j*5),5.7-q*7-abs(v-edge)),.95))
    c=mix(c,'2a1014',lash)
    # thick expressive brows, tapered outer tail
    b=(h-69)/42
    mid=1571+11*(1-b*b)-4*b+2*np.sign(x)
    thick=(9.5-4*b)*mx(0,1-b*b)**.42
    c=mix(c,'85402b',.5*ga((z-mid+6)/(thick+5))*ease(1.2,.8,abs(b)))
    c=mix(c,mix('31171a','542421',ease(-6,8,z-mid)),soft(mn(42-abs(h-69),thick-abs(z-mid))))
    # nose, rounded wings
    c=mix(c,'963825',.63*fog(h,z-1453,33,9))
    c=mix(c,'ec8550',.85*fog(h,z-1468,17,12))
    c=mix(c,'ffc486',.82*fog(x+4,z-1470,10,4))
    c=mix(c,'ffb570',.62*fog(h-21,z-1460,7,4))
    c=mix(c,'652123',.95*oval(h-14,z-1454+((h-14)/3.8)**2,5.7,2.5,1.3))
    # smile opening and lip volume
    q=h/62
    upper=1427+6*q**3-1.5*ga(h/8)
    lower=1390+43*q**2.28
    c=mix(c,'883125',.78*fog(h-60,z-1430,10,9))
    c=mix(c,'943226',.65*ga((z-lower+12)/5)*ease(.79,.29,q))
    c=mix(c,'be4031',.96*soft(mn(mn(upper+7+3*ga((h-14)/10)-z,z-lower+10),61-h),3))
    c=mix(c,'ff8158',.96*ga((z-lower+5)/6)*ease(.91,.37,q))
    c=mix(c,'ffc191',.84*fog(h,z-1385,16,2.8))
    mouth=mix('370f18','751c22',ease(1424,1389,z))
    tongue=1404-11*(h/32)**2
    mouth=mix(mouth,mix('ff8269','c73b42',ease(1390,1404,z)),soft(tongue-z))
    teeth=1411+10*(h/49)**2+.85*cos(h*.31)
    tooth=mix('fff8dc','dc9c80',.8*ease(11,-1,upper-z)+.6*ease(27,51,h))
    mouth=mix(mouth,tooth,soft(mn(z-teeth,52-h)))
    mouth=mix(mouth,'4c1419',ease(43,61,h)*.63)
    c=mix(c,mouth,soft(mn(62-h,mn(upper-z,z-lower)),1.2))
    c=mix(c,'61201e',oval(h-60,z-1431,4,4))
    return mix(skin,c,ease(-66,-116,y))
def hair(tag,g,x,y,z,nx,ny,nz,L,occ,noise):
    if tag=='skin':
        a=atan(x,45-y)
        flow=atan(x,1620-z)
        w=26*flow+(.009*y+.006*x)+.56*sin(flow*7+y*.017)
        w=18*atan(x,1640-z)+.018*y+1.10*sin(atan(x,1640-z)*5+.03*y)+.46*sin(atan(x,1640-z)*9+.027*z)
        w=np.where((y<0)&(z>1570),18*a+.012*z+.46*sin(.05*z+a*4),w)
        deep=cos(w)*.68+.17*sin(2*w);t=w*1.7
    elif tag=='bang':
        j=np.array([int(a[-1]) for a in g])
        a=np.array([-1.13,-.53,.07,.775])[j]
        u=x*cos(a)+y*sin(a)
        v=z-np.array([1636,1659,1653,1655])[j]
        r=hyp(u,v)
        t=atan(v,u)+r*.039
        w=t+r*.061+.84*sin(.044*v+u*.024)+j*1.64
        deep=cos(w)
    else:
        a=atan(x,z-1644)
        r=hyp(x,z-1644)
        w=7*a+.017*y-.022*r+sin(r/24+a*4)
        t=w+2.2*sin(3*a+r*.051)+r*.11
        deep=cos(w)*.66+cos(t)*.48
        # coils twisting around the bun
        for cx,cz,rad in [(-71,56,57),(20,76,55),(83,29,55),(-14,-9,67),(-87,-38,60),(-20,-86,54),(64,-54,64)]:
            u=x-cx;v=z-1650-cz
            l=hyp(u,v)
            a=atan(v,u)+l*.108
            b=ease(rad,rad*.62,l)*ease(160,210,y)
            deep=deep*(1-b)+(cos(a)*.74-.45*ga((l-rad*.79)/10))*b
            w=w*(1-b)+a*b
    strands=sin(11*w+.4*sin(6*t))*.38+.28*sin(17*w+sin(t*5))+.17*cos(33*w+t)
    shineband=ga((deep-.26)/.44)*ease(.4,.8,L)
    c=mix('1d101b','542924',clip(L+.12*deep-.9*occ))
    c=add(c,[16,10,6],.76*deep+.43*strands+noise*.22)
    c=mix(c,'150e18',.55*ga((deep+1)/.27)+.68*occ)
    c=add(c,[35,25,18],.54*shineband+shine(nx,ny,nz,-.55,-.58,.61,14)*.8+shine(nx,ny,nz,.51,.65,.58,12)*.61)
    c=add(c,[42,27,18],ga((deep-.64)/.34)*(.7*L+.18*strands)*clip(1-occ*1.6))
    if tag=='bang':
        glint=ga((v+3-.32*u-14*cos(u*.052))/12)
        c=add(c,[43,28,18],glint*(.72+.21*strands)*clip(.5+deep))
    if tag=='skin':
        c=add(c,[24,19,12],ga((z-1515+16*cos(.044*x))/21)*clip(.55+deep)*ease(0,90,y))
    return c
def crease(u,v,x,y,width,tilt,length,curve=0):
    d=v-y-tilt*(u-x)-curve*(u-x)**2
    return (ga((d-width)/(width*1.35))*.84-ga((d+width*.65)/width))*ga((u-x)/length)
def kit(tag,g,skin,x,h,y,z,nx,ny,nz,L,occ,noise,spec):
    # fitted welt edging and knit bindings
    if tag=='hand':
        skin=mix(skin,'f78b56',.24*ease(667,601,z))
        v=.475*(h-292)+.88*(y+4)
        facing=nx*np.sign(x)*.88-ny*.475
        for i,dz in enumerate([54,70,79,71]):
            u=v-(1.5-i)*28.9
            w=z-(636+3*i-dz)
            s=oval(u,w,6.1,7.4,2.4)*ease(.4,.73,facing)
            skin=mix(skin,'e39172',.73*s)
            skin=add(skin,[29,22,13],fog(u+1,w-3,3.5,2.7)*s)
            skin=mix(skin,'853a2c',.48*ga((w-19)/2.1)*ga(u/7)*ease(.4,.7,facing))
        return skin
    S=clip(.8*L-.8*occ+.1)
    cream=mix('99513e','fff1c8',ease(-.07,.83,S))
    cream=add(cream,[17,15,17],spec+noise*.53)
    if tag in ('leg','trunk','arm'):
        if tag=='leg':
            cloth=(z>479)|np.char.startswith(g,'hem.')|np.char.startswith(g,'shorts.')
            skin=mix(skin,'ae3b30',.32*ga((z-412)/42))
            skin=mix(skin,'74262b',.53*ease(405,462,z))
            skin=add(skin,[24,16,16],fog(h-113,z-416,40,22)*ease(0,-55,y))
            # toe separations and a warm edge on the sole
            foot=h-128+.13*(y+43)
            for a,b in [(-19,-125),(3,-121),(21,-116),(36,-103)]:
                u=foot-a+.17*(y-b)
                skin=mix(skin,'762b22',ease(b,b-23,y)*ga(u/3.2)*.74)
                skin=add(skin,[27,23,18],ga((u-6)/5)*ease(b,b-22,y)*ga((z-30)/14))
            for c,d,w in [(-33,-147,9),(-8,-156,7),(11,-153,6),(29,-143,5),(42,-115,4)]:
                nail=oval(foot-c,y-d,w,9,3)*ease(.22,.72,nz)
                skin=mix(skin,'eea072',.65*nail)
            skin=mix(skin,'ec9768',.65*ease(21,5,z))
        if tag=='arm':
            d=z-750-.12*(h-282)
            a=atan(h-281,3-y)
            band=add(cream,[12,12,12],cos(38*a+.13*d)*.5+noise*.98)
            band=mix(band,'cf7541',.81*ga((abs(d)-24)/2.3)+.49*ga((abs(d)-18)/1.7))
            band=add(band,[21,20,17],ga((abs(d)-29)/3))
            skin=mix(skin,'8d3428',.67*ga((abs(d)-38)/7))
            skin=mix(skin,band,soft(36-abs(d)))
            skin=mix(skin,'b34431',.27*ga((z-987)/33))
            skin=add(skin,[25,15,12],ga((z-1238)/50)*ga((h-210)/40))
            return skin
        if tag=='trunk' or tag=='leg':
            # Board shorts. Panelling is drawn around the thighs in polar coordinates.
            t=atan(y+3-9*ease(689,795,z),h-111)
            yoke=z-5*sin(t*3+.6)*ease(674,467,z)
            val=S-.26*ease(785,850,z)+.07*cos(5*t-.008*z)
            val-=.21*ease(75,0,h)
            val+=.27*crease(h,z,52,703,10,.53,60,-.002)*ease(0,-91,y)
            val+=.23*crease(h,z,131,772,12,-.5,85,.0002)*ease(0,-91,y)
            val+=.15*crease(h,z,41,709,9,-.2,52)*ease(0,90,y)
            val+=.09*crease(h,z,155,543,11,.58,68,.005)
            wine=mix('361429','87223f',ease(-.15,.79,val))
            wine=mix(wine,'bd4051',.8*ease(.57,1,val))
            wine=add(wine,[11,5,7],cos(t*9-.012*z)+noise*1.45)
            # Hibiscus flowers, sweeping surf stripes
            u=(abs(t)-1.36)*114
            v=z-605+u*.17
            rr=hyp(u,v)
            a=atan(v,u)-.35
            p=cos(5*a)
            rad=34+39*mx(0,(p*.5+.5))**.31-10*ga(sin(a*5)/.33)*(p>0)
            hib=soft(rad-rr,2.6)*ease(7,19,rr)
            hib*=1-.84*ga((sin(5*a)+.11)/.38)*ease(54,14,rr)
            hib=mx(hib,seg(u,v,0,0,-9,44,2.6,1.4))
            for i,j in [(-14,44),(-4,43),(-16,35),(-5,34)]:hib=mx(hib,oval(u-i,v-j,4,4))
            w=u+34
            y1=(z-529+18*sin(w*.032-1.1))
            y2=z-555+29*sin(w*.026-1.3)
            wv=soft(13+9*cos(w*.036)-abs(y1),2.2)*ease(175,74,abs(w+18))
            wv=mx(wv,soft(10-abs(y2),2.4)*ease(124,44,abs(w+67)))
            wv=wv*ease(479,498,z)
            hib*=ease(18,45,x)
            printcolor=mix('9d2d45','ff8365',clip(.11+val*.91))
            wine=mix(wine,printcolor,mx(hib,wv*(1-.92*ease(12,42,x)*ease(120,54,rr))))
            # side stripe, centre double seam, bound hem
            q=y-5*ease(485,793,z)
            stripe=soft(h-135)*soft(z-479)
            wine=mix(wine,'531629',ga((abs(q)-9)/4)*stripe)
            wine=mix(wine,cream,soft(5.5-abs(q))*stripe*.94)
            floor=468+5*cos(t)+5*cos(2*t+.45)
            d=z-floor
            wine=mix(wine,'471629',.75*ga((d-17)/3.6)+.44*ga(h/3.6)*ease(685,716,z))
            wine=add(wine,[44,19,18],ga((d-13)/2.3)+ga((h-6)/2.3)*ease(685,716,z))
            if tag=='leg':return mix(skin,wine,cloth)
            # jersey, two curved sailcloth-white bands
            a=atan(x,-y)
            edge=851+6*cos(2*a-.8)+3*sin(3*a)
            d=z-edge
            e=z-(1064+8*cos(a*2)+3*sin(a+.56))
            v=S+.105*ga((e-73)/56)-.14*ga((e+36)/23)
            v+=.225*crease(x,z,109,946,11,-.28,99,.0013)
            v+=.12*crease(x,z,139,934,6,-.15,72,.0008)
            v+=.23*crease(x,z,-93,974,14,.6,97,-.001)
            v+=.235*crease(x,z,-71,930,9,.30,104,-.00093)
            v+=.11*crease(x,z,111,995,9,-.25,74,.001)
            v-=.17*ga((abs(e)-21)/4)
            v-=.13*ga((d-43)/4)
            v-=.13*ga((d-6)/5)
            red=mix('85152a','ed4731',ease(-.14,.71,v))
            red=mix(red,'ff8d55',.91*ease(.56,1.16,v))
            red=add(red,[12,13,9],spec*.44+noise+.26*cos(2*z+sin(x))+.25*sin(x*2-y*2))
            red=add(red,[31,25,11],fog(h-76,z-1170,62,65)*ease(-20,-95,y)+fog(h-78,z-1240,39,38)*ease(32,90,y))
            red=mix(red,'c0292c',ga((z-1101)/14)*.31)
            red=mix(red,cream,mx(soft(18-abs(e)),soft(37-d)))
            red=add(red,[16,14,10],ga((abs(e)-15)/2.2)+ga((d-33)/2.6))
            # crew collar
            collar=z-(1287+17*(1-cos(a))*.42+15*sin(a)**2)
            red=mix(red,'a72428',.7*ga(collar/3.2))
            red=mix(red,cream,soft(4-abs(collar-10)))
            # pale piping tracing the raglan cut
            limit=121+28*ga((z-1122)/54)-16*ga((z-1290)/64)
            arm=h-limit
            red=mix(red,'9e2526',.65*ga((arm+14)/3)*ease(1088,1130,z))
            red=mix(red,cream,soft(4-abs(arm+8))*ease(1090,1112,z))
            skin=mix(skin,'843128',.49*ga(arm/7))
            red=mix(red,skin,soft(arm)*ease(1090,1118,z))
            # woven sun-over-swell mark centred below back collar
            f=z-1214
            halfsun=soft(20-hyp(x,f))*soft(f-3)
            wave=soft(3.0-abs(f+5-3.5*sin(x*.128)))*soft(28-h)
            wave=mx(wave,soft(2.2-abs(f+15-3*sin(x*.128)))*soft(18-h))
            red=mix(red,cream,.92*mx(halfsun,wave)*ease(45,78,y))
            return mix(wine,red,soft(d,2))
    return skin
