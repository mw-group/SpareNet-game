lit=cut('sea',.12,.22,.97,.93)
shadow=cut('shade',.13,.16,.94,.89)
dark=cut('iron',.22,.11,.89,.84)
plain=cut('bone',.07,.18,.92,.88)
warm='ochre'
def drawer(x,X,y,z,h):
    p=front(x,X,y,z,h)
    q=front(x+.004,X-.004,y-.005,z+.004,h-.004)
    r=panel(x+.006,X-.006,y-.015,z+.006,h-.006,.011,2)
    s=panel(x+.012,X-.012,y-.019,z+.012,h-.012,.008,2)
    ring(p,q,'void')
    connect(q,r,'lip')
    ring(r,s,'edge')
    handle=grip((x+X)*.5,y-.019,(z+h)*.5+.015)
    perforate(s,[handle],'drawer')
def connect(p,q,m):
    # Four straight runs with corner fans between folded and radiused profiles
    k=len(q)//4
    for i in range(4):
        j=(i+1)%4
        Q(p[i],p[j],q[k*i+1],q[k*i],m)
        for a in range(i*k+1,(i+1)*k):
            F([p[j],q[a],q[(a+1)%len(q)]],m,[(.2,.11),(.2,.55),(.48,.55)])
def bank(x,X,y,z,t,num):
    for i in range(num):drawer(x,X,y,z+(t-z)*i/num,z+(t-z)*(i+1)/num)
def countertop(x,X,y,Y,z,top=True,c=.038):
    layers=[(0,.011),(.006,.004),(.014,0),(.032,0),(.038,.003),(.043,.005),(.051,.005),(.056,.009),(.058,.015)]
    loops=[bevelrect(x+d,X-d,y+d,Y-d,z+dz,c-d,5) for dz,d in layers]
    for a,b,m in zip(loops,loops[1:],['iron','nickel','rim','nickel','void','rubber','rubber','top']):
        ring(a,b,m)
    if top:cap(loops[-1],'top',2)
    return loops[0],loops[-1]
def foot(x,y,z,w=.057):
    p=rect(x-w/2,x+w/2,y-w/2,y+w/2,z)
    def post(d,h):return bevelrect(x-d,x+d,y-d,y+d,h,.005,1)
    q=post(.028,.073);connect(p,q,'iron')
    for d,h,m in [(.026,.032,'iron'),(.024,.026,'nickel'),(.018,.024,'rubber'),(.018,.015,'nickel'),(.026,.013,'iron'),(.026,.005,'rubber'),(.022,0,'rubber')]:
        r=post(d,h);ring(q,r,m);q=r
    cap(q,'rubber')
def desk():
    p,t=countertop(-.8,.8,-.4,.4,.702)
    f,b,z,Z=-.337,.363,.085,.702
    connect(rect(-.762,.762,f,b,Z),p,'iron')
    # center shallow drawer and modesty panel share their edges with the pedestals
    x=.341
    cen=front(-x+.012,x-.012,f-.014,.621,Z-.012)
    ring(front(-x,x,f,.609,Z),cen,'lip')
    perforate(cen,[grip(0,f-.014,.657,.12,.029)],cut('sea',.03,.26,.94,.46))
    Zp=.609
    Z0=.137
    back=.283
    Q((-x,back,Zp),(x,back,Zp),(x,f,Zp),(-x,f,Zp),'top',2,2)
    X(-x,x,back,Z0,Zp,'shade',5)
    X(-x,x,b,Z0,Z,'sea',2,2)
    Q((-x,b,Z0),(x,b,Z0),(x,back,Z0),(-x,back,Z0),'iron',2)
    for a,c in [(-.762,-x),(x,.762)]:
        outer=a if a<0 else c
        inner=c if a<0 else a
        Y(outer,f,b,z,Z,'enamel')
        Y(inner,f,back,z,Zp,shadow,4,2)
        Y(inner,back,b,z,Z0,shadow)
        X(a,c,b,z,Z,'sea',2,2)
        p=front(a,c,f,z,Z)
        q=front(a+.019,c-.019,f-.006,z+.027,Z-.016)
        ring(p,q,['sea',lit,shadow,lit])
        bank(a+.019,c-.019,f-.006,z+.027,Z-.016,3)
        # recessed kick with four steel leveling feet
        for i in [0,1]:
            for j in [0,1]:
                mid=(a+c)*.5
                u,v=(a,mid) if i==0 else (mid,c)
                l,r=(f,0) if j==0 else (0,b)
                xx=a+.050 if i==0 else c-.050
                yy=f+.056 if j==0 else b-.056
                h=.0285
                P=rect(u,v,l,r,z);R=rect(xx-h,xx+h,yy-h,yy+h,z)
                for g in range(4):
                    quad=[P[g],P[g-1],R[g-1],R[g]]
                    F(quad,'iron',[((k-u)/(v-u),(n-l)/(r-l)) for k,n,_ in quad])
                foot(xx,yy,z)
def base(w,d,z,step=.024,front_y=None,back_y=None):
    f=front_y if front_y!=None else -d/2
    b=back_y if back_y!=None else d/2
    a=w/2
    p=rect(-a+step,a-step,f+step,b-step,0)
    q=rect(-a+step,a-step,f+step,b-step,z-.015)
    r=rect(-a,a,f,b,z)
    N=[ceil(w/.48),max(1,ceil(d/.48))]*2
    k=rect(-a+step+.01,a-step-.01,f+step+.01,b-step-.01,.013)
    l=rect(-a+step,a-step,f+step,b-step,.02)
    ring(p,k,'rubber');ring(k,l,'iron');ring(l,q,'iron',N);ring(q,r,'iron')
    deck(p,'slate',ceil((w-2*step)/.48),ceil((d-2*step)/.48))
def case(x,r,f,b,z,t,opening,side='sea',back='sea',up='sea'):
    n=ceil((r-x)/.48)
    k=ceil((t-z)/.48)
    ny=ceil((b-f)/.48)
    ring(rect(x,r,f,b,z),rect(x,r,f,b,t-.015),[None,side,back,side],[1,ny,n,ny],k)
    h=rect(x+.011,r-.011,f+.011,b-.011,t)
    ring(rect(x,r,f,b,t-.015),h,'edge',[n,ny,n,ny])
    deck(h,up,n,ny)
    ring(front(x,r,f,z,t-.015),front(*opening),['edge',lit,shadow,lit],[n,k,n,k])
def cabinet():
    a=.225;f=-.163;b=.30;h=.312;z=.078
    base(.5,.463,.053,.023,f,b)
    case(-.25,.25,f,b,.053,1.35,(-a,a,f+.009,z,z+4*h),'enamel')
    def filefront(y,u,v):
        p=front(-a,a,y,u,v)
        q=front(-a+.004,a-.004,y-.008,u+.004,v-.004)
        r=panel(-.219,.219,y-.012,u+.006,v-.006,.014)
        s=panel(-.213,.213,y-.017,u+.012,v-.012,.010)
        ring(p,q,'iron')
        connect(q,r,'lip');ring(r,s,'edge')
        yy=y-.017
        z=u+.087
        holes=cupboard_pull(0,yy,z,.169)
        holes.append(plug(.169,yy,z+.033,.023,.014,'lock',24))
        v0=v-.093
        outer=panel(-.098,.098,yy,v0-.034,v0+.034,.005,2)
        holes.append(outer)
        rim=panel(-.095,.095,yy-.011,v0-.032,v0+.032,.004,2)
        slot=panel(-.079,.079,yy-.011,v0-.020,v0+.020,.003,2)
        card=panel(-.077,.077,yy-.005,v0-.018,v0+.018,.002,2)
        ring(outer,rim,'nickel')
        fn=chart(s)
        perforate(rim,[slot],'file',fn=fn)
        ring(slot,card,'iron')
        cap(card,cut('bone',.248,.37,.456,.459),1)
        perforate(s,holes,'file')
    g=f+.009
    for i in range(4):
        u=z+i*h;v=u+h
        if i!=2:
            filefront(g,u,v)
            continue
        y=-.2325
        l=.209;s=u+.025;t=v-.101
        p=front(-a,a,g,u,v)
        q=front(-l,l,g,s,t)
        r=front(-l,l,y,s,t)
        ring(p,q,'iron')
        ring(q,r,['iron','shade',None,'shade'])
        A=rect(-l,l,y,g,t)
        B=rect(-l+.012,l-.012,y+.010,g-.008,t)
        ring(A,B,'edge')
        C=rect(-l+.022,l-.022,y+.013,g-.012,t+.047)
        ring(B,C,['paper',plain,'paper',plain])
        # staggered manila folders and steel hanger rails
        for j in range(4):
            b=C[0][1]+(C[2][1]-C[0][1])*j/4
            d=b+(C[2][1]-C[0][1])/4
            x=C[0][0];X=-x
            v0=t+.047
            k=x+.01+.08*j
            Z(x,k,b,d,v0,'paper')
            Z(k+.071,X,b,d,v0,'paper')
            q=rect(k,k+.071,b,d,v0)
            u1=rect(k+.005,k+.066,b+.001,d-.001,v0+.016+j*.004)
            ring(q,u1,plain)
            cap(u1,'key')
        ring(r,front(-a,a,y,u,v),shadow)
        filefront(y,u,v)
def door(x,X,f,z,t):
    a=x+.006;b=X-.006;y=f-.019
    p=front(x,X,f,z,t);q=front(x+.004,X-.004,f-.009,z+.004,t-.004)
    r=front(a,b,y,z+.008,t-.008)
    ring(p,q,'iron');ring(q,r,'lip')
    m=(z+t)/2
    # Deep-drawn end pressings and formed ventilation slots
    for s,h in [(z+.008,z+.313),(t-.313,t-.008)]:
        shape=front(a+.019,b-.019,y,s+.02,h-.02)
        ring(front(a,b,y,s,h),shape,'sea')
        well=panel(a+.032,b-.032,y+.009,s+.028,h-.028,.016,2)
        connect(shape,well,'shade')
        holes=[slit(a+.059,b-.059,y+.009,s+.047+i*.044,.033) for i in range(5)]
        perforate(well,holes,lit)
    X0=a+.091
    p=front(a,b,y,m-.14,m+.14)
    q=panel(X0-.066,X0+.066,y,m-.08,m+.08,.012,2)
    r=panel(X0-.055,X0+.055,y+.012,m-.07,m+.07,.008,2)
    ring(q,r,'rim')
    perforate(r,[plug(X0,y+.012,m+.028,.023,.013,'lock',16),grip(X0,y+.012,m-.031,.089,.027)],'iron')
    perforate(p,[q],lit)
    for s,h in [(z+.313,m-.14),(m+.14,t-.313)]:
        Xface(a,b,y,s,h,cut('sea',.12,.07,.94,.95))
Xface=X
def locker():
    base(1.20,.478,.095,.027,-.228,.25)
    f=-.205
    case(-.60,.60,-.228,.25,.095,1.90,(-.571,.571,f,.122,1.846),'enamel','sea')
    for i in range(3):
        a=-.571+1.142*i/3
        door(a,a+1.142/3,f,.122,1.846)
library={'desk':desk,'desk-down':desk,'cabinet':cabinet,'locker':locker}
def spool(x,z,rot):
    # The tape pack ends short of the front flange. It is visible through three true ports.
    y=-.251
    base,r=turn(x,z,[(y,.078),(-.267,.083),(-.27,.236),(-.282,.238),(-.284,.212),(-.317,.212),(-.319,.084),(-.325,.084)],24,['iron','iron','steel','iron','rubber','iron','iron'],ax=1,wraps=range(7))
    n=96 if HIGH else 48
    rear=circ(x,-.325,z,.249,n,1)
    lip=circ(x,-.338,z,.249,n,1)
    edge=circ(x,-.341,z,.244,n,1)
    arc_ring(rear,lip,'nickel');arc_ring(lip,edge,'rim')
    hub,tip=turn(x,z,[(-.341,.070),(-.353,.067),(-.355,.050),(-.364,.044),(-.369,.033)],16,['nickel','rim','iron','nickel'],'hub',ax=1,wraps=range(4))
    cut1=[r];cut2=[hub]
    for j in range(3):
        a=rot+j*2*pi/3
        loop=[]
        for radius,angle in [(.11,-.372),(.104,-.26),(.103,0),(.104,.26),(.11,.372),(.125,.42),(.197,.438),(.211,.415),(.219,.34),(.219,.17),(.219,0),(.219,-.17),(.219,-.34),(.211,-.415),(.197,-.438),(.125,-.42)]:
            loop.append((x+radius*cos(a+angle),-.341,z+radius*sin(a+angle)))
        back=[(a,-.325,b) for a,_,b in loop]
        ring(loop,back,'nickel')
        cut1.append(back);cut2.append(loop)
    perforate(rear,cut1,'iron')
    def flange(pt):
        theta=rot-pi*.5
        dx=pt[0]-x;dz=pt[2]-z
        return (.5+(dx*cos(theta)+dz*sin(theta))/.488,.5-(dz*cos(theta)-dx*sin(theta))/.488)
    perforate(edge,cut2,'reel',fn=flange)
    return base
def computer():
    base(1.69,.665,.122,.021,-.304,.361)
    levels=[(.140,.845,-.304,.361,.018),(.18,.89,-.345,.368,.027),(.201,.90,-.346,.376,.031),(.70,.90,-.346,.376,.031),(.762,.90,-.346,.376,.031),(1.013,.90,-.346,.376,.031),(1.767,.90,-.346,.376,.031),(1.783,.898,-.346,.376,.031),(1.887,.806,-.301,.349,.029),(1.9,.787,-.291,.341,.022)]
    loops=[rect(-w,w,y,Y,z,c) for z,w,y,Y,c in levels]
    connect(rect(-.845,.845,-.304,.361,.122),loops[0],"iron")
    for i,(p,q) in enumerate(zip(loops,loops[1:])):
        m=['sea','lip','sea','ochre','sea','enamel','edge','bone','bone'][i]
        skip=[0] if 2<=i<=5 else []
        if i in [2,5]:skip.append(4)
        ring(p,q,m,skip=skip)
        if i in [2,5]:
            for x in [-.869,0]:
                bot=p[0][2];top=q[0][2]
                A=front(x,x+.869,.376,bot,top)
                B=front(x+.009,x+.860,.376,bot+.009,top-.009)
                ring(A,B,'shade')
                vents=[slit(x+.168,x+.701,.376,(bot+.075 if i==2 else top-.345)+j*.047,.035,True) for j in range(6)]
                perforate(B,vents,'enamel')
    Q(loops[-1][5],loops[-1][4],loops[-1][1],loops[-1][0],'bone')
    for i,j,a,b in [(0,5,7,6),(1,4,2,3)]:
        p=loops[-1];Q(p[j],p[b],p[a],p[i],'bone')
    y=-.346
    for i in range(2,6):
        z,t=levels[i][0],levels[i+1][0]
        for l,r in [(-.869,-.734),(.734,.869)]:X(l,r,y,z,t,'ochre' if i==3 else lit)
    X(-.734,.734,y,.70,.762,'ochre')
    for x in [-.734,0]:
        p=front(x,x+.734,y,.201,.70)
        q=front(x+.009,x+.725,-.346,.209,.69)
        ring(p,q,'iron')
        r=front(x+.015,x+.719,-.3495,.216,.682)
        ring(q,r,'lip')
        vents=[slit(x+.123,x+.611,-.3495,.265+j*.048,.033) for j in range(7)]
        vents+=cupboard_pull(x+(.663 if x<0 else .071),-.3495,.558,.115,True)
        perforate(r,vents,'sea')
    p=front(-.734,.734,y,.762,1.013)
    q=front(-.722,.722,-.378,.776,.997)
    ring(p,q,['rubber','steel','rim','steel'])
    for l,r in [(-.722,-.25),(-.25,.25),(.25,.722)]:
        pad=front(l+.009,r-.009,-.378,.786,.987)
        ring(front(l,r,-.378,.776,.997),pad,'nickel')
        holes=[]
        if l==-.25:
            for j in range(7):
                x=(j-3)*.064
                a=front(x-.026,x+.026,-.378,.813,.958)
                b=front(x-.025,x+.025,-.385,.816,.955)
                c=front(x-.018,x+.018,-.386,.831,.941)
                d=front(x-.017,x+.017,-.397,.839,.935)
                e=front(x-.013,x+.013,-.400,.844,.929)
                ring(a,b,'steel');ring(b,c,'rubber');ring(c,d,'ochre');ring(d,e,'key')
                cap(e,'key' if j!=6 else 'redrim',1)
                holes.append(a)
        else:
            for i in range(4):
                for j in range(3):
                    x=l+.093+i*.094
                    z=.828+j*.059
                    a,b=turn(x,z,[(-.378,.021),(-.388,.020),(-.394,.014)],8,['brass','void'],'lamp' if (i+j)%3 else 'redrim',ax=1,wraps=[0,1,2])
                    holes.append(a)
        perforate(pad,holes,'iron')
    p=front(-.734,.734,y,1.013,1.767)
    q=front(-.717,.717,-.334,1.031,1.748)
    s=front(-.706,.706,-.251,1.043,1.732)
    ring(p,q,'rim');ring(q,s,['steel','iron','rubber','iron'])
    for x in [-.353,.353]:
        a=front(x-.353,x+.353,-.251,1.043,1.732)
        parts=[spool(x,1.463,pi*.5+(0 if x<0 else .45))]
        for j in [-1,1]:
            v=x+.193*j
            axis,_=turn(v,1.124,[(-.251,.035),(-.29,.043),(-.312,.033),(-.325,.042),(-.338,.034)],12,['iron','nickel','iron','rim'],'hub',ax=1,wraps=range(4))
            parts.append(axis)
        pin=x/abs(x)*.046
        v=front(pin-.02,pin+.02,-.251,1.16,1.61)
        w=front(pin-.016,pin+.016,-.291,1.164,1.604)
        ring(v,w,'nickel');cap(w,'grill',1)
        parts.append(v)
        perforate(a,parts,'iron')
    # Tape leaves the two packs tangentially, wraps the outer idlers and crosses the heads.
    k=14 if HIGH else 4
    bend=[(-.571,1.478,-.061)]
    for i in range(k+1):
        a=i*pi/(k*2)
        bend.append((-.546-.047*cos(a),1.124-.047*sin(a),a))
    path=bend+[(-x,z,pi-a) for x,z,a in reversed(bend)]
    for i,(x,z,a) in enumerate(path):
        p=[(x+offset*cos(a),d,z+offset*sin(a)) for offset,d in [(-.005,-.308),(.005,-.308),(.005,-.295),(-.005,-.295)]]
        if i:
            for j in range(4):
                Q(old[j-1],p[j-1],p[j],old[j],'band')
        if i in (0,len(path)-1):cap(p,'band',2)
        old=p
library['computer']=computer
def screen():
    def frame(w,y,b,t,c):
        return panel(-w,w,y,b,t,c,5)
    a=frame(.255,-.232,.067,.479,.039)
    b=frame(.272,-.210,.051,.496,.044)
    c=frame(.272,-.094,.051,.496,.044)
    d=frame(.264,-.077,.061,.485,.039)
    e=frame(.255,.045,.067,.476,.039)
    f=frame(.181,.171,.113,.416,.027)
    g=frame(.165,.199,.132,.394,.022)
    h=frame(.150,.210,.146,.38,.019)
    n=len(a)//4
    for l,r,m in [(a,b,'bone'),(b,c,plain),(c,d,'rubber'),(d,e,plain),(e,f,'sea'),(f,g,lit),(g,h,'edge')]:
        ring(l,r,m,skip=[0] if l==b or l==d or l==c else [n,2*n,3*n] if l==e else [])
    # elongated cooling openings in both cheeks
    for j in [n,3*n,2*n]:
        shape=[e[j],e[j+1],f[j+1],f[j]]
        def pt(u,v,off=0):
            x,y,z=mix(mix(e[j],e[j+1],u),mix(f[j],f[j+1],u),v)
            return (x+off*(1 if j==n else -1 if j==3*n else 0),y,z+(off if j==2*n else 0))
        def slot(u,v,U,V,d):return [pt(u,v,d),pt(U,v,d),pt(U,V,d),pt(u,V,d)]
        holes=[]
        for i in range(5):
            v=.072+.18*i
            p=slot(.111,v,.889,v+.105,0)
            q=slot(.122,v+.008,.878,v+.09,-.014)
            ring(p,q,['iron','shade','edge','shade']);cap(q,'void',2 if j==2*n else 0)
            holes.append(p)
        perforate(shape,holes,lit,2 if j==2*n else 0)
    perforate(h,[slit(-.097,.097,.21,.179+i*.036,.027,True) for i in range(5)],lit)
    for i,j in [(b,c),(c,d),(d,e)]:
        for k,x in enumerate([-.187,.187]):
            Q(i[k],j[k],(x,j[k][1],j[k][2]),(x,i[k][1],i[k][2]),'iron')
            Q((x,i[k][1],i[k][2]),(x,j[k][1],j[k][2]),(x,j[k][1],.018),(x,i[k][1],.018),'iron')
    for l in [b,e]:
        X(-.187,.187,l[0][1],.018,l[0][2],'grill')
    p=rect(-.187,.187,b[0][1],e[0][1],.018)
    q=rect(-.191,.191,b[0][1]-.004,e[0][1]+.004,0)
    ring(p,q,'rubber');deck(q,'top')
    p=frame(.233,-.232,.154,.452,.036)
    ring(a,p,'bone',skip=[0])
    panel0=front(-.191,.191,-.232,.073,.149)
    ring([a[0],a[1],p[1],p[0]],panel0,'iron')
    holes=[]
    for i in range(3):
        x=.041+.055*i
        q=front(x-.022,x+.022,-.232,.084,.137)
        r=front(x-.019,x+.019,-.241,.088,.133)
        s=front(x-.014,x+.014,-.244,.091,.13)
        t=[(a,b-.006-.007*(z-.091)/.039,z) for a,b,z in s]
        s=[(a,b-.001,z+.002) for a,b,z in s]
        ring(q,r,'nickel');ring(r,s,'iron')
        ring(s,t,'band');cap(t,'ochre' if i<2 else 'redrim',1)
        holes.append(q)
    holes.append(turn(-.046,.111,[(-.232,.035),(-.24,.032),(-.241,.023),(-.266,.023),(-.269,.018)],24,['nickel','iron','grill','rim'],'hub',ax=1,wraps=range(4))[0])
    for x in [-.161,-.118]:
        for z in [.095,.128]:holes.append(lens(x,-.232,z,.014,.014,'lamp',10))
    perforate(panel0,holes,'iron')
    q=frame(.202,-.195,.174,.434,.039)
    r=frame(.197,-.192,.179,.429,.041)
    ring(p,q,'iron');ring(q,r,'rubber')
    old=r;fn=chart(r)
    for i in range(1,6):
        t=1-i/6
        s=[(x*t,y-.027*(1-t*t),.304+(z-.304)*t) for x,y,z in r]
        for j in range(len(r)):
            poly=[old[j-1],old[j],s[j],s[j-1]]
            F(poly,'crt',list(map(fn,poly)))
        old=s
    F(old,'crt',list(map(fn,old)))
library['screen']=screen
def cupboards(a,b,f,z,h,n=2):
    for k in range(n):
        x=a+(b-a)*k/n;r=a+(b-a)*(k+1)/n
        p=front(x,r,f,z,h)
        q=front(x+.005,r-.005,f-.008,z+.005,h-.005)
        s=panel(x+.01,r-.01,f-.015,z+.01,h-.01,.011)
        ring(p,q,'iron');connect(q,s,'lip')
        perforate(s,cupboard_pull(x+.055 if k%2 else r-.055,f-.015,h-.134,.13,True),'sea')
def laboratory(w,height,fume=False):
    a=w/2-.028
    f=-.3345;b=.367
    top=height-.058
    base(w-.056,.708,.081,.03,f,b)
    p,t=countertop(-w/2,w/2,-.40,.4,top,False)
    connect(rect(-a,a,f,b,top),p,'slate')
    ring(rect(-a,a,f,b,.081),rect(-a,a,f,b,top),[None,'enamel','sea','enamel'],[1,2,ceil(2*a/.479),2],2)
    u=a-.023;z=.103;h=top-.017
    ring(front(-a,a,f,.081,top),front(-u,u,f,z,h),[lit,lit,shadow,lit])
    if fume:
        bank(-u,-.298,f,z,h,3)
        cupboards(-.298,.298,f,z,h,2)
        bank(.298,u,f,z,h,3)
    else:
        bank(-u,-.712,f,z,h,4)
        cupboards(-.712,.094,f,z,h)
        # recessed open shelves, with a rolled shelf edge
        for s,l in [(z,.451),(.486,h)]:
            p=front(.094,u,f,s,l)
            q=front(.135,u-.037,-.307,s+.015,l-.021)
            r=front(.135,u-.037,.23,s+.015,l-.021)
            ring(p,q,['sea',lit,shadow,lit])
            ring(q,r,['slate','slate','slate','slate'],[3,1,3,1],2)
            X(.135,u-.037,.23,s+.015,l-.021,'iron',4,1)
        X(.094,u,f,.451,.486,'rim',3)
    return t
def bench():
    t=laboratory(2.4,.794)
    z=.794;a=-1.124;b=-a
    L=-.774;R=-.076;f=-.289;y=.211
    # Continuous spun lip, sloping sides, curved fillet at the bottom
    loops=[bevelrect(L+k,R-k,f+k,y-k,Z,r,8) for k,Z,r in [
        (0,z,.062),(.006,.804,.061),(.014,.808,.055),(.041,.808,.069),(.049,.804,.067),(.056,.797,.069),
        (.060,.784,.07),(.087,.655,.057),(.093,.634,.057),(.102,.622,.05),(.119,.613,.048),(.143,.61,.044)]]
    for p,q,m in zip(loops,loops[1:],['nickel','rim','steel','rim','steel','nickel','steel','nickel','nickel','steel','steel']):ring(p,q,m)
    drain=turn(-.425,-.039,[(.61,.056),(.614,.052),(.614,.044),(.602,.038),(.60,.028)],32,['nickel','steel','iron','steel'],'drain',wraps=range(4))[0]
    perforate(loops[-1],[drain],'steel',2)
    # folded backsplash and channel shelf
    p=rect(a,b,.294,.37,z)
    holes=[loops[0],p]
    q=rect(a,b,.317,.37,.922)
    ring(p,q,['bone',plain,'sea',plain])
    for Y,dy,h,k,m in [(.31,.371,.934,.006,'rim'),(.206,.38,.943,.014,'iron'),(.201,.385,.952,.016,'nickel'),(.201,.385,.985,.016,'bone'),(.209,.38,1,.020,'rim')]:
        s=bevelrect(a,b,Y,dy,h,k,3)
        if len(q)==4:connect(q,s,m)
        else:ring(q,s,m)
        q=s
    # split top deck so both halves receive continuous, unstretched enamel
    def divide(poly,cut,axis,side):
        result=[]
        for i,A in enumerate(poly):
            B=poly[i-1]
            if (A[axis]>cut)!=(B[axis]>cut):result.append(mix(A,B,(cut-B[axis])/(A[axis]-B[axis])))
            if (A[axis]>cut)==side:result.append(A)
        return result
    for side in [True,False]:
        cap(divide(q,0,0,side),'bone')
    x=-.841
    spout=[(x,.111,z),(x,.111,.808),(x,.111,.816),(x,.111,.862),(x,.111,.914)]
    radii=[.041,.039,.020,.019,.016]
    for j in range(1,9):
        ang=j*pi/16
        spout.append((x+.066*(1-cos(ang)),.111,.914+.066*sin(ang)));radii.append(.016)
    for j in range(9):
        ang=j*pi/16
        spout.append((x+.182+.04*sin(ang),.111,.94+.04*cos(ang)));radii.append(.016)
    for h0,r0 in [(.932,.016),(.930,.021),(.91,.021),(.905,.017)]:
        spout.append((x+.222,.111,h0));radii.append(r0)
    tap,end=pipe(spout,radii,'nickel',18,'void')
    holes.append(tap)
    for cy in [.005,.218]:
        holes.append(turn(x,cy,[(z,.034),(.808,.034),(.812,.026),(.83,.018),(.854,.018),(.855,.035),(.877,.035),(.884,.027)],20,['nickel','steel','nickel','steel','iron','ochre' if cy>.08 else 'redrim','rim'],'hub',wraps=range(7))[0])
    # worktop UV split, with a continuous upstand at the back
    for side in [True,False]:
        outer=divide(t,0,0,side)
        outline=[]
        for i,v in enumerate(outer):
            if abs(v[0])<1e-6 and abs(outer[i-1][0])<1e-6:
                mid=[(0,.294,z),(b if side else a,.294,z),(b if side else a,.37,z),(0,.37,z)]
                if outer[i-1][1]>.1:mid.reverse()
                outline+=mid
            outline.append(v)
        perforate(outline,[] if side else [holes[0]]+holes[2:],'top',2,chart(outer,2))
def cupboard():
    z=.898;t=laboratory(1.5,z,True)
    a=.708;f=-.305;b=.366
    p=rect(-a,a,f,b,z)
    connect(p,t,'top')
    r=rect(-a,a,f,b,.961)
    ring(p,r,[None,lit,'sea',lit])
    perforate(front(-a,a,f,z,.961),[grip(0,f,.931,.224,.038)],'iron')
    q=rect(-a,a,f,b,1.756)
    g=front(-.642,.642,-.277,.997,1.712)
    o=front(-a,a,f,.961,1.756)
    for i in range(4):
        j=(i+1)%4
        part=[o[i],o[j],g[j],g[i]]
        if i in [0,2]:Q(*part,'rim' if i==0 else 'iron')
        else:
            # two side pulls mounted to vertical sash rails
            y=-.296
            A=[(x,y,z) for x,_,z in part]
            # replace the flat jamb with an angled shoulder and a formed rail
            sign=1 if i==1 else -1
            X0=.675*sign
            face=front(X0-.021,X0+.021,y,1.012,1.704)
            ring(part,face[1:]+face[:1] if i==1 else face[3:]+face[:3],'lip')
            perforate(face,cupboard_pull(X0,y,1.186,.135,True),'sea')
    m=front(-.621,.621,-.249,1.02,1.694)
    r=front(-.63,.63,-.264,1.009,1.703)
    ring(g,r,'steel');ring(r,m,'rubber')
    cap(m,'glass',1)
    for x in [-a,a]:
        A=[(x,f,.961),(x,b,.961),(x,b,1.756),(x,f,1.756)]
        xx=x*.96
        B=[(xx,-.25,1.007),(xx,.204,1.007),(xx,.204,1.51),(xx,-.25,1.688)]
        ring(A,B,['rim',plain,plain,'shade'])
        C=[mix(p,(x*.944,-.018,1.31),.054) for p in B]
        ring(B,C,'rubber');cap(C,cut('glass',.48,0,1,1),0)
    X(-a,a,b,.961,1.756,'enamel')
    for w,y,Y,h,c,m0 in [(.728,-.334,.374,1.771,.019,'iron'),(.744,-.364,.38,1.784,.028,'rim'),(.744,-.364,.38,1.851,.028,'bone'),(.736,-.356,.372,1.869,.026,'rim'),(.609,-.114,.349,2.069,.025,'bone'),(.603,-.11,.349,2.084,.024,'rim'),(.598,-.104,.342,2.098,.021,'steel')]:
        s=bevelrect(-w,w,y,Y,h,c,5)
        if len(q)==4:connect(q,s,m0)
        else:ring(q,s,m0)
        q=s
    vent,end=turn(0,.118,[(2.098,.191),(2.108,.19),(2.116,.17),(2.121,.146),(2.17,.146),(2.18,.154),(2.194,.154),(2.20,.148),(2.20,.129),(2.115,.128)],40,['iron','nickel','rim','steel','nickel','steel','rim','nickel','iron'],'rubber',wraps=range(9))
    perforate(q,[vent],'bone',2)
library.update({'bench-lab':bench,'fume':cupboard})
def wheel(x,y,z,ang,n=16):
    if HIGH:n*=3
    old=None
    for d,rad,m in [(-.022,.019,None),(-.020,.027,'steel'),(-.019,.034,'iron'),(-.013,.04,'rubber'),(.013,.04,'rubber'),(.019,.034,'rubber'),(.020,.027,'iron'),(.022,.019,'steel')]:
        p=[(x+cos(ang)*rad*sin(i*2*pi/n)-sin(ang)*d,y+sin(ang)*rad*sin(i*2*pi/n)+cos(ang)*d,z+rad*cos(i*2*pi/n)) for i in range(n)]
        if old:arc_ring(old,p,m)
        if d in [-.022,.022]:F(p,'hub',[(.5+.49*sin(i*2*pi/n),.5+.49*cos(i*2*pi/n)) for i in range(n)])
        old=p
def chair():
    def pad(w,h,t,back):
        count=64 if HIGH else 32
        # Superellipse cut panels and welt. Transverse tension falls away towards the occupied center.
        outline=[]
        for k in range(count):
            a=k*2*pi/count
            X=cos(a);Y=sin(a)
            mag=(abs(X)**4.5+abs(Y)**4.5)**(-1/4.5)
            outline.append((X*mag,Y*mag))
        def curve(k,level):
            loop=[]
            for x,y in outline:
                X=x*k;Y=y*k
                crease=.0028*math.cos(18*x+11*y)*k*k*level
                if back:
                    loop.append((X*w*(.95+.05*y),.229+.043*Y-level*t-.041*X*X*min(1,level*3)-crease,.724+h*Y-.009*X*X))
                else:
                    loop.append((X*w*(.953-.047*y),Y*h-.045,.389+t*level+(.029*X*X+.006*Y*Y-.012*Y)*min(1,level*3)+crease))
            return loop
        base=curve(.84,0);old=base
        m='back' if back else 'vinyl'
        for r,z,tex in [(.934,.091,'iron'),(.981,.218,'seal'),(.989,.30,'seal'),(.984,.36,cut(m,.067,.73,.925,.81)),(.996,.62,cut(m,.067,.534,.925,.73)),(1,.68,'seal'),(.985,.72,cut(m,.067,.375,.925,.421)),(.961,.81,cut(m,.067,.30,.925,.375)),(.893,.916,cut(m,.067,.197,.925,.30)),(.802,.963,m),(.63,.941,m),(.38,.829,m),(.19,.80,m)]:
            p=curve(r,z)
            if z>=.80 and r<.893:
                for i in range(count):
                    def uv(j,s):return (.5+.55*s*outline[j][0],.5-.55*s*outline[j][1])
                    F([old[i-1],old[i],p[i],p[i-1]],m,[uv(i-1,prev),uv(i,prev),uv(i,r),uv(i-1,r)])
            else:
                if tex=='seal':tex=cut('vinyl',.13,.76,.89,.82)
                repeating(old,p,tex,4)
            prev=r;old=p
        F(p,m,[uv(i,r) for i in range(count)])
        return base
    seat=pad(.262,.22,.09,False)
    back=pad(.236,.156,.079,True)
    stations=[(.076,.389,.051,.032,0),(.076,.361,.048,.021,.02),(.112,.343,.048,.005,.023),(.216,.343,.041,-.008,.024),(.256,.368,.04,-.017,.018),(.28,.411,.038,-.021,.006),(.281,.58,.037,-.021,-.002),(.269,.614,.037,-.018,-.01),(.24,.653,.037,-.015,-.017),(.229,.724,.037,-.006,-.022)]
    # Finish the sprung return exactly on the inclined rear panel
    stations[-1]=(.229+.043*.006/.156,.730,.038,-.043*.022/.156,-.022)
    old=None
    for i,(y,z,w,d,e) in enumerate(stations):
        p=[(-w,y,z),(w,y,z),(w,y+d,z+e),(-w,y+d,z+e)]
        if old:ring(old,p,['steel','rim','steel','rim'])
        else:strap=p
        old=p
    perforate(back,[p],cut('back',.103,.101,.968,.958))
    angle=-pi/4
    axis=-.042
    base,top=turn(0,axis,[(.143,.064),(.155,.066),(.165,.059),(.17,.048),(.278,.042),(.286,.044),(.298,.04),(.305,.027),(.351,.027),(.356,.041),(.369,.076),(.385,.087),(.389,.087)],16,['rim','steel','iron','iron','nickel','rim','iron','nickel','steel','iron','rubber','iron'],start=angle-pi/16,wraps=range(12))
    perforate(seat,[strap,top],'iron',2)
    n=len(base)
    b=circ(0,axis,.082,.057,n,2,angle-pi/16)
    cap(b,dark)
    ring(b,base,'iron',skip=[0,n//4,n//2,n*3//4])
    for i in range(0,n,n//4):
        a=angle-pi/16+(i+.5)*2*pi/n
        def arm(v,w,h):return (v*cos(a)-w*sin(a),axis+v*sin(a)+w*cos(a),h)
        old=[b[i],b[i+1],base[i+1],base[i]]
        for v,h,H,w in [(.091,.084,.144,.023),(.142,.09,.136,.026),(.226,.082,.122,.025),(.282,.0803,.12,.023),(.297,.085,.112,.022),(.304,.089,.107,.014)]:
            q=[arm(v,-w,h),arm(v,w,h),arm(v,w,H),arm(v,-w,H)]
            ring(old,q,['iron','steel','steel','steel'])
            old=q
        F(old,'rubber',[(0,1),(1,1),(1,0),(0,0)])
        wheel(*arm(.282,0,.04),a,14)
def board():
    a=.836;f=-.052;b=.052
    for x in [-.9,a]:
        r=x+.064
        p=rect(x,r,f,b,.17);q=rect(x,r,f,b,1.90)
        inner=1 if x<0 else 3
        ring(p,q,['lip',lit,'lip',lit],skip=[inner,0])
        for z0,z1,at in [(.17,.784,.238),(.784,1.38,.823),(1.38,1.90,1.86)]:
            perforate(front(x,r,f,z0,z1),[plug(x+.032,f,at,.016,.011,'hub',14)],'sea')
        h=r if x<0 else x
        Y(h,f,b,.17,.784,lit)
        cap(q,'rim')
        u=bevelrect(x,r,-.284,.284,.0803,.014,3)
        v=bevelrect(x,r,-.284,.284,.107,.014,3)
        w=bevelrect(x+.004,r-.004,-.265,.265,.124,.01,3)
        ring(u,v,'iron');ring(v,w,'rim');cap(u,'iron')
        # transition into upright
        connect(p,w,'nickel')
        for y in [-.213,.213]:wheel((x+r)/2,y,.04,pi/2)
    Q((-a,b,1.90),(a,b,1.90),(a,f,1.90),(-a,f,1.90),'steel')
    Z(-a,a,f,b,.784,'iron')
    for y,direction in [(f,1),(b,-1)]:
        p=front(-a,a,y,.784,1.9)
        q=front(-.8,.8,y+direction*.022,.864,1.830)
        m=front(-.821,.821,y-direction*.006,.853,1.861)
        r=front(-.807,.807,y+direction*.014,.857,1.837)
        ring(p,m,[None if direction==1 else 'steel','nickel','steel','nickel'])
        ring(m,r,'rim');ring(r,q,'rubber')
        if direction==1:
            # rolled chalk tray
            u=front(-a,a,y,.784,.856)
            d=[p[0],p[1],m[1],m[0]]
            v=front(-.786,.786,-.064,.794,.833)
            w=front(-.782,.782,-.135,.812,.831)
            t=front(-.764,.764,-.147,.817,.849)
            ring(d,v,'steel');ring(v,w,'nickel');ring(w,t,'steel')
            X(-.764,.764,-.147,.817,.849,'rim')
            cap(q,'diagram',1)
        else:X(-.8,.8,y-.022,.864,1.83,'slate')
library.update(chair=chair,board=board)
def plant():
    # thrown terracotta planter with mineral-stained returned lip
    levels=[(0,.118),(.011,.129),(.027,.13),(.242,.174),(.258,.177),(.264,.191),(.272,.197),(.317,.197),(.329,.192),(.329,.174),(.322,.166),(.298,.163)]
    mats=['iron',cut('pot',0,.91,1,1),cut('pot',0,.24,1,.92),cut('pot',0,.18,1,.26),'band',cut('pot',0,.18,1,.2),cut('pot',0,.04,1,.16),cut('pot',0,0,1,.02),cut('pot',0,.12,1,.18),'band',cut('pot',0,.23,1,.35)]
    n=72 if HIGH else 24
    pot=[circ(0,0,k,r,n,2,pi/2) for k,r in levels]
    mouth=pot[-1]
    cap(pot[0],'iron',2)
    for i,(a,b,m) in enumerate(zip(pot,pot[1:],mats)):
        if i==2:repeating(a,b,m,6)
        else:repeating(a,b,'band' if i==4 or i==9 else cut('pot',0,.012,1,.26),6)

    # Leave two branch sockets in the taper of the primary cane.
    n=16 if HIGH else 8
    stations=[(0,0,.298,.034),(.008,.003,.481,.029),(.015,.003,.526,.031),(-.025,.032,.735,.025),(-.03,.046,.775,.024),(-.033,.045,.824,.021),(.003,.047,1.114,.016),(.006,.047,1.176,.013)]
    rings=[circ(x,y,z,r,n,2,-pi*.24) for x,y,z,r in stations]
    for i,pt in enumerate(mouth):
        angle=lambda k:round((.74*pi+k*2*pi/len(mouth))*n/(2*pi))%n
        poly=[pt,mouth[(i+1)%len(mouth)],rings[0][angle(i+1)],rings[0][angle(i)]]
        coords=chart(poly,2)
        F(poly,'soil',list(map(coords,poly)))
    cap(rings[-1],'bark')
    for i,(p,q) in enumerate(zip(rings,rings[1:])):
        skip={1:0,3:6*n//8}.get(i)
        ring(p,q,'bark',skip=[skip])
        if skip!=None:
            j=skip
            pts=[p[j],p[j+1],q[j+1],q[j]]
            if i==1:loft=[(.063,-.009,.56,.019),(.121,-.026,.637,.019),(.146,-.044,.885,.012)]
            else:loft=[(-.066,-.016,.801,.017),(-.106,-.065,.853,.014),(-.162,-.126,1.012,.011)]
            for xx,yy,zz,r in loft:
                s=circ(xx,yy,zz,r,4,2,.22 if i==1 else -2.63)
                s=min([a[k:]+a[:k] for a in (s,) for k in range(4)],key=lambda pp:sum(dist(a,b)**2 for a,b in zip(pts,pp)))
                ring(pts,s,'bark')
                pts=s
            cap(s,'bark')
    import random
    R=random.Random(323)
    def crown(p,num,sc):
        for i in range(num):
            a=i*2.40+sc*4
            t=i/(num-1)
            length=R.uniform(.85,1.17)*sc
            w=R.uniform(.022,.048)*sc
            h=(.105+.16*t*t)*length
            rad=(.339-.191*t*t)*length
            dip=(.4*(1-t)**1.18+.082)*length
            twist=R.uniform(-.031,.031)
            count=38 if HIGH else 16
            for j in range(count+1):
                s=j/count
                bend=.998*sin(s*pi*.56)
                cent=twist*2.4*s
                rise=h*sin(pi*s*.71)-dip*s**2.82
                spread=w*sin(pi*s)**.74*(.872+.11*sin(26*s+7*t))
                bank=.82*sin(t*8+s*3.45)
                def point(k):
                    u=k*spread
                    r=rad*bend+bank*u*.76
                    d=cent+u
                    return (p[0]+r*cos(a)-d*sin(a)+.003*cos(a)*(1-s),p[1]+r*sin(a)+d*cos(a)+.003*sin(a)*(1-s),p[2]+.0001+rise+u*bank+abs(u)*.40)
                q=[point(-1),point(0),point(1)]
                if j:
                    # Map the dark stalk once, then follow the longitudinal veins to the tip.
                    def longitudinal(k):
                        if k<=6:return k/6
                        if k<=11:return 1-.77*(k-6)/5
                        return .23+.77*(k-11)/5
                    l0,l1=longitudinal((j-1)*16/count),longitudinal(j*16/count)
                    for k in (0,1):
                        F([old[k],q[k],q[k+1],old[k+1]],'leaf',[(l0,k*.5),(l1,k*.5),(l1,(k+1)*.5),(l0,(k+1)*.5)])
                old=q
    crown((.006,.047,1.176),10,1.06);crown((.146,-.044,.885),7,.79);crown((-.162,-.126,1.012),6,.73)
def extinguisher():
    # folded mounting plate
    p=panel(-.102,.102,.109,.036,.6,.031,3)
    q=panel(-.102,.102,.096,.036,.6,.031,3)
    r=panel(-.096,.096,.091,.042,.594,.027,3)
    ring(p,q,'rubber');ring(q,r,'nickel')
    cap(p,'iron',1)
    perforate(r,[plug(x,.091,z,.013,.01) for x in [-.074,.074] for z in [.073,.56]],'iron')
    # extruded cylinder, rolled foot, spun shoulder
    levels=[(0,.078),(.008,.085),(.023,.09),(.035,.09),(.042,.087),(.051,.09),(.414,.09),(.432,.088),(.451,.083),(.469,.074),(.484,.06),(.494,.04),(.498,.028),(.509,.028),(.515,.024)]
    redmetal=cut('red',.0,.18,.289,.78)
    bottom,neck=turn(0,0,levels,32,['rubber','rubber','iron','rim',redmetal,'red']+[cut('red',.008,.742-.12*i,.314,.894-.12*i) for i in range(6)]+['brass','nickel'],None,'iron',start=pi/2,wraps=range(14))
    a=rect(-.024,.024,-.022,.022,.523)
    b=rect(-.024,.024,-.022,.022,.56)
    # adapter with a square valve seat
    def adapter(loop,quad,ax,m):
        k=len(loop)//4
        i=min(range(len(loop)),key=lambda i:dist(loop[i],quad[0]))
        sign=1 if dist(loop[(i+k)%len(loop)],quad[1])<dist(loop[(i-k)%len(loop)],quad[1]) else -1
        for j in range(len(loop)):
            a0=quad[((j+k//2)//k)%4];a1=quad[((j+1+k//2)//k)%4]
            F([loop[(i+j*sign)%len(loop)],loop[(i+(j+1)*sign)%len(loop)],a1,a0],m,[(0,.1),(.14,.1),(.14,.91),(0,.91)])
    adapter(neck,a,2,'brass')
    ring(a,b,[None,None,'nickel',None])
    p=[a[1],a[2],b[2],b[1]]
    for x,y,z,h in [(.039,.017,.523,.55),(.077,.017,.511,.531),(.114,.018,.499,.518),(.124,.016,.504,.516)]:
        q=[(x,-y,z),(x,y,z),(x,y,h),(x,-y,h)]
        ring(p,q,['iron','steel','rim','steel']);p=q
    cap(p,'iron',0)
    c=rect(-.032,.04,-.018,.018,.573)
    ring(b,c,'nickel')
    # tapered operating paddle
    d=rect(-.036,.123,-.019,.019,.579)
    for k in [1,2]:d[k]=(d[k][0],d[k][1],.597)
    ring(c,d,'iron')
    e=[(x,y,z+.013) for x,y,z in d]
    ring(d,e,['steel','nickel','rim','nickel']);cap(e,'rim')
    start,tip=turn(0,.541,[(-.032,.014),(-.04,.029),(-.056,.029),(-.061,.025),(-.061,.022),(-.056,.021)],24,['brass','nickel','steel','rim','iron'],'gauge',ax=1,wraps=range(5))
    adapter(start,[a[0],a[1],b[1],b[0]],1,'brass')
    pts=[(-.033,0,.541),(-.058,0,.541),(-.07,0,.541),(-.081,0,.541)]
    radii=[.017,.017,.013,.012]
    for j in range(1,9):
        t=j*pi/16
        pts.append((-.081-.071*sin(t),0,.47+.071*cos(t)))
        radii.append(.012)
    for x,z,r in [(-.156,.414,.012),(-.154,.362,.012),(-.144,.307,.012),(-.126,.249,.012),(-.118,.211,.012),(-.118,.2,.017),(-.119,.187,.017),(-.121,.178,.014),(-.136,.128,.023),(-.14,.116,.024)]:
        pts.append((x,0,z));radii.append(r)
    base,tip=pipe(pts,radii,['nickel','brass']+['rubber']*14+['steel','rim','iron','rubber','rubber','iron','void'],12)
    center=Vector(pts[-1])
    for k,delta in [(.5,Vector((0,0,0))),(.44,Vector((.005,0,.016)))]:
        inside=[tuple(center+(Vector(v)-center)*k+delta) for v in tip]
        if not delta.length:ring(tip,inside,'iron')
        else:ring(prev,inside,'void')
        prev=inside
    cap(inside,'void')
    adapter(base,[a[0],a[3],b[3],b[0]],0,'nickel')
library.update({'plant-dead':plant,'extinguisher':extinguisher})
