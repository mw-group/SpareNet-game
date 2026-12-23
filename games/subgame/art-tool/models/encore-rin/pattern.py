# Split seat down the inseam. The two legs share one saddle.
saddle={};outside={}
for s in (1,-1):
    S=side(s)
    # forepart, arch, cup heel and flared tongue
    boot=[
    (0,-182,67,54),(10,-188,71,59),(19,-189,71,59),(34,-188,70,60),
    (49,-184,68,60),(55,-182,66,56),(74,-177,64,55),
    (88,-161,61,53),(104,-112,60,50),(127,-81,59,49),
    (161,-68,57,50),(173,-64,56,50),(174,-44,42,40),(197,-43,41,41)]
    tile('shoe'+S,156,109)
    for j,(h,f,b,w) in enumerate(boot):
        row=[]
        for i in range(18):
            a=i*2*pi/18
            sy=spow(cos(a),.77)
            front=max(0,sy)
            y=(b+f)/2-(b-f)*sy*.5
            x=spow(sin(a),.77)*w*(1-.12*max(0,-sy)+.04*front)-4*front
            if j<9:x*=1-.09*math.exp(-((y+42)/40)**2)
            z=h
            if j<=6:z+=max(0,(-y-135)/54)**2*(14-j*1.7)
            if j in [6,7,8]:z-=max(0,sy)*(j-6)*2
            if j in [9,10,11]:z+=front**6*(j-8)*5+sy*4
            wg=mix('foot'+S,'toes'+S,smooth((-y-72)/76))
            wg=mix(wg,'shin'+S,smooth((z-64)/106))
            row.append(vtx(s*(102+x),y,z,wg))
        if j:band(rot(prev,12),rot(row,12),vv,j/13,range(18) if j==2 else [])
        else:
            tile('sole'+S,43,77);cap(row,vtx(102*s,-54,2,'foot'+S))
            tile('shoe'+S,156,109)
        prev=row;vv=j/13
    # height, half width, depth, centre forward/back, lateral, fold bias
    pants=[(195,49,48,-1,102,0),(232,51,51,0,102,0),(235,44,45,0,102,0),
    (262,66,72,0,103,5),(309,89,96,6,103,15),(343,86,86,6,104,-12),
    (372,95,96,2,106,14),(427,94,98,0,105,5),(458,82,82,-5,102,12),
    (487,88,85,-13,100,-6),(515,90,89,-14,99,4),(546,91,91,-14,99,-5),
    (583,94,96,-9,100,6),(619,93,99,-5,101,2),(655,94,103,-2,102,2),
    (739,94,110,2,102,3),(781,91,109,2,102,-2),(800,90,108,2,102,-1),
    (855,89,107,2,100,2),(908,90,111,4,97,0),(944,95,120,7,95,0)]
    rows=[]
    tile('cargo'+S,234,321)
    for j,(h,w,d,cy,cx,r) in enumerate(pants):
        row=[]
        for i in range(18):
            a=i*2*pi/18
            if 2<j<20:
                if i==3:a=1.18
                if i==4:a=1.30
            if j in [0,1,2] and i in (3,4,5,6):a={3:.86,4:1.04,5:1.66,6:1.84}[i]
            if j==20 and i in range(9,16):
                k=i-9
                if k not in saddle:
                    saddle[k]=vtx(0,[98,76,43,5,-39,-72,-90][k],[938,922,910,906,910,922,938][k],'hips')
                row.append(saddle[k]);continue
            if j==20:
                a=(i+3 if i<9 else i-15)*pi/12
                x=182*sin(a);y=9-125*cos(a)
                y+=24*(cos(a)**9)
                z=950-12*cos(a)**8
            else:
                u=max(0,sin(a))
                fold=r*(.6*sin(3*a+j*.58)+.63*sin(5*a-j*.64)+.3*cos(2*a-j))
                x=max(5,cx+(w+fold)*spow(sin(a),.92))
                y=cy-(d+fold)*spow(cos(a),.92)
                z=h+r*(.56*cos(2*a+j*.8)-.51*sin(a-.33*j))
                if 4<=j<=12:
                    y-=18*max(0,-cos(a))**2*sat(1-abs(h-516)/247)
                if j>=18:x-=max(0,-sin(a))**4*(j-17)*2
                if j==19:z-=max(0,-sin(a))**4*19
            if j<15:
                bk=sat((y-2)/53)
                spread_knee=92+bk*72
                wt=sat(.5+(z-516)/(2*spread_knee))
                wg=mix("shin"+S,"thigh"+S,lerp(smooth(wt),wt,bk))
            else:
                t=sat((z-830)/173)
                wg=mix('thigh'+S,'hips',t*(1-.40*sat(x/83))+.25*sat((z-880)/65)*sat((62-x)/62))
            if j>=15:
                ft=sat((-y-12)/60)*sat(x/55)
                wt=lerp(wg.get("hips",0),sat(.5+(z-953)/390),ft)
                wg=mix("thigh"+S,"hips",wt)
            row.append(vtx(s*x,y,z,wg))
        t=[.016,.060,.083,.12,.18,.228,.27,.337,.39,.427,.466,.51,.56,.608,.658,.766,.81,.844,.9,.953,1][j]
        # dart folds on both sides of the bellows pocket, raised flap
        if j in [14,15,16]:
            depths={14:[23,41,45,43,26],15:[15,25,29,27,19],16:[14,18,22,18,12]}[j]
            for i in range(2,7):
                a=i*pi/9
                x,y,z=V[row[i]]
                V[row[i]]=(x+s*depths[i-2]*sin(a),y-depths[i-2]*cos(a),z+(i-4)*5+(9 if j==14 else 0))
        if j==13 or j==17:
            for i in range(2,7):
                x,y,z=V[row[i]]
                V[row[i]]=(x,y,z+(i-4)*5+(17 if j==13 else -4))
        if j==0:band(rot(prev,13),rot(row,13),0,t)
        else:
            lit=[8] if j>=3 and j<=19 and j not in range(14,18) else []
            if j==1:lit=[8,10]
            band(rot(prev,13),rot(row,13),vv,t,lit)
        prev=row;vv=t; rows.append(row)
    outside[s]=wrap(row,15,27)
base=outside[1][:-1]+outside[-1][::-1][:-1]
# Hips, ribcage, cutaway jacket front, shoulder yoke
tile('core',306,242)
bodyrows=[base]
# height, width, front, rear, lapel allowance
core=[
(973,180,109,139,0),(1007,161,106,126,0),(1037,143,99,111,0),
(1054,135,92,102,0),(1057,140,98,106,0),(1092,128,91,96,0),
(1095,118,83,88,0),(1128,102,76,80,0),(1164,98,74,78,0),
(1197,108,85,88,0),(1214,115,91,92,0),(1208,148,115,117,1),
(1233,147,119,117,1),(1274,147,133,114,1),(1315,151,142,108,1),
(1359,164,130,103,1),(1404,178,107,92,1),(1442,164,79,73,1)]
vv=0
def torso(z,x,y):
    wg=stepweights(z,[(1040,'hips'),(1148,'spine'),(1280,'chest')])
    if z<1150 and y<-10:
        wg=mix(wg,"thigh"+side(x),sat(abs(x)/55)*sat((-y-10)/60)*sat(.5-(z-953)/390))
    if z>1300:
        wg=mix(wg,'collar'+side(x),sat((abs(x)-62)/100)*sat((z-1300)/105)*.88)
    if 1200<z<1315 and y<-73 and abs(x)>46:
        wg=mix(wg,'coat'+side(x),sat((1325-z)/113)*sat((abs(x)-46)/25)*.78)
    return wg
for j,(h,w,f,b,J) in enumerate(core):
    row=[]
    for i in range(24):
        s=1 if i<=12 else -1;k=min(i,24-i)
        a=k*pi/12; x=w*sin(a);y=-(f if k<6 else b)*cos(a);z=h
        if j<4:y+=5*cos(2*a)*max(0,-cos(a))**6
        if 2<=j<=7:z+=5*(1-cos(a))
        if j>=10:
            lap=[0,35,62,70,103,132][min(k,5)]
            if k<=3:
                x=lap
                if j>=15:x-=min(1,(j-15)/2)*[0,5,10,7][k]
                if k<=2:
                    y=-f+[0,1,9][k]+J*[19,11,21][k]
                    if j in (10,11):y=-[91,89,80][k]-(j-10)*3
                else:y=-f+8 if j>=11 else -72
            if j>=11 and k>3:
                x=w*spow(sin(a),.74);y=-(f if k<6 else b)*spow(cos(a),.84)
                if k==4:y-=7
                if j==11:z-=6
            if j>=12 and k<=2 and j<=15:y-=[0,7,9,4][j-12]*(1 if k==1 else 0)
            if j==17:z-=14*abs(cos(a))
        if j==13 and k in (5,6,7):z-=17
        row.append(vtx(x*s,y,z,torso(z,x*s,y)))
    t=[.043,.103,.16,.19,.21,.272,.295,.35,.411,.474,.505,.562,.612,.68,.76,.841,.92,1][j]
    skip=list(range(4,8))+list(range(16,20)) if j>=14 else []
    band(rot(bodyrows[-1],12),rot(row,12),vv,t,[12] if j==5 else [],[(k+12)%24 for k in skip])
    vv=t;bodyrows.append(row)
# remove vertices inside sleeve cutouts later
# Stand collar integrated into neckline
tile('collar',276,70)
prev=row;vv=0
for j,(h,w,f,b) in enumerate([(1440,108,81,79),(1457,114,89,96),(1490,129,102,113),(1498,131,104,116),(1498,122,96,107),(1444,94,70,72),(1444,53,53,49),(1467,46,48,43),(1496,43,42,41)]):
    row=[]
    for i in range(24):
        k=min(24-i,i);s=1 if i<=12 else -1
        a=k*pi/12
        z=h
        if j<6:
            z=h-(h-1432)*max(0,cos(a))**3*.46
            if k<=2:z=[1434,1438,1442,1446,1450,1454][j]
            if k>=3:a=.61+(k-3)*(pi-.61)/9
        x=w*sin(a);y=-(f if k<6 else b)*cos(a)
        if j<6 and k<=2:
            x=[0,25,51][k]-(j*.68*k);y=-[69,65,59][k]+j*2.45
        if k==3 and j<6:
            x*=1.1;y*=.82
        if j==6:z=1460;y-=max(0,cos(a))*1
        if j==7:z=1476
        if j==8:z+=8*cos(a)
        wg=mix('chest','neck',[.14,.2,.25,.26,.26,.24,.35,.68,.8][j])
        row.append(vtx(s*x,y,z,wg))
    band(rot(prev,12),rot(row,12),vv,(j+1)/9,[k for k in range(24) if k<10 or k>=14] if j==3 else ());prev=row;vv=(j+1)/9
throat=row
for s in (1,-1):
    S=side(s)
    def armweight(x,y,z):
        if x<270:
            m=sat((x-139)/146)
            q=sat((z-1270)/123)
            return mix(mix('chest','collar'+S,.25+q*.71),'arm'+S,m)
        if x<630:
            inner=sat((-y-2)/54)
            u=sat(.50+(x-465)/(144+inner*146))
            return mix("arm"+S,"fore"+S,lerp(smooth(u),u,inner))
        return mix("fore"+S,"hand"+S,smooth((x-666)/64))
    prev=[bodyrows[j][k*s%24] for j,k in [(16,4),(17,4),(18,4),(18,5),(18,6),(18,7),(18,8),(17,8),(16,8),(15,8),(14,8),(14,7),(14,6),(14,5),(14,4),(15,4)]]
    # 4x4 armscye. Narrow luminous piping sweeps out from the shoulder.
    for i in prev:
        x,y,z=V[i]; W[i]=armweight(abs(x),y,z)
    tile('sleeve'+S,175,242)
    vv=0
    stations=[(180,81,91,3),(203,83,88,3),(232,79,85,6),(277,71,75,-4),
    (324,71,74,9),(354,75,78,9),(390,66,68,-7),(421,74,72,8),
    (445,70,71,-6),(466,67,67,3),(489,72,72,7),(519,77,77,-11),
    (552,71,73,10),(557,46,47,4),(563,44,43,0),(597,39,38,0),
    (601,33,32,0),(634,30,28,0),(673,26,22,0),(693,29,22,0),(706,28,21,0)]
    for j,(dx,d,w,r) in enumerate(stations):
        row=[]
        for i in range(16):
            a=i*pi/8
            if i in (3,4):a=1.16+(i-3)*.157
            if i==5:a=1.79
            q=r*(.81*cos(4*a-j*.83)+.59*sin(3*a+j))
            x=dx+r*(sin(a*2+j)+.7*cos(a*3-.7*j))
            if j<3:x+=max(0,sin(a))*(3-j)
            y=-(d+q)*cos(a);z=1362+(w+q)*sin(a)
            if j<4:
                z+=max(0,-sin(a))**2*[15,20,18,7][j]
            if j<=11:
                y+=max(0,cos(a))**2*sat(1-abs(x-464)/140)*11
            if j==12:x+=sin(a)*6
            if j==13:x=max(x,abs(V[prev[i]][0])+3)
            if j>=13 and s<0 and j in (16,17,18):z-=1
            row.append(vtx(s*x,y,z,armweight(x,y,z)))
        t=[.051,.097,.147,.22,.297,.349,.411,.47,.512,.548,.59,.648,.707,.745,.762,.823,.843,.895,.948,.976,1][j]
        band(rot(prev,11),rot(row,11),vv,t,[8] if j<=12 else ())
        prev=row;vv=t
    # palm and thumb saddle
    tile('palm'+S,91,71)
    palms=[]
    for j,(x,d,th) in enumerate([(713,32,20),(733,41,20),(753,43,17),(778,41,14),(792,40,11)]):
        row=[]
        for i in range(12):
            a=pi*i/6
            y=-d*spow(cos(a),.84)
            z=1362+th*spow(sin(a),.72)-max(0,cos(a))*j*.9
            xx=x-max(0,y/40)**2*max(0,j-2)*6
            if j==4:
                y=[-40,-37,-19,1,21,36,39,36,21,1,-19,-37][i]
                z=1359+[0,9,10,11,10,8,0,-8,-10,-11,-10,-9][i]
            row.append(vtx(xx*s,y,z,mix('hand'+S,'fingers'+S,sat((xx-769)/51)*.8)))
        if j==0:ringjoin(prev,row,0,.15)
        else:band(prev,row,vv,.15+.2125*j,lit=[2,3,4] if j==2 and s<0 else (),skip=[11,0] if j in (2,3) else ())
        vv=.15+.2125*j;prev=row;palms.append(row)
    tile('digits'+S,142,68)
    web=[row[0]]+[vtx(s*(790-k),y,1359,mix('hand'+S,'fingers'+S,.37)) for k,y in enumerate([-19,1,21])]+[row[6]]
    for k in range(5):
        if k<4:
            prev=[web[k],row[1+k],row[2+k],web[k+1],row[10-k],row[11-k]]
            x0=[792,793,791,785][k];y0=[-29,-9,11,29][k]
            length=[76,83,76,60][k];spread=[-10,-2,6,14][k]
        else:
            prev=[palms[j][i] for j,i in [(1,0),(1,1),(2,1),(3,1),(3,0),(3,-1),(2,-1),(1,-1)]]
        for j,t in enumerate([.15,.42,.7,.91,1]):
            now=[]
            for i in range(len(prev)):
                a=i*2*pi/len(prev)
                radius=[9.1,8.6,7.5,6.6,4.4][j]*(1 if k<3 else .86)
                if k<4:
                    x=x0+length*t
                    y=y0+t*spread-radius*cos(a)
                    z=1359+radius*sin(a)-t*t*(14+k*1.5)+1.6*sin(t*pi)
                    wt=mix('hand'+S,'fingers'+S,.4+.63*smooth(t*2.6))
                else:
                    x=[751,762,775,786,791][j]-radius*cos(a)
                    y=[-48,-59,-67,-71,-72][j]-radius*.91*cos(a)
                    z=1351-16*t+radius*1.44*sin(a)
                    wt='hand'+S
                now.append(vtx(x*s,y,z,wt))
            n=len(now)
            def du(i):return .212*k+.15*i/n
            for i in range(n):
                q=(i+1)%n
                face((prev[i],prev[q],now[q],now[i]),[(du(i),j*.17),(du(i+1),j*.17),(du(i+1),(j+1)*.17),(du(i),(j+1)*.17)])
            prev=now
        for i in range(1,n-1):
            face((prev[0],prev[i],prev[i+1]),[(du(m),.85+.14*(max(0,m-1)/(n-2))**1.7) for m in (0,i,i+1)])
