"""Paint the print, paper, folded shadows and gilding directly in the net.
The functions here operate on a supersampled grid, in sRGB artist's colours.
"""
import numpy as np
from numpy import sin,cos,exp,pi,sqrt,maximum,minimum,abs
import bpy
S=2
def clamp(a):return np.clip(a,0,1)
def smooth(a,b,x):
    t=clamp((x-a)/(b-a))
    return t*t*(3-2*t)
def bell(x,r):return exp(-(x/r)**2)
def cover(x):return smooth(.56,-.56,x)
def C(x):return np.array(x,dtype='f')
def d(x):return x[...,None]
def tint(c,x):return C(c)*d(x)
def mix(a,b,t):return a+(C(b)-a)*d(clamp(t))
def mod(a,t):return a*d(t)
def grid(x0,x1,y0,y1):
    return np.meshgrid((np.arange(x0*S,x1*S,dtype='f')+.5)/S,(np.arange(y0*S,y1*S,dtype='f')+.5)/S)
def paint(x,y,col):
    H,W=col.shape[:2]
    atlas[y*S:y*S+H,x*S:x*S+W]=col

def noise(x,y,seed):
    rng=np.random.default_rng(seed)
    val=rng.normal(size=(512,512)).astype('f')
    i=np.floor(x).astype('i');j=np.floor(y).astype('i')
    a=x-i;b=y-j
    a=a*a*(3-2*a); b=b*b*(3-2*b)
    i&=511;j&=511;k=(i+1)&511;l=(j+1)&511
    return ((val[j,i]*(1-a)+val[j,k]*a)*(1-b)+(val[l,i]*(1-a)+val[l,k]*a)*b).astype('f')
def grain(x,y,seed=1):
    n=noise(x/19,y/18,seed)
    m=noise(x/6,(y+x*.23)/3.5,seed+1)
    p=noise((x+y)/4,(y-.46*x)/1.15,seed+2)
    f=noise(x/1.03,y/1.21,seed+4)
    fibre=noise((x-.4*y)/1.1,(y+.7*x)/5,seed+3)
    fleck=maximum(fibre-1.26,0)**2-maximum(.65*f+fibre*.55-1,0)
    return 2.7*n+2.8*m+2.1*p+2.55*f+1.8*fibre+6.2*fleck
def gold(c,k,x,fac=1.):
    # k is the signed distance to a fine line
    glint=.52+.3*sin(.068*x+2)+.23*cos(.136*x)
    gold=mix(C([203,98,31]),[255,190,52],.56+.37*glint)
    gold=mix(gold,[255,252,177],bell(k-.63,.76)*(.51+.59*glint))
    c=mix(c,[132,48,20],.68*cover(abs(k)-2.3))
    return mix(c,mod(gold,1+(fac-1)*.47) if isinstance(fac,np.ndarray) else gold,cover(abs(k)-1.57))

def pigment(h,t,lit,w=0):
    if not h:
        col=mix(C([148,24,53]),[245,49,35],t)
        col=mix(col,[255,101,48],lit)
        col+=tint([-25,-7,9],w*clamp(1-t*.55))
    else:
        col=mix(C([31,39,120]),[37,120,233],t)
        col=mix(col,[81,197,255],lit)
        col+=tint([-7,-16,-27],w*clamp(1-t*.5))
    return col
def daisy(c,x,y,r,n=8,angle=0):
    # Rounded stamped petals, with a smaller honey-coloured raised button.
    rr=sqrt(x*x+y*y)
    th=np.arctan2(x,y)+angle
    a=th-(2*pi/n)*np.round(th*n/(2*pi))
    u=rr*sin(a)/r;v=rr*cos(a)/r
    w=(.208 if n==8 else .251)*(.76+.38*v)
    edge=(sqrt((u/w)**2+((v-.58)/.419)**2)-1)*.235*r
    c=mix(c,[95,43,26],.47*bell(maximum(0,edge-2),3.4))
    c=mix(c,[149,63,18],cover(edge-r*.061))
    hi=clamp(.61+.4*y/r+u*.88)
    pet=mix(C([238,92,12]),[255,209,48],hi)
    pet=mix(pet,[255,148,13],bell(rr/r-.34,.22)*.9)
    pet=mix(pet,[255,242,133],.95*bell(edge+1.3,r*.065)*clamp(.62+y*.7/r+u*2))
    pet=mix(pet,[255,245,151],.74*bell(v-.74,.22)*bell(u+.046,.052))
    pet=mix(pet,[197,75,13],.6*bell(v-.34,.27)*bell(u,.031))
    c=mix(c,pet,cover(edge))
    h=rr-r*.28
    c=mix(c,[142,48,10],.7*bell(maximum(h-.5,0),r*.114))
    c=mix(c,[155,54,9],cover(h-r*.054))
    c=mix(c,mix(C([236,96,13]),[255,219,45],.58+y*2.1/r),cover(h))
    c=mix(c,[255,245,156],.94*bell(h+1.3,.93)*clamp(y*5/r))
    return mix(c,[255,255,218],bell(x/r+.085,.09)*bell(y/r-.119,.073))

def leaf(c,u,v):
    t=clamp(u);shape=clamp(sin(pi*t))**.82
    m=v-.034*sin(pi*t*2+.4)-.092*sin(pi*t)
    k=(abs(m)-shape*(.165+.043*t))*54
    k=maximum(k,maximum(-u,u-1)*49)
    c=mix(c,[93,59,27],.48*bell(maximum(k+.6,0),3))
    c=mix(c,[72,79,20],cover(k-1.08))
    l=mix(C([55,94,25]),[181,203,33],(.32+t*.5+.22*np.sign(m)+.16*cos(2*pi*t)))
    side=(t-2.4*abs(m))
    lines=bell((side-.08)% .206-.103,.016)*clamp((1-t)*3)
    l=mix(l,[238,232,61],.6*lines)
    l=mix(l,[247,227,77],.89*bell(m,.017))
    l=mix(l,[234,244,72],bell(k,.9)*.52)
    return mix(c,l,cover(k))
def droplet(c,x,y,r):
    # pond beads with a bottom caustic and one small sky reflection
    p=x/r;q=y/r
    t=sqrt(p*p+q*q)
    a=sqrt((p-.11)**2+(q+.16)**2)
    c=mix(c,[37,50,86],.52*bell(a-1,.24))
    ins=mix(c,[70,100,148],clamp(.33+q*.19))
    ins=mix(ins,[172,244,255],.89*bell(t-.74,.27)*clamp(-q*1.45))
    ins=mix(ins,[216,244,252],.87*bell(t-.94,.089))
    ins=mix(ins,[255,255,255],1.42*bell(p+.29,.235)*bell(q-.43,.23))
    ins=mix(ins,[255,255,255],.89*bell(p-.14,.12)*bell(q-.568,.11))
    return mix(c,ins,cover((t-1)*r))

def crease(c,k,weight=1):
    # White broken edge, violet occlusion strip, a softer secondary bounce
    shadow=(.14*bell(k+1.1,1.6)+.19*bell(k+3,6)+.09*bell(k+6,15))*weight
    c=mix(c,[64,40,72],shadow)
    return mix(c,[255,247,203],(.78*bell(k-.8,1.16)+.18*bell(k-2.8,3))*weight)
def wetness(c,x,y,w,h=0):
    if not w:return c
    w=w*.5
    tide=(4.5*noise(x/16,y/13,43)+1.83*noise(x/4.3,y/3,44)+2*noise(x/2,y/2,45))
    line=y-(18+51*w+16*sin(x/39+1.9)+7*sin(x/17)+tide)
    line2=y-(35+58*w+13*cos(x/41)+tide)
    a=smooth(9,-6,line)
    c=mix(c,[65,99,126],.136*smooth(6,-18,line2)*w)
    c=mix(c,[50,78,114],(.24+.22*w)*a)
    c=mix(c,[31,68,97],(.19*bell(line+2.7,1.8)+.11*bell(line+5,5))*w)
    c=mix(c,[187,226,226],.32*bell(line-1.15,1.4))
    return c

def outside(h,w):
    x,y=grid(-8,332,-14,186)
    g=grain(x,y,77)
    z=clamp(y/174);u=clamp(x/313);a=w*.5
    # Facets of the pressed hull: warm paper with cool water bounce.
    c=mix(C([165,119,112]),[255,233,186],smooth(-.18,.52,z))
    c=mix(c,[255,247,220],.52*bell(y-81,30))
    c=mix(c,[158,218,241],.38*bell(y-12,19))
    c=mix(c,mix(C([65,97,134]),[210,230,231],z**.46),.82*a*np.ones_like(x))
    p=clamp(.47+.31*sin(x*.031)-.21*cos(x*.076))
    c+=tint([1,.81,.64],9*sin(2.9*pi*u)+p*4)
    # primary racing ink
    lower=107+4*sin(3.1*u)+1.1*cos(9*u)
    upper=164+1.84*cos(2*pi*u)
    red=pigment(h,.73+.24*sin(x*.043)+.18*cos(x*.078)+.16*bell(y-152,25),.45*bell(y-158,12)+.32*p**3,a)
    c=mix(c,[104,47,59],.31*bell(y-lower+1.5,5))
    c=mix(c,red,minimum(cover(lower-y),cover(y-upper)))
    c=gold(c,y-lower,x)
    c=gold(c,y-upper,x)
    c=mix(c,[255,241,174],.29*bell(y-lower-3,1.8))
    lowerpin=21+13*u**2
    c=mix(c,pigment(h,.66+.25*p,.16*p,a),cover(abs(y-lowerpin)-2.9))
    c=mix(c,[255,221,138],.45*bell(y-lowerpin-3.7,.87))
    # The garden press mark on both sides
    c=daisy(c,x,(y-65)*.82,30.3)
    c=leaf(c,(x-38)/53,(y-49-(x-38)*.46)/67)
    # Specks of gold flanking the leaves
    for i,j,r in [(103,76,3.7),(115,82,1.9)]:
        k=np.hypot(x-i,y-j)
        c=mix(c,[179,89,20],cover(k-r-1.05))
        c=mix(c,[255,188,40],cover(k-r))
        c=mix(c,[255,255,192],.93*bell(k-r*.49,1.2))
    # Alternating flaps of folded paper.
    k= x-86-(174-y)*.66
    c+=tint([-17,-20,-16],smooth(-3,1,k)*(.54+.46*bell(k-8,49)))
    c=crease(c,k,1.12)
    c=crease(c,x-85,.37*smooth(32,152,y))
    c=crease(c,(313-x)-(.28*(171-y)),.75*smooth(80,58,y)+.30)
    c=crease(c,x-310,.86)
    c=mix(c,[250,226,187],.17*smooth(312,315,x))
    # burnished seed motif in the shoulder of the stripe
    for i,j,r in [(224,139,7.1),(202,138,3.4),(241,140,3.2)]:
        seed=(abs(x-i)*.74+abs(y-j)*1.25)
        c=mix(c,[93,30,20],.52*cover(seed-r-1.5))
        c=mix(c,mix(C([255,142,28]),[255,244,174],.6+(y-j)*.11),cover(seed-r))
    c=wetness(c,x,y,w)
    c+=tint([1,.86,.72],g)
    if w:
        # ragged exposed fibres along nicks in the waterlogged lip
        edge=sin(.42*x)+1.33*noise(x/5,y/4,62)+.24*g
        c=mix(c,[249,243,209],.65*cover(166-y+edge)*bell(y-165,4.1))
        for mark,slant in [(86,.22),(149,-.68),(224,.42),(262,-.17)]:
            r=x-mark+slant*(174-y)+.26*edge
            c=crease(c,r,clamp((y-67)/92)*.77*a)
            c=mix(c,[243,237,211],.78*cover(abs(r)-1.3+edge*.52)*smooth(129,159,y)*a)
    c=mix(c,[76,54,76],.35*bell(y-1,5))
    c=mix(c,[253,226,177],.72*bell(y-6.6,1.3))
    c=mix(c,[168,84,45],.22*bell(y-170,1.15))
    c=mix(c,[255,247,215],.85*smooth(169,176,y))
    c=mix(c,[223,240,237],a*.8*smooth(169,176,y))
    c=mix(c,[255,255,240],.89*bell(y-177,1.36))
    c=mix(c,[162,107,89],.47*bell(y-182,1.7))
    if w:
        for i,j,r in [(61,143,5.7),(70,133,2.6),(247,75,7.1),(284,142,3.7)]+([(136,121,8.4),(128,131,2.5),(190,98,3.7),(32,89,3.6),(255,68,2.8)] if w==2 else []):
            c=droplet(c,x-i,y-j,r)
    paint(w*340,h*200,c)

def inside(w):
    x,y=grid(-8,332,-10,123)
    g=grain(x,y,52)
    u=clamp(x/313);z=clamp(y/113);a=w*.5
    c=mix(C([100,50,69]),[254,206,167],z**.77)
    c=mix(c,[255,244,222],smooth(.45,1.25,z))
    c=mix(c,mix(C([45,57,92]),[207,231,235],z**.87),np.full_like(u,.92*a))
    c+=tint([1,.84,.42],12*sin(pi*u*3)+16*bell(x-184,56)-11*bell(x-311,14)+g)
    c=crease(c,x-85,1.16)
    c=crease(c,311-x,.97)
    c=mix(c,[50,35,67],(.13+.11*a)*bell(x-17,67)*bell(y-45,48))
    c=crease(c,169-x-y*1.23,.49*smooth(8,81,y))
    c=crease(c,201+y*.98-x,.54)
    c=mix(c,[45,33,65],.35*bell(y-2,9))
    c=mix(c,[255,241,206],.65*bell(y-109,1.4))
    c=wetness(c,x,y,w)
    if w:
        for i,j,r in [(139,75,5.8),(150,66,2.8),(272,93,3.4)]:
            c=droplet(c,x-i,y-j,r)
    paint(340*w,400,c)

def peak(w):
    x0,y0=grid(-8,332,-9,265)
    a=.5*w
    for h in (0,1):
        x,y=(326-x0,256-y0) if h else (x0,y0)
        z=clamp(y/256); u=clamp(x/(270-240*z))
        g=grain(x,y,136)
        # Curved bounce light from the folded basin below the peak
        c=mix(C([102,55,73]),[251,215,176],smooth(-.03,.52,z))
        c=mix(c,[255,247,219],smooth(.32,.82,z))
        c=mix(c,mix(C([50,61,94]),[221,238,238],smooth(-.08,.8,z)),a*.85*np.ones_like(x))
        lt=9*cos(pi*(u-.39)*2.4)-9*bell(x,17)+6*sin((x+y*.12)*.047)
        c+=tint([1,.91,.79],lt)
        c=mix(c,[64,36,64],.54*bell(y,13))
        # Echo the main racing stripe in two rising chevrons
        k=(y-89-.426*x)
        # change direction at the corners
        k=maximum(k,y-89+.293*x-.293*(270-240*z))
        t=.93-.18*sin((x+y*.15)*.071)-.22*bell(x,13)
        c=mix(c,[132,74,59],.32*bell(k+3,6))
        ink=pigment(h,t,.54*bell(x-58,31)+.36*bell(k-62,6),a)
        c=mix(c,ink,cover(abs(k-12)-12))
        c=mix(c,ink,cover(abs(k-54)-11))
        for l in [0,24,43,65]:c=gold(c,k-l,x+y*.12)
        c=crease(c,x-1.7,.96)
        c=crease(c,(270-240*z)*.408-x,.75)
        c=crease(c,x-(267-240*z),.97)
        c=mix(c,[125,66,38],.54*bell(y-255,6))
        c=wetness(c,x,y*.86,w)
        c+=tint([1,.87,.75],g)
        if w:
            for i,j,r in [(67,115,5.7),(73,126,2.4),(121,79,4.3)]+([(19,169,4.1),(15,161,2.1),(100,58,6.7),(168,62,2.7)] if w==2 else []):
                c=droplet(c,x-i,y-j,r)
        if not h: base=c
        else: base=np.where(d(x+240*z<283),c,base)
    paint(w*340,533,base)

def flag(h):
    x,y=grid(-8,352,-107,110)
    g=grain(x,y,65)
    u=clamp(x/343);v=clamp(.5+y/(174-160*u))
    wave=sin(2.53*pi*u+.38*v)
    t=.47+.41*wave+.24*v-.25*bell(x-7,12)
    lt=.55*bell(u-.175,.14)+.33*bell(u-.8,.094)+.26*bell(v-.9,.16)
    c=pigment(h,t,lt)
    c+=tint([1,.51,.49],g*1.2)
    c=mix(c,[66,32,52],.45*bell(x,6))
    c=mix(c,[255,214,131],.57*bell(x-9,1.7))
    k=87-80*u-abs(y)
    c=mix(c,[128,46,29],.5*bell(k-5,3.5))
    c=gold(c,k-4,x)
    c=mix(c,[253,181,49],.74*smooth(3,.56,k))
    c=mix(c,[255,249,186],.94*bell(k-.8,1.2))
    c=daisy(c,(x-80)*.952,y-1,51,7,-.16)
    c+=tint([1,.87,.64],.49*g)
    paint(360*h,807,c)

def pin():
    x,y=grid(-13,16+267,-15,80)
    u=clamp(x/267);v=y/72
    gl=cos(4*pi*v+pi)
    sl=sin(y*.78+sin(x*.06+y*.28)+.4*sin(x*.034))
    g=noise(x/24,y/1.45,14)+.48*noise(x/8,y/1.13,15)
    c=mix(C([93,37,24]),[236,151,67],.57+.36*gl+.12*g-.09*sl)
    c=mix(c,[255,202,113],.77*bell(gl-.98,.29))
    c=mix(c,[80,36,28],.62*bell(x-2,13)+.48*bell(x-261,12))
    c=mix(c,[85,34,24],.76*bell(v-.025,.095)+.78*bell(v-.993,.087))
    for k in [14,20,65,71,247,253]:
        c=gold(c,x-k,y*1.9,1+gl*.55)
    paint(728,807,c)
    x,y=grid(-13,16+267,-8,114)
    u=x/267;v=y/102
    hl=cos(4*pi*u+2.42)
    c=mix(C([156,61,13]),[255,166,19],.22+.21*hl+.89*v)
    c=mix(c,[255,241,94],smooth(.33,.99,v))
    c=mix(c,[255,222,86],.45*bell(v-.13,.11))
    c=mix(c,[254,253,196],.76*bell(hl-1,.41)*bell(v-.69,.31))
    c=mix(c,[255,255,247],1.16*bell(hl-1,.082)*bell(v-.733,.125))
    c=mix(c,[255,252,200],.52*bell(v-.952,.12))
    c+=tint([1,.74,.53],grain(x,y,165)*.66)
    paint(728,902,c)

def build(path):
    global atlas
    atlas=np.full((1024*S,1024*S,3),210,'f')
    for w in range(3):
        for h in range(2): outside(h,w)
        inside(w);peak(w)
    flag(0);flag(1);pin()
    atlas[:,1020*S:,:]=atlas[:,1020*S-1:1020*S,:]
    assert np.isfinite(atlas).all()
    a=atlas.reshape(1024,S,1024,S,3).mean(axis=(1,3))
    rgba=np.ones((1024,1024,4),dtype='f')
    rgb=clamp(a/255)
    rgba[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im=bpy.data.images.new("Garden print",width=1024,height=1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(rgba.ravel())
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB';sc.render.dither_intensity=0
    im.save_render(str(path),scene=sc)
    bpy.data.images.remove(im)
