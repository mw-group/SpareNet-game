from forms import *
def spend(q,inside,tex='iron'):
    # fill a planar opening around the socket
    connect(frame(q),quarters(inside),tex,local(mean(q),norm(sub(q[1],q[0])),norm(sub(q[3],q[0])),math.dist(q[0],q[1])/2,math.dist(q[0],q[-1])/2))
def runs(F,top,back,z,deep,span,part='hard'):
    # Shared scalloped edge. Six edge loops flow out of each opening into a hanging drop.
    mid=[];front=[];rear=[]
    for j,drop in enumerate(deep):
        a,b=span[j:j+2]
        amp=min(b-a,.265)
        c=(a+b)*.5+.026*amp*sin(j*3)
        half=amp*(.15+.028*cos(j*4))
        root=min(drop*.48,.148+.024*sin(2*j))
        xs=[a,c-half,c,c+half,b]
        H=[.068,root-.023,root,root-.023,.068]
        for i,s in enumerate(xs):
            if j and i==0:continue
            edge=sin(pi*s)
            lift=.01*sin(39*s)+.006*cos(14*s)
            mid.append(F(s,.044,z+.003))
            front.append(F(s,[.039,.063,.076,.063,.039][i],z-H[i]))
            rear.append(F(s,.021 if part=="soft" else .015,z-H[i]+.013))
        pos=4*j
        A=front[pos+1:pos+4]+rear[pos+1:pos+4][::-1]
        R=min(.033,half*1.42)
        for ratio,sc,t,blo,y1,y2 in [(.55,.67,.01,.041,.75,.39),(.81,1.14,-.03,.045,.39,.20),(.951,1.04,-.035,.045,.20,.07)]:
            height=z-root-ratio*(drop-root)
            B=[F(c+(x*sc+t)*half,blo+R*sc*y,height) for x,y in [(-.91,.5),(0,1),(.91,.5),(.91,-.5),(0,-1),(-.91,-.5)]]
            for i in range(6):
                us=[.08,.48,.86,.99,.62,.2,.08]
                tile(quad(A,B,i),'drop',us[i],y1,us[i+1],y2,part)
            A=B
        tip=F(c-.035*half,.042,z-drop)
        for i in range(6):face([A[i],A[(i+1)%6],tip],'drop',[(.18,.1),(.63,.1),(.45,.01)],part)
    for i in range(len(mid)-1):
        u=(i%4)*.25
        tile([mid[i],mid[i+1],front[i+1],front[i]],'drop',u,1,u+.25,.75,part)
        if i%4 in (0,3):tile([front[i],front[i+1],rear[i+1],rear[i]],'drop',u,.75,u+.25,.28,part)
    def seam(A,B,k,down,up):
        # join an unevenly sampled boundary
        N,M=len(A)-1,len(B)-1;i=j=0
        while i<N or j<M:
            x,y=i/N,j/M
            if j==M or (i<N and (i+.5)/N<(j+.5)/M):
                face([A[i],A[i+1],B[j]],k,[(x,up),((i+1)/N,up),(y,down)],part);i+=1
            else:
                face([A[i],B[j+1],B[j]],k,[(x,up),((j+1)/M,down),(y,down)],part);j+=1
    seam(top,mid,'wax',.65,.96)
    if part=='soft':
        cradle=[F((a+b)/2,.017,z-.035) for a,b in zip(span,span[1:])]
        seam(back,cradle,'wax',.12,.4)
        for i in [0,-1]:
            face([back[i],cradle[i],rear[i]],'wax',[(0,0),(.2,.7),(.9,.3)],part)
        seam(cradle,rear,'drop',.15,.72)
    else:seam(back,rear,'drop',.13,.65)
    for i in (0,-1):
        face([back[i],top[i],mid[i],front[i],rear[i]],'wax',[(.12,.81),(.4,1),(.8,.75),(.87,.47),(.44,.38)],part)
def vat():
    start('vat')
    a=turned([(.945,.945,.128,0),(.977,.977,.13,.095,'steel'),(.97,.97,.13,.147,'gold'),
      (1.003,1.003,.14,.16,'steel'),(1.01,1.01,.14,.254,'rivet','steel'),(.95,.95,.13,.288,'blue'),
      (.96,.96,.135,.68,'tank','steel'),(.996,.996,.14,.7,'steel'),(1,1,.14,.787,'rivet','steel'),
      (.96,.96,.13,.812,'blue'),(.974,.974,.138,1.22,'tank','steel'),(1.006,1.006,.14,1.24,'steel'),
      (1.01,1.01,.14,1.33,'rivet','steel'),(1.005,1.005,.14,1.371,'gold')],bottom='soot')
    lip=rect(1.01,1.01,.145,1.467)
    pool=rect(.885,.885,.125,1.409)
    for j,depth in enumerate([[.31,.78,.235,.49],[.63,.21,.38,.74],[.86,.345,.58,.2],[.26,.49,.725,.34]]):
        i=2*j
        out=norm(sub(mean([lip[i],lip[i+1]]),(0,0,1.467)))
        def F(s,d,h):return add(mix(lip[i],lip[i+1],s),add(mul(out,d),(0,0,h-1.467)))
        runs(F,lip[i:i+2],a[i:i+2],1.442,depth,[[0,.2,.49,.66,1],[0,.36,.53,.78,1],[0,.31,.55,.83,1],[0,.23,.52,.83,1]][j],'soft')
        face(quad(a,lip,i+1),'wax',ob='soft')
    wrap(lip,pool,'wax',4,.63,1,ob='soft')
    # Three raised cells of molten tallow share the pool's surface and UV projection.
    pUV=local((0,0,1.409),X,Y,.885,.885)
    inside=plane(.726,.711,1.409)
    outer=[pool[:2],pool[1:5],pool[4:6],pool[5:]+[pool[0]]]
    edge=[[p,mix(p,inside[(i+1)%4],.5),inside[(i+1)%4]] for i,p in enumerate(inside)]
    connect(outer,edge,'pool',pUV,'hard-light')
    for i,C in enumerate([(-.424,-.302,.13),(.177,-.52,.079),(.389,.22,.119),None]):
        a,b=inside[i],inside[(i+1)%4]
        q=[a,mix(a,b,.5),(0,0,1.409),mix(inside[i-1],a,.5)]
        if C is None:
            face(q,'pool',[pUV(p) for p in q],'hard-light');continue
        x,y,r=C
        A=section((x,y,1.409),X,Y,12,r)
        ordered=q[-i:]+q[:-i]
        connect(frame(ordered),quarters(A),'pool',pUV,'hard-light')
        for z,sz in [(1.432,.855),(1.45,.565)]:
            B=section((x,y,z),X,Y,12,r*sz)
            wrap(A,B,'drop',2,.31,.76,ob='hard-light')
            A=B
        flat(A,'wax',ob='hard-light')

    export('vat')
def boiler():
    start('boiler')
    n=24
    a=lathe(0,0,n,[(.947,0),(.962,.085,'steel',6,0,.72),(.942,.14,'steel',6,.72,1),(.85,.162,'blue',6),
        (.82,.318,'shell',3),(.87,.35,'gold',6),(.87,.391,'steel',6),(.801,.421,'blue',4)],bottom='soot')
    # openings in the two service courses, and two staggered return lines
    pipes=[(-6,-6),(-9,-9)]
    sockets=[]
    for t,(z,r,tex) in enumerate([(1.252,.809,'fire'),(2.035,.823,'dial')]):
        b=cyl(r,z,n)
        for j in [0,6,12]:
            inds=[(j+i)%n for i in range(-2,3)]
            q=[a[i] for i in inds]+[b[i] for i in inds[::-1]]
            rd=(sin(j*tau/n),-cos(j*tau/n),0)
            p=add(mul(rd,.827 if not t else .838),(0,0,.857 if not t else 1.694))
            mount(q,tex,.344 if not t else .251,.115 if not t else .093,p,4,16)
        occupied=set(range(-2,2))|set(range(4,8))|set(range(10,14))
        for j in [-6,-9]:
            i=j%24
            rd=(sin(j*tau/n),-cos(j*tau/n),0)
            hor=(-rd[1],rd[0],0)
            q=[a[i-1],a[i],a[i+1],b[i+1],b[i],b[i-1]]
            p=add(mul(rd,.813 if t==0 else .829),(0,0,[.636,.941][j==-9] if not t else [1.741,1.812][j==-9]))
            A=shell(frame(q,2),hor,Z,p,.153,.153,'iron',12)
            for w,rad,mat in [(.025,.151,'steel'),(.045,.134,'stud'),(.048,.074,'gold')]:
                B=section(add(p,mul(rd,w)),hor,Z,12,rad)
                wrap(A,B,mat);A=B
            sockets.append((p,rd,hor,A))
            occupied.update([j-1,j])
        for i in range(24):
            if i in {k%24 for k in occupied}:continue
            u=(i+3)%6/6
            tile(quad(a,b,i),('halo' if t==0 else 'shroud') if i not in (17,16) else 'drum',u,0,u+1/6,1)
        a=b
        for rad,h,k in [(r+.047,z+.018,'steel'),(r+.055,z+.112,'stud'),(r+(.01 if not t else .057),z+.136,'gold')]:
            b=cyl(rad,h,n);wrap(a,b,k,6 if k!='stud' else 4);a=b
    for k in [0,1]:
        p,rd,hor,A=sockets[k];q=sockets[k+2][0];B=sockets[k+2][-1]
        base,high=p[2],q[2]
        # rising copper return with two soft elbows and swaged brass collars
        radius=.954 if k==0 else 1.065
        def center(s,z):return add(mul(rd,s),(0,0,z))
        path=[(add(p,mul(rd,.048)),.074,0,'pipe'),(center(radius-(.054 if not k else .087),base+.016),.059,.39,'pipe'),
           (center(radius-.016,base+.052),.05,1.01,'pipe'),(center(radius,base+.091),.053,pi/2,'pipe'),
           (center(radius,base+.176),.053,pi/2,'pipe'),(center(radius,base+.192),.07,pi/2,'gold'),
           (center(radius,base+.266),.07,pi/2,'stud'),(center(radius,base+.28),.053,pi/2,'gold'),
           (center(radius,high-.25),.053,pi/2,'pipe'),(center(radius,high-.235),.07,pi/2,'gold'),
           (center(radius,high-.168),.07,pi/2,'stud'),(center(radius,high-.15),.053,pi/2,'gold'),
           (center(radius,high-.099),.053,pi/2,'pipe'),(center(radius-.012,high-.05),.05,2.15,'pipe'),
           (center(radius-(.048 if not k else .079),high-.016),.054,2.62,'pipe'),(add(q,mul(rd,.048)),.074,pi,'pipe')]
        for m,(P,r,ang,key) in enumerate(path[1:],1):
            C=section(P,hor,add(mul(Z,cos(ang)),mul(rd,-sin(ang))),12,r)
            if m==len(path)-1:C=[B[(9-j)%12] for j in range(12)]
            wrap(A,C,key,2 if key=='pipe' else 1);A=C
    # The tallow displaces the dome itself from the collar to the rim.
    low=a
    hi=cyl(.839,2.241,n)
    wrap(low,hi,'drum',4,skip=range(17,23))
    def spill(s,d,h):
        t=(17+6*s)*tau/n
        return ((.899+d)*sin(t),-(.899+d)*cos(t),h)
    runs(spill,hi[17:24],low[17:24],2.191,[.224,.343,.651,.315],[0,.28,.52,.8,1])
    a=hi
    old={17:a[17],23:a[23]}
    # The two margins of the spill meander independently as the crown narrows.
    for r,h,t0,t1,dl,dr,lift,tilt in [
        (.832,2.304,0,.115,.17,-.085,.064,.18),(.79,2.385,.115,.245,.16,.17,.059,.35),
        (.729,2.47,.245,.405,-.3,.46,.052,.6),(.639,2.543,.405,.57,-.36,.32,.045,.72),
        (.499,2.614,.57,.81,-.08,.021,.044,.94),(.331,2.667,.81,1,0,0,0,1)]:
        b=cyl(r,h,n)
        rim={17:b[17],23:b[23]}
        for i in range(17,24):
            p=(i-17)/6
            change=dl*(1-p)+dr*p
            z=h+lift*tilt
            if i in (17,23) and lift>0:
                t=(i+change)*tau/n
                rim[i]=(r*sin(t),-r*cos(t),h)
                change+=(.175 if i==17 else -.175)
            mag=lift*(1-.23*cos(4*i+1.79*t1))
            rr=r+mag*(1-tilt)**.5
            t=(i+change)*tau/n
            b[i]=(rr*sin(t),-rr*cos(t),h+tilt*mag)
        for i in range(n):
            if 17<=i<23:tile(quad(a,b,i),'wax',(i-17)/6,t0,(i-16)/6,t1)
            else:
                x=(i+1)%6/6
                ps=quad(a,b,i)
                if i==16 or i==23:
                    j=17 if i==16 else 23
                    if i==16:ps[1:3]=[old[j],rim[j]]
                    else:ps[0],ps[-1]=old[j],rim[j]
                    L=[old[j],a[j],b[j],rim[j]]
                    if t0==0:face(L[1:],'drop',[(.15,.16),(.39,.94),(.03,.82)])
                    elif t1==1:face(L[:3],'drop',[(.1,.06),(.35,.19),(.14,.75)])
                    else:tile(L,'drop',.025,t0,.38,t1)
                tile(ps,'iron',x,t0,x+1/6,t1)
        a=b;old=rim
    for r,h,key,rep in [(.337,2.747,'stud',2),(.258,2.781,'gold',2),(.216,3.07,'drum',3),(.245,3.218,'blue',3),(.317,3.315,'gold',3),(.317,3.38,'stud',2),(.288,3.4,'gold',2),(.242,3.39,'steel',2),(.185,3.01,'soot',2)]:
        b=cyl(r,h,n);wrap(a,b,key,rep);a=b
    flat(a,'soot')
    export('boiler')
def stove():
    start('stove')
    under=rect(.74,.657,.086,.132)
    top=rect(.775,.687,.084,.209)
    belt(under,top,'steel')
    q=squared(under,'soot',.975)
    for r in grid(q,(0,.5,1),(0,.5,1),.98,'soot'):
        for cell in r:
            x=math.copysign(.481,cell[0][0]+cell[1][0]);y=math.copysign(.497,cell[0][1]+cell[3][1])
            foot=lathe(x,y,8,[(.119,0),(.13,.049,'steel'),(.109,.088,'gold'),(.122,.132,'iron')],bottom='soot')
            spend(cell,foot[7:]+foot[:7],'soot')
    a=rect(.762,.68,.075,.256)
    belt(top,a,'gold')
    b=rect(.776,.69,.087,1.072)
    belt(a,b,'iron','steel',skip=[0,2,4,6])
    for i in (0,4):
        cells=grid(quad(a,b,i),[0,.567,1] if not i else [0,.433,1],s=.983,k='blue')[0]
        fire,hatch=cells if not i else cells[::-1]
        p=add(mean(fire),(0,0,-.021))
        mount(fire,'fire',.321,.107,p)
        relief(hatch,'hatch',.922,.051,'gold','iron')
    for i in (2,6):
        relief(quad(a,b,i),'fan',.87,.023,'steel','drum')
    a=b
    for w,d,c,z,t in [(.78,.705,.089,1.1,'stud'),(.846,.751,.089,1.146,'steel'),(.86,.763,.095,1.213,'shell'),(.835,.743,.102,1.253,'gold')]:
        b=rect(w,d,c,z);belt(a,b,t,'steel');a=b
    left,right=grid(squared(a,'steel'),(0,.5,1),s=.965,k='soot')[0]
    # The flue grows through a flared collar cut into the hob.
    x=.382;y=-.233;n=12
    A=section((x,y,1.253),X,Y,n,.253)
    spend(right,A,'iron')
    for r,h,k,rep,x0,y0 in [(.246,1.29,'steel',2,x,y),(.222,1.34,'stud',2,x,y),(.157,1.423,'steel',2,x,y),
              (.14,1.535,'blue',2,x,y),(.133,2.044,'drum',2,x,y),(.157,2.072,'gold',2,x,y),
              (.16,2.146,'rivet',2,x,y),(.134,2.16,'gold',2,x,y),(.141,2.315,'drum',2,x,y),
              (.141,2.54,'drum',2,x+.069,y+.095),(.139,2.68,'drum',2,x+.098,y+.131),
              (.146,3.165,'drum',2,x+.098,y+.131),(.181,3.272,'steel',2,x+.098,y+.131),
              (.197,3.302,'gold',2,x+.098,y+.131),(.199,3.377,'rivet',2,x+.098,y+.131),
              (.184,3.4,'steel',2,x+.098,y+.131),(.144,3.383,'gold',2,x+.098,y+.131),
              (.122,3.255,'soot',1,x+.098,y+.131)]:
        B=section((x0,y0,h),X,Y,n,r)
        wrap(A,B,k,rep);A=B
    flat(A,'soot')
    x=-.349;y=-.091
    A=section((x,y,1.253),X,Y,12,.306)
    spend(left,A,'iron')
    for radius,h,key in [(.287,1.278,'rivet'),(.22,1.286,'steel'),(.186,1.287,'soot'),(.257,1.332,'pipe'),(.286,1.444,'pipe')]:
        B=section((x,y,h),X,Y,12,radius)
        wrap(A,B,key,3 if key=='pipe' else 2);A=B
    # two opposed lugs turn directly into an arched bail
    B=section((x,y,1.533),X,Y,12,.256)
    wrap(A,B,'pipe',3,skip=[1,7])
    L=[]
    for i in [1,7]:
        plate=quad(A,B,i)
        u=norm(sub(plate[1],plate[0]))
        h=mean(plate)
        T=section(h,u,Z,6,.038)
        connect(frame(plate),[T[:2],T[1:4],T[3:5],T[4:]+[T[0]]],'pipe')
        C=section((x,y+(-.308 if i==1 else .308),h[2]),u,Z,6,.027)
        wrap(T,C,'stud')
        L.append(C)
    C=L[0]
    for i in range(11):
        th=i*pi/10
        P=(x,y-.354*cos(th),1.537+.321*sin(th))
        D=section(P,X,(0,cos(th),-sin(th)),6,.022 if i<4 or i>6 else .036)
        wrap(C,D,'gold' if i<5 or i>6 else 'wood')
        C=D
    wrap(C,[L[-1][(2-j)%6] for j in range(6)],'gold')
    A=B
    for r,h,k in [(.295,1.547,'pipe'),(.298,1.583,'gold'),(.256,1.597,'wax'),(.24,1.566,'wax')]:
        B=section((x,y,h),X,Y,12,r)
        wrap(A,B,k,2);A=B
    flat(A,'pool')
    export('stove')
def handwheel(q):
    # Flat four-spoke handwheel, joined to the stem and the side of the press
    p=(.757,0,.778)
    n=12
    a=shell(frame(q),Y,Z,p,.13,.13,'iron',n)
    for d,r,k in [(.805,.114,'stud'),(.825,.046,'gold'),(.901,.046,'steel'),(.924,.088,'gold')]:
        b=section((d,0,p[2]),Y,Z,n,r);wrap(a,b,k);a=b
    B=section((.974,0,p[2]),Y,Z,n,.088)
    skip=[1,4,7,10]
    wrap(a,B,'gold',skip=skip)
    C=section((1,0,p[2]),Y,Z,n,.06)
    wrap(B,C,'steel')
    flat(C,'gold',(1,2))
    rim=section((.924,0,p[2]),Y,Z,n,.244)
    end=section((.974,0,p[2]),Y,Z,n,.244)
    wrap(rim,end,'red',2,skip=skip)
    for i in skip:wrap(quad(a,B,i),quad(rim,end,i),'red',4)
    a=rim
    for d,r,k in [(.904,.269,'red'),(.921,.3,'red'),(.978,.3,'red'),(.995,.278,'scroll')]:
        b=section((d,0,p[2]),Y,Z,n,r);wrap(a,b,k,4);a=b
    wrap(a,end,'red',3)
def press():
    start('press')
    a=turned([(.864,.732,.1,0),(.88,.75,.112,.114,'steel'),(.838,.717,.104,.176,'rivet','steel'),(.754,.626,.1,.224,'blue'),
             (.74,.596,.085,.297,'gold')],bottom='soot')
    b=rect(.757,.62,.084,.966)
    belt(a,b,'iron','steel',skip=[0,2,4,6])
    for i in [0,4]:
        l,m,r=grid(quad(a,b,i),[0,.32,.68,1],k='steel')[0]
        for cell in [l,r]:relief(cell,'vent',.92,.024,'steel','blue')
        mount(m,'gem',.195,.058,add(mean(m),(0,0,.053)),n=12)
    handwheel(quad(a,b,2));relief(quad(a,b,6),'fan',.835,.017)
    a=b
    for w,d,z,t in [(.786,.645,1,'gold'),(.772,.631,1.045,'steel')]:
        b=rect(w,d,.052,z);belt(a,b,t,'steel');a=b
    base=grid(squared(a,'blue',.978),[0,.24,.76,1],s=.974,k='steel')[0]
    a=rect(.791,.316,.057,1.962)
    crossbar=grid(squared(a,'soot',.977),[0,.24,.76,1],s=.975,k='blue')[0]
    for w,d,c,z,k in [(.829,.357,.075,1.992,'gold'),(.858,.362,.083,2.18,'shell'),(.827,.342,.075,2.232,'steel'),(.705,.302,.077,2.27,'gold')]:
        b=rect(w,d,c,z);belt(a,b,k,'steel');a=b
    x=squared(a,'iron')
    A=section((0,0,2.27),X,Y,8,.188)
    spend(x,A,'iron')
    for r,z,k in [(.171,2.32,'steel'),(.159,2.397,'stud'),(.119,2.43,'gold')]:
        B=section((0,0,z),X,Y,8,r);wrap(A,B,k);A=B
    flat(A,'gold')
    for j in [0,2]:
        x=(j-1)*.52
        A=section((x,0,1.045),X,Y,8,.142)
        spend(base[j],A)
        for r,z,k in [(.142,1.11,'rivet'),(.121,1.17,'gold'),(.092,1.231,'steel'),(.085,1.727,'silver'),
                       (.118,1.805,'blue'),(.135,1.859,'stud'),(.14,1.937,'gold'),(.14,1.962,'blue')]:
            B=section((x,0,z),X,Y,8,r);wrap(A,B,k,2 if k=='silver' else 1);A=B
        spend(crossbar[j],A,'blue')
    a=rect(.335,.404,.047,1.045)
    connect(frame(base[1]),[a[:2],a[1:5],a[4:6],a[5:]+[a[0]]],'iron',local((0,0,0),X,Y,.36,.56))
    b=rect(.375,.425,.032,1.123);belt(a,b,'rivet','steel')
    a=rect(.347,.405,.032,1.153);belt(b,a,'silver')
    plates=grid(squared(a,'steel'),[0,.25,.5,.75,1],s=.94,k='blue')[0]
    for k,cell in enumerate(plates):
        x=(k-1.5)*.139
        A=section((x,0,1.153),X,Y,8,.059)
        spend(cell,A,'blue')
        B=section((x,0,1.228),X,Y,8,.057)
        wrap(A,B,'pipe',2);flat(B,'wax')
    top=turned([(.323,.331,.041,1.275),(.378,.369,.047,1.316,'steel'),(.372,.362,.044,1.429,'stud','steel'),(.298,.291,.041,1.48,'iron')],bottom='blue')
    A=section((0,0,1.48),X,Y,8,.159)
    spend(squared(top,'steel'),A,'iron')
    for r,z,t in [(.127,1.524,'gold'),(.101,1.592,'blue'),(.101,1.855,'screw'),(.162,1.903,'gold'),(.16,1.962,'steel')]:
        B=section((0,0,z),X,Y,8,r);wrap(A,B,t,1 if t=='screw' else 2);A=B
    spend(crossbar[1],A,'blue')
    export('press')
def coffer(q,k):
    u=norm(cross(sub(q[1],q[0]),sub(q[-1],q[0])))
    a=q
    for s,d,tex in [(.96,0,'umber'),(.899,.036,'wood'),(.795,.039,k),(.721,.016,k),(.675,.02,k)]:
        b=move(scale(q,s),mul(u,d))
        if tex==k:
            proj=local(mean(q),norm(sub(q[1],q[0])),norm(sub(q[-1],q[0])),math.dist(q[0],q[1])*.45,math.dist(q[0],q[-1])*.45)
            connect(frame(a),frame(b),k,proj)
        else:wrap(a,b,tex,4)
        a=b
    face(a,k,[proj(p) for p in a])
def counter():
    start('counter')
    a=turned([(.975,.552,.089,0),(.997,.573,.09,.066,'umber'),(.99,.577,.096,.127,'wood'),
          (.924,.516,.088,.167,'gold'),(.916,.489,.068,.199,'umber')],bottom='umber')
    b=rect(.936,.509,.083,.873)
    belt(a,b,'umber','wood',skip=[0,2,4,6])
    for i in (0,4):
        for j,q in enumerate(grid(quad(a,b,i),[0,.33,.67,1],k='umber',s=.961)[0]):
            coffer(q,'candle' if j==1 else 'door')
    for i in (2,6):
        coffer(quad(a,b,i),'door')
    a=b
    for x,y,c,z,k in [(.951,.532,.094,.896,'wood'),(.962,.554,.092,.977,'carve'),(.975,.558,.09,.991,'gold'),(1,.569,.082,1.011,'umber')]:
        b=rect(x,y,c,z);belt(a,b,k,'wood');a=b
    b=rect(.991,.573,.083,1.095)
    belt(a,b,'wood',skip=[0,4])
    roof=[]
    for i in (0,4):
        u=[0,.042,.354,1] if not i else [0,.076,.34,1]
        line=[mix(b[i],b[i+1],t) for t in u]
        roof+=line+[b[i+2],b[i+3]]
        bl,br=[(p[0],p[1],1.032) for p in line[1:3]]
        tl,tr=line[1:3]
        for P in [[a[i],a[i+1],br,bl],[a[i],bl,tl,line[0]],[a[i+1],line[-1],tr,br]]:
            face(P,'wood',[(.5+p[0]*.538,(p[2]-1.011)/.084) for p in P])
        def F(s,d,h):return (mix(bl,br,s)[0],(-1 if i==0 else 1)*(.574+d),h)
        runs(F,[tl,tr],[bl,br],1.072,[.253,.454,.176] if i==0 else [.152,.249,.384],[0,.315,.749,1])
    c=(0,0,1.095)
    pUV=local(c,X,Y,.991,.573)
    for i,p in enumerate(roof):
        pts=[p,roof[(i+1)%len(roof)],c]
        face(pts,'worktop',[pUV(v) for v in pts])
    export('counter')
def coachwheel(q):
    s=1 if q[0][1]<0 else -1
    u=(s,0,0)
    x=.508*math.copysign(1,mean(q)[0])
    z=.239*cos(pi/12)
    p=(x,q[0][1],z)
    A=shell(frame(q),u,Z,p,.078,.078,'blue',12)
    for w,r,t in [(.731,.072,'iron'),(.751,.207,'soot'),(.771,.239,'steel'),(.868,.239,'steel'),(.893,.224,'gold')]:
        B=section((x,-s*w,z),u,Z,12,r)
        wrap(A,B,t,2);A=B
    proj=local(mean(A),u,Z,.224,.224)
    for w,r in [(.879,.139),(.903,.079),(.935,.054)]:
        B=section((x,-s*w,z),u,Z,12,r)
        connect(quarters(A),quarters(B),'wheel',proj);A=B
    face(A,'wheel',[proj(p) for p in A])
def cabin():
    start('cabin')
    a=rect(.893,.672,.068,.125);flat(a,'soot')
    b=rect(.893,.672,.068,.437)
    belt(a,b,'shell','steel',skip=[0,4])
    for i in (0,4):
        for q in grid(quad(a,b,i),[0,.5,1],s=.948,k='steel')[0]:coachwheel(q)
    a=b
    for x,y,c,z,k in [(.948,.699,.09,.482,'steel'),(.958,.888,.089,.513,'soot'),(.978,.909,.093,.568,'gold'),
                     (.961,.902,.088,.752,'red'),(.965,.915,.082,.798,'gold')]:
        b=rect(x,y,c,z);belt(a,b,k,'steel' if z<.55 else 'red');a=b
    b=rect(.99,.931,.083,1.433)
    belt(a,b,'red','red',skip=[0,2,4,6])
    for i in (0,2,4,6):
        q=quad(a,b,i)
        for j,cell in enumerate(grid(q,[0,.314,.686,1],k='red',s=.954)[0]):
            if j==1:relief(cell,'car',.971,.019,'red','red')
            else:
                B=scale(cell,.903)
                wrap(cell,B,'red',4)
                C=move(scale(cell,.83),mul(norm(cross(sub(B[1],B[0]),sub(B[-1],B[0]))),-.017))
                wrap(B,C,'gold',4)
                face(C,'red')
    a=b
    for x,y,z,k in [(.994,.955,1.47,'red'),(1,.965,1.508,'gold'),(.978,.922,1.535,'red')]:
        b=rect(x,y,.098,z);belt(a,b,k,'red');a=b
    # Open at both ends between the tall double-glazed lantern walls.
    b=rect(.978,.922,.098,2.225)
    belt(a,b,'red','red',skip=[0,2,4,6])
    for i in [0,4]:
        for q in grid(quad(a,b,i),[0,.5,1],s=.978,k='red')[0]:
            relief(q,'window',.975,-.029,'gold','red',ob='hard-light')
    for P in [a,b]:face([P[7],P[2],P[3],P[6]],'oak' if P is a else 'back')
    for i,j in [(2,7),(6,3)]:
        for q in grid([a[i],a[j],b[j],b[i]],[0,.5,1],s=.958,k='red')[0]:
            relief(q,'window',.955,-.014,'red','red',ob='hard-light')
    a=b
    for w,d,c,z,k in [(.991,.968,.099,2.257,'gold'),(.981,.938,.094,2.307,'red'),(.99,.956,.09,2.514,'scroll'),
                      (.999,.96,.082,2.559,'gold'),(1.01,1.02,.055,2.611,'steel'),(1.01,1.02,.055,2.685,'rivet')]:
        b=rect(w,d,c,z);belt(a,b,k,'red' if z<2.58 else 'steel');a=b
    # Cambered coach roof with gable edge molding and hooded roof vent
    rows=[]
    for y,z in [(-.96,2.737),(-.814,2.818),(-.583,2.883),(-.254,2.936),(.254,2.936),(.583,2.883),(.814,2.818),(.96,2.737)]:
        rows.append([(-.973,y,z),(.973,y,z)])
    for j,startpoint in [(0,0),(4,-1)]:
        L=rows[startpoint][::1 if j==0 else -1]
        face([a[j],a[j+1],L[1],L[0]],'gold')
    for j in [0,1,2,4,5,6]:
        p,q=rows[j:j+2]
        tile(p+q[::-1],'iron',0,j/7,1,(j+1)/7)
    for i,f in enumerate([6,2]):
        b=[a[f-1],a[f],a[f+1],a[(f+2)%8]]+[r[i] for r in (rows if i==0 else rows[::-1])]
        center=mean(b)
        c=move(scale(b,.849),(.025 if i==0 else -.025,0,.012))
        wrap(b,c,'steel',len(b))
        flat(c,'iron',(1,2))
    a=section((0,0,2.936),X,Y,12,.173)
    connect(frame(rows[3]+rows[4][::-1]),quarters(a),'iron',local((0,0,2.936),X,Y,.973,1.778))
    for r,h,k in [(.137,2.998,'gold'),(.144,3.037,'soot'),(.208,3.054,'steel'),(.198,3.081,'gold'),(.13,3.13,'iron')]:
        b=section((0,0,h),X,Y,12,r);wrap(a,b,k,2);a=b
    flat(a,'iron')
    export('cabin')
def stock(floor,stocklist,s):
    # ordered toward the viewer. Widths are the allotted fractions of the shelf.
    us=[0]
    for item,w,h in stocklist:us.append(us[-1]+w)
    cells=grid(floor,[x/us[-1] for x in us],s=(.959,.697),k='umber')[0]
    for cell,(item,w,h) in zip(cells,stocklist):
        x,y,z=mean(cell)
        wi=math.dist(cell[0],cell[1])*.5
        if item=='space':
            face(cell,'umber');continue
        if item in ['flask','pot','taper','jar']:
            iswax=item=='taper'
            r=min(.088 if not iswax else .054,wi*.83)
            loc=(x,y-.003*s,z)
            A=section(loc,mul(X,s),mul(Y,s),6,r*.84,-2*pi/3)
            connect(frame(cell),[A[:2],A[1:4],A[3:5],A[4:]+[A[0]]],'umber',local(mean(cell),mul(X,s),mul(Y,s),wi,.15))
            if iswax:
                prof=[(.92,.87,'drop'),(.96,1,'wax'),(.24,.935,'drop')]
            else:
                mat={'flask':'glass','pot':'pipe','jar':'drum'}[item]
                prof=[(1,.12,mat),(.92,.565,mat),(.407,.805,mat),(.54,.947,'gold'),(.329,1,'wood')]
            for radius,t,key in prof:
                B=section(add(loc,(0,0,h*t)),mul(X,s),mul(Y,s),6,r*radius,-2*pi/3)
                wrap(A,B,key,2);A=B
            flat(A,'soot' if iswax else 'wood')
        else:
            book=item[0].isdigit()
            edge=.011 if book else .018
            width=wi-edge
            depth=.094 if book else .097
            A=[off((x,y,z),X,s*u,Y,s*v) for u,v in [(-width,-depth),(width,-depth),(width,depth),(-width,depth)]]
            connect(frame(cell),frame(A),'umber',local(mean(cell),mul(X,s),mul(Y,s),wi,.15))
            if book:
                key='books'+item[0]
                lo,hi=int(item[1]),int(item[2])
                t=[[0,.222,.415,.616,.811,1],[0,.2,.397,.597,.799,1]][int(item[0])]
                B=move(A,(0,0,h))
                for i in range(4):
                    q=quad(A,B,i)
                    if i==0:tile(q,key,t[lo],0,t[hi],.986)
                    elif i==2:face(q,'umber')
                    else:tile(q,key,t[lo]+.021,.04,t[lo]+.071,.951)
                C=scale(B,.803)
                wrap(B,C,key,4,.927,.975)
                face(C,'pages')
            else:
                B=move(A,(0,0,h-.015))
                for i in range(4):
                    if i==0:
                        if item=='drawer':face(quad(A,B,i),'drawer')
                        elif item=='box':tile(quad(A,B,i),'drawer',0,.52,.49,1)
                        else:tile(quad(A,B,i),'drawer',0,0,1,.5)
                    else:face(quad(A,B,i),'wood')
                C=move(scale(B,.91),(0,0,.015))
                wrap(B,C,'wood',4)
                flat(C,'wood')
def shelf():
    start('shelf')
    a=turned([(.976,.398,.061,0),(.981,.394,.061,.072,'umber'),(.963,.373,.057,.128,'wood'),
               (.957,.358,.044,.156,'gold')],bottom='umber')
    b=rect(.963,.362,.043,2.305)
    for i in [1,3,5,7]:
        face(quad(a,b,i),'wood',[(0,1),(0,0),(1,0),(1,1)])
    for i in [2,6]:
        for q,k in zip(grid(quad(a,b,i),vs=[0,.31,.7,1],k='umber',s=.952)[0:3],['door','candle','door']):
            relief(q[0],k,.938,-.013,'wood','wood')
    rows=[
      [('drawer',.405,.381),('112',.1,.315),('024',.187,.382),('103',.26,.341),('flask',.214,.298),('double',.39,.189),('taper',.15,.265)],
      [('002',.17,.322),('124',.184,.383),('space',.084,0),('taper',.127,.369),('pot',.196,.246),('flask',.175,.325),('space',.086,0),('drawer',.399,.388),('134',.105,.298),('045',.121,.349)],
      [('flask',.212,.36),('box',.234,.19),('space',.09,0),('104',.358,.387),('034',.114,.344),('125',.275,.316),('taper',.162,.282),('box',.236,.212)],
      [('003',.278,.403),('134',.115,.345),('space',.075,0),('flask',.202,.341),('jar',.186,.246),('double',.395,.183),('taper',.132,.338),('014',.288,.374)],
      [('taper',.161,.327),('pot',.19,.257),('double',.387,.196),('023',.112,.309),('102',.204,.383),('135',.21,.331),('drawer',.4,.358)],
      [('014',.269,.326),('134',.098,.36),('drawer',.421,.398),('space',.12,0),('flask',.218,.34),('box',.218,.196),('003',.276,.354)],
      [('box',.235,.215),('taper',.13,.323),('space',.112,0),('023',.103,.354),('101',.101,.4),('035',.191,.359),('123',.119,.326),('space',.11,0),('pot',.195,.348),('double',.369,.184)],
      [('drawer',.39,.395),('space',.135,0),('jar',.208,.327),('004',.348,.388),('124',.191,.339),('space',.082,0),('flask',.201,.349),('taper',.14,.263)]]
    for count,i in enumerate([0,4]):
        s=1-2*count
        for j,(q,) in enumerate(grid(quad(a,b,i),vs=[0,.25,.5,.75,1],s=.965,k='wood')):
            front=scale(q,.927)
            for f in range(4):
                if f%2:face(quad(q,front,f),'wood',[(0,0),(1,0),(1,1),(0,1)])
                else:face(quad(q,front,f),'wood' if f==0 else 'umber')
            rear=[(x,-s*.035,z) for x,y,z in front]
            face(rear,'back')
            for f in (1,2,3):face(quad(front,rear,f),'back')
            stock(quad(front,rear,0),rows[j+count*4],s)
    a=b
    for w,d,c,z,k in [(.967,.37,.049,2.331,'gold'),(.995,.392,.053,2.366,'umber'),(1,.4,.055,2.441,'carve'),(.98,.39,.058,2.46,'wood')]:
        b=rect(w,d,c,z);belt(a,b,k,'wood');a=b
    flat(a,'oak')
    export('shelf')
