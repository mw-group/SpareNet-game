curl=load('curls.png')
rng=np.random.default_rng(7711)
grain=rng.standard_normal((512,512))
def noise(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int)
    a=x-i;b=y-j
    def at(r,s):return grain[(j+s)%512,(i+r)%512]
    return mix(mix(at(0,0),at(1,0),a),mix(at(0,1),at(1,1),a),b)
def hair(x,y):
    xx=x+5*noise(x/33,y/41)+1.8*noise(x/17,y/14)
    return 4.5*noise(xx/4,y/16)+7*noise(xx/1.8,y/8)+4*noise(xx/8,y/26)+2.2*noise(x,y)
def plush(b,n,f,ao=0):
    nx,ny,nz=n.T
    l=.68*nz-.33*nx-.19*ny
    # amber skylight and soft pink bounce
    b=tint(b,[255,230,155],.37*sm((l-.15)*1.7))
    b=tint(b,[146,52,37],.52*sm((.24-l)*1.15)+ao)
    b=tint(b,[245,155,188],.24*sm((-nz-.48)*2.1))
    return b+f[:,None]*[1,1,.81]
def facepaint(u,t,x,y,z,n):
    a=abs(u-.5)*20;k=t*20;xx=abs(x)
    f=hair(x-.17*z*np.sin(x*.014),z)
    # golden blaze down forehead
    edge=np.maximum(sm((a-7)/3),sm((k-17)/3))
    base=tint([242,146,43],[255,204,82],.7*g(a/4)+.28*g((k-10)/5))
    base=tint(base,[255,229,157],.78*g(xx/(27+.10*abs(z-900)))*sm((z-898)/97))
    base=tint(base,[255,217,136],sm((871-z+f*.62)/78))
    base=tint(base,[255,237,185],sm((814-z+f*.68)/64)*g(x/155))
    cheek=g((xx-156)/64)*g((z-857)/28)
    base=tint(base,[255,98,80],.78*cheek)
    base=tint(base,[203,68,47],.24*g((xx-124)/75)*g((z-893)/22))
    inp=g((a-5)/3.1)*g((k-12.1)/2.4)
    base=tint(base,[162,51,19],inp*.83)
    # milky raised whisker pads and stitches
    pad=((a-1.49)/2.59)**2+((k-4.78-.38*a/3)/2.56)**2
    base=tint(base,[167,66,30],.65*g((pad-1)/.32))
    base=tint(base,[255,230,166],sm((1.22-pad+.004*f)*3.8))
    base=plush(base,n,f*.95,.32*edge+.18*sm((725-z)/32))
    base=tint(base,[115,36,30],.77*g(a/.125)*sm(7-k)*sm((k-3.9)*4))
    for j,h in [(2.12,5.18),(2.69,5.56),(2.92,4.91)]:
        base=tint(base,[93,37,22],.92*sm((.176-np.hypot(a-j,k-h))/.086))
    for j in range(3):
        m=5.24+j*.56
        base=tint(base,[255,207,115],.72*g((a-m-.18*(k-6))/.089)*g((k-6-j*.23)/.37))
        base=tint(base,[137,55,27],.58*sm((a-3.67-j*.38)*1.72)*sm((8.45-.25*j-a)*1.31)*g((k-5.26+j*.33-(.18-j*.16)*(a-5))/.047))
    # soft heart-shaped nose
    pk=k-6.62
    D=(a/1.62)**2+((pk-.24*a+.13*a*a)/(1.07-.13*a.clip(0,2)))**2
    D+=.32*a*sm(-pk*2)
    base=tint(base,[107,32,28],.86*sm((1.32-D)*4.3))
    nose=tint([180,56,45],[255,140,115],sm((pk+.87)/1.66))
    nose=tint(nose,[106,25,29],.96*sm((.285-np.hypot(a-.97,pk+.06-.35*(a-.97)))/.125))
    nose=tint(nose,[255,221,185],.7*g((pk-.58+.12*a*a)/.133)*g((u*20-9.67)/.61))
    nose=tint(nose,[168,48,44],.6*g(a/.047)*sm(.34-pk))
    base=tint(base,nose,sm((1.08-D)*6))
    # brows stitched in espresso
    b=(a-5.08)/2.79;pos=16.11-1.17*b*b+.21*b+.22*np.sin(3*b)+.35*np.sign(u-.5)-.28*np.sign(u-.5)*b
    dd=np.abs(k-pos)/(.85-.26*np.clip(b,-1,1)) + abs(b)**8
    base=tint(base,[128,47,19],.32*g((dd-1)/.84))
    brow=tint([66,20,13],[137,50,21],.85*sm((k-pos+.37)*1.21))+hair((k-pos)*19,b*84)[:,None]*.83
    base=tint(base,brow,sm((1.16-dd)*5))
    # eyes, ivory sclera, amber flecks, one broad and a small pinpoint catchlight
    h=(a-5)/2.78
    top=12.12-.21*h*h-.8*h**6
    low=9.43+.54*h*h+1.19*h**6
    openmask=sm((k-low)*7)*sm((top-k)*7)
    base=tint(base,[112,41,17],.92*sm((k-low+.17)*6)*sm((top-k+.18)*6))
    eye=tint([255,247,210],[147,72,39],.64*g((k-top)/.54))
    ex=(a-4.68)/1.7;ey=(k-10.98)/1.34
    rr=np.hypot(ex,ey)
    glint=.75*np.clip(-ey+.29*ex,0,1)+.17*g((ex-.64)/.32)
    iris=tint([53,19,18],[245,151,43],glint+.1*np.sin(24*np.arctan2(ey,ex))*glint)
    iris=tint(iris,[40,16,21],sm((rr-.84)*8))
    iris=tint(iris,[39,15,19],sm((.73-rr)*20))
    iris=tint(iris,[134,73,72],.42*g((ey-.44+.22*ex)/.23))
    eye=tint(eye,iris,sm((1-rr)*18))
    sgn=np.sign(u-.5)
    eye=tint(eye,[255,255,246],sm((.25-np.hypot(ex*sgn+.34,ey-.27))*20))
    eye=tint(eye,[255,241,197],sm((.114-np.hypot(ex*sgn-.32,ey+.39))*25))
    base=tint(base,eye,openmask)
    lin=12.18-.32*h*h+.11*h-.68*h**6+.91*sm((h-.79)*3)
    lash=sm((.445-abs(k-lin))*6)*sm((1.235-h)*5)*sm((h+1.12)*7)
    base=tint(base,[51,15,13],lash)
    lip=g((k-3)/1.52)*sm(5.4-a)
    base=tint(base,[90,28,24],lip*.8)
    base=tint(base,[57,13,20],sm((1.24-abs(k-3)-.72*sm((a-4)*1.75))*8)*sm((4.7-a)*5))
    # auburn, asymmetrical forelock, curling to a point
    b=(u-.5)*20
    r=sm((20.23-k)/2.85)
    off=1.23*np.sin(3.7*r)-.4
    width=3.7*(1-r**1.52)
    stripe=(b+off)/(np.maximum(.7,width))
    lock=sample(curl,461+165*stripe,329+132*r-32*stripe)
    pel=sm((width-abs(b+off))*7)*sm((k-17.53)*6)
    base=tint(base,[125,53,21],sm((width+.45-abs(b+off))*2.11)*.42*sm((k-17.36)*4))
    base=tint(base,lock,pel)
    return base
def knit(u,t):
    u=(u+.5)%1-.5
    t=t-.76*abs(u)
    d=(t+.5)%1-.5
    yarn=sm(1.17-(d/.535)**2-(u/.55)**6)
    return .6*yarn+.23*g((d-.12)/.24)+.085*np.sin(d*23+u*6)+.062*noise(u*14,t*13)+.09*np.sin(u*6.28)
def mainlocks(name,u,t,x,y,z,n):
    if name=='mane':
        a=u*2*np.pi
        rad=.57+.305*np.sin(t*2.75)-.033*t
        twist=.34*np.sin(6*t)-.1*np.sin(3*a+5*t)
        xx=rad*np.sin(a+twist)
        zz=-rad*np.cos(a+twist)
    else:
        xx=(u-.5)*1.312;zz=(t-.5)*1.312
        rad=np.hypot(xx,zz)
        a=np.arctan2(xx,-zz)
        twist=(.34*np.sin(6)-.1*np.sin(3*a+5))*rad/.656
        xx=rad*np.sin(a+twist);zz=-rad*np.cos(a+twist)
    col=sample(curl,621-613*xx,591-604*zz)
    if name=='mane':
        # broad curls at the temples; feather them into the rear whorl
        side=sample(curl,625+1.39*y+64*np.sin(z*.012),543-1.26*(z-972)+64*np.sin(y*.016))
        wt=sm((abs(x)-200)/138)*sm((t-.28)/.18)*sm((.98-t)/.21)
        col=tint(col,side,wt*.86)
        lock=sample(curl,486+45*(u*60-30),351-t*1086)
        col=tint(col,lock,sm(3.6-abs(u*60-30))*sm((.161-t)*11)*.64)
    nx,ny,nz=n.T
    l=.65*nz-.21*nx-.09*ny+.17*(z-910)/315
    col=tint(col,[255,184,67],.27*sm((l-.18)*1.8))
    col=tint(col,[105,25,28],.47*sm((.15-l)*1.19))
    if name=='mane':
        j=u*60
        col=tint(col,[83,24,21],.48*sm((.104-t)*12)+.36*g((t-.195)/.096)*sm(14-abs(j-30)))
        # embroidered band
        rib=(t-.143)/.137
        sel=sm(rib*14)*sm((1-rib)*12)*sm((13.9-abs(j-30))*2)
        b=(j-30)*.46
        h=knit(b*6,rib*4)
        wool=tint([9,46,48],[32,118,116],h)
        motif=(abs((b+.5)%1-.5)*2+abs(rib-.5)*2.6)
        wheat=tint([187,96,24],[255,224,121],h+.21)
        wool=tint(wool,wheat,sm((.22-abs(motif-.67))*12)+sm((.18-motif)*16))
        wool=tint(wool,[9,37,45],.45*sm((abs(rib-.5)-.28)*5))
        col=tint(col,wool,sel)
    return col
def brush(name,uv,p,n):
    u,t=uv.T;x,y,z=p.T;nx,ny,nz=n.T
    if name=='face':return facepaint(u,t,x,y,z,n)
    if name=='inside':return tint([49,11,27],[146,31,39],.68*g((t-.13)/.23))
    if name=='tongue':
        tongue=tint([177,36,61],[255,129,137],.78*t+.31*nz)
        return tint(tongue,[255,199,186],.71*g((x+13)/7)*g((y+335)/10)*sm(nz*2))
    if name in ('mane','back'):return mainlocks(name,u,t,x,y,z,n)
    if name=='keeper':
        a=(u-.5)*2;b=(t-.538)*2.36
        l=knit(u*7,t*12)
        col=tint([8,52,59],[41,121,123],l)
        pattern=np.zeros(len(a))
        for rot in range(3):
            c=math.cos(pi*rot/3);s=math.sin(pi*rot/3)
            j=abs(a*c+b*s);k=abs(a*s-b*c)
            pattern=np.maximum(pattern,np.maximum(sm((.085-j)*25)*sm((.765-k)*20),sm((.084-abs(j-k+.35))*25)*sm((.26-j)*24)*sm((k-.31)*29)))
        gold=tint([215,122,27],[255,238,142],l)
        col=tint(col,gold,pattern+sm((.052-abs(abs(a)-.79))*41)*sm(1.5+np.sin(48*t)*2))
        return col
    if name in ('scarf','tab') or name.startswith('puff'):
        if name=='scarf':
            h=knit(t*4.54,u*31)
            h+=.12*np.sin(u*70*np.pi)+.07*noise(x*.35,z*.29)
            ao=.49*g((t-.55)/.052)+.44*g(t/.18)+.39*g((t-1)/.13)
        elif name=='tab':
            h=knit(u*10,t*6)
            ao=.25*g(t/.23)
        else:
            h=.5+hair(np.arctan2(z-921,x-336*np.sign(x))*81,np.hypot(z-921,x-336*np.sign(x)))*.032
            ao=.35*g(t/.18)
        grey=204+51*h+19*nz-6*nx-35*ao
        return grey[:,None]*[1,1,1]
    f=hair(x+.39*y,z-.42*y)
    base=tint([232,125,28],[255,186,61],.57+.34*nz)
    ao=0
    if name=='body':
        m=(x/142)**2+((z-380)/179)**2
        base=tint(base,[255,225,165],sm((1.08-m+f*.007)*4)*sm(-y/78))
        ao=.46*sm((z-463)/104)+.26*g((x-60)/73)*sm((z-365)/46)*sm(-y/92)
    if name.startswith(('thumb','arm','digits','ends')):
        f=hair(y+(z+.1*x)*.12,z-abs(x))
        base=tint(base,[255,215,117],sm((409-z+f*.91)/75))
        ao=.2*sm((z-464)/89)
        if name.startswith('digits'):
            ch=(u*14)%7
            ao+=.33*sum(g((u*14-j)/.33) for j in [1,3,7,9])*sm(t*2)
        if name.startswith('ends'):ao+=.37*g((abs(u-.5)-.216)/.065)
    if name.startswith('leg'):
        f=hair(x+y*.12,z-y*.43)
        base=tint(base,[255,209,111],sm((139-z+f)/61))
        a=abs(x)-133+.08*(y+74)
        ao=(g((a-28)/8)+g((a+28)/8))*.5*sm((-y-120)/70)+.19*g((z-115)/24)
        # sole with stitched toe beans
        sole=sm((-nz-.54)*2.8)*sm((36-z)/19)
        paw=tint([129,57,45],[201,94,85],.57+.3*noise(x/10,y/10))
        pad=np.hypot(a/58,(y+50-11*np.cos(a*.07))/48)
        for j in range(-1,2):pad=np.minimum(pad,np.hypot((a-52*j)/21,(y+148-abs(j)*17)/30))
        paw=tint(paw,[255,159,128],sm((1.2-pad)*4))
        paw=tint(paw,[244,117,112],.12);base=tint(base,paw,sole)
    if name=='tail':
        f=hair(u*275,t*748)
        tex=sample(curl,626+160*np.cos(2*np.pi*u)+57*np.sin(t*11),1024-900*(t-.46))
        base=tint(base,tex,sm((t-.437+f*.0011)*17))
    c=plush(base,n,f*1.10,ao)
    if name.startswith('leg'):c=tint(c,paw,sole*.8)
    return c
