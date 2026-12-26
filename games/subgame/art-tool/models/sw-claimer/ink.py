from sculpt import *
# Atlas painter. Work in sRGB code values. UV-space washes are subsequently
# registered to low-poly anatomical landmarks in object space.
def clip(x):return np.clip(x,0,1)
def readpaint(path):
    import bpy
    im=bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    p=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(p)
    return p.reshape(h,w,4)[::-1,:,:3].mean(2)*255
def sample(p,x,y):
    x=np.clip(x,0,p.shape[1]-1.01);y=np.clip(y,0,p.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(p[j,i],p[j,i+1],x-i),mix(p[j+1,i],p[j+1,i+1],x-i),y-j)
def ramp(x,*pairs):return np.interp(x,*zip(*pairs))
def paint():
    face,coat,study=[readpaint(p+'.png') for p in ['face','coat','concept']]
    Yp,Xp=np.mgrid[0:1024,0:1024]+.5
    data=np.zeros_like(Yp)+37
    rng=np.random.default_rng(65)
    def noise(sx,sy):
        ar=rng.normal(size=(int(1024/sy)+3,int(1024/sx)+3))
        return sample(ar,Xp/sx,Yp/sy)
    tooth=noise(1.7,3);fibre=noise(2,12);fog=noise(14,23)
    def put(rect,func):
        x,y,w,h=rect
        p=np.s_[max(0,y-5):y+h+5,max(0,x-5):x+w+5]
        u=(Xp[p]-x)/w;v=(Yp[p]-y)/h
        data[p]=func(u,v,tooth[p],fibre[p],fog[p])
    def felt(u,v,n,e,f,back=False):
        a=2*u-1
        y=ramp(v*581+6,(6,66),(19,77),(32,30),(40,25),(59,76),(76,104),(107,149),(145,202),(189,256),(229,314),(279,380),(378,513),(451,623),(510,716),(567,800),(587,839))
        if back:
            c=1016
            w=ramp(y,(25,51),(63,106),(110,139),(208,153),(328,175),(491,208),(650,243),(819,266))
        else:
            c=391-12*clip((y-340)/460)
            w=ramp(y,(25,59),(74,113),(100,126),(166,140),(249,153),(320,172),(420,185),(597,238),(853,264))
        x=c+w*a*(1.12-.12*a*a)
        y+=clip((y-736)/85)*(9*np.sin(5*pi*a)+6*np.cos(8*a))
        z=sample(coat,x,y)
        # lower face and inside the turned collar
        neck=sample(face,467-a*129,687+(1-v*24)*92)*.64
        inner=sample(coat,309+a*16,23+v*1080)
        z=np.where(v<.018,neck,np.where(v<.048,9+inner*.85+f*6,z))
        z+=clip((.042-v)*160)*clip((v-.021)*130)*(5*e+4*f+3*n)
        # Ink sinks into the underfolds. A broken dry edge picks up on each turn.
        z=z*.97-8+f*3+e*2+n*2
        lip=np.abs(v*581+6-40+e*.85+f)
        z+=clip((3.4-lip)*.68)*clip(.69+e*.28+n*.18)*158
        dist=(1-abs(a))*170
        stroke=clip((9-dist+e*2.6+f*3+n*1.6)/3)*clip(.66+f*.5+n*.25+e*.14)
        z=mix(z,227+n*14,stroke*(1-.7*clip((.26-v)*12)))
        # Scuffed side seams catch fragmented light higher up the ribs.
        rim=clip((10-np.abs(dist-18+4*np.sin(v*25)+3*f+e*3+n))*0.45)
        z=mix(z,235+n*10,rim*clip(.24+f*.49+.19*e)*clip((v-.39)*9)*clip((.99-v)*9))
        # Dust encrustation gathered at fraying hem
        z+=clip((v-.944)*17+n*.23+f*.3)*clip((v-.927)*22)*52
        return z
    put((6,6,341,581),felt);put((359,6,341,581),lambda *q:felt(*q,True))
    def features(u,v,n,e,f):
        y=47+689*v
        a=1-2*u; b=abs(a)
        s=np.sign(a)
        cx=ramp(y,(44,434),(145,427),(278,455),(341,456),(464,469),(548,472),(708,465))
        w=ramp(y,(43,42),(70,98),(114,147),(178,178),(246,191),(300,192),(347,195),(391,192),(438,186),(486,179),(523,174),(563,167),(603,157),(667,114),(711,56))
        t=ramp(b,(0,0),(.092,.144),(.21,.294),(.35,.496),(.538,.723),(.722,.914),(.88,.994),(1,1.052))
        x=cx+s*t*w
        z=sample(face,x,y)
        # blend to exact profile at the temples
        xs=ramp(b,(.35,1096),(.538,1135),(.722,1186),(.88,1233),(1,1270))
        p=sample(face,xs,y)
        z=mix(z,p,clip((b-.65)*2.9)*clip((y-146)/118)*clip((620-y)/92))
        # side locks sweep upwards into a pale broken fringe
        lock=clip((b-.72)*5+e*.19)*clip((314-y)/53)*clip((y-138)/74)
        strand=sample(face,647+(b-.72)*341,y+13*np.sin(a*11))
        z=mix(z,strand,lock)
        z+=clip((b-.81+e*.041)*8)*clip((331-y)/77)*clip((y-133)/80)*clip(.68+e*.24+f*.27)*42
        band=clip((b-.852)*7)
        grey=sample(face,1450+(1-b)*130,y)
        z=mix(z,grey+22,band*clip((341-y)/60))
        return (z-130)*1.13+136+1.9*n-clip((y-671)/63)*34
    put((712,6,306,262),features)
    def hair(u,v,n,e,f):
        a=abs(2*u-1)
        y=47+v*689
        x=1442-155*clip((.32-v)*6)+(1-a)*ramp(y,(47,120),(147,225),(229,177),(323,228),(433,210),(539,106),(670,62))
        z=sample(face,x,y-clip((y-390)/337)*113)
        z=mix(z,sample(face,1290+(1-a)*92,y),clip((.21-v)*10))
        z=mix(z,89+e*6,clip((v-.67)*6))
        z+=clip((.27-v)*4)*clip(.5+e*.4)*27
        z+=clip((a-.73)*5)*clip((.52-v)*6)*clip((v-.09)*10)*clip(.56+f*.4+e*.29)*48
        z=mix(z,sample(face,1450-(1-a)*130,y)+22,clip((a-.85)*7)*clip((341-y)/60))
        z=mix(z,199+15*e+n*8,clip((.076-v)*15))
        return z+n*2
    put((712,281,306,167),hair)
    put((874,694,46,32),lambda u,v,n,e,f:205+e*6+n*6-12*u)
    for offset in [712,787]:
        def ear(u,v,n,e,f):
            # outer to inner helix
            t=(u*14-1)*tau/14; c=np.cos(t); s=np.sin(t)
            x=636+v*115-22*c
            y=414+124*c
            z=np.where(s<0,(sample(face,x,y)-124)*1.26+127,91+v*55+c*12+f*6)
            return z+clip((v-.83)*8)*clip(.68-.62*c+n*.13)*78+n*2.7
        put((offset,460,63,58),ear)
        put((offset,530,63,16),lambda u,v,n,e,f:sample(face,1383-83*u,350+128*v)+31+7*e+16*clip((.2-u)*10))
    for x0,s in [(6,1),(300,-1)]:
        def sleeve(u,v,n,e,f):
            t=(u*14-2)*pi/7
            # elbow stroke turns about the seam, sleeve is drawn from inner arm
            g=ramp(v*418,(0,59),(68,155),(135,263),(181,389),(228,506),(281,607),(340,750),(418,750))
            mid=ramp(g,(45,1557),(157,1539),(319,1496),(438,1511),(520,1499),(640,1535),(734,1542))
            w=ramp(g,(45,24),(139,67),(245,102),(330,96),(404,84),(487,91),(553,75),(620,81),(715,81))
            sc=(np.arcsin(np.cos(t))*.637)
            x=mid+w*sc
            y=g+np.sin(t)*14+sc*24*clip((g-636)/80)+11*s*np.sin(t*.0+g*.016)
            z=sample(coat,x,y)*.92-6+f*4+e*2+n*2.6
            z*=.65+.35*clip(1.3-np.cos(t))
            edge=clip((.03-abs(np.cos(t)+.98)+.023*(e+f+n))*30)*clip(.31+f*.48+e*.17+n*.15)
            z=mix(z,225+n*14,edge*clip((v-.06)*6))
            z+=clip((.24-v)*6)*(4+f*7+e*3)
            # crease around dropped sleeve seam, interrupted in the shadow
            line=(v-.205+.044*np.sin(t+.52)+n*.003)*420
            z-=clip((4-abs(line))*.35)*clip(f*.3+.89)*23
            z+=clip((2-abs(line-3))*.64)*clip(.4+f*.35)*36
            side=clip((.122-abs(np.cos(t)+.943)+.03*n+.029*f)*14)
            z+=side*clip((.23-v)*9)*clip(.68+n*.23+f*.34)*131
            z+=clip((.062-abs(np.cos(t)+.84)+.021*e)*22)*clip(.36+e*.33+f*.46)*clip((v-.255)*16)*121
            z+=clip((.077-v+e*.01)*18)*clip(-np.cos(t)*1.65)*clip(.52+f*.65+n*.18)*137
            d=v*418-340
            z+=clip((d+16+5*e+6*f)/17)*63
            z=np.where(d>1,21+np.minimum(73,abs(d-10)*5)+n*3,z)
            # old hands, grouped bent knuckles and painted fingernails
            kn=(1-np.sin(t))*.5
            u1=kn*3.9+.045*f-.35
            nail=clip((d-62)*.23)*clip((.31-abs(u1-np.round(u1)))*16)
            lines=np.exp(-(np.cos(u1*pi)*6)**2)*clip((d-36)/15)
            val=136-34*np.cos(t)+9*f+6*e-84*lines+43*nail+12*np.sin(pi*d/17)
            return np.where(d>=18,val*clip((d-9)/23)+n*4,z)
        put((x0,600,282,418),sleeve)
    for x0 in [594,812]:
        def shoe(u,v,n,e,f):
            z=sample(study,197+(u-.5)*73,911+v*94)
            z=mix(z,44+f*7+n*3,clip((.57-v)*13))
            z+=clip((.024-abs(v-.842)+n*.007)*50)*72
            return z*.83+e*4+n*2
        put((x0,746,206,117),shoe)
    for x0 in [594,727]:
        def lath(u,v,n,e,f):
            a=abs(2*u-1)
            horiz=a<.84
            h=np.where(horiz,u,v)
            width=np.where(horiz,np.mod(v-.044,.867)/.05,(1-a)*6.4)
            x=np.where(horiz,1199+168*h,1184+width*13)
            y=np.where(horiz,29+17*width,16+388*h)
            z=sample(study,x,y)
            z+=np.where(horiz,7*np.sin(17*width),e*6)+f*8+n*4
            z+=clip((.29-width+e*.11)*11)*95
            z-=clip((width-.71)*6)*42
            return np.where((v>.852)&(a>.78)&(v<.924),sample(study,1181+np.mod(u*300,21),394+(v-.852)*210),z)
        put((x0,598,121,134),lath)
    for x in [617,749]:
        put((x,627,79,30),lambda u,v,n,e,f:127+27*np.cos(u*6.28)+15*f-19*n+30*v)
        put((x+11,667,56,8),lambda u,v,n,e,f:138+9*n)
    def cloth(u,v,n,e,f):
        a=clip((u-.49)/.45)
        b=sample(study,1264+a*77,402+v*77)
        knot=sample(study,1284+a*46,406+v*45)
        ink=np.where(u<.49,sample(study,1265+u*151,408+v*44),b)+n*4+f*6
        # loose cotton tied around the rail
        ink=np.where(u>.49,sample(study,1276+63*a,406+v*56),ink)
        ink+=clip((v-.86)*5)*40
        q=(u-.735)*4.1
        cord=np.abs(q+.12*np.sin(7*v))
        knot=(q*q+(v-.44)**2*7)**.5
        ink=mix(ink,32,clip((.034-cord)*110)*clip((.73-v)*14))
        loop=np.abs(np.sqrt(((abs(q)-.155)*.74)**2+((v-.395+.18*abs(q))*2.7)**2)-.105)
        cord2=abs(abs(q)-.12-1.03*(v-.487))
        ink=mix(ink,42+9*e,clip((.032-loop)*81))
        ink=mix(ink,53+6*e,clip((.035-cord2)*84)*clip((v-.44)*21)*clip((.734-v)*21))
        ink=mix(ink,47+e*10,clip((.103-knot)*150))
        return ink
    put((862,460,156,104),cloth)
    put((860,600,158,38),lambda u,v,n,e,f:83+e*11+f*17+4*n)
    put((858,649,160,34),lambda u,v,n,e,f:121+43*np.sin(v*17+u*42)+f*18+12*n+24*np.sin(u*99+v*52))
    for i in range(6):
        def lead(u,v,n,e,f):
            val=[110,73,63,86,47,162][i]
            dist=np.minimum.reduce([u,1-u,v,1-v])
            ink=sample(coat,260+u*88+v*42,540+v*115)
            return val+ink*.27-15+e*3+f*5+n*3+45*clip((.052-dist+n*.014)*19)
        put((595+71*i,894,60,100),lead)
    for y in [700,726]:
        put((940,y-8,42,16),lambda u,v,n,e,f:106+19*e+6*n)
    put((595,1005,409,12),lambda u,v,n,e,f:146+n*16+e*25+f*29)
    put((720,576,265,11),lambda u,v,n,e,f:170+n*15+f*31)
    return np.clip(data,4,255)
