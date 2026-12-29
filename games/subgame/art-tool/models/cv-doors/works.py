from forge import *
def vault():
    f=Part('frame');d=Part('leaf',(1.404,-.19,0))
    c=1.6*Z
    turn(f,c,X,Z,[(1.353,-.119),(1.57,-.119),(1.6,-.094),(1.6,.229),(1.575,.25),(1.353,.25)],
         [dict(key='beam',rep=12,shift=2),chrome,dict(key='iron',rep=16),brite,'beam',shade],48,rep=8,close=True)
    # nested forged drum. All profiles from lock escutcheon to rear cover share welded rings.
    profile=[(.197,-.25),(.228,-.226),(.228,-.141),(.341,-.041),(1.09,-.041),(1.128,-.132),(1.34,-.132),(1.321,.185),(1.158,.185),(1.12,.088),(.342,.088),(.326,.205),(.191,.205)]
    turn(d,c,X,Z,profile,[chrome,'iron','rim',dict(key='well',rep=8,shift=3),shade,'rim',dict(key='steel',rep=12),'beam',shade,dict(key='well',rep=8,start=1,end=0,shift=3),'steel','rim'],48,('dial','cap'),rep=8)
    for i in range(12):
        ang=i*pi/6
        C=c+1.474*(X*cos(ang)+Z*sin(ang))
        turn(f,C,X,Z,[(.085,-.119),(.077,-.16),(.061,-.178)],[shade,chrome],6,(None,'cap'),offset=ang,rep=2)
    for i in range(8):
        a=i*pi/4;A=X*cos(a)+Z*sin(a);B=Z*cos(a)-X*sin(a)
        loops=[section(c+A*r-Y*(.041+h/2),B,Y,w,h) for r,w,h in [(.341,.165,.064),(.522,.099,.051),(.92,.112,.059),(1.079,.164,.073)]]
        extrude(d,loops,[[('beam',.065,.02,.316,.997),shade,None,shade],['beam',shade,None,shade],[gold,shade,None,shade]],shade,shade)
        # piston rods and bearing blocks
        tube(d,c+A*.342+Y*.147,c+A*.895+Y*.147,.052,'steel',6,B)
        beam(d,c+A*.895+Y*.156,c+A*1.107+Y*.156,.198,.136,[('beam',.0,0,.385,1),chrome,None,chrome],B,(dark,shade),bevel=0)
    rim(d,c-Y*.202,.515,.039,'steel',30)
    for i in range(6):
        a=tau*i/6+pi/2
        A=X*cos(a)+Z*sin(a);B=Z*cos(a)-X*sin(a)
        tube(d,c+A*.228-Y*.202,c+A*.470-Y*.202,.033,'steel',6,B)
    for s in (-1,1):
        P=c+X*1.404-Y*.19+Z*.45*s
        tube(d,P-.105*Z,P+.105*Z,.059,'steel',8,X)
        for sign in (-1,1):
            p=P+sign*.109*Z;q=P+sign*.185*Z
            tube(f,p,q,.058,'iron',8,X,(dark,'cap'))
            beam(f,p+.038*sign*Z+Y*.058,p+.038*sign*Z+Y*.071,.058,.063,'steel',X)
        a=P-X*.491;b=P-X*.059
        extrude(d,[section(a,Y,Z,.093,.24,.017),section(b,Y,Z,.093,.18,.017)],
          [[shade,chrome,'beam',brite,shade,chrome,('beam',.015,0,.415,1),brite]],dark,shade)
        beam(d,(1.162,-.1435,P.z),(1.162,-.132,P.z),.093,.151,'iron')
    save('vault-door',f,d)

def rectloop(cx,y,cz,w,h,num=1):
    corners=section((cx,y,cz),X,Z,w,h)
    return [a.lerp(b,j/num) for a,b in zip(corners,corners[1:]+corners[:1]) for j in range(num)]
def push(m,x,z,y,sign,width,depth,r,k):
    # single continuously bent pull
    pts=[V((x+dx*width/2,y+sign*dy*depth,z)) for dx,dy in [(-1,0),(-.86,1),(.86,1),(1,0)]]
    path(m,pts,r*1.49,k,Z,4,offset=pi/4,terminal=(1,y))
def path(m,pts,r,k,axis,n=6,caps=(None,None),offset=0,terminal=None,stair=False):
    pts=list(map(V,pts))
    dirs=[(b-a).normalized() for a,b in zip(pts,pts[1:])]
    rings=[]
    for p,a,b in zip(pts,[dirs[0]]+dirs,dirs+[dirs[-1]]):
        A=(a+b).normalized().cross(axis)
        rings.append(circle(p,axis,A/max(.2,a.dot((a+b).normalized())),r,n,offset))
    if terminal:
        index,value=terminal
        for ring in [rings[0],rings[-1]]:
            for p in ring:p[index]=value
    if stair:
        for p in rings[0]:p.z=pts[0].z+.6*(p.y-pts[0].y)
    for a,b in zip(rings,rings[1:]):connect(m,a,b,k,rep=2 if n%2==0 else 1)
    lid(m,rings[0],caps[0],offset);lid(m,rings[-1],caps[1],offset)
def door(m,cx,width,side,port):
    x0=cx-width/2;x1=cx+width/2
    depth=.031 if port else .022
    lip=.052 if port else .03
    zc=1.73
    h=1.24;top=2.4;bt=top-h
    count=4
    n=count*4
    def outline(y,size):
        if port:return circle((cx,y,zc),X,Z,size,n,-3*pi/4)
        # rectangular vision panel with clipped and radiused corners
        w=.333+size-.282;h=.385+size-.282;r=.057+(.282-size)*-.34
        return [V((cx+dx,y,zc+dz)) for dx,dz in [(-w+r,-h),(-w*.58,-h),(0,-h),(w*.58,-h),(w-r,-h),(w,-h+r),(w,0),(w,h-r),
                (w-r,h),(w*.58,h),(0,h),(-w*.58,h),(-w+r,h),(-w,h-r),(-w,0),(-w,-h+r)]]
    rim0=outline(0,.226)
    for s in (-1,1):
        y=s*depth
        outer=rectloop(cx,y,(top+bt)/2,width,h,count)
        a=outline(y,.287);b=outline(s*lip,.269);c=outline(s*lip,.235)
        def paintfront(pts):
            m.face(pts,'jade',[(1-abs(p[0]-cx)*2/width,1-abs(p[2]-1.78)/.62) for p in pts])
        for j in range(n):
            i=(j+1)%n
            paintfront([outer[j],outer[i],a[i],a[j]])
        band(m,a,b,shade,4);band(m,b,c,'rim' if port else 'sash',4);band(m,c,rim0,'iron',4)
        # Lower pressings with a stainless push bar and recessed latch well
        xs=[x0+width*j/count for j in range(count+1)]
        for j,(l,r) in enumerate(zip(xs,xs[1:])):
            def quad(t,b):return [V((l,y,t)),V((r,y,t)),V((r,y,b)),V((l,y,b))]
            A=1-abs(l-cx)*2/width;B=1-abs(r-cx)*2/width
            m.quad(quad(.96,.379),'jade',A,1,B,0)
            m.quad(quad(.379,0),'kick',A,0,B,1)
            pp=quad(1.16,.96)
            if j==(0 if side<0 else count-1) and not port:
                C=(l+r)*.5
                q=rectloop(C,y,1.06,.255,.139)[::-1]
                z=rectloop(C,y*.38,1.06,.22,.108)[::-1]
                band(m,pp,q,'beam');band(m,q,z,shade)
                m.face(z,'iron')
                beam(m,(C-.11,y*.78,1.064),(C+.11,y*.78,1.064),.012,.026,chrome,Y)
            else:
                m.quad(pp,'sash' if port else 'beam',j/count,0,(j+1)/count,1)
        if port:push(m,cx+side*.269,1.06,y,s,.306,.067,.016,'steel')
    # Bridge both skins around their entire perimeter.
    outer=rectloop(cx,depth,(top+bt)/2,width,h,count)
    edge=outer[count:]+[outer[0]]
    edge+=[V((x0,depth,z)) for z in (.96,.379,0)]
    edge+=[V((x0+width*j/count,depth,0)) for j in range(1,count+1)]
    edge+=[V((x1,depth,z)) for z in (.379,.96)]
    band(m,edge,[p-Y*depth*2 for p in edge],'iron',len(edge))
    # Wire repeats through the opening independently of the perimeter extrusion
    # Sutherland-Hodgman clipping keeps the wire pitch constant at the frame.
    def clip(poly,z,d):
        pts=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            if (a.z-z)*d>0:pts.append(a)
            if ((a.z-z)*d>0)!=((b.z-z)*d>0):pts.append(a.lerp(b,(z-a.z)/(b.z-a.z)))
        return pts
    for j in range(-2,2):
        h=.228
        z=zc+j*h
        pts=clip(clip(rim0,z,1),z+h,-1)
        if pts:m.face(pts,'wire',[(.5+(p.x-cx)/.687,(p.z-z)/h) for p in pts])
def doors():
    m=Part('leaf',(-.7,0,0))
    door(m,0,1.4,1,False);save('door-steel',m)
    a,b=Part('leaf.L',(-1,0,0)),Part('leaf.R',(1,0,0))
    door(a,-.502,.996,1,True);door(b,.502,.996,-1,True)
    save('door-double',a,b)
def window():
    f=Part('frame');g=Part('glass')
    loops=[rectloop(0,y,.6,w,h) for w,h,y in [(1.6,1.2,0),(1.6,1.2,-.049),(1.576,1.176,-.062),(1.454,1.054,-.062),(1.43,1.03,-.037),(1.39,.99,-.037),(1.37,.97,0)]]
    for sign in (-1,1):
        ll=[[V((p.x,p.y*sign,p.z)) for p in a] for a in loops]
        for a,b,k in zip(ll,ll[1:],['beam',olive,('jade',.03,.0,.99,.16),shade,'steel',shade]):
            band(f,a,b,k,4)
    for x in [-.685,.022]:
        plate(g,x,x+.663,.115,1.085,0,'wire',1,4)
    beam(f,(0,0,.115),(0,0,1.085),.044,.064,['sash',shade,'sash',shade],bevel=0)
    save('window',f,g)
def shutter():
    m=Part('shutter')
    for s in (-1,1):
        c=X*(1.733*s)
        # formed guide section with a deep central channel
        pr=[(-.04,-.108),(.067,-.108),(.067,.108),(-.04,.108),(-.067,.079),(-.067,.047),(-.021,.047),(-.021,-.047),(-.067,-.047),(-.067,-.079)]
        loops=[[c+X*(s*x)+Y*y+Z*z for x,y in pr] for z in (0,.99,1.96,2.71)]
        for a,b in zip(loops,loops[1:]):connect(m,a,b,['beam','beam','beam',chrome,shade,shade,'beam',shade,shade,chrome])
        lid(m,loops[0],dark)
    hood=[(-.149,2.71),(-.178,2.753),(-.178,2.913),(-.115,3),(.115,3),(.178,2.913),(.178,2.753),(.149,2.71)]
    loops=[[V((x,y,z)) for y,z in hood] for x in np.linspace(-1.8,1.8,7)]
    extrude(m,loops,[[shade,'beam','sash','beam','sash','beam',shade,'beam']]*6,'jade','jade')
    # Roll formed steel curtain. Profile includes a safety shoe.
    profile=[(1.5,.049),(1.528,.082),(1.686,.082),(1.718,.037)]
    for i in range(6):profile.append((1.718+(2.71-1.718)*(i+1)/6,.029 if i%2==0 else .037))
    for s in (-1,1):
        for i,((z,y),(zz,yy)) in enumerate(zip(profile,profile[1:])):
            k=['steel','warning','iron'][i] if i<3 else 'slat'
            a=[V((x if i<4 else x*1.02164,s*y,z)) for x in (-1.663,-.5543,.5543,1.663)]
            b=[V((x if i<3 else x*1.02164,s*yy,zz)) for x in (-1.663,-.5543,.5543,1.663)]
            for j in range(3):m.face([b[j],b[j+1],a[j+1],a[j]],k)
            for j in (0,3):
                
                m.face([a[j],b[j],V((b[j].x,0,zz)),V((a[j].x,0,z))],shade)
    beam_bottom=[V((x,-.049,1.5)) for x in (-1.663,-.5543,.5543,1.663)]
    for a,b in zip(beam_bottom,beam_bottom[1:]):m.face([a,b,b+Y*.098,a+Y*.098],'beam')
    save('shutter',m)
def safe():
    f=Part('cage');d=Part('leaf',(.582,-.455,0))
    # One continuous folded safe casing from exterior through rebate and interior.
    def casing(m,profile,keys):
        loops=[rectloop(0,y,.983,w,h,2) for y,w,h in profile]
        def fill(loop,k):
            for i in range(4):
                c=V((0,loop[0].y,.983))
                a,b,e=loop[i*2],loop[i*2+1],loop[(i*2+2)%8]
                ps=[a,b,c,loop[(i*2-1)%8]]
                m.face(ps,k,[(1-abs(v.x/a.x),1-abs((v.z-.983)/(a.z-.983))) for v in ps])
        for a,b,key in zip(loops,loops[1:],keys):
            if key=='panels':
                for j in range(8):
                    l=(j+1)%8
                    mid=[a[p].lerp(b[p],.5) for p in (j,l)]
                    for ps in ([a[j],a[l],mid[1],mid[0]],[b[j],b[l],mid[1],mid[0]]):
                        m.face(ps,'jade',[(0,j%2),(0,1-j%2),(1,1-j%2),(1,j%2)])
            else:band(m,a,b,key,8 if key=='beam' else 4)
        fill(loops[0],'jade');fill(loops[-1],'jade')
    casing(f,[(.466,1.237,1.89),(.439,1.30,1.966),(-.341,1.30,1.966),(-.38,1.236,1.90),(-.38,1.112,1.762),(-.349,1.09,1.74),(.325,1.09,1.74)],
           ['sash','panels','sash','beam','steel','panels'])
    casing(d,[(-.424,1.013,1.655),(-.424,1.041,1.683),(-.4,1.075,1.714),(-.291,1.056,1.714),(-.271,1.04,1.68)],[gold,'rim','beam','sash'])
    for z in (.397,1.57):
        p=V((.582,-.455,z))
        tube(d,p-Z*.097,p+Z*.097,.048,'steel',8,X,('cap','cap'))
        for s in (-1,1):
            tube(f,p+Z*.1*s,p+Z*.157*s,.045,'iron',8,X,(dark,'cap'))
            a=p+Z*.129*s+X*.004
            beam(f,a+Y*.045,a+Y*.075,.048,.052,chrome,X)
        beam(d,p-X*.048,p-X*.21,.062,.168,[shade,None,shade,('beam',0,0,.39,1)],Y,(None,chrome))
    C=Z*1.041
    w=turn(d,C,X,Z,[(.35,-.424),(.34,-.449),(.31,-.463),(.139,-.463),(.105,-.499),(.105,-.573)],
         [shade,'steel',None,chrome,'iron'],24,(None,'dial'),rep=4)
    for j in range(24):
        ps=[w[2][j-1],w[2][j],w[3][j],w[3][j-1]]
        d.face(ps,'cap',[(.5+v.x/.625,.5-(v.z-1.041)/.625) for v in ps])
    rim(d,C-Y*.531,.242,.021,'steel',20)
    for i in range(4):
        a=tau*i/4+.64
        tube(d,C-Y*.531+(X*cos(a)+Z*sin(a))*.105,C-Y*.531+(X*cos(a)+Z*sin(a))*.217,.016,'steel',6,Y)
    turn(d,(-.414,0,1.041),X,Z,[(.064,-.424),(.061,-.472),(.044,-.489)],[chrome,gold],12,(None,'cap'),rep=2)
    # Throw handle, hanging downward when locked
    path(d,[(-.414,-.489,1.041),(-.414,-.526,1.041),(-.414,-.526,.84),(-.414,-.489,.83)],.017,'steel',X,6,(None,'cap'))
    # Cage: bolted stanchions around an open access bay, bars at sides and rear.
    for s in (-1,1):
        x=s*.742
        for y in [-.542,.542]:
            beam(f,(x,y,0),(x,y,1.99),.116,.116,['beam']*4,X,('iron',None),cuts=2)
        for z in [.071,1.872]:
            beam(f,(x,-.484,z),(x,.484,z),.09,.142,['beam']*4)
        for y in np.linspace(-.417,.417,7):
            tube(f,(x,y,.142),(x,y,1.801),.018,'steel',6)
    for z in [.071,1.872]:
        beam(f,(-.684,.54,z),(.684,.54,z),.09,.142,['beam']*4,Y,cuts=2)
    for x in np.linspace(-.61,.61,10):
        tube(f,(x,.54,.142),(x,.54,1.801),.019,'iron',6)
    # forged lintel and side headers mitred together
    for y in (-.542,.542):
        beam(f,(-.8,y,2.045),(.8,y,2.045),.116,.11,['beam','beam','beam','warning' if y<0 else 'beam'],Y,('beam','beam'),cuts=2)
    for s in [-1,1]:
        beam(f,(s*.742,-.484,2.045),(s*.742,.484,2.045),.116,.11,['beam']*4)
    save('safe-cage',f,d)
def rail():
    m=Part('rail')
    pts=[(-.947,0,.055),(-.947,0,.936),(-.923,0,.996),(-.863,0,1.021),(.863,0,1.021),(.923,0,.996),(.947,0,.936),(.947,0,.055)]
    path(m,pts,.029,'yellow',Y)
    for x in (-.947,.947):
        beam(m,(x,0,0),(x,0,.023),.106,.143,'iron',X,('iron','beam'))
        tube(m,(x,0,.023),(x,0,.055),.041,'steel',6,X,(None,shade))
    tube(m,(-.921,0,.505),(.921,0,.505),.021,'yellow',6,Y,cuts=2)
    for b,t in [(.023,.485),(.525,.993)]:
        tube(m,(0,0,b),(0,0,t),.024,'yellow')
    beam(m,(0,0,0),(0,0,.023),.106,.143,'iron',X,('iron','beam'))
    save('rail',m)
def ladder():
    m=Part('ladder')
    for s in (-1,1):
        x=.268*s
        # Stiles with folded corners and four stand-off cleats
        beam(m,(x,0,0),(x,0,3),.052,.076,['yellow',shade,'iron','yellow','yellow',shade,'iron','yellow'],X,(dark,chrome),cuts=3,bevel=.011)
        for z in (.214,2.786):
            beam(m,(x,.038,z),(x,.163,z),.042,.086,'iron',X)
            beam(m,(x,.163,z),(x,.184,z),.103,.146,'beam',X,('beam',shade))
    for i in range(10):
        z=.15+.3*i
        tube(m,(-.242,0,z),(.242,0,z),.021,'steel' if i not in (0,9) else 'yellow',4,Y,offset=pi/4)
    save('ladder',m)
def stairs():
    m=Part('stairs')
    count=17;run=5/count;step=3/count
    # Two folded cheeks, the upper seat follows the pitch exactly
    for s in (-1,1):
        x=.762*s
        def top(t):return t*.6+step
        def lower(t):return t*.6-.123
        # trim the sloping beams at floor and landing
        yn=[0,*np.linspace(.205,5-run,7),5]
        cross=[[V((x+dx,y,z)) for dx,z in [(-.038,max(0,lower(y))),(.038,max(0,lower(y))),(.038,min(3,top(y))),(-.038,min(3,top(y)))]] for y in yn]
        extrude(m,cross,[['beam']*4]*8,'iron','iron')
        a=.078;b=4.925
        # Outer tangency to an inclined handrail
        railpts=[(x,a,top(a)),(x,a,top(a)+.854),(x,a+.035,top(a)+.926),(x,a+.124,top(a+.124)+.91),
          (x,b-.192,top(b-.192)+.91),(x,b-.075,3.989),(x,b,3.942),(x,b,3.)]
        # Split the long grab rail along its run to keep the trim at full resolution.
        railpts[4:4]=[tuple(V(railpts[3]).lerp(V(railpts[4]),j/7)) for j in range(1,7)]
        path(m,railpts,.029,'yellow',X,4,offset=pi/4,stair=True)
        for t in (1.69,3.31):
            a=circle((x,t,top(t)),X,Y+.6*Z,.026,4)
            connect(m,a,[p+Z*.885 for p in a],'yellow',rep=2)
        for p,q in zip([.078,1.69,3.31],[1.69,3.31,4.925]):
            a,b=[circle((x,t,top(t)+.427),X,Z,.02,6) for t in (p+(.021 if p==.078 else .026),q-(.021 if q>4 else .026))]
            connect(m,a,b,'yellow',rep=2)
    for i in range(count):
        y=i*run;z=(i+1)*step
        # open grating, roll-formed leading edge and heel
        for j in range(3):
            x=-.724+j*1.448/3;xx=x+1.448/3
            m.face([(x,y+.024,z),(xx,y+.024,z),(xx,y+run-.013,z),(x,y+run-.013,z)],'grid')
        profile=[(y,z-.046),(y,z-.01),(y+.024,z),(y+run-.013,z),(y+run,z),(y+run,z-.043)]
        for j,k in enumerate(['yellow' if i%4==0 else 'iron',chrome,None,chrome,shade]):
            a,b=profile[j];c,d=profile[j+1]
            m.face([(-.724,a,b),(.724,a,b),(.724,c,d),(-.724,c,d)],k)
    save('stairs',m)

def tube_light():
    m=Part('reflector')
    # folded reflector return lips
    pr=[(-.145,.019),(-.153,.032),(-.115,.116),(-.092,.131),(.092,.131),(.115,.116),(.153,.032),(.145,.019),(.096,.088),(-.096,.088)]
    hood=[[V((x,y,z)) for y,z in pr] for x in [-.65,0,.65]]
    extrude(m,hood,[['steel','sash',olive,'beam',olive,'sash','steel',pale,'rim',pale]]*2,'beam','beam')
    # Recessed contact saddles
    for s in [-1,1]:
        beam(m,(s*.571,0,.048),(s*.638,0,.048),.192,.08,(['iron','sash',None,'sash'] if s>0 else [None,'sash','iron','sash']),Y,('milk','beam'))
    for y in (-.056,.056):
        loops=[circle((x,y,.039),Y,Z,.02,8) for x in [-.571,-.537,.537,.571]]
        extrude(m,loops,['steel','neon','steel'])
    save('tube-lamp',m)
def caged():
    m=Part('bulkhead')
    def oval(y,w,h):
        a=circle((0,y,.195),X,Z,w,14,pi/14)
        return [V((p.x,p.y,p.z+(1 if p.z>.195 else -1)*(h-w))) for p in a]
    ll=[oval(*r) for r in [(.081,.108,.174),(.023,.124,.195),(-.018,.123,.195),(-.018,.089,.16),(-.06,.083,.149),(-.093,.061,.125)]]
    for a,b,k in zip(ll,ll[1:],['iron','sash','beam','hot','hot']):
        if k=='hot':
            for j in range(14):
                i=(j+1)%14;ps=[a[j],a[i],b[i],b[j]]
                m.face(ps,k,[(.5+p.x/.18,.5-(p.z-.195)/.32) for p in ps])
        else:band(m,a,b,k,2)
    m.face(ll[0],'jade',[(.5+p.x/.232,.5-(p.z-.195)/.36) for p in ll[0]])
    m.face(ll[-1],'hot',[(.5+p.x/.18,.5-(p.z-.195)/.32) for p in ll[-1]])
    for z in (.124,.266):
        pts=[(-.106,-.018,z),(-.09,-.078,z),(-.065,-.109,z),(.065,-.109,z),(.09,-.078,z),(.106,-.018,z)]
        path(m,pts,.008,'iron',Z,3,terminal=(1,-.018))
    path(m,[(0,-.018,.019),(0,-.125,.063),(0,-.125,.327),(0,-.018,.371)],.008,'iron',X,3,terminal=(1,-.018))
    save('lamp-cage',m)
def siren():
    m=Part('beacon')
    profile=[(.133,0),(.133,.029),(.117,.042),(.117,.103),(.101,.115),(.098,.239),(.092,.267),(.067,.292),(.039,.302)]
    ll=[circle((0,0,z),X,Y,r,14) for r,z in profile]
    for j,(a,b) in enumerate(zip(ll,ll[1:])):
        if j<4:band(m,a,b,['iron',chrome,'beam','steel'][j],2)
        else:band(m,a,b,'red',2,1-(profile[j][1]-.115)/.19,1-(profile[j+1][1]-.115)/.19)
    lid(m,ll[0],shade);lid(m,ll[-1],('red',.44,.0,.56,.045))
    save('siren',m)
def camera():
    m=Part('camera')
    # Local axes of the tilting head
    ang=.235
    F=-Y*cos(ang)-Z*sin(ang);U=Z*cos(ang)-Y*sin(ang)
    O=Z*.298
    def at(y,z=0):return O+F*y+U*z
    loops=[]
    for y,w,h,cut in [(-.246,.174,.158,.022),(-.229,.202,.188,.024),(-.194,.202,.188,.024),(.2,.202,.188,.024),(.204,.169,.157,.019),(.191,.164,.142,.017)]:
        a=section(at(y),X,U,w,h,cut)
        if y in (.2,.204):
            for i,p in enumerate(a):
                a[i]+=F*(.013+.086*max(0,(p-O).dot(U)/.094))
        loops.append(a)
    body=[shade,shade,('kick',.17,.02,.91,.96),pale,'rim',pale,('kick',.19,.1,.85,.83),shade]
    extrude(m,loops,[['iron',chrome,chrome,chrome,pale,chrome,chrome,shade],['iron']*8,body,['iron',shade,pale,pale,chrome,pale,pale,shade],shade],None,'iron')
    m.face(loops[0],'kick',[(.83+p.x/.59,.56-(p-at(-.246)).dot(U)/.21) for p in loops[0]])
    turn(m,O,X,U,[(.07,-.191),(.068,-.21),(.062,-.235),(.052,-.244)],[shade,'steel','iron'],12,(None,'eye'),rep=3)
    # Knuckle, tension bolt, cranked support arm and wall plate
    p=at(-.035,-.14)
    tube(m,p-X*.055,p+X*.055,.046,'iron',8,Z,('cap','cap'))
    beam(m,p-Z*.046,p-Z*.073,.059,.062,'iron',X)
    arm=[section(q,X,B,w,h) for q,B,w,h in [
        (p-Z*.073,Y,.059,.062),(p-Z*.122+Y*.012,Y+Z,.06,.057),(p-Z*.122+Y*.08,Z,.06,.056),(p-Z*.122+Y*.302,Z,.065,.061)]]
    extrude(m,arm,[['iron','steel','iron','steel'],shade,['iron','beam','steel','beam']])
    q=p-Z*.122+Y*.302
    extrude(m,[section(q,X,Z,.14,.182,.022),section(q+Y*.035,X,Z,.152,.194,.027)],['iron'],'beam',shade)
    # Strain-relief loop from the rear panel to the mount.
    start=at(-.246,-.026)+X*.043
    end=q+X*.043+Z*.051
    pts=[start,start-F*.054,(.043,.338,.292),(.043,.342,.211),(.043,.318,.148),end-Y*.036,end]
    path(m,pts,.009,'iron',X,3)
    save('camera',m)
