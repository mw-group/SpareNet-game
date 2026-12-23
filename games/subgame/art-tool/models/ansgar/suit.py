from loft import *

def trunk(z):
    if z>1150:return mixw('chest','neck',smooth(z,1140,1290)*.78)
    if z>870:return mixw('spine','chest',smooth(z,858,1031))
    return mixw('hips','spine',smooth(z,700,890))
def shirt(neck):
    chart('smock',(6,360,426,396))
    rows=[neck]
    spec=[ # height, halfspan, depth, center, fold
        (1241,101,91,-19,1),(1200,98,94,-15,1),
        (1211,124,106,-12,2),(1176,185,127,-7,2),(1156,186,128,-7,2),
        (1144,174,116,-1,2),(1081,188,124,1,3),(1027,146,111,-1,3),
        (944,132,104,-6,4),(873,148,119,-6,8),(839,146,109,-5,3),
        (831,156,119,-4,1),(811,173,136,-3,1),(789,160,123,-3,1),
        (768,175,137,-2,1),(747,157,121,-1,1),
        (719,166,124,1,5),(638,191,142,7,8),(560,204,147,8,8),
        (541,201,144,8,8),(549,181,118,8,6)]
    for j,(h,w,d,cy,f) in enumerate(spec,1):
        ring=[]
        for i in range(16):
            a=i*pi/8;si=sin(a);co=cos(a)
            z=h;wave=cos(6*a+.43)+.35*cos(3*a+z*.02)
            if j in (3,4,5,6):
                z-=([39,105,101,98][j-3]*max(0,co)**4+([4,38,35,33][j-3])*max(0,-co)**3)
            if j==7:z-=max(0,co)**4*76
            if j==8:z-=max(0,co)**4*29
            if j in (9,10,11):z+=7*sin(3*a+2*j)+5*si
            if 12<=j<=16:z+=9*sin(a+.5)+6*cos(2*a-1.5)+(j-14)*3*sin(a-.45)
            if j>16:z+=12*sin(3*a+1)+6*sin(5*a)-8*co
            x=si*(w+wave*f);y=cy-co*(d+wave*f)
            if 3<=j<=8:y+=smooth(-co,0,1)*24
            if j==6 and i in (3,4,5,11,12,13):z-=13
            wt=trunk(z)
            if j>=17:
                r=[.12,.37,.54,.59,.63][j-17]
                f=smooth(x,-99,99)
                wt={'hips':1-r,'legL':(1-f)*r,'legR':f*r}
            ring.append(vtx((x,y,z),wt))
        rows.append(ring)
    # Cylindrical chart has its seam at center back
    ys=[0,22,60,82,148,168,182,234,286,343,411,440,453,476,500,523,546,573,651,726,745,775]
    def cut(j,i):
        return (5<=j<8 and i in (2,3,4,5,10,11,12,13)) or (12<=j<16 and i==9)
    for j in range(21):
        if j==11:continue
        k=j+2 if j==10 else j+1
        band('smock',close(rows[j][8:]+rows[j][:8]),close(rows[k][8:]+rows[k][:8]),ys[j],ys[k],omit=lambda i:cut(j,i))
    for s,side in [(-1,'L'),(1,'R')]:
        # shoulder hole edge order: anterior, top, posterior, armpit
        hole=[rows[5][s*i] for i in range(2,7)]+[rows[j][s*6] for j in range(6,9)]+[rows[8][s*i] for i in (5,4,3,2)]+[rows[j][s*2] for j in (7,6)]
        for k in hole:
            x,y,z=verts[k]
            w=.06+.32*smooth(abs(x),103,184)
            weights[k]={'arm'+side:w,'chest':1-w}
        sleeve(s,side,hole)
    hems=rows[-1]
    bridge=vtx((0,6,574),{'hips':.42,'legL':.29,'legR':.29})
    for s,side in [(-1,'L'),(1,'R')]:
        opening=[hems[(s*i)%16] for i in range(9)]+[bridge]
        trousers(s,side,opening)
    knot=[rows[j][1] for j in range(12,17)]+[rows[j][2] for j in range(16,11,-1)]
    bell(knot)

def sleeve(s,side,hole):
    name='sleeve'+side
    chart(name,(442 if s<0 else 668,360,216,396))
    rings=[hole]
    # centerline parameter, section radii, drape and rumple
    for j,(t,r,ry,dy,n,fold) in enumerate([
        (50,85,90,0,10,0),(123,75,78,0,10,6),
        (190,69,71,0,10,6),(220,73,76,6,10,8),
        (247,69,68,5,10,6),(265,60,61,0,10,3),
        (275,75,70,0,10,2),(302,76,72,0,10,2),(322,67,64,0,10,1),
        (316,43,46,-1,8,1),(350,39,41,-2,8,0),(406,30,31,-1,8,0),(429,32,32,-1,8,0)]):
        ring=[]
        if j>=1:n=8
        if j in (4,5,9,10):n=7
        for i in range(n):
            a=(i/n-.14)*2*pi
            ca=cos(a);sa=sin(a)
            wav=fold*sin(3*a+j*1.7)
            b=t+wav+(8*sin(a+.3) if j in range(5,10) else 0)
            if not j:b+=18*max(0,-ca)
            bump=[17,33,38,37,31,29,28,27,26,21,16,7,4][j]
            x=175+.537*b+ca*(r+wav)*.844+bump*(1-.26*ca)
            z=1122-.844*b+ca*(r+wav)*.537
            y=-15*max(0,(b-224)/203)+dy+sa*(ry+wav)
            weights_=mixw('arm'+side,'fore'+side,smooth(b,137,308))
            if j==0:weights_=mixw('chest','arm'+side,.68+.12*ca)
            if j==1:weights_=mixw('chest','arm'+side,.96+.04*ca)
            if j>=10:weights_=mixw('fore'+side,'hand'+side,smooth(b,395,455))
            ring.append(vtx((s*x,y,z),weights_))
        rings.append(ring)
    ys=[0,66,135,202,234,265,284,300,330,351,372,405,462,486]
    # Change start at the elbow so inner seam faces the tunic
    strip(name,rings,ys)
    hand(s,side,rings[-1])

def hand(s,side,wrist):
    name='palm'+side
    chart(name,(610 if s<0 else 744,766,124,102))
    rows=[wrist]
    # tangent frame allows the palm and knuckles to curl back in towards the leg
    def new(t,r,d,k=0):
        x=408+.46*t+.854*r+k-9*(t/150)**2
        z=761-.88*t+.52*r
        return vtx((s*x,-16+d-.08*t,z),'hand'+side)
    for j,(t,w,d,off) in enumerate([(22,34,44,0),(54,35,57,2),(83,31,60,5)]):
        row=[]
        for i in range(10):
            a=2*pi*(i-1.5)/10
            r=cos(a)*w+off
            b=sin(a)*d
            if j==2:
                b=30*([0,1,2,3,4,4,3,2,1,0][(i+1)%10]-2)
                r=(1 if i in (9,0,1,2,3) else -1)*(20-abs(b)*.105)+off
            row.append(new(t-(j*.00089*b*b),r,b))
        rows.append(row)
    strip(name,rows,[0,24,56,86],skip=lambda j,i:j==1 and i in (8,9))
    # thumb spring on palm side
    hole=[rows[1][8],rows[1][9],rows[1][0],rows[2][0],rows[2][9],rows[2][8]]
    thumb=[hole]
    key='thumb'+side
    chart(key,(894 if s<0 else 960,682,57,74))
    for t,r,d,rad in [(48,-18,-74,20),(83,-33,-88,17),(110,-37,-85,14)]:
        thumb.append([new(t+rad*(.92 if t==48 else .42)*sin(i*pi/3-2.73),r+rad*cos(i*pi/3-2.73),d+rad*(.50 if t==48 else .90)*sin(i*pi/3-2.73)) for i in range(6)])
    strip(key,thumb,[0,32,62,86])
    cap(key,thumb[-1],new(123,-38,-84),86,97)
    # Joined webs; each digit takes its own arc from the row of knuckles
    root=rows[-1]
    for j in range(4):
        low=(j-2)*30
        length=[84,94,85,64][j]
        b=low+15
        key='digit'+str(j)+side
        chart(key,(878+(j%2)*75,766+(j//2+(0 if s<0 else 2))*65,65,56))
        rim=[root[i%10] for i in (j-1,j,7-j,8-j)]
        rr=[rim]
        for t,k,r in [(.29,6,13.7),(.68,-1,13),(1,-22,10)]:
            ring=[]
            for i,(dr,dd) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
                ring.append(new(82+length*t+dr*(3+7*t),k+dr*r,b*(1+.115*t)+dd*r*.81,-14*t*t))
            rr.append(ring)
        strip(key,rr,[0,24,59,84])
        cap(key,rr[-1],new(85+length,-32,b*1.115,-17),84,95)

def trousers(s,side,hole):
    name='legs'+side
    chart(name,(6 if s<0 else 308,766,139,252))
    rows=[hole]
    for j,(h,cx,cy,w,d,fold) in enumerate([
        (520,94,-4,70,79,3),(458,99,-13,64,69,5),(410,103,-21,64,70,7),
        (380,106,-22,67,68,4),(347,111,-5,57,58,6),(313,112,4,71,69,4),
        (289,113,5,62,59,3),(283,114,5,75,72,2),(226,116,2,73,68,2),
        (211,116,0,69,64,2),(219,116,-2,36,37,0),
        (171,117,-1,32,33,1),(127,118,2,43,42,3)]):
        row=[]
        for i in range(8):
            a=(i-.55)*2*pi/8
            wav=fold*sin(a*3+j*2.3)
            x=cx+(w+wav)*sin(a)
            y=cy-(d+wav)*cos(a)
            z=h+wav+(-7*sin(a+s) if 6<=j<=10 else fold*sin(2*a+.4))
            wt=mixw('leg'+side,'shin'+side,smooth(z,476,315))
            if z<185:wt=mixw('shin'+side,'foot'+side,smooth(z,175,76))
            if j==0:wt=mixw('hips','leg'+side,.8)
            row.append(vtx((s*x,y,z),wt))
        rows.append(row)
    strip(name,rows,[0,42,98,151,182,222,256,282,297,354,366,396,442,485])
    clog(s,side,rows[-1])

def clog(s,side,ankle):
    name='clogs'+side
    chart(name,(155 if s<0 else 457,766,143,252))
    rows=[ankle]
    # Outline follows the last, including the boat-like prow and cambered heel.
    for j,(w,front,back,n) in enumerate([(62,83,75,8),(82,142,91,10),(93,218,96,14),
                                           (97,244,98,12),(96,237,96,12),(86,218,89,12)]):
        row=[]
        for i in range(n):
            a=(i/n-1/n)*2*pi
            if j>1 and i in [0,2]:a*=.69
            ca=cos(a);sa=sin(a)
            y=(back-front)/2-ca*(front+back)*.5
            t=clip01((y*-1-127)/100)
            x=w*copysign(abs(sa)**.78,sa)*(.97+.11*ca)
            if j==0:z=114+23*max(ca,0)**2
            if j==1:z=112+31*max(ca,0)**4
            if j==2:z=105+7*ca+70*max(ca,0)**11
            if j==3:z=68+8*ca+75*max(ca,0)**8
            if j==4:z=37+23*max(0,ca)**6+17*exp(-((y+30)/48)**2)
            if j==5:z=13*max(ca,0)**9+26*exp(-((y+31)/40)**2) if -75<y<10 or ca>.85 else 0
            row.append(vtx((s*(120+x-y*.207),y+.195*x,z),'foot'+side))
        rows.append(row)
    strip(name,rows,[0,28,77,149,184,232,264])
    cap(name,rows[-1],vtx((s*126,-77,5),'foot'+side),264,303)

def clip01(t):return min(1,max(0,t))

def bell(knot):
    chart('bell',(610,878,258,140))
    # Belly projects from the rope knot. Open into a dark throat and back out to the clapper.
    rows=[knot]
    for j,(z,cx,d,w,h,n) in enumerate([
        (804,91,-154,38,38,10),(756,95,-177,31,24,8),(725,98,-184,19,17,8),
        (706,99,-189,43,40,10),(680,100,-193,55,53,12),(626,106,-201,63,62,12),
        (603,109,-208,77,76,12),(588,110,-211,75,75,12),
        (603,110,-208,49,49,10),(616,110,-204,19,18,8),
        (578,110,-212,21,21,8)]):
        ring=[]
        if j>1:n=10 if j in (4,5,6,7) else 7
        for i in range(n):
            a=-i*2*pi/n-pi*.10
            b=w*sin(a);p=-h*cos(a)
            if j==0:ring.append(vtx((cx+b,d+p*.32+.38*b,z-p*.99+.12*b),'hips'))
            elif j==1:ring.append(vtx((cx+b,d+p*.76+.23*b,z-.51*p+.11*b),'hips'))
            else:ring.append(vtx((cx+b,d+p,z+.18*b-.24*p),'hips'))
        rows.append(ring)
    strip('bell',rows,[0,36,64,94,114,138,184,208,222,245,268,295])
    cap('bell',rows[-1],vtx((110,-215,564),'hips'),295,315)
