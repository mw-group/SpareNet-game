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
            face(f,('cs',909,780,927,819))
            continue
        if k=='shade':
            face(f,'tar');face([B[i],B[j],D[j],D[i]],'tar')
            continue
        if k.endswith('r'):
            proj(f,paint)
            face([B[i],B[j],D[j],D[i]],k,[uv(k,v,u) for v,u in [(h0,.01),(h1,.01),(h1,.5),(h0,.5)]])
        else:
            if w0<0: # nose return wraps to lamp or grille
                face(f,k,[uv(k,c+2 if c<50 else c-abs(w),v) for w,v in [(abs(w0)+8,h0),(abs(w1)+11,h1),(abs(w1),h1),(abs(w0),h0)]])
            else:proj(f,paint)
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
    band(a,b,lambda f,i:proj(f,skin),False)
    band(b,c,'tar',False)
    face(c,'tar')
    return a,[b[0],c[0],c[-1],b[-1]]
def floorpath(A,B,D,run):
    path=[D[0],B[0],A[0]]+run+[A[-1],B[-1],D[-1]]
    # continuous underside polygon, all arch openings are recessed into its outline
    face(path,'tar')
def wheel(s,y,z,r,w=139,n=18):
    rings=[]
    for x,R in [(w-50,.87),(w-46,.978),(w-10,1),(w-3,.94),(w,.74),(w-2,.58),(w-7,.51),(w-2,.37),(w+1,.18)]:
        rings.append([(s*x,y+r*R*cos(tau*i/n),z+r*R*sin(tau*i/n)) for i in range(n)])
    def tyre(f,i):
        proj(f,'ty',lambda p:(531+(p[1]-y)*69/r,297+(p[2]-z)*69/r))
    def tread(f,i):face(f,'tread',rect('tread',0,(i%3)/3,1,(i%3+1)/3))
    face(rings[0],'tar')
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        band(a,b,['tar',tread,tyre,tyre,tyre,tyre,tyre,tyre][i])
    tyre(rings[-1],0)
def bumper(y,z,w,d,h,k,center,V,W,tilt=0):
    # rolled and turned at both ends
    def apron(f,i):
        if i not in (0,4) or k not in ('vf','cf','cb','tf'):return face(f,'trim')
        a,b,c,d=f
        p=interp(a,b,.5);q=interp(c,d,.5)
        for g in [[a,p,q,d],[p,b,c,q]]:proj(g,k,lambda v:(center-abs(v[0])*W/w,V+v[2]-z))
    levels([ring(0,y+tilt*(i-1),z+q,w-a,d-a,6) for i,(q,a) in enumerate([(-h,3),(-h+4,0),(h-4,0),(h,3)])],
         ['iron',apron,'tar'],'iron','tar')
def axle(y,z,w=89):
    a=[]
    for x,r in [(-w,10),(-28,10),(-18,19),(0,23),(18,19),(28,10),(w,10)]:
        a.append([(x,y+r*sin(i*tau/8),z+r*cos(i*tau/8)) for i in range(8)])
    for l,h in zip(a,a[1:]):band(l,h,'tar',split=True)
def beacon(s):
    rs=[]
    for v,r in [(47,17),(31,17),(28,13),(14,11),(11,8)]:
        rs.append([(s*63+r*cos(tau*i/10),700+r*sin(tau*i/10),v) for i in range(10)])
    for i,(a,b) in enumerate(zip(rs,rs[1:])):band(a,b,['tar','iron','blue','blue'][i],split=True)
    face(rs[-1],'blue')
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
        beacon(s)
        # rear facing mirror with dog-leg brackets
        rod((s*120,613,143),(s*143,608,126),2.6,'tar',6,(False,False))
        levels([ring(s*148,608,v,w,d,2.3) for v,w,d in [(99,5,4),(102,8,6),(131,8,6),(134,5,4)]],['iron','tar','iron'])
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
            if i<=3:proj(f,'tf',lambda p:(max(46,98-(abs(p[0])-64)*.84),max(517,p[2])))
            else:proj(f,'tr',lambda p:((p[1]-484)/167,(abs(p[0])-67)/69))
        band(inside,outside,wing,False)
        for a,b in [(outside,inner),(inner,lip)]:band(a,b,lambda f,i:proj(f,'ts'),False)
        band(lip,liner,'tar',False);face(liner,'tar')
        step=[(s*101,742,626),(s*101,742,586)]
        proj(A[:7]+inside[7::-1],'ts')
        proj(A[6:]+[step[1]]+inside[9:6:-1],'ts')
        proj([inside[9],step[1],step[0],inside[10]],'ts')
        stepwall=[inside[-1],*step,A[-1]]
        returnwall=[swap(p,s*78) for p in stepwall[:-1]]+[A[-1]]
        band(stepwall,returnwall,'tar',False)
        floorpath(A,B,D,[inside[0],outside[0],inner[0],lip[0],liner[0],liner[-1],lip[-1],inner[-1],outside[-1],inside[-1],*returnwall[:-1]])
        wheel(s,541,631,65,139,15);wheel(s,1009,634,63,136,15)
        rod((s*91,620,477),(s*119,611,454),2.4,'iron',5,(False,False))
        rod((s*123,608,446),(s*123,615,446),10,'iron',8)
        # small, inset headlamps in their bezels
        cap=[]
        for y,r in [(468,14),(450,17),(445,16)]:
            cap.append([(s*85+cos(tau*i/10)*r,y,532+sin(tau*i/10)*r) for i in range(10)])
        band(cap[0],cap[1],('ts',455,521,477,543));band(cap[1],cap[2],'iron',split=True)
        proj(cap[-1],'tf',lambda p:(121+abs(p[0])-85,p[2]))
    axle(541,631);axle(1009,634,86)
    bumper(425,621,136,24,15,'tf',192,625,140)
    # fairlead drum on flanged ends, rolled steel cable on barrel
    rings=[]
    for x,r in [(-44,20),(-37,23),(-33,16),(33,16),(37,23),(44,20)]:
        rings.append([(x,406+cos(i*tau/10)*r,586+sin(i*tau/10)*r) for i in range(10)])
    face(rings[0],'trim');face(rings[-1],'trim')
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        band(a,b,lambda f,j: face(f,'tf',rect('tf',156,591,190,609)[1:]+rect('tf',156,591,190,609)[:1]) if i==2 else face(f,'iron'))
    for s in [-1,1]:rod((s*38,410,608),(s*38,406,604),3.7,'iron',6,(False,False))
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
    face(a,'ts',[uv('ts',821+(p[1]-771)*.84,495+(p[0]+127)*.18) for p in a])
    # strapped canvas, eased over an irregular load
    sections=[]
    for y,w,v,sl in [(774,119,408,4),(796,125,390,0),(846,124,394,-2),(874,123,400,1),(896,123,398,2),(942,122,408,1),(955,121,410,1),(972,119,425,-1),(980,119,458,0)]:
        sections.append([(x,y+dy,z) for x,dy,z in [(-w,0,532),(-w,0,482),(-w+6,0,v+31),(-w+17,0,v+9),(-74,0,v+3),(0,0,v+sl),(71,0,v+1),(w-18,0,v+6),(w-8,0,v+25),(w,0,482),(w,0,532)]])
    def canvas(f,i):
        if f[0][1]>=955 and 1<=i<=8:
            proj(f,'tb',lambda p:(1365-abs(p[0])*.78,417+max(0,p[2]-410)*.64-(980-p[1])*.26))
        elif i<3 or i>6:
            proj(f,'ts',lambda p:(p[1],(p[2] if p[2]<482 else 480-.65*(p[2]-482))))
        else:
            face(f,'ts',[uv('ts',min(964,p[1]),420+abs(p[0])*.32) for p in f])
    for a,b in zip(sections,sections[1:]):band(a,b,canvas,False)
    for a in [sections[0],sections[-1]]:
        for s in (-1,1):
            pts=(a[:6] if s<0 else a[5:][::-1])+[(0,a[0][1],532)]
            proj(pts,'tb',lambda p:(1365-abs(p[0])*.78,417+(min(514,p[2])-410)*.54))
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
            rod((s*83,y,933),(s*103,y,933),18,('cs',926,916,990,948),10,(False,True),14)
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
        levels([ring(s*57,y,v,w,d,6) for y,v,w,d in [(774,811,34,9),(772,820,40,13),(751,874,44,11),(717,897,44,44),(717,917,43,43)]],['iron','trim','tar','tar'],'iron',None)
    bumper(387,929,155,13,14,'cf',185,931,165,1)
    bumper(1155,925,153,13,14,'cb',1350,926,159,-2)
    finish()
wreck()
