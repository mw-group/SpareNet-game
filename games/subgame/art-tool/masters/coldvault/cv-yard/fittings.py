X=(1,0,0);Y=(0,1,0);Z=(0,0,1);F=(0,-1,0)
def wheel(s,y,z,r,w=139,n=None):
    # Continuous tyre profile. Each tread tooth belongs to the same casing.
    van=asset=='van-police';K='ty' if van else 'tt';n=sides(32)
    def rr(t,R,x):return (s*(w+x),y+r*R*cos(t),z+r*R*sin(t))
    def loop(dx,R):return [rr(i*tau/n,R,dx) for i in range(n)]
    def disk(f,i=0):proj(f,K,lambda p:(531+(p[1]-y)*69/r,297+(p[2]-z)*69/r))
    def profile(steps,start=None,end=None):
        a=loop(*steps[0][:2])
        if start:face(a,start)
        for dx,R,k in steps[1:]:
            b=loop(dx,R);band(a,b,k,split=True);a=b
        if end:disk(a)
        return a
    left=profile([(-42,.23),(-45,.5,'iron'),(-49,.66,'tar'),(-48,.815,'tar'),(-45,.916,'rubber')],'tar')
    def grip(dx,lo,hi,phase):
        return [rr((i+t+phase)*tau/n,hi if j in [1,2] else lo,dx) for i in range(n) for j,t in enumerate([0,.115,.8,.92])]
    teeth=[grip(dx,l,h,q) for dx,l,h,q in [(-42,.938,.981,0),(-26,.96,1,.26),(-10,.938,.984,0)]]
    def join(a,b,k):
        for i in range(n):
            j=(i+1)%n
            for l in range(4):face([a[i if l<2 else j],b[4*i+l],b[(4*i+l+1)%(4*n)]],k)
            face([a[i],a[j],b[4*i+2]],k)
    join(left,teeth[0],'rubber')
    for j,(a,b) in enumerate(zip(teeth,teeth[1:])):
        def tread(f,i):
            k=i%4;t=i//4
            if k==1:
                u=j*.5;v=t%6/6
                face(f,'tread',[uv('tread',m,q) for m,q in [(u,v),(u,v+1/6),(u+.5,v+1/6),(u+.5,v)]])
            else:face(f,'tar' if k==3 else 'rubber')
        band(a,b,tread)
    join(loop(-6,.924),teeth[-1],'rubber')
    profile([(-6,.924),(-2,.852,disk),(0,.744,disk),(-1,.632,disk),(-4,.577,disk),(-2,.553,disk),(-2,.51,disk),(-8,.475,disk),(-10,.402,disk),(-5,.353,disk),(-4,.263,disk),(-2,.209,disk),(1,.186,disk),(2,.14,disk)],end=True)
    for i in range(8 if van else 6):
        t=tau*i/(8 if van else 6)+(.39 if van else 0)
        bolt(rr(t,.317 if van else .248,-5.1),(s,0,0),2.8,'bolt')
def beacon(s):
    turn((63*s,700,48),(0,0,-1),[(0,17),(6,17),(8,16),(12,16),(14,14),(15,13),(31,12),(34,11),(35,8)],
        ['gasket','trim','iron','trim','rubber','blue','blue','blue'],22,end='blue')
def shackle(x,y,z,s):
    for d in [-1,1]:
        extrude((x+8*d,y,z),X,Z,(0,10*s,0),3.8,10,2,'iron',caps=False)
    rod((x-14,y+6*s,z),(x+14,y+6*s,z),2.7,'galv')
    pathpipe([(x+8*cos(t),y+s*(10+9*sin(t)),z+15*sin(t)) for t in np.linspace(0,pi,13)],2.55,'iron',8)
def lens(o,d,r,k='lamp',edge='chrome'):
    turn(o,d,[(0,r*.85),(3,r),(6,r),(7.8,r*.93),(7.9,r*.8),(6,r*.71),(7,r*.53),(7.6,r*.32)],
         ['gasket','iron',edge,edge,'gasket',k,k],22,end=k)
def bar(p,q,r,k='chrome',n=8):
    rod(p,q,r,k,n,(False,False))
def catch(s,x,y,z,L,depth=6):
    pathpipe([(s*(x+i),y+j*L,z) for i,j in [(-3,-.48),(depth,-.48),(depth+2,-.36),(depth+2,.39),(depth,.5),(-3,.5)]],1.9,'chrome',8)
    bolt((s*x,y+L*.45,z),(s,0,0),4.4)
def vane(p,w,l,n,off,dir=1):
    for i in range(n):
        x,y,z=p;z+=i*off
        extrude((x,y,z),X,Z,(0,-l,0),w,1.68,1.15,'iron','tar',False)
def van_hardware(s):
    O=(s,0,0)
    # Shoulder glazing guard and two protected radiator intake banks
    for j in range(3):
        extrude((s*124,527,167+j*6),Y,Z,(s*7,0,0),35,1.8,1.4,'iron','gasket',False)
    for y in [627,720,762,929,1102]:
        bolt((s*126.7,y,243),O,4.0)
    # split screen armoured reveal, the wiper blade and its sprung arm
    flange((45*s,611,94),X,(0,-.725,1),43,16,4,(0,-1,-.63),6,'navy','iron',n=3)
    bar((s*62,575,130),(s*25,591,112),1.4,'iron')
    bar((s*10,591,111),(s*54,591,111),1.4,'gasket')
    bolt((s*62,578,131),(0,-1,-.67),4.1)
    lens((s*94,428.25,209),F,17.3);lens((s*94,428.5,242),F,7.6,'amber','iron')
    lens((s*107,1138,240),Y,10,'red','iron')
    shackle(53*s,403,268,-1);shackle(53*s,1156,268,1)
    catch(s,127,713,157,21)
    # slit window escutcheons and externally serviced hinges
    for y,z,w,h in [(680,103,38.5,21),(932,84,36,12.5),(1065,84,33.2,12.5)]:
        flange((s*(111+(z-50)*.109),y,z),Y,(s*.11,0,1),w,h,3.8,O,5,'navy','iron',n=2)
        for hz in (-h+2.6,h-2.6):
            for hy in [-w+4,w-4]:
                bolt((s*(116.15+(z+hz-50)*.109),y+hy,z+hz),O,2.24)
    for h in [132,216]:
        x=121 if h<180 else 128
        extrude((s*x,624,h),Y,Z,(s*5,0,0),13,4.8,2,'iron',caps=False)
        turn((s*(x+5),614,h-8),Z,[(0,3),(4,3),(5,2.4),(11,2.4),(12,3),(16,3)],['iron','trim','iron','trim','iron'],8,'iron','iron')
    for h in [77,218]:
        y=1134 if h<100 else 1140
        extrude((s*82,y,h),X,Z,(0,6,0),13,4.3,2,'iron',caps=False)
        rod((s*91,y+5,h-7),(s*91,y+5,h+7),3,'iron')
    extrude((s*146,613,116),X,Z,(0,3,0),6.4,14.4,2,'galv','tar',False)
    # Boarding step and stamped drip channels
    extrude((s*121,666,277),Y,Z,(s*16,0,0),41,4,2.6,'iron','trim',False)
    for xx in (26,63):
        extrude((s*xx,905,40),Y,X,(0,0,-5),170,4,3,'navy','navy',False)
def van_face():
    flange((0,427,211),X,Z,72,42,5,F,6,'iron','trim',n=3)
    vane((0,431,178),66,8,9,8.25)
    for s in [-1,1]:
        for x in range(4):bolt((s*(9+16*x),421,172),F,1.56)
def truck_hardware(s):
    catch(s,96,716,491,20)
    extrude((s*100,691,622),Y,Z,(s*23,0,0),49,5,3,'iron','trim',False)
    # Genuine split screen and folding mirror
    bar((s*34,581,456),(s*55,596,441),1.35,'iron')
    bar((s*20,597,441),(s*66,597,441),1.32,'gasket')
    flange((s*92,685,439),Y,(s*.026,0,1),41,26,8,(s,0,0),7,'tr','iron',n=4)
    for i in range(3):
        extrude((s*61,552,492+6*i),Y,Z,(s*12,0,0),42,1.8,1.35,'tr','iron',False)
    for y in (778,932,1080,1157):
        extrude((s*141,y,518),Y,Z,(s*4,0,0),4.6,39,1.6,'iron','patina',False)
        for v in [487,522,550]:bolt((s*145,y,v),(s,0,0),2.3)
    for x in [0,116]:
        if x or s>0:
            extrude((s*x,1176,518),X,Z,(0,5,0),5.4,39,1.6,'iron','patina',False)
            for v in [487,522,550]:bolt((s*x,1181,v),Y,2.3)
    lens((s*100,1154,586),Y,10,'red')
    turn((s*111,789,594),Y,[(0,14),(3,19),(6,21),(14,21),(15,23),(20,23),(21,21),(67,21),(68,23),(73,23),(74,21),(80,21),(84,19),(86,14)],
         ['patina','iron','patina','trim','iron','trim','patina','trim','iron','trim','patina','iron','patina'],16,'patina','patina')
def fairlead():
    # recoil winch with grooved drum, supports, cable and cast hook
    turn((-49,407,586),X,[(0,12),(3,18),(6,20),(8,24),(13,24),(15,17),(83,17),(85,24),(90,24),(92,20),(95,18),(98,12)],
         ['patina','iron','trim','iron','trim',lambda f,j:face(f,'cable',[uv('cable',float((i//2)),(j+i%2)/sides(24)) for i in [0,1,3,2]]),'trim','iron','trim','iron','patina'],24,'bolt','bolt')
    for s in [-1,1]:
        extrude((s*46,404,603),Y,Z,(s*8,0,0),12,25,7,'iron','patina')
        bolt((s*53,405,586),(s,0,0),7)
    pathpipe([(5,389,582),(5,386,594),(5,384,617),(5,384,636)],2.75,'galv',8)
    turn((5,384,628),Z,[(0,4),(6,4),(8,6),(11,5)],'iron',12,end='trim')
    pathpipe([(5,384,636),(3,384,641),(-3,384,650),(-4,384,655),(0,384,660),(7,384,662),(13,384,658),(15,384,651),(12,384,646)],
        [3,3,4,4.4,4.4,4.3,3.3,2.1,1.3],'iron',9,True)
    for x in range(-36,37,6):
        extrude((x,436,539),X,Z,(0,-9,0),1.41,43-abs(x)*.11,1.12,'iron','gasket',False)
    bar((0,584,454),(0,615,406),1.9,'galv')
def tarp():
    # Cut to follow the uneven shoulders of the load. Webbing paths press
    # into the canvas. Tangent lines from each strap drive the pleats.
    straps=[810,885,973]
    def coord(y,t):
        k=t*2-1;u=abs(k);s=1 if k>=0 else -1
        f=(y-773)/207
        top=402+13*f-7*cos((f-.26)*pi)+26*(max(0,f-.8)*5)**1.6+24*max(0,1-f*8)**2
        x=np.interp(u,[0,.28,.58,.71,.78,.85,.95,1],[0,49,100,113,119,123,124,124])
        v=np.interp(u,[0,.28,.58,.71,.78,.85,.95,1],[0,.025,.054,.111,.21,.48,.834,1])
        fold=sin(.178*y+k*7+3*v)+.46*cos(y*.309+12*k)+.34*sin(y*.465+k*24)
        scallop=2.6*cos(.089*y+.07*x)+1.44*fold+2.1*sin(k*28-7*f)
        pull=sum(exp(-((y-q)/5)**2) for q in straps)
        height=top+(519-top)*v+(scallop+4*pull)*(1-clip01((u-.66)*4))
        X=x+(scallop-4*pull+2*sin(y*.186+height*.21))*clip01((u-.52)*4)
        return (s*X,y,height)
    n=36 if HIGH else 20
    ys=sorted({y for y in np.linspace(773,980,65 if HIGH else 29).tolist() if min(abs(y-810),abs(y-885))>1.4}|{810,885})
    sec=[[coord(y,i/n) for i in range(n+1)] for y in ys]
    def canvas(f,i):
        a=lambda j: .5+(j/n-.5)*.985
        face(f,'cloth',[uv('cloth',a(ix),(p[1]-773)/207) for ix,p in zip([i,i+1,i+1,i],f)])
    for a,b in zip(sec,sec[1:]):band(a,b,canvas,False)
    for q in [sec[0],sec[-1]]:
        proj(q,'burlap',lambda p:(.5+p[0]/263,(p[2]-390)/136))
    for y in straps:
        yy=min(y,980)
        points=[coord(yy,i/n) for i in range(1,n)]
        points=[(-146,y,556),(-146,y,481),(-131,y,472)]+[tuple(Vector(p)+Vector(((1 if p[0]>0 else -1)*clip01((abs(p[0])-80)/33)*3,0,-3))) for p in points if p[2]<470]+[(131,y,472),(146,y,481),(146,y,556)]
        L=[]
        for i,p in enumerate(map(Vector,points)):
            u=(Vector(points[min(len(points)-1,i+1)])-Vector(points[max(0,i-1)])).normalized()
            v=u.cross(Vector(Y)).normalized();L.append([p+Vector(Y)*a+v*b for a,b in [(-4,-1.35),(4,-1.35),(4,1.35),(-4,1.35)]])
        # On the broad outside of the straps measure distance along the
        # strap itself. Restart the tape repeat at the preceding fold.
        v0=.062*straps.index(y)
        for j,(a,b) in enumerate(zip(L,L[1:])):
            pitch=(b[0]-a[0]).length/164
            if v0+pitch>.997:v0=.003
            v1=v0+pitch
            def paint(f,i):
                if i==0:face(f,'stitch',rect('stitch',0,v0,1,v1))
                else:face(f,'leather')
            band(a,b,paint)
            v0=v1
        for s in [-1,1]:
            flange((147*s,y,497),Y,Z,7,9,3,(s,0,0),3,'galv','iron',n=1)
            bolt((147*s,y,550),(s,0,0),2.6)
def clip01(x):return min(1,max(0,x))
def wreck_detail(s):
    # Wheel bearing, five studs, spring and a bent lower suspension link
    for y in (508,977):
        turn((81*s,y,931),(s,0,0),[(0,16),(9,23),(14,24),(15,27),(21,27),(23,26),(24,20),(25,13),(30,11),(35,8)],
            ['patina','patina','iron','patina','trim','patina','iron','patina','iron'],22,end='bolt')
        for i in range(5):
            t=i*tau/5
            bolt((s*105,y+16*sin(t),931+16*cos(t)),(s,0,0),2.8)
        pathpipe([(s*78,y-44,907),(s*89,y-37,921),(s*92,y-30,934),(s*92,y,945),(s*79,y+45,921)],5,'patina',9,True)
        rod((s*86,y,885),(s*89,y,924),7.1,'patina',12)
    # Torn window seals and chrome surrounds follow the opening
    for y in (752,917):
        catch(s,141,y,854,26)
    for idx,(y1,y2,z1,z2) in enumerate([(642,711,826,767),(711,886,767,767),(886,942,767,826),(643,938,828,828)]):
        lift=1.84 if idx==0 else 0
        rod((s*((132 if z1>820 else 115)+lift),y1,z1),(s*((132 if z2>820 else 115)+lift),y2,z2),2.1,'chrome',9)
    flange((s*97,1149,887),X,Z,39,15,6,Y,10,'chrome','iron',n=4)
    for y,sg in [(374,-1),(1168,1)]:
        extrude((s*69,y-sg*4,931 if sg<0 else 925),X,Z,(0,sg*10,0),7,24,5,'chrome','iron')
        extrude((s*69,y+sg*3,929 if sg<0 else 924),X,Z,(0,sg*7,0),4,16,3,'gasket','rubber',False)
    # hinge and arm rest on the inner door card
    extrude((110*s,725,868),Y,Z,(-6*s,0,0),37,4.5,2.7,'leather','patina')
    rod((s*134,620,841),(s*142,615,871),2.8,'patina')
def cabin():
    extrude((0,640,847),X,Z,(0,27,0),108,14,9,'rubber','gasket')
    bar((57,648,860),(57,691,830),5,'iron')
    rim=[(57+34*cos(t),693+14*sin(t),824+29*sin(t)) for t in np.linspace(0,tau,41)]
    rs=[]
    for t,p in zip(np.linspace(0,tau,41),rim):
        v=Vector((0,29,-14)).normalized();u=Vector((34*cos(t),14*sin(t),29*sin(t))).normalized()
        rs.append([Vector(p)+3.1*(u*cos(j*tau/sides(10))+v*sin(j*tau/sides(10))) for j in range(sides(10))])
    for a,b in zip(rs,rs[1:]):band(a,b,'leather',split=True)
    for i in (0,10,20):bar((57,693,824),interp((57,693,824),rim[i],.955),2.4,'iron')
    turn((57,685,827),(0,1,-.45),[(0,9),(8,10),(12,8)],'rubber',18,end='bolt')
    pathpipe([(0,712,914),(0,712,888),(0,725,862)],2.7,'iron')
    turn((0,725,864),(0,0,-1),[(0,4),(4,6),(9,5),(11,3)],'leather',12,end='tar')
    # Rear bench waterfall upholstery
    levels([ring(0,y,v,w,d,9) for y,v,w,d in [(889,816,98,13),(888,827,101,15),(879,858,101,19),(855,894,101,41),(856,916,98,38)]],['leather','rubber','leather','gasket'],'leather',None)
    for y in [619,996]:
        for i in range(-4,5):
            if (i+y)%4==0:continue
            x=i*21;V=818;Y0=624 if y<800 else 1000
            p=[(x-10,Y0,V+8),(x+10,Y0,V+8),(x+8,Y0+(3 if y<800 else -3),V-2),(x-4,Y0+(6 if y<800 else -6),V-5-3*sin(i*22))]
            b=[(x,q+3,z+1) for x,q,z in p]
            levels([p,b],['iron'],'galv','patina')
    for x in range(-55,56,11):extrude((x,399,886),X,Z,(0,-11,0),1.4,17,1,'patina','iron',False)
    for i in range(8):
        extrude((0,389,869+5*i),X,Z,(0,-7,0),58.6,1.23,1,'galv','patina',False)
def nose(B,D):
    # The socket is a hole in the nose panel with a drawn metal back.
    def line(t,s):return interp(D[t],B[t],s)
    def pos(u,v):return Vector(interp(line(2,u),line(1,u),v))
    def screen(f,i=0):proj(f,'cf',lambda p:(185-abs(p[0])*1.11,859+1.16*(p[2]-864)))
    def inset(u,v,depth):return pos(u,v)+Vector((0,depth,0))
    right=.45
    a=[pos(0,0),pos(right,0),pos(right,1),pos(0,1)]
    b=[inset(0,.08,5),inset(right-.028,.08,5),inset(right-.028,.92,5),inset(0,.92,5)]
    band(a,b,'patina',False)
    face(b,'vent')
    for l,r in [(right,.725),(.725,1)]:
        def arc(t,rad,offset,perim=False):
            X=cos(t);Y=sin(t)
            if perim:rad=1/max(abs(X),abs(Y))
            return inset((l+r)/2+X*(r-l)*.5*rad,.5+Y*.5*rad,offset)
        rings=[]
        for rad,d in [(1,0),(.981,-2),(.938,-4.7),(.855,-5.4),(.814,-4),(.786,0),(.705,8),(.56,13),(.34,16)]:
            n=sides(32)
            rings.append([arc(tau*(i/n+1/8),rad,d,rad==1) for i in range(n)])
        for a,b,k in zip(rings,rings[1:],[screen,'patina','chrome','galv','iron','patina','tar','gasket']):
            band(a,b,k,split=True)
        face(rings[-1],'tar')
def seats(s):
    loops=[]
    # stitched edge roll, sunken foam channels and a forward knee bolster
    rows=[(775,808,33,7),(773,811,38,10),(772,818,40,11),(770,826,41,12),(764,843,42,12),(755,864,43,13),(752,875,44,14),(727,882,45,41),(717,889,45,45),(717,898,46,46),(717,913,44,44),(717,916,42,41)]
    for i,(y,v,w,h) in enumerate(rows):
        loop=[]
        for j in range(sides(40)):
            t=tau*j/sides(40)
            a,b=cos(t),sin(t)
            x=copysign(abs(a)**.42,a);d=copysign(abs(b)**.42,b)
            channel=(max(0,1-abs(x)*1.25)*2.6-.96*cos(x*17)) if b<0 else 0
            loop.append((s*57+(w-2)*x,y+d*h+channel,v-.9*cos(x*10) if 6<i<9 else v))
        loops.append(loop)
    for i,(a,b) in enumerate(zip(loops,loops[1:])):band(a,b,'rubber' if i in [2,6,9] else 'leather',split=True)
    face(loops[0],'leather')
    for t in [-1,1]:rod((s*57+12*t,775,810),(s*57+12*t,775,796),1.8,'galv',8,(False,False))
    extrude((s*57,782,796),X,Z,(0,-15,0),26,10,6,'leather','rubber')
