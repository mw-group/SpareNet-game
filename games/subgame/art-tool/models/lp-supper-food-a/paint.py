"""Paint the unlit atlas in surface coordinates, using Blender's smoothed normals.
All color choices are sRGB. The two-times bake is box filtered after bleeding the UVs.
"""
import numpy as np
from numpy import sin,cos,exp,abs,sqrt,pi,maximum as mx,minimum as mn
from shapes import rects

def sat(x):return np.clip(x,0,1)
def smooth(a,b,x):
    f=sat((x-a)/(b-a))
    return f*f*(3-2*f)
def sq(x):return x*x
def bump(x):return exp(-x*x)
def spot(x,y):return exp(-x*x-y*y)
def cut(x,y,f=.14):return smooth(1+f,1-f,x*x+y*y)
def col(c):
    return np.array(list(bytes.fromhex(c)),dtype='f') if isinstance(c,str) else c
def mix(a,b,x):
    a=col(a);b=col(b)
    return a+(b-a)*np.asarray(x)[...,None]
def ramp(u,*colors):
    c=col(colors[0])
    for i,b in enumerate(colors[1:]):
        c=mix(c,b,sat(u*(len(colors)-1)-i))
    return c
def tint(c,x,amount=(1,1,1)):
    return c+np.asarray(x)[...,None]*np.array(amount,dtype='f')
def hash2(x,y):
    # Lattice noise, fixed seed.
    x=x.astype('int32')
    y=y.astype('int32')
    a=x*96721+y*239461+1840265
    a=(a^(a>>13))*1274126177
    return ((a^(a>>16))&65535).astype('f')/32768-1
def noise(x,y):
    i=np.floor(x);j=np.floor(y)
    u=smooth(0,1,x-i);v=smooth(0,1,y-j)
    a=hash2(i,j)*(1-u)+u*hash2(i+1,j)
    b=hash2(i,j+1)*(1-u)+u*hash2(i+1,j+1)
    return a+(b-a)*v
def noise3(x,y,z):
    k=np.floor(z)
    t=smooth(0,1,z-k)
    a=noise(x+17*k+5,y-11*k)
    return a+(noise(x+17*k+22,y-11*k-11)-a)*t
def flecks(x,y):
    i=np.floor(x);j=np.floor(y)
    x=x-i-.5-.236*hash2(i+4,j)
    y=y-j-.5-.235*hash2(i,j-5)
    r=.16+.078*hash2(i+18,j-6)
    return cut((x+.19*y)/r,y*1.21/r,.32),hash2(i,j)
def gleam(x,y):
    # A broad reflection, broken by two small pin lights
    return sat(.34*spot(x/1.62,y/1.62)+.84*cut(x,y,.31)+.68*cut((x-1.51)/.32,(y+.3)/.47,.35))
def norm(n):
    return n/np.maximum(.0001,np.linalg.norm(n,axis=1)[:,None])
def shade(patch,s,p,n,g,st):
    x,y,z=p.T
    u,v,w=n.T
    X,Y,Z=g.T
    U,V=st.T
    # Slanting brush grain and minute variation, common to all materials.
    a=X*71+Z*29; b=Y*88-Z*91
    coarse=noise(a,b)
    brush=noise(2.46*a+.51*b,b*1.32)
    fine=noise(X*320+Y*84+Z*179,(Y-Z)*332)
    grain=coarse*1.49+brush*1.55+fine*2.18
    L=sat(.38+.54*w-.209*u-.112*v)
    low=smooth(.21,-.54,w)
    P=patch
    if P in ['tan','pale']:
        # Eggshell freckles and warm occlusion in the gap between the pair.
        tan=P=='tan'
        lit=sat(.46+.44*z-.226*x-.134*y+.085*w)
        c=ramp(lit,*(['9e503a','d68959','f6b67b','ffd29b','ffedc7'] if tan else ['bf7553','e8ae81','ffdbad','ffedce','fff9e9']))
        c=tint(c,4*noise(x*8+y*4,z*9)+grain,(.45,.86,1))
        for scale,k in [(5.6,.64),(9.7,.33)]:
            for a0,b0,axis in [(x,y,z),(y,z,x),(z,x,y)]:
                blot,amt=flecks((a0+tan*.357)*scale+3.23,b0*scale+.112+axis*.28)
                c=mix(c,'a84920' if tan else 'cf7139',blot*k*smooth(-.41,.52,amt)*smooth(.47,.807,abs(axis)))
        sh=mx(0,(x*.94+y*.32)*(1-2*tan))
        c=mix(c,'824228',sat(sh**6*.61+low*.082))
        r=x*.766+y*.643
        t=y*.766-x*.643
        c=mix(c,'fffcf1',.24*spot((r+.38)/.44,(t+.21)/.41)*smooth(0,.4,z))
        q=x+.418
        h=y+.355
        c=mix(c,'ffffff',(.75*cut((q-.29*h)/.142,h/.176,.35)+.42*spot(q/.21,h/.23)+.71*cut((q+.16)/.049,(h-.18)/.054))*smooth(.35,.65,z))
        c=mix(c,'fff3cc',.37*spot((x-.38)/.23,(z-.7)/.17)*sat(y*3))
    elif P=='sunbase':
        c=ramp(z,'d38b48','e7af69','cd773a')
    elif P=='sun':
        q=x-.048; h=y+.056; t=np.arctan2(h,q)
        r=z
        # Soft white, halo of the yolk and undulations in the albumen
        rip=noise(x*6.4,y*6.4)
        outer=noise(x*14,y*14)
        c=ramp(sat(L+.079*rip),'bb7750','d79f74','f4d8b8','fff2de','fffefa')
        c=tint(c,-14*bump((r-.733+.035*rip)/.053)+3*rip+grain*.7,(.52,.83,1))
        c=mix(c,'ce6f25',.52*bump((r-.461)/.052)+.12*bump((r-.49)/.118))
        c=mix(c,'fff9dc',.55*bump((r-.6+.015*rip)/.026))
        wave=.017*rip+.016*outer+.008*grain/4
        rim=r+wave
        crust=ramp(sat(.49+.50*w-.124*u+.16*coarse+.091*fine),'a74620','d47123','f79c29','ffbe41','ffe88b')
        crust=mix(crust,'ae4d18',.33*smooth(.945,.98,rim))
        c=mix(c,'efab50',.79*smooth(.806,.911,rim))
        c=mix(c,crust,smooth(.848,.882,rim))
        c=mix(c,'fffada',.88*bump((rim-.864)/.009)*smooth(-.34,.5,coarse+.35*brush))
        c=mix(c,'fff3bd',.81*bump((rim-.919)/.015)*smooth(-.45,.46,brush))
        for scale in [13,22]:
            f,i=flecks(x*scale,y*scale)
            c=mix(c,'fff8c1',f*.68*smooth(.72,.89,r)*smooth(-.4,.26,i))
            c=mix(c,'b96322',f*.72*smooth(.78,.94,r)*smooth(-.43,-.8,i))
        for ax,ay,uv in [(-.19,.809,.046),(-.611,-.52,.057),(.545,-.572,.048),(.656,.183,.049),(-.616,.227,.038),(-.572,.267,.021),(.681,.249,.022),(-.525,-.536,.021),(.583,-.512,.026),(.068,-.693,.057)]:
            A=(x-ax)/uv; B=(y-ay)/uv
            c=mix(c,'df8f3d',.32*bump((sqrt(A*A+B*B)-.95)/.32))
            c=mix(c,'fff5d1',.74*cut(A,B,.37))
            c=mix(c,'ffffff',.96*cut((A+.25)/.63,(B-.24)/.37,.37))
        for ax,ay,wd in [(-.59,-.26,.113),(.585,-.43,.092),(.53,.36,.077),(-.20,.612,.076),(.15,-.706,.12)]:
            A=(x-ax)*ay-(y-ay)*ax;B=(x-ax)*ax+(y-ay)*ay
            c=mix(c,'ffffff',.94*gleam(A/wd/.65,B/.024))
        # Translucent yolk with a warm lower bounce
        yc=ramp(sat(.33+.55*w-.252*u+.193*v+.077*coarse*.3),'d4560b','f37d06','ffa200','ffbe09','ffe13f')
        yc=mix(yc,'ed6c00',.51*bump((r-.419)/.035))
        yc=mix(yc,'fff080',.55*bump((r-.384)/.014)*smooth(.3,.9,sin(t+1.8)))
        A=q+.153; B=h-.144
        yc=mix(yc,'fffff5',gleam((A-.55*B)/.125,(B+.6*A)/.071))
        yc=mix(yc,'fffdce',.96*cut((q+.265)/.033,(h+.007)/.047)+.66*cut((q-.222)/.055,(h+.176-.34*(q-.222))/.023))
        yc=tint(yc,grain*.42)
        c=mix(c,yc,smooth(.453,.431,r+.002*rip))
    elif P in ['fish','sail','fork']:
        c=bluefish(P,p,n,g,st,L,grain)
    elif P in ['coal','coalbase']:
        c=char(P,p,n,g,L,grain,coarse,brush)
    elif P in ['fresh','pink','fan','crisp']:
        c=prawn(P,p,n,g,st,L,grain,coarse,brush)
    else:
        c=meat(P,s,p,n,g,L,grain,brush)
    return np.clip(c,0,255)

def bluefish(P,p,n,g,st,L,grain):
    x,y,z=p.T;u,v,w=n.T
    U,V=st.T
    X,Y,Z=g.T
    if P=='fish':
        ang=np.arctan2(y,abs(z)+.0001)
        r=np.sqrt(y*y+z*z)
        # A blue-green back grading through moonstone into a pale belly.
        H=r*ang
        wave=noise(.6*x+.17*H,.52*H)
        val=.5+.41*ang+.035*sin(x*.275+1)+.015*wave
        c=ramp(val,'ffdaa7','ffeed1','d6efe1','75d1cd','3aaec4','398dcc','3867b0','334286')
        c=tint(c,(L-.67)*66+grain+wave*3,(.97,.79,.63))
        c=mix(c,'294c81',sat(.225*(1-w)+.223*smooth(11,18,x))*smooth(-1.62,-.12,ang))
        c=mix(c,'f7ab69',.39*smooth(-1.18,-1.56,ang))
        gill=-9.9-.039*(H+.55)**2-.151*H
        G=x-gill
        # Individually scalloped overlapping scales. The rows shrink into the peduncle.
        yy=(ang*1.99+.12*cos(x*.25)+.084*sin(ang*2.3+x*.11)+.013*wave)
        row=np.floor(yy+.5)
        dy=yy-row
        xx=x/5.29+.00130*(x+4)**2+.024*H-.5*row+.011*wave
        line=xx-.42*sqrt(mx(0,1-(dy/.519)**2))
        d=(line+.5)%1-.5
        field=smooth(-.13,1.3,G)*smooth(19,11.7,x)*smooth(-1.29,-.51,ang)*smooth(1.57,1.1,ang)
        sca=hash2(np.floor(line),row)
        c=tint(c,(10*sca+16*sin(-6.28*d-.68)+6*cos(dy*6.28))*field,(.46,.9,1))
        c=mix(c,'163d79',field*(.30*bump((d-.052)/.073)+.19*bump((d-.012)/.022)))
        c=mix(c,'cbfffb',field*(.55*bump((d+.046)/.035)+.14*bump((d+.106)/.119))*(.71-.54*dy))
        c=mix(c,'effff8',field*.66*cut((d+.109)/.048,(dy-.23)/.133)*smooth(-.24,.55,sca))
        c=mix(c,'e8fff2',field*.45*cut((d+.19)/.052,(dy-.008)/.051)*smooth(.19,.89,sca))
        # Face mask, porcelain cheek, and gill cover
        c=mix(c,'8ae3e6',.35*spot((x+17)/7.1,(H+1.65)/5.22))
        coverage=smooth(-1,-.45,ang)*smooth(1.24,.55,ang)
        c=mix(c,'224677',coverage*(.44*bump((G-.31)/.84)+.32*bump(G/.266)))
        c=mix(c,'e2fff0',.48*coverage*bump((G+.436)/.318))
        c=mix(c,'ffba80',.44*spot((x+15.7)/2.54,(H+6.35)/1.61))
        # Swept pectoral flipper, painted as a shell relief with curved rays
        a=(x+4.8)/5.72
        b=(H+4.6-1.52*a+.58*a*a)/(2.74+.61*np.clip(a,-1,1))
        dist=(abs(a)**2.13+abs(b)**2)**.5
        shadow=sqrt(sq(a-.024)+sq(b+.32))
        c=mix(c,'183962',.62*smooth(1.34,.61,shadow))
        fin=ramp(sat(.62+.25*b-.19*a+.15*cos(b*8.8+.43*a)),'203b72','286593','258cb2','4ac3cf','8ef0e1')
        fin=mix(fin,'235686',.81*smooth(.76,1.02,dist))
        fin=mix(fin,'d9ffff',.83*bump((dist-.876)/.052)*smooth(-.47,.81,b-.45*a)+.66*bump((b-.12+.11*a)/.082)*bump((a+.28)/.66))
        c=mix(c,fin,smooth(1.05,.972,dist))
        # Mouth hooks into the front edge of the muzzle.
        lip=H-(-.75-.95*(x+26)-.48*sin((x+26)*1.39))
        l=smooth(-20.61,-22.24,x)*smooth(0,1,r)
        c=mix(c,'32506b',l*(.75*bump(lip/.305)+.17*bump((lip+.04)/.62)))
        c=mix(c,'fff5d5',l*.82*bump((lip+.531)/.29))
        # Eye dish, gold inner iris, ink-blue pupil and bright diamond glint.
        A=(x+17.79)/3.61; B=(H+2.01)/4.05
        D=np.hypot(A,B)
        c=mix(c,'244571',.71*spot(A/1.43,(B-.22)/1.39))
        c=mix(c,'c8fffc',.77*bump((D-1.17)/.086))
        eye=ramp(sat(.47-.51*B),'263779','4862a6','8bd9e1','fff2bd')
        eye=mix(eye,'15224a',smooth(.754,.963,D))
        eye=mix(eye,'fefce2',.96*smooth(.91,1,D))
        eye=mix(eye,'294976',.92*smooth(1.02,1.095,D))
        eye=mix(eye,'101734',smooth(.732,.669,np.hypot(A+.087,B-.06)))
        eye=mix(eye,'faffff',smooth(.427,.32,abs(A+.27)+abs(B-.332))+.92*cut((A-.385)/.109,(B+.206)/.107))
        eye=mix(eye,'7d9dd3',.29*spot(A/.74,(B-.56)/.31))
        c=mix(c,eye,smooth(1.115,1.044,D))
        c=mix(c,'d4ffff',.31*spot((x+14)/6.76,(H-5.09)/2)+.62*cut((x+16.2)/2.17,(H-4.92-.14*(x+16.2))/.469))
        # Soft dusk under the fin root.
        c=mix(c,'223464',.64*spot((x+.31)/8.4,(ang-1.34)/.292))
        # Fade the cream underside into the caudal stem before the fork.
        c=mix(c,'316da1',smooth(12.2,19.17,x))
        c=mix(c,'234b83',smooth(1.18,1.49,ang)*smooth(-13,-10,x)*smooth(11,7,x)*.72)
        for a,b,rad in [(-12.2,3.86,.306),(-13.26,4.29,.443),(-14.07,3.27,.214),(-15.38,3.78,.275),(-13.4,-4.4,.295),(-14.25,-5.07,.187)]:
            c=mix(c,'fffbd3',.82*cut((x-a)/rad,(H-b)/rad))
    elif P=='fork':
        Y=abs(y)
        d=Y/(3.23+.71*(x-19.1))
        t=d*3.52+.12*sin(.39*(x-19))+.045*noise(x,y)
        light=cos(t*2*pi)
        c=ramp(sat(.35+.31*L+.152*light+.13*cos(t*1.7)-.26*smooth(.84,1.04,d)),'21336e','2b5295','3383b5','43b4c3','86e2d6')
        c=mix(c,'233a77',.74*bump(y/1.09)+.41*smooth(30,33,x))
        c=mix(c,'c5fff9',.64*bump((t%1-.236)/.077)*bump((x-26.8)/4.8))
        c=mix(c,'cefffb',.52*cut((x-28.8)/2.53,(Y-6.74-.484*(x-28.8))/.34))
        c=mix(c,'316da1',smooth(23,19.17,x))
        c=tint(c,grain)
    else:
        a=(x+11.1)/21.1
        h=mn(V,1-V)*2
        q=h+.11*sin(4.1*a)+.045*cos(6*h+3*a)
        c=ramp(sat(.39+.24*L+.149*sin(15*q)+.21*h),'23477f','286192','278fb1','4ac3cc','aaf2dc')
        c=mix(c,'234b83',smooth(.37,0,h))
        c=mix(c,'244a84',.67*smooth(.108,0,mn(U,1-U)))
        c=mix(c,'bcffff',.73*bump((q-.61)/.051)*bump((a-.47)/.42))
        c=tint(c,grain)
    return c

def bread(g,n,L,grain):
    # Coarse broken flakes with a bright lip and toasted cavities underneath.
    x,y,z=g.T;u,v,w=n.T
    a=x*62+3.3
    b=y*62+1.4
    h=z*62
    grain0=noise3(a*.44,b*.44,h*.44)
    a+=.31*noise3(b*.66,a*.73,h*.61)
    b+=.27*noise3(a*.93,b*.7,h*.78)
    h+=.41*noise3(h*.66,b*.82,a*.74)
    large=noise3(a,b,h)
    small=noise3(2.16*a+5,b*2.16,h*2.16)
    bits=noise3(a*3.9,b*3.9,h*3.9)
    tone=large+.514*small+.29*bits+.31*grain0
    top=noise3(a-.18,b-.042,h+.48)+.587*noise3(2.16*a+4.66,b*2.16-.121,h*2.16+.65)
    relief=.086*tone+.146*(tone-top)+.059*smooth(-.14,.21,tone)
    lm=sat(.016+.842*L+relief)
    c=ramp(lm,'7e2e10','ac3d0e','db5f0c','f88a12','ffa91f','ffbd31','ffe076')
    c=mix(c,'fff6bf',.91*smooth(.21,.77,tone)*L*bump((tone-top-.69)/.47))
    c=mix(c,'b64614',.49*bump((tone+.73)/.212))
    c=mix(c,'ffffbd',.78*smooth(.32,.72,bits)*smooth(-.47,.45,tone)*L)
    for a0,b0,axis in [(a,b,w),(b,h,u),(h,a,v)]:
        f,i=flecks(.64*a0,.67*b0)
        c=mix(c,'fffabb',f*.98*smooth(-.78,.24,i)*L*smooth(.32,.69,abs(axis)))
        c=mix(c,'943311',f*.63*smooth(-.31,-.93,i)*smooth(.32,.69,abs(axis)))
    return tint(c,grain*2.02,(.58,1,.86))
def prawn(P,p,n,g,st,L,grain,coarse,brush):
    x,y,z=p.T;u,v,w=n.T
    X,Y,Z=g.T;U,V=st.T
    if P=='fan':
        a=mn(V,1-V)*2
        ray=(U-.5)*3/(.539+.477*smooth(0,.66,a))
        h=cos(ray*2*pi+.46*sin(5*a)+.074*coarse)
        c=ramp(sat(.31+.309*L+.169*h+.109*sin(a*4)-.13*a),'94212a','bd2e21','e74123','ff5c2c','ff863d','ffc46c')
        c=mix(c,'8b2122',.67*smooth(-.46,-1,h)*smooth(.03,.62,a))
        c=mix(c,'ffd595',bump(((ray+.241+.061*sin(5*a))%1-.5)/.085)*bump((a-.49)/.29)*.8)
        c=mix(c,'ffba60',.77*bump((ray+.22+.06*sin(4*a)-np.round(ray+.22+.06*sin(4*a)))/.065)*bump((a-.53)/.341))
        c=mix(c,'ffdc94',.54*bump((a-.82)/.035)*smooth(-.53,.76,h))
        c=mix(c,'b93120',smooth(.26,0,a))
        return tint(c,grain)
    ang=np.arctan2(y,abs(z)+.001)
    at=ang+.14*sin(x*2.51)
    ph=x+.055*sin(3.22*ang+1.96*x)+.018*coarse+.01*brush
    base=np.floor(ph+.18)
    F=ph-base
    # Cupped ends of the shell wrap across the top of the meat
    wrap=smooth(.38,1,x)
    d=(ph+.56)%1-.56
    seam=bump(d/.059)*wrap
    fres=smooth(.1,.81,z)
    if P=='crisp':
        c=bread(g,n,L,grain)
        c=mix(c,'d36817',.189*seam)
        c=mix(c,'df6315',.66*smooth(4.78,5,x))
    else:
        pink=P=='pink'
        light=sat(L*.81+.16+.074*cos(6.283*(ph-.42))+.035*coarse)
        c=ramp(light,*(['b54c33','e98353','ffb57d','ffdcab','fff1d6'] if pink else ['b06a59','e69972','ffc69e','ffdfbd','fff0db']))
        stripe=smooth(-.28,-.21,d)*smooth(.134,.096,d)
        stripe=mx(stripe*wrap,smooth(.89,.61,x))
        stripe=mx(stripe,smooth(4.31,4.88,x))
        stripe=mx(stripe,.83*smooth(.21,1.32,ang+.21*sin(ph*6.28)))
        band=ramp(light,*(['962533','cf3625','f9532b','ff7538','ffaf65'] if pink else ['b4514c','db7157','ed9074','ffab88','ffd0ae']))
        c=mix(c,band,stripe*(.94 if pink else .359))
        c=mix(c,'ab3824' if pink else 'b25240',seam*(.403 if pink else .256))
        c=mix(c,'92372a',.178*bump((d+.034)/.157)*wrap)
        c=mix(c,'ffedc9' if pink else 'fff7e4',.74*bump((d-.081)/.036)*wrap*sat(.45+L))
        c=mix(c,'fff5de',.299*bump((ph-.495)%1/.16)*fres)
        c=mix(c,'fff8e2',.27*spot((at-.27)/.55,(d+.416)/.31))
        c=tint(c,grain+brush*2,(.56,1,1))
        for i in range(5):
            width=.134+.043*cos(3.62*i)
            a=(x-i-.351+.093*at)/width
            b=(at-.29+.139*cos(3*i))/(.187+.026*cos(i*4))
            hot=gleam(a,b)
            c=mix(c,'fffffb',.893*hot*sat(2*z))
            c=mix(c,'fff7df',sat(.66*cut((a-1.52)/.44,(b+.54)/.29,.45)+.5*cut((a+.21)/.962,(at+.717-.06*sin(i))/.083,.41))*sat(2*z))
        c=mix(c,'ffedc2',.43*bump((ang-1.264)/.107)*smooth(-.56,.57,coarse))
    c=mix(c,'942737',.28*smooth(-.56,-1.55,ang))
    c=mix(c,'b93120',smooth(4.82,5,x))
    return c

def meat(P,s,p,n,g,L,grain,brush):
    x,y,z=p.T;u,v,w=n.T;X,Y,Z=g.T
    i=int(P[-1])
    if P.startswith('bite'):
        c=bread(g,n,L,grain)
    else:
        cutlet=P.startswith('slice')
        # Ivory striations follow a shallow chevron round each cut edge.
        phase=.217*i+.062*sin(2.9*x+1.71*y+i)+.009*brush+.002*grain
        if cutlet:
            t=(2.06+.095*cos(i*4.3))*y-.716*sqrt(sq(x-.105*cos(4*i))+.038)-.29*z+.182*x*y+phase
        else:
            t=(1.44+.18*sin(5*i))*y+1.32*x+.567*z+.29*x*x+.213*x*y+phase
        d=(t+.5)%1-.5
        vein=bump(d/(.083+.034*sin(5.56*x+1.61*y+i)))
        half=bump((d+.37)/.029)
        line=bump((d-.136)/.12)
        gleam1=smooth(.52,.96,w)*smooth(-.9,-.56,y)
        if cutlet:
            c=ramp(sat(L+.052*sin(t*6.28)+.042*brush),'a93427','d44527','ed5b3e','ff7655','ff9474','ffad8a')
            c=tint(c,grain*1.3,(.55,1,.84))
            c=mix(c,'d83a24',line*.334)
            c=mix(c,'ffebca',vein*.92+half*.35)
            # the pale saddle and a narrow fat line above it
            h=z+.46-.22*x+.097*cos(5*y)+.013*grain
            fat=mx(smooth(.093,-.10,h),smooth(.703,.986,abs(y-.124*z))*.92)
            pale=ramp(L,'a34b35','d6825e','ffb18c','ffd6ad','fff2db')
            pale=tint(pale,-16*vein+grain)
            c=mix(c,pale,fat)
            c=mix(c,'fff5d5',.75*bump((h-.146)/.055))
            edge=.827-abs(y-.122*z)+.039*cos(x*3.5)
            c=mix(c,'fff1d6',.59*bump(edge/.048)*smooth(-.322,.71,z))
        else:
            c=ramp(sat(.044+.988*L+.038*sin(6.28*t)),'aa6746','dba780','f1cfa9','ffe9d0','fff6e4','fffdf6')
            c=mix(c,'bc7138',.205*line+.182*half)
            c=mix(c,'fffdf5',.935*vein)
            c=tint(c,-9*noise(x*9+y*4,z*2)+grain,(.54,.95,1))
        for sign in (-1,1):
            hi=bump((x-.668*sign-.048*y-.08*z)/.083)*bump((y-.05*sin(i*2))/.752)
            c=mix(c,'fffdf6',hi*.81*smooth(.41,.77,z))
        c=mix(c,'fffdf2',.69*bump((y+.672-.056*x-.047*sin(6*x+i))/.041)*bump((x+.12)/.61)*sat(w*2))
        c=mix(c,'fffafa',.69*cut((x+.44+.09*sin(i))/.223,(y+.163+.168*x+.37*cos(i*2.21))/.053)*gleam1)
    # Soft reflected contact from the other real pieces.
    shade=np.zeros_like(x)
    for j,group in enumerate(s.shells):
        if i==j:continue
        points=s.v[group]
        center=(points.max(0)+points.min(0))*.5
        d=center-g
        if P.startswith('slice'):
            d[:,1]=-.267*d[:,0]
            distance=np.linalg.norm(d,axis=1)
            fade=smooth(.104,.05,distance)
        else:
            distance=np.linalg.norm(d,axis=1)
            fade=smooth(.182,.052,distance)
        facing=np.sum(n*norm(d),1)
        shade=mx(shade,fade*sat(.64+.72*facing))
        if P.startswith('bite') and j==3:
            a,b=(X-center[0])/.085,(Y-center[1])/.088
            shade=mx(shade,smooth(2.5,.54,a*a+b*b)*smooth(-.14,.28,w))
    return mix(c,'712522' if not P.startswith('cod') else '996341',(.66 if P.startswith('bite') else .52)*shade)

def char(P,p,n,g,L,grain,coarse,brush):
    x,y,r=p.T;u,v,w=n.T
    if P=='coalbase':return mix('2c181c','361f21',r)
    # Charcoal crust with three lobes and dark splitting along the joins.
    coarse=noise3(*((g*58).T))
    brush=noise3(*((g*103).T))
    X=x+.026*coarse+.009*brush
    Y=y+.037*noise(x*9,y*11)+.009*brush
    seed=[(0,.52),(-.49,-.298),(.48,-.321)]
    D=np.sort(np.array([sq(X-a)+sq(Y-b) for a,b in seed]),axis=0)
    gap=D[1]-D[0]
    c=ramp(sat(.03+.81*L+.137*coarse+.065*brush),'1e161d','2e1c20','3c2626','4e3230','684238','926049')
    c=mix(c,'201421',.68*bump(gap/.161))
    c=tint(c,noise3(*((g*191).T))*6.92)
    hot=np.zeros_like(x)
    for i,(a,b) in enumerate(seed):
        dx=X-a; dy=Y-b
        t=np.arctan2(dx,dy)+i*1.73
        d=np.hypot(dx,dy)
        wave=sin(1.5*t+.22*sin(3*t)+.67*d)*d
        heat=smooth(.44,.065,d+.115*cos(t+.72)+.073*coarse)
        hot=mx(hot,bump(wave/.038)*heat)
        c=mix(c,'190e18',.68*bump((wave+.019)/.035)*smooth(.601,.304,d))
        c=mix(c,'a66947',.43*bump((wave-.045)/.026)*smooth(.549,.3,d))
        c=mix(c,'ff5610',.41*bump(wave/.124)*heat)
    c=mix(c,ramp(hot,'7d2b14','e4520d','ff8211','ffdb52','fff4ae'),smooth(.061,.349,hot)*.99)
    f,amt=flecks(13*x,13*y)
    c=mix(c,'ff9340',.81*f*smooth(.46,.95,amt)*smooth(.86,.34,r))
    return c

def bake(models,aa=2):
    # Rasterize the unique charts. Interpolate local paint coordinates, actual
    # Blender normals, and fitted positions separately to keep shading continuous.
    size=aa*1024
    atlas=np.zeros((size,size,3),dtype='f')
    used=np.zeros((size,size),bool)
    done=set()
    for k,s in models.items():
        for key in dict.fromkeys(s.patches):
            if key in done:continue
            done.add(key)
            x,y,w,h=[j*aa for j in rects[key]]
            data=np.column_stack((s.p,s.normals,s.v)).astype('f')
            idx=np.zeros((h,w),bool)
            vals=np.zeros((h,w,9),dtype='f')
            for i,pat in enumerate(s.patches):
                if pat!=key:continue
                t=s.uv[i]*aa-[x+.5,y+.5]
                l,b=np.ceil(t.min(0)).astype(int)
                r,a=np.floor(t.max(0)).astype(int)
                yy,xx=np.mgrid[b:a+1,l:r+1]
                im=np.linalg.inv((t[1:]-t[0]).T)
                q=im@np.array([xx.ravel()-t[0,0],yy.ravel()-t[0,1]])
                weights=np.vstack((1-q.sum(0),q))
                valid=weights.min(0)>-1e-6
                v0=yy.ravel()[valid];u0=xx.ravel()[valid]
                idx[v0,u0]=True
                vals[v0,u0]=weights[:,valid].T@data[s.faces[i]]
            assert not np.any(used[y:y+h,x:x+w]&idx),key
            iy,ix=np.nonzero(idx)
            st=np.column_stack(((ix+.5-6*aa)/(w-12*aa),(iy+.5-6*aa)/(h-12*aa))).astype('f')
            wgt=vals[idx]
            paint=shade(key,s,wgt[:,:3],norm(wgt[:,3:6]),wgt[:,6:],st)
            atlas[y+iy,x+ix]=paint
            used[y+iy,x+ix]=True
        print('Painted',k,flush=True)
    usage=used.mean()*100
    # Island bleed at high resolution, and continue into unused space at 1x.
    def extend(a,f,count):
        for _ in range(count):
            for axis,di in ((1,1),(0,1),(1,-1),(0,-1)):
                to=(~f)&np.roll(f,di,axis=axis)
                iy,ix=np.nonzero(to)
                a[iy,ix]=a[(iy-di*(1-axis))%len(a),(ix-di*axis)%len(a)]
                f[to]=True
            if f.all():break
    extend(atlas,used,2*aa)
    atlas=atlas.reshape(1024,aa,1024,aa,3).mean(axis=(1,3))
    used=used.reshape(1024,aa,1024,aa).all(axis=(1,3))
    extend(atlas,used,10)
    atlas[~used]=[121,73,57]
    return atlas,usage
