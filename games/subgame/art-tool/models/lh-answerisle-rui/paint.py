"""Colour painting in pattern space, including embroidery, face and the island skylight."""
import numpy as np
from numpy import sin,cos,exp,abs,sqrt,pi,maximum as mx,minimum as mn
def c(x):return np.clip(x,0,1)
def s(a,b,x):
    t=c((x-a)/(b-a))
    return t*t*(3-2*t)
def g(x,w=1):return exp(-(x/w)**2)
def line(d,r=.002,aa=.001):return s(r+aa,r-aa,abs(d))
def K(x):return x[:,None]
def mix(a,b,m):return a+(np.asarray(b)-a)*K(c(m))
def shift(a,b,m):return a+K(m)*b
def dist(x,y,w=1,h=1):return np.hypot(x/w,y/h)
def disk(x,y,r,t=.0012):return s(r+t,r-t,np.hypot(x,y))
def oval(x,y,w,h,a=.04):return s(1+a,1-a,dist(x,y,w,h))
def box(x,y,w,h,r):
    a=abs(x)-w+r;b=abs(y)-h+r
    return np.hypot(mx(a,0),mx(b,0))+mn(mx(a,b),0)-r
def seg(x,y,x0,y0,x1,y1):
    dx=x1-x0;dy=y1-y0
    t=c(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy))
    return dist(x-x0-t*dx,y-y0-t*dy)
def light(a,d,shadow):
    return a+K(d)*[1,.97,.88]-K(shadow)*[76,89,84]
def facepaint(color,x,z):
    # Peony cheek washes
    u=abs(x)
    dx=u-.205;dy=z-1.071
    blush=dist(dx,dy,.066,.048)
    color=mix(color,[252,115,94],.37*g(blush,1.38)+.46*s(1.12,.68,blush))
    color=shift(color,[21,15,7],g(dx+.007,.048)*g(dy-.021,.009))
    for i in range(3):
        color=mix(color,[255,194,145],.53*line(dx+.013-i*.013-dy*.36,.0014)*g(dy+.004,.009))
    for px,pz,r in [(.062,1.103,.0032),(.086,1.096,.0046),(.084,1.116,.0035),(.113,1.085,.0027),(.054,1.127,.0023),(.156,1.083,.0029)]:
        color=mix(color,[178,79,54],.72*disk(u-px,z-pz+.002*sin(x*37),r))
    for px,py,r in [(-.018,.021,.004),(-.004,.024,.0025)]:
        color=mix(color,[255,235,183],disk(dx-px,dy-py,r))
    # The mouth is a pair of quadratic arcs with dimples and a curved tongue
    h=z-1.037
    p=u/.066
    top=.010*p**2-.001
    low=-.033+.042*p**2
    gap=mx(h-top,low-h)
    color=mix(color,[210,98,68],.40*g(gap,.009)*s(1.15,.9,p))
    color=mix(color,[111,43,44],s(.002,-.001,gap))
    color=mix(color,[178,57,53],s(.001,-.002,gap+.006)*s(-.005,-.03,h))
    color=mix(color,[248,107,87],s(.002,-.001,mx(gap+.004,h+.014+.018*(p-.12)**2)))
    color=mix(color,[255,224,167],g(h+.043-.029*p*p,.004)*g(p,.42))
    color=mix(color,[111,43,44],disk(u-.065,h-.009,.004))
    # Eye whites, lashes, violet irises, two-tone limbal rings and sun flecks
    dx=(u-.136); dz=z-1.159-.028*dx
    a=dx/.063;b=dz/.072
    shape=dist(a,b)
    color=mix(color,[188,91,68],.56*g(shape-.95,.21)*(.58+.42*s(-.4,.55,b)))
    color=mix(color,[255,246,224],s(1.024,.976,shape))
    color=mix(color,[196,155,147],s(1,.95,shape)*s(.08,1,b)*.78)
    ix=(dx+.006)/.045; iy=dz/.068
    ir=dist(ix,iy)
    iris=shift(np.array([41,28,52]),[68,62,107],s(.43,-.93,iy))
    iris=shift(iris,[23,14,24],g(ir-.82,.14)*s(-.16,-.74,iy))
    iris=shift(iris,[21,15,23],g(ir-.77,.18)*(.58+.42*sin(29*np.arctan2(ix,iy)))*s(0,-.5,iy))
    iris=mix(iris,[40,23,45],s(.87,1,ir))
    iris=mix(iris,[29,21,43],oval(ix,iy-.12,.69,.78))
    iris=mix(iris,[87,67,85],.26*g(ir-.60,.32)*s(-.5,.6,iy))
    color=mix(color,iris,s(1.024,.976,ir)*s(1.01,.98,shape))
    col=[52,30,41]
    lash=dist(a,b-.033)
    color=mix(color,col,s(1.137,1.07,lash)*s(.82,.939,lash)*s(-.48+.28*(1-a),.38,b))
    color=mix(color,col,s(.003,-.001,seg(a,b,.935,.48,1.103,.55)-.043)*s(1.16,.97,a))
    for X,Y,R,clr in [(-.015,.032,.0115,[255,254,240]),(.021,-.031,.005,[255,226,173]),(.008,-.046,.003,[219,183,224])]:
        px=dx+.006-X*np.sign(x);py=dz-Y
        color=mix(color,clr,.26*g(dist(px,py),R*1.65)+disk(px,py,R))
    # Arch and tapered tips
    t=(u-.134)/.056
    bz=1.269-.019*t*t-.004*t+.008*sin(9*x)
    r=.012*sqrt(c(1-t*t))+.001
    color=mix(color,[160,72,53],.38*g(z-bz+.005,.014)*s(1.06,.8,abs(t)))
    color=mix(color,[59,35,47],line(z-bz,r,.0016)*s(1.025,.956,abs(t)))
    color=shift(color,[32,23,25],g(z-bz-.003,.004)*g(t,.62))
    return color
def swatch(name,u,v,t,x,y,z,nx,ny,nz,ao):
    rng=np.random.default_rng(177)
    noise=rng.standard_normal(len(x)).astype('f')
    L=np.sqrt(nx*nx+ny*ny+nz*nz)+.00001
    nx=nx/L;ny=ny/L;nz=nz/L
    # Warm overhead, fill from a cool sky, reflected apricot from the sand.
    key=.79*nz-.29*nx-.40*ny
    hemi=.5+.5*nz
    dl=27*key+16*nz+5*ny
    ao=1-np.exp(-ao*1.8)
    tex=sin(257*x+179*y+25*z)*sin(333*z+180*x)+.65*sin(456*(z-y))*cos(318*y)
    linen=light([242,230,212],dl*.83,ao*.96)
    linen=shift(linen,[-10,-7,9],1-hemi)
    linen=shift(linen,[1,1,1],1.35*noise+.92*tex)
    red=light([232,70,53],dl*1.04,ao*.72)
    red=shift(red,[-12,-10,1],1-hemi)
    red=shift(red,[1,1,1],1.68*noise+1.29*tex)
    skin=light([255,195,148],dl*.68,ao*.91)
    skin=shift(skin,[11,8,0],g(x,.23)*g(y+.333,.11))
    skin=shift(skin,[0,-15,-9],1-hemi)
    if name=='face' or name=='nose' or name.startswith('ear'):
        x=x/.965
        z=np.where(z<1.251,z-.031,1.220+(z-1.251)/.885)
        skin=shift(skin,[-24,-34,-29],g(z-1.344,.088))
        skin=shift(skin,[3,-13,-8],g(z-1.011,.048))
        skin=facepaint(skin,x,z)
        # Softly curling side locks with a honey-coloured reflected edge
        side=abs(x)
        d=(1.237-z)/.148
        cx=.286-.040*d*d*d
        loc=side-cx
        width=.043*c(1-d**7)**.63
        mask=(s(1.084,1.096,z)*s(.006,-.002,loc-width)*s(-.002,.004,loc+width))
        shade=g(mx(abs(loc)-width,0),.013)*s(1.079,1.110,z)*s(-.03,-.17,y)
        skin=shift(skin,[-41,-48,-34],shade)
        strands=sin(loc*579+4*d)+.45*sin(loc*1090)
        wave=shift(np.array([43,32,50]),[1,.88,1.23],g(loc,.022)*(14+4*strands+16*g(d-.58,.21)))
        # wrap the temple over the ear, give the cut behind it a curved return.
        earline=(z-1.165-.013*cos(y*38))
        across=s(-.217,-.189,y)*s(-.004,.003,earline)
        lower=s(-.004,.003,y+.036*g(z-1.065,.087)+.030*g(z-1.197,.051))
        behind=mx(across,lower)
        if name.startswith('ear'):
            q=dist(y+.111,z-1.095,.092,.068)
            behind*=s(.82,1.13,q)*s(2.05,.32,t)
            behind*=s(.342,.315,side)
            mask*=s(.8,0,t)*s(.342,.315,side)
        mask=mx(behind,mask*s(-.03,-.154,y))
        skin=mix(skin,wave,mask)
    if name=='face':return skin
    if name=='nose':
        a=mix(skin,[246,136,90],s(1.20,.72,dist(x,z-1.113,.032,.021))*.74)
        a=mix(a,[255,190,140],s(.015,.04,abs(x))*.30)
        a=shift(a,[16,28,18],g(z-1.127,.013)*s(0,2,t))
        a=shift(a,[-13,-34,-17],g(z-1.098,.009)*s(.1,1,t)*g(x,.024))
        a=mix(a,[255,221,156],oval(x+.009,z-1.123,.009,.004,.28))
        return mix(skin,a,s(0,.68,t))
    if name.startswith('ear'):
        a=shift(skin,[1,-26,-19],s(0,1.8,t))
        a=shift(a,[-9,-26,-18],s(1.3,2.3,t)*g(z-1.06,.03))
        a=mix(a,[193,79,53],s(3.26,5,t)*.57)
        a=shift(a,[22,27,14],g(z-1.078,.017)*s(4,5,t))
        a=shift(a,[-26,-25,-16],g(t-4.12,.36)*s(1.08,1.106,z))
        return shift(a,[19,32,16],g(t-3.3,.48)*s(1.08,1.13,z))
    if name in ('nape','fringe'):
        rear=name=='nape'
        # Hair glints follow the wave paths and break up into small brush marks.
        q=u*6+.048*sin(t*1.22+u*30)
        if not rear:q-=.2*g(q-4.34,.59)
        lock=sin(pi*q)**2
        stroke=sin(q*47+sin(q*7)*1.1)+.7*cos(87*q+sin(q*32))+.42*sin(q*137)
        edge=s(0,.18,v)*s(1,.8,v)
        flow=20*lock+5*sin(4*q)+2.9*stroke
        shine=(g(v-.62-.046*sin(18*u)-.022*sin(q*6),.116) if not rear else (g(v-.43-.048*sin(23*u),.12)+.75*g(v-.824-.05*sin(26*u),.068)))
        a=light([40,32,51],dl*.46,ao*.38)
        a=shift(a,[1,.92,1.19],flow*edge+shine*(31+5.7*stroke)*lock)
        a=shift(a,[23,18,20],g(shine-.86,.14)*g(lock-.9,.21)*g(stroke-1.6,.42))
        if rear:
            a=shift(a,[-14,-12,-11],g(t-6.56,.69)+.78*g(t-1.49,.59))
        return shift(a,[-12,-11,-11],1-edge)
    if name=='toque':
        # Highlights widen out of each pinch in the silk-linen crown.
        q=u*12+.064*sin(31*u+v*1.7)
        pleat=sin(q*pi)**2
        grain=sin(905*u)*sin(326*v)+.3*sin(670*u+16*v)
        a=shift(linen,[1,.98,.9],grain*1.86)
        a=shift(a,[-19,-25,-16],g(t-4.36,.65))
        a=shift(a,[15,16,16],g(t-1.38,.36))
        a=shift(a,[-26,-22,-9],g(t-.68,.145)+.66*g(t-3.28,.12))
        a=shift(a,[16,13,8],g(t-.86,.12))
        a=shift(a,[-16,-20,-18],g(t-3.7,.86))
        a=shift(a,[-20,-25,-28],s(5,9,t))
        a=shift(a,[-41,-45,-38],g(t-2.26,.046)*s(-.72,-.12,cos(2*pi*u*113)))
        a=shift(a,[16,15,11],g(t-2.34,.055))
        a=shift(a,[-16,-15,-14],g(t-2.70,.54)*g(x,.007)*s(.15,.29,y))
        a=shift(a,[-32,-38,-35],pleat**3*g(t-6.7,2.36))
        a=shift(a,[11,10,7],(1-pleat)*g(t-7.45,1.68))
        taper=g(t-5.58,1.46)
        fall=g(sin((q+.19+.037*(t-5))*pi),.26)+g(sin((q-.19-.02*(t-5))*pi),.23)
        a=shift(a,[-19,-27,-28],fall*taper)
        a=shift(a,[8,5,2],g(cos((q+.155)*pi),.32)*g(t-6.8,1.65))
        return a
    if name.startswith('knot'):
        a=shift(red,[-50,-21,-16],g(t-.62,.72))
        a=shift(a,[27,28,14],g(t-2.75,.77)*g(z-(.894 if name=='knot1' else .617),.021))
        return shift(a,[-26,-23,-17],g(cos((u-.09)*pi*2),.39)*g(t-2,1))
    if name.startswith('tie'):
        a=shift(red,[-47,-26,-24],g(t-.25,.87))
        a=shift(a,[23,23,12],g(t-2.28,.76))
        a=shift(a,[-30,-21,-19],g(sin(2*pi*(u+.08*v)),.36)*g(t-1.3,1.1))
        a=shift(a,[-58,-29,-18],s(2.61,3.68,t))
        a=shift(a,[-20,-18,-7],g(t-1.1,.64)*g(sin(pi*(u-.72)),.32))
        return a
    if name in ('bib','coat'):
        # Double-breasted jacket with bronze buttons. Scarf across the neckline.
        front=name=='bib'
        side=abs(x)
        seam=side-(.097+.021*(z-.70))
        wave=.004*sin(24*x+14*z)
        a=shift(linen,[-29,-33,-31],g(t-14.66,1.14)+.68*g(t-9,.56))
        a=shift(a,[-35,-30,-19],g(side-.196,.038)*g(t-10,1.08))
        a=shift(a,[15,14,14],g(t-9.88,.53))
        a=shift(a,[1,1,.95],(sin(18*u*pi+.4*z*15)*8+sin(29*pi*u+z*6)*5)*g(t-5.6,1.63))
        # Turn under the flared lower edge
        a=shift(a,[-28,-31,-24],g(t-2.12,.56)+.58*g(t-3.05,.088))
        a=shift(a,[19,21,14],g(t-3.19,.086))
        if front:
            a=shift(a,[-49,-44,-35],g(seam,.0032)*s(8,9,t)+.36*g(seam-.005,.009)*s(8,9,t))
            a=shift(a,[20,18,13],g(seam+.004,.003)*s(8,9,t))
            # four domed brass buttons with their own cast shadows
            for pz in [.673,.753]:
                dx=side-.062
                dy=z-pz
                r=dist(dx,dy)
                a=mix(a,[132,78,47],g(dist(dx-.001,dy+.005),.022)*.72)
                a=mix(a,[98,55,32],s(.020,.017,r))
                metal=shift(np.array([157,78,30]),[1,1,.72],65*g(r-.0138,.0028)+61*g(r,.013))
                metal=shift(metal,[24,55,64],g(dy-.006,.007))
                metal=mix(metal,[255,238,153],g(dist(dx+.004,dy-.006),.0056))
                a=mix(a,metal,s(.017,.014,r))
        if not front:
            # A smaller echo of the pocket embroidery at the back yoke.
            a=shift(a,[-27,-25,-23],g(z-.759-.020*(x/.2)**2,.003)*s(.195,.125,side))
            a=shift(a,[22,21,19],g(z-.754-.020*(x/.2)**2,.002)*s(.195,.125,side))
            a=wheat(a,x*1.23,(z-.799)*1.23,True)
        # scarf
        scarf=shift(red,[-45,-27,-12],g(t-15.12,.32)+.69*g(t-18.3,.46))
        ribbon=t-16.84+.45*sin(15*x+.65)+.27*sin(27*y)
        scarf=shift(scarf,[-46,-31,-16],g(ribbon,.18)+.57*g(ribbon-.14,.42))
        scarf=shift(scarf,[19,16,10],g(ribbon+.38,.22))
        a=mix(a,scarf,s(14.96,15.16,t))
        a=mix(a,skin,s(18.29,18.65,t))
        # warm shadow beneath the chin
        a=shift(a,[-24,-21,-19],g(t-19.26,1.39))
        if front:
            shadow=seg(x,z,.055,.851,-.038,.755)
            shadow=mn(shadow,seg(x,z,.088,.86,.176,.772))
            a=shift(a,[-58,-61,-47],g(shadow,.035)*g(t-13.66,1.9))
        # Skirt pattern and belt
        hue=shift(red,[-24,-23,-13],g(t-6.19,.29)+.62*g(t-8.71,.45))
        hue=shift(hue,[17,22,13],g(t-7.24,.37))
        hue=shift(hue,[-33,-26,-11],g(t-6.63,.128)+.74*g(t-8.12,.10))
        a=shift(a,[-45,-38,-28],g(t-6.08,.44))
        a=mix(a,hue,s(6.02,6.32,t)*s(8.84,8.6,t))
        if front:
            # Rounded corners and dashed topstitching on the apron.
            apron=shift(red,[-40,-28,-18],g(t-6.09,.31)+g(t-2.03,.43))
            margin=side-(.174-.035*s(3,6,t))
            offset=(t-2.25)*.035
            d=mx(margin,-offset)
            apron=shift(apron,[-30,-21,-19],g(d,.004))
            apron=shift(apron,[19,12,8],g(d+.006,.003))
            stitch=line(d+.013,.00182,.00125)*s(-.92,-.23,cos(298*np.where(margin>-offset,z,x)))
            apron=mix(apron,[255,219,164],.96*stitch)
            # Pocket with turned edge and embroidery
            dx=x;dy=z-.479
            def D(x,y):
                return box(x,y,.104,.063,.006+.024*s(-.02,-.06,y))
            pocket=D(dx,dy)
            apron=shift(apron,[-73,-44,-23],g(D(dx-.002,dy+.009),.012))
            apron=shift(apron,[-40,-27,-17],g(pocket,.004))
            cloth=shift(red,[16,14,8],.29+.71*s(-.06,.052,dy))
            cloth=shift(cloth,[-26,-20,-17],g(pocket,.0032))
            cloth=shift(cloth,[15,23,13],g(pocket+.004,.0026))
            cloth=mix(cloth,[255,220,156],line(pocket+.010,.0017,.0013)*s(-.76,-.28,cos(350*np.where(abs(dx)>.09,dy,dx))))
            cloth=wheat(cloth,dx,dy)
            apron=mix(apron,cloth,s(.0008,-.0019,pocket))
            a=shift(a,[-59,-54,-39],g(d-.003,.008)*s(6.43,6,t))
            a=mix(a,apron,s(.0015,-.0015,d)*s(6.52,6.18,t))
        else:
            # Long flowing apron strings, the loops cast shadows on the coat.
            dx=side-.039-(.563-z)*.267-.007*sin(17*z)
            dy=z-.457-.18*x*(x>0)-dx*.25
            end=mx(abs(dx)-.028,-dy)
            r=shift(red,[1,1,.86],14*cos(97*dx)+5*sin(135*dx))
            r=shift(r,[-35,-27,-17],g(end,.003))
            r=shift(r,[25,17,9],g(end+.006,.002))
            sh=seg(side,z,.022,.579,.114,.511)
            a=shift(a,[-55,-54,-42],g(end-.005,.009)*s(6.4,5.8,t))
            a=mix(a,r,s(.0016,-.0016,end)*s(6.5,6,t))
            a=shift(a,[-54,-50,-42],g(sh,.046)*g(z-.553,.066))
        # share the underarm tint across the pattern edge.
        tint=shift(linen,[-30,-26,-14],g(z-.700,.056))
        a=mix(a,tint,s(.145,.188,side)*s(.663,.696,z)*s(.873,.832,z))
        return mix(a,[41,34,47],s(1.69,1.09,t))
    if name.startswith('arm'):
        ang=2*pi*u
        a=shift(linen,[-24,-20,-18],g(t-.48,.84)*(1.12+.35*cos(ang)))
        a=shift(a,[11,13,16],g(t-1.49,.68))
        # set-in sleeve seam and folds gathered on the bias at the cuffs
        seam=t-.87-.21*cos(ang)
        a=shift(a,[-35,-33,-25],g(seam,.045)+.39*g(seam+.04,.13))
        a=shift(a,[22,21,14],g(seam-.11,.083))
        a=shift(a,[19,18,15],sin(ang*5+t*2)*g(t-3.35,.84))
        a=shift(a,[-49,-47,-37],g(t-4.45,.41))
        a=shift(a,[17,20,17],g(t-5.64,.5))
        a=shift(a,[-39,-36,-27],g(t-6.74,.088)+.63*g(t-5.97,.09))
        a=shift(a,[20,21,14],g(t-6.59,.086))
        a=shift(a,[-58,-58,-50],g(t-8.64,.52))
        palm=shift(skin,[-51,-58,-47],g(t-8.75,.86))
        palm=shift(palm,[0,-12,-10],s(10.7,12,t))
        tint=shift(linen,[-30,-26,-14],g(z-.700,.056))
        a=mix(a,tint,s(.71,0,t))
        return mix(a,palm,s(8.58,8.99,t))
    if name.startswith('leg'):
        wave=.096*sin(u*4*pi)
        # charcoal herringbone
        pant=light([64,57,80],dl*.55,ao*.5)
        pant=shift(pant,[1,1,1],.93*noise+1.42*sin(308*x+287*z+y*120))
        pant=shift(pant,[-20,-20,-27],g(t,.99)+.80*g(t-4-wave,.52))
        pant=shift(pant,[12,10,9],g(t-3.61-wave,.19)*s(0,-.10,y))
        pant=shift(pant,[-28,-22,-27],g(y,.0045)*s(.166,.202,abs(x)))
        pant=shift(pant,[10,10,15],g(t-5.4,.74))
        pant=shift(pant,[-23,-19,-25],g(t-4.65,.20)+.81*g(t-6.01,.134))
        a=mix(pant,skin,s(6.54,6.89,t))
        a=shift(a,[-52,-54,-46],g(t-6.88,.36)+g(t-8.29,.34))
        shoe=light([62,44,52],dl*.81,ao*.51)
        shoe=shift(shoe,[-20,-17,-13],g(t-9.68,.84))
        toe=g(y+.158,.054)
        shoe=shift(shoe,[61,46,36],g(t-11.29,.52)*toe*g(abs(x)-.120,.061))
        shoe=shift(shoe,[27,19,16],g(t-11.2,.20)*toe*g(abs(x)-.122,.039))
        shoe=shift(shoe,[25,17,12],g(t-9.27,.23))
        vamp=mn(t-10.50-3.2*(abs(x)-.145)**2*25,(.073-abs(abs(x)-.145))*27)
        shoe=shift(shoe,[-26,-22,-18],g(vamp,.11)*s(7,10,t)*s(14.1,12.85,t))
        shoe=shift(shoe,[28,26,19],g(vamp-.158,.10)*s(7,10,t)*s(14.1,12.85,t))
        shoe=shift(shoe,[-27,-24,-18],g(t-13,.36))
        shoe=shift(shoe,[50,38,21],g(t-13.89,.44))
        shoe=shift(shoe,[-23,-17,-13],s(14.6,15.2,t))
        shoe=mix(shoe,[189,132,74],line(t-13.97,.095,.07)*s(-.72,-.12,cos(2*pi*u*38))*.84)
        shoe=shift(shoe,[40,32,23],g(t-10.06,.12)*s(-.084,-.146,y))
        shoe=shift(shoe,[42,34,24],g(t-11.16,.14)*g(abs(x)-.115,.018)*toe)
        shoe=shift(shoe,[18,14,10],g(t-12.07,.29)*s(.042,.099,y))
        return mix(a,shoe,s(8.42,8.78,t))
    if name.startswith('sole'):
        tread=s(.05,.4,sin(v*65+3*abs(u-.5)))
        a=shift([58,39,41],[42,25,17],tread*.94)
        a=shift(a,[32,15,6],g(dist(u-.5,v-.5,.45,.45)-.94,.032))
        return a
    a=shift(skin,[0,-15,-11],.91+g(t-2.4,.93)*.54)
    if name.startswith('digit'):
        a=mix(a,[255,197,161],.55*oval(u-.26,t-1.74,.113,.399,.18))
        a=shift(a,[10,16,16],g(u-.28,.08)*g(t-1.67,.25))
    return shift(a,[-18,-22,-16],g(t-.70,.45)*s(0,.35,t))
def wheat(col,x,y,dark=False):
    x=x+.006
    a=seg(x,y,-.03,-.044,.038,.027)
    a=mn(a,seg(x,y,-.019,-.032,-.029,.014))
    a=mn(a,seg(x,y,-.012,-.024,.025,-.02))
    d=a-.0024
    for X,Y,angle,r in [(-.028,.015,-.16,.011),(-.019,.002,.5,.011),(-.036,-.002,-.68,.011),(-.032,-.016,-.84,.010),(.004,.008,.15,.012),(.019,.021,.18,.011),(.036,.032,.84,.014),(.036,.01,1.21,.013),(.022,-.004,1.49,.012),(.02,-.02,1.42,.018)]:
        dx=x-X;dy=y-Y
        p=cos(angle)*dx-sin(angle)*dy
        q=sin(angle)*dx+cos(angle)*dy
        d=mn(d,(dist(p,q,.0064,r)-1)*.007)
    col=shift(col,[-64,-42,-27],g(d,.004))
    gold=shift(np.array([255,185,69]),[2,56,73],s(.003,-.004,d))
    gold=shift(gold,[4,9,13],sin(y*1367))
    if dark:gold-=np.array([44,69,37])
    return mix(col,gold,s(.0013,-.0012,d))
