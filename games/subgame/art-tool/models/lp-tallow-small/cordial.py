from studio import *

# A change of sampling at the shoulder lets the sealing wax flow down in fingers.
falls=[(2,34,1.6),(8,76,1.83),(14,21,1.39),(20,60,1.85),(27,36,1.61),(33,82,1.87),(39,32,1.62),(44,58,1.81)]
def drop(p):
    p=np.asarray(p)
    return sum(h*np.exp(-(arcwrap((p-i)/48)*48/r)**4) for i,h,r in falls)
def jar():
    s=Shape('p-heal')
    last=None
    def guv(j,f):return (f,s.v[j][2]/314)
    for z,r in [(0,95),(13,121),(44,138),(112,146),(155,145),(198,137),(216,126)]:
        a=s.ring(24,z,r,phase=-pi)
        if not last:
            s.cap(a,'sole',lambda k:(.5+s.v[k][0]/194,.5+s.v[k][1]/194),'hard-light')
        else:
            for i in range(24):
                mat='hard' if 9<=i<15 and z in (112,155,198) else 'hard-light'
                j=(i+1)%24
                s.face([last[i],last[j],a[j],a[i]],'jar',[(i/24,zz/314),((i+1)/24,zz/314),((i+1)/24,z/314),(i/24,z/314)],mat)
        last=a;zz=z
    rings=[[] for _ in range(5)]
    for j in range(48):
        t=j*TAU/48-pi
        e=drop(j)/82
        g=math.sin(3*t+.5)+.5*math.sin(7*t+1)
        q=math.sin(6*t+1.2)
        r=109+18*e**1.7
        b=304-e*69+2*g
        # saddle points pinch in at the neck, wider molten lobes run out to shoulder
        for k,(z,rad) in enumerate([(min(256+g,b-11),101+24*e**2),(b,r),(b+12+e*4,r+14+5*e),(334+4*g+2*q,127+4*g+q),(352+3*g,115+3*g)]):
            a=t+.022*math.sin(t*4+.4)*(1-k/5)
            near=min([48*arcwrap((j-i)/48) for i,_,_ in falls],key=abs)
            if abs(near)==1:a-=near*[.012,.034,.037,.034,.008][k]
            rings[k].append(s.add(polar(a,rad,z)))
    for i in range(24):
        a=last[i];b=last[(i+1)%24];j=i*2
        x,y,z=[rings[0][q%48] for q in (j,j+1,j+2)]
        for f,us in [([a,x,y],[j,j,j+1]),([a,y,b],[j,j+1,j+2]),([b,y,z],[j+2,j+1,j+2])]:
            s.face(f,'jar',[guv(k,u/48) for k,u in zip(f,us)],'hard-light')
    for i in range(48):
        j=(i+1)%48;f=[rings[0][i],rings[0][j],rings[1][j],rings[1][i]]
        s.face(f,'jar',[guv(k,u/48) for k,u in zip(f,[i,i+1,i+1,i])],'hard')
    for k in range(3):s.band(rings[k+1],rings[k+2],'drips',[0,.21,.71][k],[.21,.71,1][k],'soft')
    top=[s.add(polar(t,99+2*sin(7*t),357+2.6*sin(3*t))) for t in [i*TAU/24-pi for i in range(24)]]
    dip=s.ring(24,345,81,phase=-pi)
    def suv(k):
        x,y,z=s.v[k]
        return (.5+x/245,.5+y/245)
    for i in range(24):
        a=rings[4][2*i];b=rings[4][2*i+1];c=rings[4][(2*i+2)%48]
        d=top[i];e=top[(i+1)%24]
        for f in ([a,b,d],[b,d,e],[b,e,c]):
            s.face(f,'seal',[suv(k) for k in f],'soft')
    s.planar(top,dip,'seal',suv,'soft')
    s.cap(dip,'seal',suv,'soft')
    return s

@tile('sole')
def sole(u,v):
    r=np.hypot(u-.5,v-.5)
    return fillet(sample('glass',u,v)*cc(.46+.27*ga(r-.4,.08)),r-.38,.047)
@tile('seal')
def seal(u,v):
    r=np.hypot(u-.5,v-.5)
    pix=sample('wax',u*.96+.02,v*.96+.02)
    pix+=mul(ga(r-.4,.045),[18,6,4])
    return pix
@tile('drips')
def drips(u,v):
    a=u*TAU-pi;p=u*48
    # Painted Fresnel rim and reflected sparks around the raised drip edges
    h=drop(p)
    slope=(drop(p+.03)-drop(p-.03))/.06/20
    q=speck(u*5,v*.8)
    ridge=v+.055*np.sin(a*7+.6)+.03*np.sin(13*a+v*4)+.01*q
    k=.48+.18*np.cos(a*3+v*1.8)+.1*np.cos(a*9+v*2.7)+.14*np.sin(a*2-1)+.07*q
    nx=slope*(1-v)**1.1
    hi=ga(nx-.6,.35)*cl(h/24)*ga(v-.37,.22)
    tip=ga(v-.235,.16)*cl(h/40)*ga(slope,.94)
    light=k+.65*hi+.28*tip+.36*ga(ridge-.75,.17)-.69*ga(v,.15)-.2*ga(v-.49,.19)
    base=ramp(light,[(-.2,(58,12,22)),(.15,(105,11,23)),(.51,(162,24,32)),(.9,(198,43,44)),(1.3,(255,105,72))])
    base+=mul(ga(ridge-.77,.031)*cl(.24+1.4*np.sin(9*a+2*v)+q*.3),[63,87,88])
    base+=mul(ga(nx-.54,.17)*ga(v-.31,.072)*cl(h/35)+ga(ridge-.79,.058)*cl(2*np.cos(a*6+1)-1.1),[99,154,167])
    base+=mul(ga(v-.117,.033)*tip,[88,52,24])
    # Crescent reflections of the hot wax gathered at each end
    for i,depth,spread in falls:
        x=48*arcwrap((p-i)/48)
        base+=mul(ga(x+.3,.7)*ga(v-.24-.054*x*x,.09),[36,16,10])
        base+=mul(ga(x+.49,.24)*ga(v-.29+.08*x,.048)*cl(depth/40),[102,134,125])
        base+=mul(ga(x-.53,.31)*ga(v-.153-.08*x,.023)*cl(depth/40),[72,36,16])
    return base

@tile('jar')
def spirit(u,v):
    a=(u-.5)*TAU;z=v*314;h=drop(48*u)
    q=speck(u*5,v)
    # Stretched reflection and darker lips of blown glass
    S=sample('glass',abs(arcwrap(u+.24))*2,.02+.96*cl(z/248))
    # Secondary refractions disperse through the crown, breaking up the symmetry
    S=mix(S,[245,123,24],.29*ga(a+1.53,.19))
    base=mul(1,[245,135,16])+S*.0
    base=mix(S,base,.21)
    light=1+.16*np.cos(3*a)+.04*q-.22*ga(z-122,43)-.51*ga(z-245,24)-.49*ga(z-4,9)
    base*=cc(light)
    base+=mul(ga(z-54-6*np.sin(a*4),28),[56,42,6])
    base+=mul(ga(z-205,2.5)+ga(z-19,2.8)*(.55+wave(a*7)),[68,57,11])
    # highlights break up on the shoulder and appear reflected at the foot
    for i in (-2.26,-1.1,1.24,2.01):
        dx=(a-i)*127+9*np.sin(z/38)
        d=(dx/17)**2+((z-218-.32*dx)/11)**2
        base+=mul(ga(dx,24)*ga(z-209,32)+.9*cl(1.5-d),[98,105,97])
        base+=mul(ga(dx-5,5)*ga(z-164,71)+ga(dx+4,8)*ga(z-25,8),[84,74,52])
    shade=(.81+.28*wave(4*a)+.15*np.cos(12*a)+.09*q)
    base=fillet(base,z-126,12,shade)
    base=fillet(base,z-266,12,shade*1.13)
    base=fillet(base,z-252,4,shade*.98)
    base*=cc(1-.61*ga(304-z-h*.84,11))
    for ax in (1.58,2.31,-1.58,-2.31):base=button(base,(a-ax)*144,z-126,6)
    # Holding band has wear and a few pinpricks of trapped light.
    base+=mul(ga(z-133,2.4)*cl(.4+speck(u*11,v*4)),[42,51,30])
    for xx,zz,r in [(-1.28,74,2.7),(-1.19,79,1.35),(-1.17,86,1.2),(.861,172,2),(.895,181,1.2),(2.24,84,3.2),(2.21,90,2.3),(-2.62,166,2.8)]:
        x=(a-xx)*139;w=z-zz
        base+=mul(ga(np.hypot(x,w)-r,.65)+ga(np.hypot(x+1,w-1),.8),[85,65,27])
    # Back strap carries a flame in a pointed lozenge
    x=abs(arcwrap(u)*TAU)*144;y=z-126
    D=((abs(x/46)**1.35+abs(y/65)**1.35)**(1/1.35)-.88)*37
    base*=cc(1-.48*ga(D+1,11))
    base=mix(base,[64,24,24],smooth((0-D)/2))
    base=fillet(base,D,6,1.05+.33*y/60)
    base=flame(base,arcwrap(u)*TAU*144,y,49)
    # Heart ticket, shadow under the hammered pins
    x=a*142
    d=np.maximum(abs(x)-102,abs(z-121)-76)
    base*=cc(1-.56*ga(d+1,8))
    label=sample('label',x/205+.5,(z-121)/153+.5)
    edge=smooth((label[:,:,0]-62)/58)*smooth((2-d)*.7)
    base=mix(base,label*cc(.95+.13*ga(x,74)),edge)
    for side in (-1,1):base=button(base,x+side*99,z-126,11)
    return base
