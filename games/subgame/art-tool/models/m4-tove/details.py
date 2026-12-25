# Details authored at garment scale. Quantities at the drawing surface are in mm.
import numpy as np
from numpy import cos,sin,exp,abs,sqrt,arctan2,maximum,minimum
from math import pi
from paint import sm,mix,ga,sat,gain,wave,band,shade,fleece
def length(x,y):return sqrt(x*x+y*y)
def line(g,w,a=1.2):return sm(abs(g),w+a,w-a)
def dh(x,cycle):return (x+cycle/2)%cycle-cycle/2
def seam(c,d,t,opacity=1,thread=(255,223,164),step=18,r=2.65):
    # padded seam with a row of blanket stitches
    dd=length(d,maximum(0,abs(dh(t,step))-step*.225))
    c=gain(c,1-opacity*(.32*ga((d+1)/5.2)+.26*ga(dd/4.7)-.108*ga((d-6)/3.1)))
    return mix(c,gain(thread,.92+.12*sm(d,-3,2)),opacity*sm(dd,r+1.45,r-1.45))
def broderie(c,x,y,k,opacity=1):
    # Twin leaf sprigs alternating with satin-stitched snowflowers
    w=dh(x,k*2)
    px=dh(x,k);rad=length(px,y)
    a=arctan2(px,y)
    petal=length((rad-10)*.56,rad*sin(3*a)*.83)
    def leaf(x,y):return length(.44*x,y)
    bud=minimum(leaf((abs(px)+y)*.707-12,(y-abs(px))*.707),leaf(y-11,px))
    d=np.where(abs(w)<k/2,minimum(petal,rad*1.09),bud)
    c=gain(c,1-.33*sm(d,7,3)*opacity)
    return mix(c,gain([255,225,169],.94+.12*cos(d*.71)),sm(d,5.1,2.7)*opacity)
def button(c,xx,yy,opacity):
    r=length(xx,yy);h=(-.61*xx+.75*yy)/(r+.1)
    shadow=length(xx-4,yy+7)
    c=gain(c,1-.51*sm(shadow,36,20)*opacity)
    g=gain([247,155,32],1+.14*h-.32*ga((r-25)/2.8)-.41*ga((r-18.4)/2.2)+.17*h*ga((r-22)/2))
    g+=np.array([36,79,94])*(ga((r-22)/1.8)*sm(h,.12,.96)+ga((r-15)/2.9)*sm(h,-.14,-.96))[:,None]
    hole=length(abs(xx)-7,abs(yy)-7)
    g=mix(g,[96,42,16],sm(hole,4.9,2.1))
    d=length(maximum(0,abs(xx)+abs(yy)-14),abs(xx)-abs(yy))
    g=gain(g,1-.28*ga(d/5.2))
    g=mix(g,[255,230,166],sm(d,4.4,1.1))
    return mix(c,g,opacity*sm(r,27,24))
def strap(c,d,t,mask):
    b=abs(d)
    c=gain(c,1-.36*sm(b,28,14)*mask)
    leather=gain([152,73,37],1+.11*cos(d*.21)+.12*sin(d*.29)+.07*sin(.054*t)-.21*ga((b-16)/2))
    leather=seam(leather,b-11,t,.91,[247,171,89],16,1.65)
    return mix(c,leather,mask*sm(b,18,15))
def parka(u,v,x,y,z,l,ao,grit):
    t=2*pi*u
    q=v+.04*sin(7*t)
    fold=sin(9*t-.29*q+.3*sin(t*6))+.37*sin(15*t+.36*q)+.22*sin(22*t-.24*q)
    gathered=(.057+.033*cos(q*1.76))*fold
    h=.972+gathered+.017*grit-.145*ga((v-3.16)/.21)-.18*ga((v-11.08)/1.2)
    c=shade(gain(mix([93,156,207],[135,200,226],sm(z,361,679)),h),l,ao,1.25)
    # piped asymmetrical overlap
    front=sm(-y,51,120)
    d=x-69-10*sm(z,580,392)
    c=gain(c,1+front*(-.29*ga((d-3)/4.5)+.13*ga((d+4)/3.7)+.038*line(d+43,43)))
    c=seam(c,d+10,z,front,step=21,r=2.45)
    c=seam(c,x+14,z,front*.78,thread=[183,223,236],r=1.8)
    # warm lined welt pockets
    b=abs(u-.5)*1410
    d=(b-180)*.83+(z-502)*.55
    along=(z-502)*.83-(b-180)*.55
    pocket=sm(abs(along),62,43)
    c=gain(c,1+pocket*(.19*ga((d-10)/10)-.4*ga((d+4)/6)-.26*ga((d-23)/4)))
    c=seam(c,d-14,along,pocket*.97,[229,222,185])
    # shoulder straps joined to the inset bag
    d=abs(x)-(110+11*sm(z,550,698))
    mask=sm(z,556,576)*sm(abs(y),29,75)
    c=strap(c,d,z,mask)
    pr=length(d,z-580)
    c=mix(c,gain([136,67,33],1+.13*cos(d*.24)),sm(pr,19,15)*sm(abs(y),37,68))
    c=mix(c,gain([233,152,50],1+.045*(z-580-d)),sm(pr,10,6)*sm(abs(y),37,68))
    # border
    a=u*1500
    c=gain(c,1+.056*sm(q,4.75,4.48)-.16*ga((q-3.51)/.19))
    c=seam(c,(q-3.63)*40,a,step=22,r=2.7)
    c=broderie(c,a,(q-4.28)*39,62.5)
    for i,j in enumerate([471,553,635]):
        c=button(c,x-(34+3*cos(i)),z-j,front)
    fur=fleece(1580*u,32*v,l,ao)
    fur=gain(fur,1-.25*ga((v-3.22)/.34)+.05*sin(t*26+v*1.4))
    return mix(fur,c,sm(v+grit*.018,3.1,3.19))
def arm(u,v,x,y,z,l,ao,grit):
    a=u*2*pi
    f=1+.059*cos(5*a+v*.72)+.032*sin(11*a-v)+.014*grit-.159*ga((v-3.39+.19*sin(a*3))/.27)
    c=shade(gain([115,179,213],f),l,ao,1.25)
    c=gain(c,1-.19*ga((v-6.1)/.28)+.065*ga((v-4.7)/.58)-.16*ga((v-5.6)/.23))
    c=seam(c,(v-5.54)*42,u*556,step=20,r=2.68)
    c=broderie(c,u*520,(4.99-v)*42,52)
    c=seam(c,(u-.74)*530,v*38,.58,[158,214,237],r=1.7)
    c=seam(c,(v-.88+.12*sin(a*2))*42,u*526,.68,[196,219,223],step=19,r=1.65)
    # twisted orange mitten keeper sewn down the front of both sleeves
    d=(u-.414-.036*cos(.96*v-.84))*488
    q=2*pi*v*3.8+.245*d
    rope=gain([241,132,37],.97+.21*cos(d*.39+.95)+.12*sin(q)+.03*grit)
    c=gain(c,1-.42*ga((d+3)/8.5)*sm(v,1.3,1.5))
    c=mix(c,rope,line(d,5.4)*sm(v,1.34,1.49))
    r=length(d,v*42-62)
    c=mix(c,[120,58,24],sm(r,15,11))
    c=mix(c,gain([234,149,55],.99+.21*cos((r-8)*.7)-.012*d),line(r-9,4))
    fur=fleece(u*590,v*31,l,ao)
    fur=gain(fur,.97+.051*sin(11*a+v)-.19*ga((v-6)/.31)-.16*ga((v-7.9)/.34))
    warm=mitten(u,v,l,ao,grit)
    return mix(mix(c,fur,sm(v+.026*grit,5.99,6.08)),warm,sm(v+.015*grit,7.79,7.89))
def mitten(u,v,l,ao,g):
    a=u*2*pi
    q=.988+.018*g+.042*sin(21*a)*sm(v,9.1,8.74)-.16*ga((v-8.76)/.12)
    c=shade(gain([238,89,20],q),l,ao,1.35)
    c=seam(c,(v-8.58)*41,u*374,.945,thread=[255,187,89])
    d=abs(dh(u-.65,1))*366-74
    m=maximum(d,(v-11.28)*43)
    m=maximum(m,(8.91-v)*37)
    m+=7*ga((v-11.15)/.42)
    t=(v-8.8)*47+u*350
    c=seam(c,m,t,.87,thread=[255,194,104],step=18,r=2.35)
    # small Nordic diamond
    xp=dh(u-.65,1)*394;yp=(v-10.04)*41
    h=abs(xp)+abs(yp)
    c=mix(c,[255,202,109],.88*(line(h-24,3.9)+line(h,10)))
    # warm palm bounce and a soft line in the thumb crease
    palm=dh(u-.315,1)
    crease=sm(v,9.54,10.5)*sm(v,11.56,10.8)*ga(palm/.095)
    return gain(c,1-.25*crease)
def boot(u,v,x,y,z,l,ao,g):
    a=u*2*pi
    b=dh(u-.5,1)
    q=1+.023*g+.081*cos(a*7+v)+.04*sin(11*a-2*v)-.18*ga((v-3.12)/.33)
    c=shade(gain([51,68,106],q),l,ao)
    c=seam(c,(u-.75)*492,v*40,.72,[173,173,160],step=14,r=1.85)
    fur=fleece(u*651,v*32,l,ao)
    fur=gain(fur,1+.054*cos(13*a+v)-.14*ga((v-5.53)/.26))
    grain=.026*g+.023*cos(8*a+v)+.026*sin(7*a-.72*v)
    patina=sin(a*13-.23*v)*sin(7*a-v*4)
    leather=shade(gain([152,78,44],1+grain+.042*patina-.32*ga((v-5.65)/.35)-.18*ga((v-6.43-.19*cos(a*3))/.19)),l,ao,1.28)
    # rounded toe cap and stitched heel
    d=(-y-96)*.964+(z-106)*.244
    m=sm(v,5.81,6.49)
    leather=gain(leather,1+m*(.105*sm(d,-3,4)-.26*ga(d/6)+.142*ga((d-6)/3)))
    leather=seam(leather,d-12,655*u+z*.3,m,[255,186,106],step=19,r=2.8)
    leather=seam(leather,y-37,z,.79,[226,151,85],step=17,r=2.2)
    leather=seam(leather,(v-9.46)*49,u*723,.92,[240,167,99],step=19,r=2.53)
    leather=gain(leather,1-.21*ga((v-9.86)/.13))
    # clumps of snow clinging to the toe and at the top of the sole
    scatter=sin(.19*x+.14*y)*cos(.21*z-.035*x)+sin(.05*x+.06*y-.03*z)+.51*g
    fleck=sm(scatter,1.32,2.32)
    patch=sm(y,-140,-199)*sm(z,55,95)
    drift=sm(z+8*scatter,52,92)*sm(y+.12*x+sin(.052*x)*13,-153,-216)
    line_snow=ga((v-9.73+.037*sin(11*a))/.18)
    snow=maximum(drift,line_snow*.76)+.2*patch+.185*scatter+.15*fleck
    snow=sm(snow,.42,.91)*maximum(sm(v,6.6,7.84),sm(v,6.4,5.3))
    sole=shade(gain([82,45,33],1+grain+.26*ga((v-10.19)/.19)-.26*sm(v,10.63,11.1)*ga(dh(u*24,1)/.145)),l,ao)
    leather=mix(leather,sole,sm(v,9.95,10.04))
    leather=mix(leather,gain([245,244,238],.978+.018*g),snow*.96)
    c=mix(c,fur,sm(v+.026*g,3.22,3.32))
    return mix(c,leather,sm(v+.028*g,5.38,5.49))
def satchel(u,v,x,y,z,l,ao,grit):
    c=gain([138,64,36],.99+.028*grit+.12*ga((v-3)/.25)+.06*sin(u*71+v)-.26*ga((v-1.15)/.38))
    c=gain(c,1-.44*ga((v-2.9)/.15)+.17*ga((v-3.12)/.12))
    c=seam(c,(v-3.43)*27,u*1012,.86,[236,157,76],step=23,r=2.5)
    c=seam(c,(v-1.44)*27,u*1012,.75,[229,143,71],step=21,r=2.4)
    c=strap(c,z-547-.05*x,v*32,sm(abs(x),106,129))
    return shade(c,l,ao,1.14)

def wool_ball(x,y,z,l,ao,study):
    # Paint a spray of cut yarn in each of the principal views. The
    # first octave supplies broad tufts that survive the half-size mip.
    x,y,z=x+211,y-98,z-1231
    r=np.sqrt(x*x+y*y+z*z)
    x,y,z=x/r,y/r,z/r
    rng=np.random.default_rng(803)
    table=rng.normal(size=(256,256))
    def noise(a,b):
        a=a.astype(float)%255;b=b.astype(float)%255
        i=minimum(a.astype(int),254);j=minimum(b.astype(int),254)
        u=a-i;v=b-j
        return (1-u)*((1-v)*table[i,j]+v*table[i,j+1])+u*((1-v)*table[i+1,j]+v*table[i+1,j+1])
    def brush(s,t,w):
        a=arctan2(t,s)
        d=np.arccos(np.clip(abs(w),0,1))*105
        # Isolate the fine nap in the turnaround from its painted shadows.
        sx=131+86*s
        sy=154-86*t
        p=study(sx,sy)[:,1]
        blur=sum(study(sx+u,sy+v)[:,1] for u,v in [(3,4),(-3,-4),(3,-4),(-3,4)])*.25
        # Vary the length, break up straight lines with a small curl.
        a+=.025*noise(11*a,d*.039)
        fleck=noise(a*32,d/18)*.70+noise(a*61,d/10)*.63+noise(a*8,d/29)*.34
        return ((p-blur)*.68+fleck*27)*abs(w)**5
    flecks=(brush(x,z,y)+brush(-y,z,x)+brush(x,-y,z))/(x**4*abs(x)+y**4*abs(y)+z**4*abs(z))
    key=-.46*x-.49*y+.745*z+.21*sm(y,0,1)
    under=sm(z,.27,-.86)
    c=mix([228,60,10],[255,139,24],sm(key,-.64,1.03))
    c+=np.array([18,23,25])*(sm(key,.28,1.16))[:,None]
    c+=np.array([.75,1.,.66])*flecks[:,None]
    c+=np.array([12,34,48])*sm(flecks,20,58)[:,None]
    return gain(c,1-.13*under-.46*ao)

def braid(u,v,l,ao):
    """Bake interlacing tufts to one tapered silhouette. Cast out from the
    axis of the plait through three round locks on a figure-eight path."""
    a=2*pi*u-5*pi/6
    y,z=cos(a),sin(a)
    radius=.92
    step=pi/3
    def project(phase):
        best=np.full_like(v,-5.)
        t=v.copy()
        for dt in np.linspace(-radius,radius,53):
            q=(v+dt-2)*step+phase
            cy=-.81*sin(q*2);cz=1.07*cos(q)
            depth=radius**2-dt**2-(cy*z-cz*y)**2
            far=cy*y+cz*z+sqrt(maximum(depth,0))
            take=(depth>=0)&(far>best)
            best=np.where(take,far,best)
            t=np.where(take,v+dt,t)
        q=(t-2)*step+phase
        ny=(best*y+.81*sin(2*q))/radius
        nz=(best*z-1.07*cos(q))/radius
        ns=(v-t)/radius
        dy=-1.62*step*cos(2*q)
        dz=-1.07*step*sin(q)
        # Striping follows each individual hank of hair
        phi=arctan2(nz*(1+dy**2)-dz*(ns+ny*dy),(ny-ns*dy)*sqrt(1+dy**2+dz**2))
        fibre=.65*cos(14*phi+.9*sin(3*q))+.37*sin(23*phi+.2*t)+.25*sin(35*phi+.3*t)
        lamp=.53*nz-.36*ns+.77*abs(ny)
        sheen=ga((lamp-.887)/.20)
        c=mix([54,26,19],[99,50,32],sm(lamp,-.36,.94))
        c+=np.array([39,26,15])*(sheen*sm(best,.8,1.92))[:,None]
        c=gain(c,(1+.14*fibre)*(.68+.32*sm(best,.53,1.74)))
        return best,c
    depths,paints=zip(*(project(phi) for phi in (0,2*pi/3,4*pi/3)))
    depths=np.stack(depths,1)
    mixw=exp((depths-depths.max(1,keepdims=True))*21)
    pigment=np.sum(np.stack(paints,1)*mixw[:,:,None],axis=1)/mixw.sum(1,keepdims=True)
    gap=-np.diff(np.sort(-depths,axis=1)[:,:2],axis=1)[:,0]
    pigment=gain(pigment,1-.28*ga(gap/.38))
    return shade(pigment,l,ao,.94)

def hair_tie(u,v,l,ao):
    a=2*pi*u-5*pi/6
    f=abs(dh(u-1/6,.5))
    q=(v-9)*(.5+.49*sm(f,.18,.04))+.051*cos(a+.41)
    t=cos(a*2+.64)
    stripe=sm(abs(q),.18,.092)
    ribbon=mix([18,131,139],[255,181,48],stripe)
    ribbon=gain(ribbon,1+.10*t+.15*cos(6.8*q+.7)-.38*ga((abs(q)-.54)/.083)+.08*sin(a*8+q))
    ribbon+=np.array([38,36,18])*(ga((q+.32)/.098)*sm(t,-.6,.4))[:,None]
    ribbon=gain(ribbon,1-.38*ga((f-.15)/.026)-.19*ga(f/.025))
    centre=.25-f
    # The gathered knot crosses the grain of the two ribbon loops.
    kink=abs(centre+.03*q)
    knot=mix([12,119,137],[255,185,68],sm(kink,.033,.014))
    knot=gain(knot,.82+.34*ga((centre-.02)/.034)+.21*cos(q*6.6+.25))
    ribbon=gain(ribbon,1-.42*ga((kink-.073)/.025)+.24*ga((kink-.146)/.026))
    ribbon=mix(ribbon,knot,sm(kink,.08,.052))
    return shade(ribbon,l,ao,.92),sm(abs(v-9),1.11,.95)
