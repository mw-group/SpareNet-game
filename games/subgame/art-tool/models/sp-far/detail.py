def decorate(p,n,typ):
    # The snow laps further up the plinths at the corners. Leave the
    # front doorstep clear. Cool falloff in the eaves, candlelight bloom.
    y,x=np.mgrid[:512,:512]
    t=(y-222)/210
    if typ=='side':
        p=mix(p,[75,58,101],(.16+.25*(1-smooth(t*3)))*smooth((y-180)/60))
    if typ=='back':p=mix(p,[104,78,140],.15*smooth((y-140)/80))
    glow=sat((p[:,:,0]-218)/29)*sat((p[:,:,1]-130)/67)*sat((145-p[:,:,2])/42)
    for j in (2,4,7,10,13):
        glow=(glow+sum(np.roll(glow,k,axis=ax) for k in [-j,j] for ax in (0,1)))/5.
    p=mix(p,[255,184,53],.34*glow)
    p[:,:,0]+=33*glow
    p[:,:,1]+=42*glow
    p[:,:,2]+=8*glow
    dy=15+8*np.cos(.037*x+n)+4*np.sin(x*.092+n*3)+10*smooth((abs(x-255)-70)/134)
    if typ=='front':dy*=smooth((abs(x-255)-42)/47)
    d=y-470+dy
    p=mix(p,[104,67,108],.42*smooth((d+14)/14))
    cream=mix([255,226,214],[194,170,219],.87*smooth((d-3)/19))
    p=mix(p,cream,smooth((d+3)/5))
    return np.clip(p,0,255)
def trail(snow,X,Y):
    # Curving lane, snow-covered stair treads and tracks to the doors.
    rng=random.Random(651)
    t=sat((-Y-1.37)/5.05)
    path=-1.985+.32*t+1.78*np.sin(t*pi)**2
    u=X-path
    feather=smooth((-Y-1.22)/.35)*smooth((Y+6.48)/.99)
    edge=np.abs(u)-(.68+.11*np.sin(13*Y)+.16*np.cos(4*Y))
    snow=mix(snow,[156,137,196],.48*feather*(1-smooth((edge-.03)/.45)))
    snow=mix(snow,[255,219,185],.85*feather*(1-smooth((edge+.37)/.37)))
    snow=mix(snow,[255,235,217],.72*feather*np.exp(-((edge-.17)/.13)**2))
    def spot(x,y,width,height,f):
        i,j=np.rint(((6.5-y)*886/13,(x+12)*1773/24)).astype(int)
        ri,rj=int(height*68)+2,int(width*74)+2
        sl=np.s_[max(0,i-ri):i+ri,max(0,j-rj):j+rj]
        snow[sl]=f(snow[sl],X[sl]-x,Y[sl]-y)
    for j in range(10):
        b=(j+.82+rng.uniform(-.09,.09))/11.15
        xp=-1.985+.32*b+1.78*sin(b*pi)**2
        yp=-1.37-5.05*b
        def slab(s,x,y):
            a=x+(.06+1.11*sin(2*b*pi))*y+.06*sin(j*4)
            y=y+.065*np.sin(4*a+j)
            w=.57+.12*cos(j*1.5)
            r=((a/w)**6+((y+.034*np.sin(a*6))/.208)**6)**(1/6)
            s=mix(s,[124,100,149],.60*(1-smooth((r-.85)/.52)))
            tint=mix([158,109,109],[222,169,126],smooth((y+.163)/.12))
            s=mix(s,tint,.86*(1-smooth((r-.77)/.22)))
            seam=(a-.31*np.cos(j*4.3)+.05*y)
            s=mix(s,[129,88,92],.75*(1-smooth((r-.7)/.26))*(1-smooth(abs(seam)/.046)))
            r2=(((a+.18*sin(j*1.4))/w)**4+((y-.107-.058*np.sin(7*a+j))/.12)**4)**.25
            return mix(s,[255,231,209],.92*(1-smooth((r2-.57)/.47)))
        spot(xp,yp,1.27,.4,slab)
    # Paired dimples in the snow with a lip facing the afternoon sun.
    def printmark(s,x,y):
        r=((x/.089)**2+(y/.147)**2)**.5
        s=mix(s,[255,233,212],.83*(1-smooth((r-.82)/.58)))
        return mix(s,[142,120,166],.63*(1-smooth((r-.37)/.72))*smooth((y+.124)/.09))
    for line in [[(-8.9,-2.7),(-8.8,-3.5),(-7.8,-4.2),(-6.1,-4.1),(-4.4,-3.1),(-2.6,-2.3)],
                 [(5.43,-3.04),(5,-3.76),(3.66,-4.5),(2.49,-4.79),(.58,-4.47)],
                 [(2.07,1.03),(1.5,.22),(1.85,-1.48),(1.06,-2.98)],
                 [(-6.2,1.23),(-6.44,-.24),(-5.32,-.96),(-5.73,-2.83),(-6.05,-4.12)]]:
        k=0
        for (x0,y0),(x1,y1) in zip(line,line[1:]):
            dx=x1-x0;dy=y1-y0; d=math.hypot(dx,dy)
            for j in np.arange(.15,d,.31):
                a=(-1)**k*.118
                spot(x0+(dx*j+a*dy)/d,y0+(dy*j-a*dx)/d,.23,.25,printmark)
                k+=1
    # Low berry thickets tucked into pink pockets in the drifts.
    def tuft(s,x,y):
        s=mix(s,[122,104,162],.7*(1-smooth((np.hypot((x-.15)*.63,(y-.05))-.18)/.29)))
        for k in range(7):
            a,b=rng.uniform(-.54,.54),rng.uniform(.41,.79)
            t=sat((a*x+b*y)/(a*a+b*b))
            r=np.hypot(x-a*t,y-b*t)
            s=mix(s,[157,60,78],1-smooth((r-.041)/.062))
            for u in [.75,1]:
                cx=x-a*u;cy=y-b*u
                s=mix(s,[202,59,57],1-smooth((np.hypot(cx,cy)-.083)/.057))
                s=mix(s,[255,203,137],1-smooth((np.hypot(cx+.024,cy-.034)-.018)/.038))
        for a,b,d in [(-.34,.09,.21),(.29,.12,.28),(-.12,.04,.33)]:
            r=np.hypot((x-a)*.76,y-b)
            s=mix(s,[169,143,197],1-smooth((r-.57*d)/(.62*d)))
            s=mix(s,[255,224,217],1-smooth((r-.43*d-(y-b)*.52+(x-a)*.157)/(.52*d)))
        return s
    for a,b in [(-7.6,-3.28),(-4.48,-2.07),(-3.46,-4.82),(2.9,-2.82),(6.83,-3.92),
                (8.2,-1.63),(2.12,-5.12),(-7.9,2.8),(3.67,4.52),(-.8,3.11)]:
        spot(a,b,1.11,.99,tuft)
    return snow
