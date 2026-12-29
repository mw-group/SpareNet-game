# Coachwork is drafted in the turnaround's side elevation. Each station specifies
# the outer chine, rolled edge and the crown at the centre of the body.
def carstart(n):
    begin(n)
    global T
    T=lambda p:(p[0],p[1],-p[2])
def shoulder(st,s,paint,zones):
    A=[];B=[];D=[]
    for w,y,v,u,l,t,dy,dv in st:
        A.append((s*w,y,v));B.append((s*u,l,t));D.append((0,l+dy,t+dv))
    for i in range(len(st)-1):
        j=i+1;k,c,h0,h1,w0,w1=zones[i]
        f=[A[i],A[j],B[j],B[i]]
        if k=='hole':
            # Long grain follows the sloping pillar in the window cutout.
            lo=683 if i==6 else 813
            face(f,('cs',lo,769,lo+126,789))
            continue
        if k=='shade':
            face(f,'tr',rect('tr',.32,.43,.60,.85))
            face([B[i],B[j],D[j],D[i]],'tr',rect('tr',.24,.32,.76,.84))
            continue
        if k in ('tr','cr','vr'):
            def hood(i,q):
                p=interp(B[i],D[i],q)
                lift=(1.8 if k!='vr' else 1) if i>0 and i<len(zones) and zones[i-1][0]==zones[i][0] else 0
                dz=lift*sin(q*pi)
                if k=='cr' and i in [4]:
                    dz+=sin(q*9+i)*1.88+sin(q*15)*.78

                return (p[0],p[1],p[2]-dz)
            if k=='tr' and i>=9:
                proj(f,'tr',lambda p:((p[1]-600)/162,(p[2]-380)/72))
            elif k=='tr':
                proj(f,'tr',lambda p:((p[1]-426)/169,(p[2]-429)/74))
            else:proj(f,paint)
            n=sides(10)
            for t in range(n):
                a,b=t/n,(t+1)/n
                g=[hood(i,a),hood(j,a),hood(j,b),hood(i,b)]
                face(g,k,[uv(k,x,.5+(.5-y/2)*s) for x,y in [(h0,a),(h1,a),(h1,b),(h0,b)]])
            continue
        if k not in ('tr','cr','vr'):
            if w0<0: # nose return wraps to lamp or grille
                face(f,k,[uv(k,c+2 if c<50 else c-abs(w),v) for w,v in [(abs(w0)+8,h0),(abs(w1)+11,h1),(abs(w1),h1),(abs(w0),h0)]])
            elif k=='tf' and i>=6:
                proj(f,'tr',lambda p:((p[1]-578)/92,(p[2]-372)/112))
            else:proj(f,paint)
            if k=='cf' and i==1:
                nose(B,D)
                continue
            if k=='vf' and i<4:
                x0,x1=72,72
                a,b=interp(D[i],B[i],x0/abs(w0)),interp(D[j],B[j],x1/abs(w1))
                def inset(p):return (p[0],p[1]+(4 if p[2] in (244,188) else 0),p[2])
                p,q=inset(a),inset(b)
                face([B[i],B[j],b,a],k,[uv(k,c-abs(w),v) for w,v in [(w0,h0),(w1,h1),(x1,h1),(x0,h0)]])
                face([a,b,q,p],'tar')
                face([p,q,inset(D[j]),inset(D[i])],k,[uv(k,c-abs(w),v) for w,v in [(x0,h0),(x1,h1),(0,h1),(0,h0)]])
                continue
            face([B[i],B[j],D[j],D[i]],k,[uv(k,c-abs(w),v) for w,v in [(w0,h0),(w1,h1),(0,h1),(0,h0)]])
    return A,B,D
def zone(k,c,hs,ws=None):
    ws=ws or [1]*len(hs)
    return [(k,c,x,y,u,v) for x,y,u,v in zip(hs,hs[1:],ws,ws[1:])]
def well(s,skin,outer,rim,w,inside,lip,x0=None):
    # cambered arch, downward return, recessed liner
    a=[(s*w,y,z) for y,z in outer];b=[(s*lip,y,z) for y,z in rim]
    c=[swap(p,s*inside) for p in b]
    if skin=='cs':
        q=[swap(interp(p,r,.62),s*(lip+1.5)) for p,r in zip(a,b)]
        q[0]=interp(a[0],b[0],.62);q[-1]=interp(a[-1],b[-1],.62)
        band(a,q,lambda f,i:proj(f,skin),False)
        band(q,b,lambda f,i:proj(f,skin),False)
    else:
        q=[swap(interp(p,r,.35),s*(lip-4)) for p,r in zip(a,b)]
        q[0]=interp(a[0],b[0],.35);q[-1]=interp(a[-1],b[-1],.35)
        band(a,q,lambda f,i:proj(f,skin),False)
        band(q,b,lambda f,i:proj(f,skin),False)
    band(b,c,'tar',False)
    face(c,'gasket' if asset=='car-wreck' else 'tar')
    return a,[b[0],c[0],c[-1],b[-1]]
def floorpath(A,B,D,run):
    path=[D[0],B[0],A[0]]+run+[A[-1],B[-1],D[-1]]
    # continuous underside polygon, all arch openings are recessed into its outline
    face(path,'tar')
def bumper(y,z,w,d,h,k,center,V,W,tilt=0):
    # rolled and turned at both ends
    def apron(f,i):
        if i not in (0,4) or k not in ('vf','cf','cb','tf','vb'):return face(f,'trim')
        a,b,c,d=f
        p=interp(a,b,.5);q=interp(c,d,.5)
        for g in [[a,p,q,d],[p,b,c,q]]:proj(g,k,lambda v:(center-abs(v[0])*W/w,V+v[2]-z))
    levels([ring(0,y+tilt*(i-1),z+q,w-a,d-a,6) for i,(q,a) in enumerate([(-h,3),(-h+4,0),(h-4,0),(h,3)])],
         ['iron',apron,'tar'],'iron','tar')
def axle(y,z,w=89):
    a=[]
    for x,r in [(-w,10),(-28,10),(-18,19),(0,23),(18,19),(28,10),(w,10)]:
        a.append([(x,y+r*sin(i*tau/sides(16)),z+r*cos(i*tau/sides(16))) for i in range(sides(16))])
    for l,h in zip(a,a[1:]):band(l,h,'tar',split=True)
def van():
    carstart('van-police')
    st=[
    (123,437,282,107,429,282,-4,0),
    (129,436,244,112,428,244,-3,0),
    (129,437,188,114,429,188,-3,0),
    (127,445,165,109,436,162,-3,-2),
    (120,461,159,105,446,154,-1,-3),
    (120,589,140,103,581,131,-6,-2),
    (119,601,131,103,593,123,-4,-1),
    (112,649,66,96,642,56,-5,-1),
    (112,671,57,91,652,46,-2,-1),
    (112,750,56,91,750,39,0,-2),
    (112,1098,56,91,1097,40,0,-2),
    (115,1120,72,100,1129,60,3,-1),
    (125,1132,159,110,1140,159,1,0),
    (129,1137,190,114,1142,190,0,0),
    (129,1134,242,114,1140,242,0,0),
    (124,1125,282,107,1132,282,1,0)]
    zones=zone('vf',194,[280,245,188,163,152],[-110,-117,-117,-109,-104])+zone('vr',0,[0,1])+zone('vf',194,[137,126,64,47],[111,110,101,86])+zone('vr',0,[0,.18,1])+zone('vb',1358,[44,65,160,189,243,282],[-88,-103,-118,-123,-122,-116])
    for s in (-1,1):
        A,B,D=shoulder(st,s,'vs',zones)
        arches=[];floor=[];side=[]
        for y in (531,992):
            a,c=well(s,'vs',[(y+q,z) for q,z in [(-93,284),(-78,223),(-50,195),(45,195),(74,224),(94,290)]],
                [(y+q,z) for q,z in [(-81,285),(-65,233),(-40,213),(35,213),(61,234),(82,289)]],130,77,143)
            side+=a;floor+=[a[0],*c,a[-1]]
            wheel(s,y,297,68)
        # axial break at the belt line
        proj(A[2:14],'vs')
        proj(A[:3]+A[13:]+side[::-1],'vs')
        floorpath(A,B,D,floor)
        beacon(s);van_hardware(s)
        # rear facing mirror with dog-leg brackets
        rod((s*120,613,143),(s*143,608,126),2.6,'tar',6,(False,False))
        levels([ring(s*148,608,v,w,d,2.3) for v,w,d in [(99,5,4),(102,8,6),(131,8,6),(134,5,4)]],['iron','tar','iron'])
    van_face()
    axle(531,297);axle(992,297)
    bumper(417,269,132,15,16,'vf',194,271,132)
    bumper(1144,268,131,13,15,'vb',1358,269,130)
    finish()
van()

def truck():
    carstart('truck-robbers')
    st=[(62,443,606,48,434,606,-2,0),
        (63,441,530,46,434,530,-3,0),
        (63,446,489,45,437,489,-2,-1),
        (61,459,474,43,446,476,-2,-3),
        (60,481,466,42,463,466,-1,-3),
        (68,579,460,57,578,455,-6,-4),
        (91,612,462,78,596,455,-6,0),
        (94,624,435,80,609,429,-6,-1),
        (92,638,411,79,622,408,-4,-3),
        (90,653,400,75,635,396,-4,-2),
        (89,682,396,73,678,392,0,-2),
        (89,724,396,72,729,392,2,-2),
        (94,743,409,76,748,403,2,-2),
        (99,749,488,82,755,486,1,0),
        (100,747,583,86,754,584,1,0)]
    zones=zone('tf',192,[604,530,490,472,459],[-48,-48,-44,-41,-38])+zone('tr',0,[0,1])+zone('tf',192,[464,456,434,409,399],[68,88,88,82,74])+zone('tr',0,[.01,.31,.8,1])+zone('shade',0,[0,1,2])
    for s in (-1,1):
        A,B,D=shoulder(st,s,'ts',zones)
        # rolled, deeply drawn wings integrated with bonnet side
        arch=[(64,445,606),(65,450,552),(65,464,526),(66,491,520),(67,520,517),(68,550,517),(71,578,523),(96,598,532),(99,619,552),(100,637,585),(100,647,627)]
        inside=[(s*w,y,v) for w,y,v in arch]
        outside=[(s*w,y,v) for w,y,v in [(124,445,606),(124,453,565),(125,466,544),(126,491,529),(126,520,521),(126,550,521),(126,578,528),(126,601,541),(126,621,561),(126,636,589),(126,647,628)]]
        inner=[(s*139,y,v) for y,v in [(451,612),(465,579),(477,563),(500,545),(520,538),(547,537),(568,542),(591,556),(610,578),(625,608),(633,631)]]
        lip=[(s*141,y,v) for y,v in [(457,612),(470,585),(484,569),(504,555),(522,550),(544,549),(563,553),(584,565),(600,585),(610,611),(616,631)]]
        liner=[swap(p,s*76) for p in lip]
        def wing(f,i):
            if i<=2:proj(f,'tf',lambda p:(max(46,98-(abs(p[0])-64)*.8),max(517,p[2])))
            else:proj(f,'tr',lambda p:((p[1]-484)/167,(abs(p[0])-67)/69))
        def fair(arr):
            out=[]
            for i,(a,b) in enumerate(zip(arr,arr[1:])):
                p,q=arr[max(i-1,0)],arr[min(len(arr)-1,i+2)]
                for t in np.arange(0,1,1/sides(3)):
                    out.append(tuple(.5*(2*A+(B-P)*t+(2*P-5*A+4*B-Q)*t*t+(-P+3*A-3*B+Q)*t**3) for A,B,P,Q in zip(a,b,p,q)))
            return out+[arr[-1]]
        extra= [interp(a,b,.5) for a,b in zip(outside,inner)]
        extra=[(x+s*3,y,z-3) for x,y,z in extra]

        outside0=outside
        outside,extra,inner,lip,liner=map(fair,[outside,extra,inner,lip,liner])
        for i in range(len(outside0)-1):
            m=sides(3);g=outside[i*m:(i+1)*m+1]
            pts=[inside[i],inside[i+1],*g[::-1]]
            if i<2:wing(pts,i)
            else:proj(pts,'tr',lambda p:(((p[1]-438)+max(0,p[2]-524)*(-.5 if i<4 else .5)+40)/300,(abs(p[0])-60)/70))
        
        def archpaint(f,i):
            if i<5*sides(1):proj(f,'tr',lambda p:((abs(p[0])-110)/39,(p[2]-510)/105))
            else:proj(f,'ts',lambda p:(max(462,p[1]+1),p[2]))
        for a,b in [(outside,extra),(extra,inner),(inner,lip)]:band(a,b,archpaint,False)
        band(lip,liner,'tar',False);face(liner,'tar')
        step=[(s*101,742,626),(s*101,742,586)]
        proj(A[:7]+inside[7::-1],'ts')
        proj(A[6:]+[step[1]]+inside[9:6:-1],'ts')
        proj([inside[9],step[1],step[0],inside[10]],'ts')
        stepwall=[inside[-1],*step,A[-1]]
        returnwall=[swap(p,s*78) for p in stepwall[:-1]]+[A[-1]]
        band(stepwall,returnwall,'tar',False)
        floorpath(A,B,D,[inside[0],outside[0],extra[0],inner[0],lip[0],liner[0],liner[-1],lip[-1],inner[-1],extra[-1],outside[-1],inside[-1],*returnwall[:-1]])
        wheel(s,541,631,65,139,15);wheel(s,1009,634,63,136,15)
        rod((s*91,620,477),(s*119,611,454),2.4,'iron',5,(False,False))
        rod((s*123,608,446),(s*123,615,446),10,'iron',8)
        turn((s*85,474,532),F,[(0,11),(12,16),(23,17),(25,16)],['tr','tr','iron'],24,end='iron')
        lens((s*85,450,532),F,16)
        truck_hardware(s)
    axle(541,631);axle(1009,634,86)
    bumper(425,621,136,24,15,'tf',192,625,140)
    fairlead()
    # Exposed frame between the cab and the load bed. Bolt up at the
    # bulkhead and continue through to the rear crossmember.
    for s in (-1,1):
        rod((s*54,733,596),(s*54,768,596),13,'tar',6,(False,False))
    # frame and rear light apron
    def frame(f,i):
        if i==4:
            a,b,c,d=f;p=interp(a,b,.5);q=interp(c,d,.5)
            for g in [[a,p,q,d],[p,b,c,q]]:proj(g,'tb',lambda v:(1365-abs(v[0])*1.12,v[2]))
        else:proj(f,'ts',lambda p:(min(1133,p[1]),min(601,p[2])))
    def chassis(v,w):
        return [(i*x,y,v) for i in (1,-1) for x,y in ([(w,763),(w,917),(76,943),(76,1073),(w,1096),(w,1156)] if i==1 else [(w,1156),(w,1096),(76,1073),(76,943),(w,917),(w,763)])]
    def underframe(f,i):
        if i==5:frame(f,4)
        elif i in (0,4,6,10):frame(f,2)
        else:face(f,'tar')
    levels([chassis(v,w) for v,w in [(558,115),(605,112),(614,100)]],[underframe,'tar'],None,'tar')
    # single continuous drop-side bed with inset deck
    rs=[ring(0,967,v,w,d,c) for v,w,d,c in [(558,138,206,5),(548,142,210,6),(484,142,210,6),(477,139,210,6),(477,127,196,4),(532,127,196,4)]]
    def bed(f,i):
        if i in (0,4):
            a,b,c,d=f;p=interp(a,b,.5);q=interp(c,d,.5)
            for g in [[a,p,q,d],[p,b,c,q]]:proj(g,'tb',lambda v:(1365-abs(v[0]),v[2]))
        else:proj(f,'ts')
    levels(rs,[bed,bed,'iron',('ts',783,523,1164,543),bed],'tar',None)
    a=rs[-1]
    # Individually crowned timbers are attached to the bed return. The
    # recessed seams and chipped deck are exposed behind the cargo.
    y0,y1=771,1163
    left,right=-123,123
    profile=[]
    for j in range(12):
        for q,h in [(0,532),(.084,529.83),(.29,529.41),(.89,529.7)]:
            profile.append((left+(right-left)*(j+q)/12,h))
    profile.append((right,532))
    for j,((x,z),(X2,Z2)) in enumerate(zip(profile,profile[1:])):
        t=j//4
        for i in range(4):
            y=771+i*98
            f=[(x,y,z),(x,y+98,z),(X2,y+98,Z2),(X2,y,Z2)]
            if j%4 in (0,3):face(f,'patina')
            else:
                n=(i+2*t)%3
                l=j%4-1
                face(f,'wood',rect('wood',.01,(n+.36*l)/3,.99,(n+.36 if l==0 else n+.94)/3))
    for sig,x1,x2 in [(-1,a[0],a[5]),(1,a[1],a[4])]:
        if sig==-1:face([x1,a[-1],a[-2],x2],'wood')
        else:face([x1,a[2],a[3],x2],'wood')
    # low end grain above the two straight walls
    for y in [y0,y1]:
        for i in range(12):
            prof=profile[i*4:i*4+5]
            proj([(x,y,z) for x,z in prof],'leather',lambda p:((p[0]-prof[0][0])/21,(p[2]-529)/3.1))

    tarp()
    finish()
truck()

def wreck():
    carstart('car-wreck')
    st=[
    (138,413,951,124,400,949,-2,0),
    (145,405,907,135,395,907,-3,0),
    (148,392,864,134,387,864,-4,2),
    (143,403,848,132,402,844,-2,1),
    (142,487,836,126,483,827,0,1),
    (143,603,833,128,603,822,0,-3),
    (133,620,829,121,619,818,-5,0),
    (114,703,763,103,704,764,-5,0),
    (112,717,758,96,712,756,-1,-2),
    (110,797,756,95,797,753,0,-2),
    (112,888,758,97,894,754,1,-1),
    (114,907,763,103,914,762,3,0),
    (132,987,828,115,1007,818,4,0),
    (142,1045,836,129,1045,822,0,-1),
    (143,1133,844,129,1141,842,2,0),
    (146,1151,869,135,1157,869,0,0),
    (141,1145,911,134,1153,911,0,0),
    (129,1127,950,120,1131,949,1,0)]
    zones=zone('cf',185,[951,909,859,833],[-148,-151,-149,-136])+zone('cr',0,[0,.38,.97,1])+zone('hole',0,[0,1])+zone('cr',0,[0,.045,.47,.95,1])+zone('hole',0,[0,1])+zone('cr',0,[0,.31,1])+zone('cb',1350,[834,863,911,949],[-135,-154,-154,-137])
    for s in [-1,1]:
        A,B,D=shoulder(st,s,'cs',zones)
        side=[];floor=[]
        for y,r in [(508,78),(977,77)]:
            def arch(r,d):return [(y+r*cos(pi-i*pi/10),958-d-(r-2)*sin(pi-i*pi/10)) for i in range(11)]
            a,c=well(s,'cs',arch(r+4,-1),arch(r-4,0),146,83,151)
            side+=a;floor+=[a[0],*c,a[-1]]
            # suspension mount visible in the empty wells
        wreck_detail(s)
        proj(A[:7]+A[12:]+side[::-1],'cs')
        floorpath(A,B,D,floor)
        # open greenhouse. Outer and inner window reveals, B-post and continuous cabin liner
        q=[(s*w,y,z) for w,y,z in [(130,643,826),(115,714,767),(115,783,767),(115,802,767),(115,885,767),(130,941,826),(130,793,826),(130,775,826)]]
        iq=[(p[0]-s*6,p[1],p[2]) for p in q]
        for g in [[A[6],A[7],q[1],q[0]],A[7:12]+q[4:0:-1],[A[11],A[12],q[5],q[4]],[A[12],A[6],q[0],q[7],q[6],q[5]],[q[2],q[3],q[6],q[7]]]:proj(g,'cs')
        for arr in [[0,1,2,7],[3,4,5,6]]:
            band([q[i] for i in arr],[iq[i] for i in arr],'tar')
        # headliner and rear parcel shelf
        f0=(s*116,630,830);f1=(s*97,710,771)
        g0=(s*111,978,830);g1=(s*97,908,770)
        for g in [[f0,f1,iq[1],iq[0]],[f1,g1,*iq[4:0:-1]],[g1,g0,iq[5],iq[4]],[iq[2],iq[3],iq[6],iq[7]],
                  [B[6],B[7],f1,f0],[B[11],B[12],g0,g1],
                  [B[6],D[6],swap(f0,0),f0],[B[7],D[7],swap(f1,0),f1],[B[11],D[11],swap(g1,0),g1],[B[12],D[12],swap(g0,0),g0],
                  [f1,g1,swap(g1,0),swap(f1,0)]]:face(g,'tar')
        inner=[f0,iq[0],iq[7],iq[6],iq[5],g0]
        base=[(s*112,666,916),(s*111,885,916)]
        face(inner+base[::-1],'tar')
        face([f0,swap(f0,0),swap(base[0],0),base[0]],'tar')
        face([g0,swap(g0,0),swap(base[1],0),base[1]],'tar')
        face([*base,swap(base[1],0),swap(base[0],0)],'tar')
        # sagged bucket seats
        seats(s)
    cabin()
    bumper(387,929,155,13,14,'cf',185,931,165,1)
    bumper(1155,925,153,13,14,'cb',1350,926,159,-2)
    finish()
wreck()
