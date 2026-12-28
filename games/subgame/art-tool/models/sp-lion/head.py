chart('face',440,400)
X=[0,24,49,72,96,124,155,184,207,231,256]
# horizontal loops, outer cheek and chin contour
Z=[692,729,778,789,802,824,852,877,895,902,905,929,957,969,985,1002,1024,1044,1065,1085,1104]
B=[(124,715,194),(185,732,173),(226,765,156),(238,780,151),(247,793,147),(261,815,144),(267,843,138),(263,874,135),(255,891,138),(249,902,142),(245,913,144),(238,929,146),(231,952,150),(227,967,151),(222,983,151),(216,1000,150),(210,1017,147),(203,1034,146),(191,1052,146),(170,1068,150),(126,1086,161)]
# muzzle and eyes
cz=[[692,693,695,697,700],[729,730,732,737,744],[771,771,778,801,818],[789,789,795,807,827],[810,808,813,816,836],[824,822,827,838,854],[850,848,851,860,871],[878,877,877,882,886],[898,897,895,895,896]]
cy=[[225,224,221,218,215],[286,285,281,275,270],[318,318,314,308,299],[325,325,322,314,304],[335,347,343,326,307],[351,366,358,335,310],[381,376,356,332,308],[384,380,365,322,303],[343,341,331,310,298]]
R=[]; edge={}
for k,z0 in enumerate(Z):
    row={}
    for j in range(-10,11):
        a=abs(j);s=1 if j>=0 else -1; end='.L' if s==1 else '.R'
        if k==3 and a<4:continue
        w,ze,ye=B[k];q=a/10
        x=X[a]*min(1,w/216)+(w-256*min(1,w/216))*q**3
        if k<2:x=w*sin(pi*q*.45)/sin(.45*pi)
        if k>=18:x=mix(x,w*q,.52)
        z=mix(z0,ze,q**3)
        y=304-(304-ye)*(x/w)**2.5 -max(0,z-927)**2*.00192*(1-q**3)
        if k<=8:
            if a<=4:z=cz[k][a];y=cy[k][a]
            else:
                t=(a-4)/6
                z=mix(cz[k][4],ze,t*.45+t*t*.55)
                y=mix(cy[k][4],ye,t**1.9)+14*sin(pi*t)
                if k<=1:y-=12*sin(pi*t)
        if 9<=k<=14:
            h=max(0,1-((a-5)/3)**2)
            if 2<=a<=8:
                z=[894,899+1*h,909+19*h,917+42*h,930+43*h,954+31*h][k-9]+(a-5)*1.5
                y+=[0,3,9,9,7,3][k-9]*h
            elif a<2:
                z=[905,913,930,948,963,982][k-9]
                y+=[20,12,5,1,0,0][k-9]*(1-.22*a)
            else:z=mix([899,906,915,924,938,960][k-9],ze,(a-8)/2)
        weights='head'
        if k<=6:
            if k<=1:
                # chin carried by jaw, with a soft join beside the mouth
                jv=(.37 if k==0 else .86)*(1-smooth((a-2)/7))
                mv=(.0 if k==0 else .23)*smooth((a-1)/3)*(1-smooth((a-4)/5))
            else:
                mv=[0,.14,.43,.77,1,.71,.33,.1,0,0,0][a]*[0,0,.94,1,.94,.6,.21][k]
                jv=(1-mv)*[0,0,1,.5,.02,0,0][k]*(1-smooth((a-3)/3))
            weights=tw('jaw',jv,'mouth'+end,mv,'head',1-jv-mv)
        if 9<=k<=18:
            lid=[0,0,.42,.77,.995,.97,.64,.18,0,0,0][k-8]*[0,.16,.27,.58,.86,1,.89,.6,.26,.08,0][a]
            brow=[0,0,0,0,0,0,.23,.72,.96,.72,.21][k-8]*[0,.04,.24,.61,.9,1,1,.84,.6,.18,0][a]
            weights=tw('lid'+end,lid,'brow'+end,brow,'head',1-lid-brow)
        row[j]=tex(v([s*x,-y,z],weights),.5+j*.05,k/20)
    if R:
        prev=R[-1]
        for j in range(-10,10):
            if k in (3,4) and -4<=j<4:continue
            face(prev[j],prev[j+1],row[j+1],row[j])
    R.append(row)
border=[R[0][j] for j in range(10)]+[R[k][10] for k in range(20)]+[R[20][j] for j in range(10,-10,-1)]+[R[k][-10] for k in range(20,0,-1)]+[R[0][j] for j in range(-10,0)]
# mouth lining, dark pouch & animated tongue
chart('inside',152,87)
lips=[]
for k in [2,3,4]:
    lips.append([R[k].get(i) for i in range(-4,5)])
rows=[]
for k in range(7):
    r=[]
    for j in range(9):
        l,h=lips[0][j],lips[2][j]
        if k==0:i=l
        elif k==6:i=h
        elif k==3 and j in (0,8):i=lips[1][j]
        elif j in (0,8):i=None
        else:
            t=[0,.09,.22,.5,.78,.93,1][k]
            depth=[0,21,53,70,53,21,0][k]*(1-.55*((j-4)/4)**2)
            p=mix(P[l],P[h],t)+[0,depth,0]
            i=v(p,tw(W[l],1-t,W[h],t))
        if i!=None:tex(i,j/8,k/6)
        r.append(i)
    rows.append(r)
for k in range(6):
    for j in range(1,7):
        if k==1 and 2<=j<6:continue
        face(rows[k][j],rows[k+1][j],rows[k+1][j+1],rows[k][j+1])
for a,b in [(0,1),(8,7)]:
    for k in [0,3]:
        face(rows[k][a],rows[k+1][b],rows[k][b])
        face(rows[k][a],rows[k+3][a],rows[k+2][b],rows[k+1][b])
        face(rows[k+3][a],rows[k+3][b],rows[k+2][b])
tongue=blockhole(rows[1:3],2,6)
chart('tongue',98,65)
last=mark(tongue,0)
for k,(wid,dep,ht,weight,rad) in enumerate([(41,303,791,.38,7),(40,318,792,.76,10),(34,331,792,1,10),(22,343,792,1,8)]):
    r=[]
    for i in range(10):
        a=2*pi*(i-2)/10
        r.append(v([wid*sin(a),-dep,ht-rad*cos(a)-2*exp(-(sin(a)*5)**2)],tw('tongue',weight,'jaw',1-weight)))
    mark(r,(k+1)/5);join(last,r);last=r
cap(last,[0,-349,792],'tongue',1)
