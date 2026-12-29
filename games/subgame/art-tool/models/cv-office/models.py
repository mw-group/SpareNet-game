lit=cut('sea',.12,.25,.97,.98)
shadow=cut('shade',.1,1,.85,0)
dark=cut('iron',.18,.22,.88,.86)
plain=cut('bone',.08,.23,.88,.94)
warm=cut('ochre',.1,.2,.92,.93)
def bevel(x,r,y,z,t,width,lip,m,n=1,k=1,edge='edge',corn=0):
    p=front(x,r,y,z,t)
    q=front(x+width,r-width,y-lip,z+width,t-width,corn)
    if corn:bridge(q,p,edge)
    else:ring(p,q,[shadow,lit,edge,lit])
    deck(q,m,n,k,1)
def mount(p):
    # Replace the covered part of a flat panel with a UV-continuous opening.
    l,y,b=p[0];r,_,t=p[2]
    for j in range(len(faces)-1,-1,-1):
        poly=faces[j]
        if len(poly)!=4 or any(abs(pt[1]-y)>1e-6 for pt,u in poly):continue
        A,B,C,D=[pt for pt,u in poly]
        if not (A[0]<l<r<B[0] and D[2]<b<t<A[2] and D[0]==A[0] and B[0]==C[0]):continue
        faces.pop(j)
        inner=[]
        for x,yy,z in [p[3],p[2],p[1],p[0]]:
            a=(x-A[0])/(B[0]-A[0]);v=(z-A[2])/(D[2]-A[2])
            inner.append((key((x,y,z)),mix(mix(poly[0][1],poly[1][1],a),mix(poly[3][1],poly[2][1],a),v)))
        for i in range(4):faces.append([poly[i-1],poly[i],inner[i],inner[i-1]])
        return
    raise ValueError(('mount fails',p))
def grip(x,y,z,w=.154,h=.035):
    p=front(x-w*.47,x+w*.47,y,z-h*.27,z+h*.52)
    r=front(x-w*.44,x+w*.44,y-.035,z-h*.47,z+h*.39)
    mount(p)
    ring(p,r,['void','steel','rim','steel'])
    cap(r,'steel',1)
def drawer(x,X,y,z,h):
    bevel(x,X,y,z,h,.008,.012,'drawer')
    grip((x+X)/2,y-.012,(z+h)/2+.016)
def bank(x,X,y,z,t,num):
    for i in range(num):drawer(x,X,y,z+(t-z)*i/num,z+(t-z)*(i+1)/num)
def countertop(x,X,y,Y,z,top=True,c=.036):
    p=rect(x+.009,X-.009,y+.009,Y-.009,z,c-.005)
    q=rect(x,X,y,Y,z+.011,c)
    r=rect(x,X,y,Y,z+.046,c)
    t=rect(x+.011,X-.011,y+.011,Y-.011,z+.058,c-.006)
    n=ceil((X-x)/.40)
    N=[n,1,2,1,n,1,2,1]
    if top:
        ring(p,q,dark);ring(q,r,'rim',N)
    else:
        ring(p,r,'rim',N)
    ring(r,t,'rubber')
    if top:deck(t,'top',n,2)
    return p,t
def foot(x,y,z,w=.057):
    h=w*.5
    p=rect(x-h,x+h,y-h,y+h,z)
    q=rect(x-h+.006,x+h-.006,y-h+.006,y+h-.006,.017)
    r=rect(x-h+.003,x+h-.003,y-h+.003,y+h-.003,0)
    ring(p,q,'iron');ring(q,r,'rubber')
    cap(r,dark)
def desk():
    p,t=countertop(-.8,.8,-.4,.4,.702)
    f,b,z,Z=-.345,.363,.085,.702
    bridge(p,rect(-.762,.762,f,b,Z),'iron')
    # center shallow drawer and modesty panel share their edges with the pedestals
    x=.341
    bevel(-x,x,f,.609,Z,.012,.012,cut('sea',.05,0,.99,.47))
    grip(0,f-.012,.657,.12,.025)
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
        Y(outer,f,b,z,Z,'sea',2,2)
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
    ring(p,q,'iron',N);ring(q,r,'iron')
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
    case(-.25,.25,f,b,.053,1.35,(-a,a,f+.009,z,z+4*h))
    def filefront(y,u,v):
        bevel(-a,a,y,u,v,.010,.017,'file')
        yy=y-.017
        z=u+.010+.236*(v-u-.02)
        p=front(-.093,.093,yy,z-.018,z+.018)
        r=front(-.088,.088,yy-.023,z-.015,z+.015)
        mount(p)
        ring(p,r,[dark,'nickel','rim','nickel'])
        cap(r,cut('file',.295,.70,.705,.812),1)
    g=f+.009
    for i in range(4):
        u=z+i*h;v=u+h
        if i!=2:
            filefront(g,u,v)
            continue
        # One extended drawer. The folder stack fills the bottom of the tray.
        y=-.26
        l=.209
        s=u+.025; t=v-.101
        p=front(-a,a,g,u,v)
        q=front(-l,l,g,s,t)
        r=front(-l,l,y,s,t)
        ring(p,q,'iron',[2,1,3,1])
        ring(q,r,['iron','shade',None,'shade'])
        # Exposed stepped file baffles and paper
        A=rect(-l,l,y,g,t)
        B=rect(-l+.012,l-.012,y+.013,g-.012,t)
        ring(A,B,'edge')
        C=rect(-l+.022,l-.022,y+.016,g-.015,t+.054)
        ring(B,C,['paper',plain,'paper',plain])
        deck(C,'paper')
        ring(r,front(-a,a,y,u,v),shadow)
        filefront(y,u,v)
def door(x,X,f,z,t):
    p=front(x,X,f,z,t)
    a=x+.010;b=X-.010;y=f-.017
    ring(p,front(a,b,y,z+.009,t-.009),['edge',dark,'iron','shade'])
    z+=.009;t-=.009
    m=(z+t)*.5
    for s,h,tex in [(z,z+.275,'vent'),(t-.317,t,'vent')]:
        Xpanel=front(a,b,y,s,h)
        ring(Xpanel,front(a+.017,b-.017,y,s+.036,h-.026),lit)
        Xface(a+.017,b-.017,y,s+.036,h-.026,tex)
    Xface(a,b,y,m+.079,t-.317,cut('sea',0,.14,1,.91),2,2)
    Xface(a,b,y,z+.275,m-.068,cut('sea',0,.26,1,.96),2,2)
    Xface(a,a+.021,y,m-.068,m+.079,cut('sea',.33,.33,.92,.65))
    Xface(a+.021,a+.161,y,m-.068,m+.079,'latch')
    Xface(a+.161,b,y,m-.068,m+.079,cut('sea',.33,.33,.92,.65))
Xface=X
def locker():
    base(1.20,.478,.095,.027,-.228,.25)
    f=-.233
    case(-.60,.60,-.228,.25,.095,1.90,(-.571,.571,f,.122,1.846))
    for i in range(3):
        a=-.571+1.142*i/3
        door(a,a+1.142/3,f,.122,1.846)
library={'desk':desk,'desk-down':desk,'cabinet':cabinet,'locker':locker}
def computer():
    base(1.69,.665,.122,.021,-.304,.361)
    # Formed side cheeks taper into the crown. Outer profile is a closed loft.
    layers=[(.122,.845,-.304,.361),(.188,.90,-.346,.40),(.70,.90,-.346,.40),(.762,.90,-.346,.40),
            (1.013,.90,-.346,.40),(1.777,.90,-.346,.4),(1.90,.80,-.294,.348)]
    qs=[rect(-x,x,f,b,z) for z,x,f,b in layers]
    for i,(p,q) in enumerate(zip(qs,qs[1:])):
        m=['sea','sea',warm,lit,'sea','bone'][i]
        n=[1,2,2,1,2,1][i]
        ring(p,q,[None,m,m,m],[1,2,4,2],n,skip=[2] if i in (1,4) else [])
        if i in (1,4):
            for a in [-.9,0]:
                y=.4
                s,t=p[0][2],q[0][2]
                # recessed air intake set in each rear service door
                for v in (0,1):
                    l=a+v*.45
                    X(l,l+.45,y,s,s+.14,lit)
                    X(l,l+.45,y,s+.14,s+.398,'vent')
                    X(l,l+.45,y,s+.398,t,cut('sea',0,1,1,.02) if v==0 else cut('sea',1,1,0,.02))
    deck(qs[-1],'bone',4,2)
    # front
    Q(*[qs[1][0],qs[1][1],qs[0][1],qs[0][0]],'sea',4)
    Q(qs[-1][0],qs[-1][1],qs[-2][1],qs[-2][0],'bone',4)
    y=-.346
    for i in range(1,5):
        z,t=layers[i][0],layers[i+1][0]
        m=warm if i==2 else 'shade'
        X(-.90,-.734,y,z,t,m,1,2 if i in (1,4) else 1)
        X(.734,.90,y,z,t,m,1,2 if i in (1,4) else 1)
    X(-.734,.734,y,.70,.762,warm,5)
    for x in [-.734,0]:
        p=front(x,x+.734,y,.188,.70)
        q=front(x+.012,x+.722,-.364,.202,.69)
        ring(p,q,['edge',shadow,'edge',lit])
        a=x+.155;b=x+.579
        X(x+.012,x+.722,-.364,.202,.295,lit,2)
        X(x+.012,a,-.364,.295,.563,lit)
        X(a,b,-.364,.295,.563,'vent')
        X(b,x+.722,-.364,.295,.563,lit)
        X(x+.012,x+.722,-.364,.563,.69,lit,2)
        grip(x+(.545 if x<0 else .187),-.364,.631,.144,.031)
    p=front(-.734,.734,y,.762,1.013)
    q=[(-.725,-.4,.784),(.725,-.4,.784),(.725,-.355,1.007),(-.725,-.355,1.007)]
    ring(p,q,['rubber','steel','rim','steel'],[4,1,3,1])
    for i in range(3):
        u,v=i/3,(i+1)/3
        Q(mix(q[3],q[2],u),mix(q[3],q[2],v),mix(q[0],q[1],v),mix(q[0],q[1],u),'control' if i!=1 else flip('control'))
    ring(front(-.734,.734,y,1.013,1.777),front(-.708,.708,-.254,1.032,1.755),['steel',dark,'iron',dark],[4,2,4,2])
    X(-.708,.708,-.254,1.032,1.212,'tape',3)
    for a in [-.354,.354]:
        # tape spindles stand proud of the dark well
        start=pi*1.25
        p,q=turn(a,1.479,[(-.254,.227),(-.317,.248),(-.341,.239)],20,['rubber','rim'],None,None,1,start)
        F(q,'reel',[(.5+((x-a)*cos(.52 if a>0 else 0)+(z-1.479)*sin(.52 if a>0 else 0))/.487,.5-((z-1.479)*cos(.52 if a>0 else 0)-(x-a)*sin(.52 if a>0 else 0))/.487) for x,y,z in q])
        # Black baffle directly around the base of each spindle
        outer=front(a-.354,a+.354,-.254,1.212,1.755)
        for i in range(20):
            j=(i+1)%20
            k=((i+2)//5)%4
            l=((i+3)//5)%4
            quad=[p[i],p[j],outer[l],outer[k]]
            def backing(points):
                # A continuous planar quadrant of aged steel, mirrored across both reel axes.
                F(points,'iron',[((abs(x-a)-.034)/.3205,(abs(z-1.479)+.0004)/.2767) for x,y,z in points])
            if l!=k:
                e,f=mix(p[i],p[j],.5),mix(outer[l],outer[k],.5)
                if k%2==0:
                    # Axial seam, same continuation on both halves
                    for A,B,C,D in [(p[i],e,f,outer[k]),(e,p[j],outer[l],f)]:
                        F([A,B,C,D],'iron',[(abs(x-a)/.355,(abs(z-1.479)-.071)/.21) for x,y,z in (A,B,C,D)])
                else:
                    backing([p[i],e,f,outer[k]])
                    backing([e,p[j],outer[l],f])
            else:backing(quad)
def screen():
    # deep vacuum tube shell with a tapered ventilated tail and a sloped bezel
    def frame(w,y,b,t,c,slant=0):
        return [(x,Y+(z-b)*slant,z) for x,Y,z in front(-w,w,y,b,t,c)]
    a=frame(.255,-.244,.067,.479,.027,.068)
    b=frame(.272,-.214,.051,.496,.032,.068)
    c=frame(.272,-.094,.051,.496,.032)
    d=frame(.264,-.077,.061,.485,.026)
    e=frame(.255,.045,.067,.476,.036)
    f=frame(.181,.171,.113,.416,.027)
    g=frame(.165,.247,.132,.394,.022)
    h=frame(.150,.258,.146,.38,.015)
    for l,r,m in [(a,b,[shadow,plain,plain,plain,'bone',plain,plain,plain]),(b,c,plain),(c,d,'rubber'),(d,e,plain),(e,f,['slate',lit,'vent',lit,'grill',lit,'vent',lit]),(f,g,lit),(g,h,'edge')]:
        ring(l,r,m,[1,1,1,1,3 if l==e else 1,1,1,1],skip=[0] if l==b or l==d or l==c else [])
    cap(h,'vent',1)
    # Interlocking pedestal
    for i,j in [(b,c),(c,d),(d,e)]:
        for k,x in enumerate([-.187,.187]):
            Q(i[k],j[k],(x,j[k][1],j[k][2]),(x,i[k][1],i[k][2]),'iron')
            Q((x,i[k][1],i[k][2]),(x,j[k][1],j[k][2]),(x,j[k][1],.018),(x,i[k][1],.018),'iron')
    for l in [b,e]:
        X(-.187,.187,l[0][1],.018,l[0][2],'grill')
    p=rect(-.187,.187,b[0][1],e[0][1],.018)
    q=rect(-.191,.191,b[0][1]-.004,e[0][1]+.004,0)
    ring(p,q,'rubber');deck(q,'top')
    p=frame(.224,-.245,.154,.451,.024,.068)
    q=frame(.20,-.207,.175,.435,.032,.068)
    # controls occupy the chin
    ring(a,p,[None,plain,plain,plain,plain,plain,plain,plain])
    Q(p[0],p[1],a[1],a[0],'knob')
    ring(p,q,['rim',dark,dark,dark,'void',dark,dark,dark])
    r=frame(.16,-.221,.194,.417,.03,.068)
    for i in range(8):
        j=(i+1)%8
        ps=[q[i],q[j],r[j],r[i]]
        F(ps,'crt',[(.5+x/.403,.5-(z-.305)/.262) for x,y,z in ps])
    F(r,'crt',[(.5+x/.403,.5-(z-.305)/.262) for x,y,z in r])
library.update(computer=computer,screen=screen)
def cupboards(a,b,f,z,h,n=2):
    for k in range(n):
        x=a+(b-a)*k/n;r=a+(b-a)*(k+1)/n
        bevel(x,r,f,z,h,.009,.013,'sea',max(1,ceil((r-x)/.49)),2)
        grip(x+.092 if k%2 else r-.092,f-.013,h-.097,.12,.03)
def laboratory(w,height,fume=False):
    a=w/2-.028
    f=-.341;b=.367
    top=height-.058
    base(w-.056,.708,.081,.03,f,b)
    p,t=countertop(-w/2,w/2,-.40,.4,top,False)
    bridge(p,rect(-a,a,f,b,top),'slate')
    ring(rect(-a,a,f,b,.081),rect(-a,a,f,b,top),[None,'sea','sea','sea'],[1,2,ceil(2*a/.479),2],2)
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
    z=.794; a=t[0][0];b=-a
    # split the work surface into a large clean prep area, sink and upstand
    L=-.774;R=-.076;f=-.289;y=.225
    Z(L,R,t[0][1],f,z,'top',2)
    Z(L,R,y,.294,z,'top',2)
    for j,x1,x2 in [(0,a,L),(1,R,b)]:
        Z(x1,x2,t[0][1],.294,z,'top',ceil((x2-x1)/.402),2)
    for k in [0,1]:
        i=7 if k==0 else 2
        x0=t[k][0]
        v=t[i][0]
        Q(t[5-k],t[6 if k==0 else 3],t[i],t[k],'top',1,2)
    # recessed stainless basin
    p=rect(L,R,f,y,z)
    q=rect(L+.019,R-.019,f+.019,y-.019,z+.011,.039)
    bridge(q,p,'steel')
    r=rect(L+.061,R-.061,f+.061,y-.061,z+.011,.049)
    ring(q,r,'steel')
    s=rect(L+.104,R-.104,f+.104,y-.104,.644,.044)
    ring(r,s,'nickel',[2,1,2,1,2,1,2,1])
    v=rect(L+.126,R-.126,f+.126,y-.126,.61,.041)
    ring(s,v,'steel')
    bridge(v,rect(L+.24,R-.24,f+.18,y-.18,.61),cut('nickel',0,0,1,1))
    Z(L+.24,R-.24,f+.18,y-.18,.61,'drain')
    # stepped splashback with reagent ledge
    p=rect(a,b,.294,t[5][1],z)
    q=rect(a,b,.325,t[5][1],.934)
    ring(p,q,['bone',plain,'sea',plain],[4,1,4,1])
    r=rect(a,b,.201,t[5][1],.955)
    s=rect(a,b,.201,t[5][1],1)
    ring(q,r,'slate',[2,1,1,1]);ring(r,s,'steel',[4,1,4,1])
    deck(s,'bone',6)
    # Low gooseneck clears the shelf
    x=-.823
    pipe([(x,.112,z),(x,.112,.841),(x,.112,.93),(x+.018,.112,.967),(x+.06,.112,.98),(x+.16,.112,.98),(x+.18,.112,.956),(x+.18,.112,.916)],
        [.038,.016,.016,.016,.016,.016,.016,.021],'nickel',5,'void')
    for cy in [.012,.212]:
        turn(x,cy,[(z,.032),(.842,.022),(.88,.033)],5,['nickel',warm if cy>.08 else 'redrim'],'hub',wraps=[0])
def cupboard():
    z=.898
    t=laboratory(1.5,z,True)
    a=.708;f=-.305;b=.366
    p=rect(-a,a,f,b,z)
    bridge(t,p,'top')
    r=rect(-a,a,f,b,.961)
    ring(p,r,['rubber',lit,'sea',lit],[3,2,4,2])
    q=rect(-a,a,f,b,1.756)
    # flush sash and deep rubber gaskets
    g=front(-.642,.642,-.277,.997,1.712)
    ring(front(-a,a,f,.961,1.756),g,['rim','shade','iron','shade'],[4,2,4,2])
    m=front(-.621,.621,-.249,1.02,1.694)
    ring(g,m,['steel',dark,'iron',dark],[2,1,2,1])
    def pane(A,B,C,D,n):
        for t,u,lo,hi in [(0,.273,0,96/220),(.273,.454,96/220,32/220),(.454,1,32/220,1)]:
            Q(mix(A,D,t),mix(B,C,t),mix(B,C,u),mix(A,D,u),cut('glass',0,lo,1,hi),n)
    pane(m[3],m[2],m[1],m[0],3)
    grip(0,-.305,.935,.224,.03)
    for x in [-a,a]:
        A=[(x,f,.961),(x,b,.961),(x,b,1.756),(x,f,1.756)]
        xx=x*.96
        B=[(xx,-.25,1.007),(xx,.204,1.007),(xx,.204,1.51),(xx,-.25,1.688)]
        ring(A,B,['rim',plain,plain,'shade'],[2,2,2,2])
        pane(B[3],B[2],B[1],B[0],1)
    X(-a,a,b,.961,1.756,'sea',4,2)
    A=rect(-.744,.744,-.364,.38,1.784,.027)
    bridge(A,q,'slate')
    B=rect(-.744,.744,-.364,.38,1.861,.027)
    ring(A,B,['bone','steel',plain,'steel','sea','steel',plain,'steel'],[4,1,2,1,4,1,2,1])
    C=rect(-.602,.602,-.108,.349,2.07,.021)
    ring(B,C,['bone','rim','bone','rim','sea','rim','bone','rim'],[4,1,2,1,4,1,2,1])
    D=rect(-.60,.60,-.106,.347,2.098,.022)
    ring(C,D,'rim',[3,1,2,1,3,1,2,1])
    P=rect(-.20,.20,-.083,.32,2.098)
    bridge(D,P,'bone')
    # pressed flange and recessed exhaust
    l,r=turn(0,.118,[(2.098,.177),(2.12,.146),(2.20,.146),(2.20,.127),(2.105,.127)],12,
        ['rim','nickel','steel','void'],'iron',wraps=[],start=-pi*.75)
    for i in range(12):
        k=((i+1)//3)%4;j=((i+2)//3)%4
        F([l[i],l[(i+1)%12],P[j],P[k]],plain,[(0,0),(1,0),(1,1),(0,1)])
library.update({'bench-lab':bench,'fume':cupboard})
def chair():
    # The upholstery is contoured through the center rather than stretched over a flat cap.
    outline=[(-.70,-1),(.70,-1),(.94,-.906),(1,-.66),(1,.65),(.926,.903),(.67,1),(-.67,1),(-.926,.903),(-1,.65),(-1,-.66),(-.94,-.906)]
    def pad(w,h,t,back=False):
        def curve(k,v):
            out=[]
            for x,y in outline:
                if back:
                    out.append((x*w*k*(.937+.063*y),.229+.043*y*k-v*t-.036*x*x*k*min(1,v*3),.724+h*y*k-.014*x*x))
                else:
                    out.append((x*w*k*(.94-.06*y),y*h*k-.045,.389+t*v+(.022*x*x*k+.008*y*y-.011*y)*min(1,v*3)))
            return out
        p=curve(.83,0);q=curve(.979,.19);s=curve(1,.60);r=curve(.912,.946)
        ring(p,q,'rubber')
        ring(q,s,cut('vinyl',.27,.72,.92,.93))
        ring(s,r,cut('vinyl',.05,.015,.78,.204))
        # outside return and flexible center
        center=(0,.229-.86*t,.724) if back else (0,-.045,.389+t*.715)
        for i in range(12):
            j=(i+1)%12
            def tex(j):
                x,y=outline[j]
                return (.5+(.47 if back else -.47)*x,.5-.47*y)
            F([r[i],r[j],center],'vinyl',[tex(i),tex(j),(.5,.5)])
        cap(p,cut('vinyl',.15,.12,.92,.85) if back else 'slate',1 if back else 2)
    pad(.258,.22,.095)
    pad(.237,.162,.079,True)
    # brushed spring support with a dogleg below the seat
    stations=[(.06,.389,.049,.028,0),(.06,.351,.047,.029,.018),(.211,.351,.041,-.009,.018),(.271,.405,.038,-.021,.009),(.283,.625,.037,-.021,-.008),(.22608,.713,.037,-.005305,-.02)]
    # channel follows the outer contour in side view
    prev=None
    for y,z,w,Y,dz in stations:
        q=[(-w,y,z),(w,y,z),(w,y+Y,z+dz),(-w,y+Y,z+dz)]
        if prev:ring(prev,q,['nickel','rim',dark,'rim'])
        prev=q
    # Swivel hub and four swept legs
    angle=-pi/2+pi/4
    p,q=turn(0,-.042,[(.143,.064),(.169,.05),(.286,.042),(.297,.026),(.36,.026),(.382,.083),(.389,.087)],8,
        ['rim','iron','rim','nickel','iron','rubber'],start=angle-pi/8,wraps=[1,3])
    b=circ(0,-.042,.082,.05,8,2,angle-pi/8)
    cap(b,dark)
    ring(b,p,'iron',skip=[0,2,4,6])
    for i in range(0,8,2):
        a=angle+i*pi/4
        def arm(v,w,h):return (v*cos(a)-w*sin(a),-.042+v*sin(a)+w*cos(a),h)
        old=[b[i],b[i+1],p[i+1],p[i]]
        for v,h,H,w in [(.221,.080,.119,.024),(.298,.080,.107,.018)]:
            q1=[arm(v,-w,h),arm(v,w,h),arm(v,w,H),arm(v,-w,H)]
            ring(old,q1,[dark,'nickel','steel','nickel'])
            old=q1
        F(old,'rubber',[(0,1),(1,1),(1,0),(0,0)])
        caster(*arm(.277,0,.04),a)
def caster(x,y,z,a,n=6):
    q=[]
    for w in [-.022,.022]:
        q.append([(x+cos(a)*z*sin(j*pi*2/n)-sin(a)*w,y+sin(a)*z*sin(j*pi*2/n)+cos(a)*w,z*(1+cos(j*pi*2/n))) for j in range(n)])
    ring(q[0],q[1],'rubber')
    for p in q:F(p,'hub',[(.5+.48*sin(j*pi*2/n),.5-.48*cos(j*pi*2/n)) for j in range(n)])
def board():
    # Folded channel frame with integral writing ledge
    a=.836;f=-.052;b=.052
    for x in [-.9,a]:
        r=x+.064
        p=rect(x,r,-.052,.052,.17)
        q=rect(x,r,-.052,.052,1.90)
        inner=1 if x<0 else 3
        ring(p,q,[lit,lit,lit,lit],skip=[inner],k=2)
        h=r if x<0 else x
        Y(h,-.052,.052,.17,.784,lit)
        
        
        cap(q,'rim')
        # base
        u=rect(x,r,-.284,.284,.082);v=rect(x,r,-.252,.252,.139)
        ring(u,p,['rim','iron','rim','iron']);cap(u,dark)
        for y in [-.221,.221]:caster((x+r)/2,y,.041,pi/2,6)
    Q((-a,b,1.90),(a,b,1.90),(a,f,1.90),(-a,f,1.90),'steel',5)
    Z(-a,a,f,b,.784,'iron',2)
    for y,direction in [(f,1),(b,-1)]:
        p=front(-a,a,y,.784,1.9)
        q=front(-.8,.8,y+direction*.022,.864,1.830)
        ring(p,q,['steel','steel','steel','steel'],[4,2,4,2])
        s=y+direction*.022
        if direction==1:
            X(-.8,.8,s,.864,1.217,'slate',4)
            X(-.8,.8,s,1.697,1.830,cut('slate',0,.8,1,.49),4)
            X(-.8,-.49,s,1.217,1.697,'slate')
            X(-.49,-.25,s,1.217,1.697,cut('diagram',0,0,.50,1))
            X(-.25,.115,s,1.217,1.369,'slate')
            X(-.25,.115,s,1.369,1.485,'trace')
            X(-.25,.115,s,1.485,1.697,'slate')
            X(.115,.355,s,1.217,1.697,cut('diagram',.50,0,1,1))
            X(.355,.8,s,1.217,1.697,'slate')
        else:X(-.8,.8,s,.864,1.83,'slate',4,2)
library.update({'chair':chair,'board':board})
def plant():
    # stoneware planter with deep returned lip
    _,mouth=turn(0,0,[(0,.127),(.262,.181),(.277,.199),(.33,.199),(.313,.164)],10,
        [cut('pot',0,.26,1,1),cut('pot',0,.17,1,.278),cut('pot',0,0,1,.188),cut('pot',0,.34,.8,.48)],None,'iron',start=pi/2,wraps=[])
    for i,point in enumerate(mouth):
        F([mouth[i-1],point,(0,0,.313)],'soil',[(0,0),(1,.0),(.5,1)])
    bark=cut('pot',.08,.315,.95,1)
    pipe([(0,0,.312),(.015,.003,.512),(-.033,.045,.824),(.006,.047,1.176)],[.034,.029,.024,.016],bark,5)
    pipe([(.015,.003,.512),(.13,-.026,.634),(.146,-.044,.885)],[.022,.019,.016],bark,4)
    pipe([(-.024,.036,.762),(-.106,-.065,.853),(-.162,-.126,1.012)],[.017,.014,.011],bark,4)
    # folded dry lanceolate leaves; both sides of each blade are visible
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
            def point(r,v,z):
                return (p[0]+r*cos(a)-v*sin(a),p[1]+r*sin(a)+v*cos(a),p[2]+z)
            # Catenary-like fall, with a fibrous, twisting midrib.
            P=point(.005,0,-.024+.013*t)
            D=point(rad*.95,twist*2.4,h*.81-dip)
            prev=[P,P]
            sections=4 if t<.33 else 2 if t>.72 else 3
            for j in range(1,sections+2):
                s=j/(sections+1)
                bend=math.sin(s*pi*.56)
                v=twist*2.4*s
                rise=h*math.sin(pi*s*.71)-dip*s**2.82
                splay=w*math.sin(pi*s)**.65
                bank=.77*math.sin(t*8+s*2.42)
                q=[point(rad*bend+bank*u*.4,v+u,rise+u*bank) for u in [splay,-splay]]
                if j==sections+1:q=[D,D]
                if j==1:
                    F([P,*q],'leaf',[(0,.48),(1,0),(1,1)])
                elif j==sections+1:
                    F([*prev,D],'leaf',[(0,0),(0,1),(1,.56)])
                else:Q(prev[0],q[0],q[1],prev[1],'leaf' if j%2 else flip('leaf'))
                prev=q
    crown((.006,.047,1.176),10,1.06);crown((.146,-.044,.885),7,.79);crown((-.162,-.126,1.012),6,.73)
def extinguisher():
    # Rolled tank with a cast valve housing and two folded levers.
    p=front(-.102,.102,.109,.036,.6,.022)
    q=front(-.102,.102,.090,.036,.6,.022)
    ring(p,q,'rubber')
    cap(p,'top',1);cap(q,'top',1)
    bottom,neck=turn(0,0,[(0,.083),(.023,.09),(.061,.09),(.412,.09),(.467,.069),(.499,.034)],12,
         ['rubber',cut('redrim',0,.44,1,.96),'red',cut('redrim',0,.19,1,.44),cut('redrim',0,.0,1,.19)],None,dark,start=pi/2,wraps=[2])
    a=rect(-.025,.025,-.022,.022,.513)
    b=rect(-.025,.025,-.022,.022,.56)
    for i in range(12):
        j=(i+1)%12;k=(i//3+3)%4;l=(j//3+3)%4
        F([neck[i],neck[j],a[l],a[k]],'rim',[(0,0),(1,0),(1,1),(0,1)])
    ring(a,b,[None,None,'steel',None])
    # Raised lower lever and top paddle
    p=[a[1],a[2],b[2],b[1]]
    q=[(.116,-.019,.506),(.116,.019,.506),(.116,.019,.522),(.116,-.019,.522)]
    ring(p,q,[dark,'steel','rim','steel']);cap(q,'iron',0)
    c=rect(-.034,.124,-.017,.017,.573)
    for i in [1,2]:c[i]=(c[i][0],c[i][1],.597)
    ring(b,c,['steel','iron','steel','rim'])
    d=[(x,y,z+.013) for x,y,z in c]
    ring(c,d,['rim','iron','rim','iron'])
    cap(d,'rim')
    # Rolled pressure gauge
    p=circ(0,-.046,.537,.027,8,1,pi*1.25)
    r=[a[0],a[1],b[1],b[0]]
    for i in range(8):
        j=(i+1)%8;k=(i//2)%4;l=(j//2)%4
        F([p[i],p[j],r[l],r[k]],'rim',[(0,0),(1,0),(1,1),(0,1)])
    cap(p,'gauge',1)
    # Coupling into the flexible hose
    r=[a[0],a[3],b[3],b[0]]
    mark=len(faces)
    pipe([(-.025,0,.535),(-.078,0,.535),(-.123,0,.513),(-.151,0,.466),(-.153,0,.348),(-.116,0,.199),(-.135,0,.118)],
        [.013,.013,.013,.013,.013,.016,.024],['nickel',dark,dark,dark,dark,'rubber'],5,'void')
    loop=[faces[mark+i][-1][0] for i in range(5)]
    # Match the pentagonal coupling to the four edges of the valve.
    loop.sort(key=lambda p:math.atan2(p[2]-.535,p[1]))
    k=min(range(5),key=lambda j:dist(loop[j],r[0]))
    loop=loop[k:]+loop[:k]
    for i in range(5):
        a,b=round(i*4/5)%4,round((i+1)*4/5)%4
        F([loop[i],loop[(i+1)%5],r[b],r[a]],'nickel',[(0,0),(1,0),(1,1),(0,1)])
library.update({'plant-dead':plant,'extinguisher':extinguisher})
