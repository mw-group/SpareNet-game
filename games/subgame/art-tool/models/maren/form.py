"""Maren. Patterns in millimetres, z up. Each loop shares the actual boundary
vertices of its neighbours. Charts are in paint coordinates with v up."""
from math import *
import numpy as np
from collections import Counter
P=[];W=[];F=[];T=[];UV=[]
boxes={}
def pt(x,y,z,w):
    P.append((x,y,z))
    W.append({w:1} if isinstance(w,str) else w)
    return len(P)-1
def sm(x,a,b):
    t=min(1.,max(0.,(x-a)/(b-a)))
    return t*t*(3-2*t)
def mix(a,b,w):
    if isinstance(a,str):a={a:1}
    if isinstance(b,str):b={b:1}
    # Stable order for equally weighted joints in the exported skin.
    return {k:a.get(k,0)*(1-w)+b.get(k,0)*w for k in sorted(set(a)|set(b))}
def side(s):return 'L' if s<0 else 'R'
def name(a,s):return a+side(s)
def loop(a):return a+[a[0]]
def line(a,y,x0=0,x1=1):
    return [(k,(float(x),y)) for k,x in zip(a,np.linspace(x0,x1,len(a)))]
def tri(t,a,b,c):
    if len({a[0],b[0],c[0]})<3:return
    F.append((a[0],b[0],c[0]));T.append(t);UV.append([a[1],b[1],c[1]])
def bridge(t,a,b,skip=(),flip=()):
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        u=(i+1)/(len(a)-1) if i+1<len(a) else 2
        v=(j+1)/(len(b)-1) if j+1<len(b) else 2
        if abs(u-v)<1.e-6:
            if i not in skip:
                if i in flip:
                    tri(t,a[i],a[i+1],b[j+1]);tri(t,a[i],b[j+1],b[j])
                else:
                    tri(t,a[i],a[i+1],b[j]);tri(t,b[j],a[i+1],b[j+1])
            i+=1;j+=1
        elif u<v:
            tri(t,a[i],a[i+1],b[j]);i+=1
        else:
            tri(t,b[j],a[i],b[j+1]);j+=1
def strip(t,rows,ys=None,start=0,end=1):
    if ys is None:ys=range(len(rows))
    for i in range(len(rows)-1):
        a,b=rows[i:i+2]
        bridge(t,line(loop(a),ys[i],start,end),line(loop(b),ys[i+1],start,end))
def disk(t,r,center,mid=(.5,.5),radii=(.5,.5)):
    L=len(r)
    c=(center,mid)
    a=[(k,(mid[0]+radii[0]*sin(2*pi*i/L),mid[1]-radii[1]*cos(2*pi*i/L))) for i,k in enumerate(r)]
    if center is None:
        i,j=0,L-1
        while j-i>=2:
            if i+j>=L-1:tri(t,a[i],a[j-1],a[j]);j-=1
            else:tri(t,a[i],a[i+1],a[j]);i+=1
    else:
        for v,w in zip(a,a[1:]+a[:1]):tri(t,c,v,w)
def power(q,a):return copysign(abs(q)**a,q)
def torso_w(z):
    return mix(mix('hips','spine',sm(z,644,820)),'chest',sm(z,790,955))
def leg_w(s,z):
    return mix(mix(name('foot',s),name('shin',s),sm(z,70,160)),name('leg',s),sm(z,303,450))
def skirt_w(x,z):
    k=sm(z,638,388)*.49
    return mix(torso_w(z),mix(leg_w(-1,z),leg_w(1,z),sm(x,-125,125)),k)
def coat():
    # Radius, front and back depth, level. Cut the side of the upper panels for set-in sleeves.
    sec=[(244,151,177,461),(287,178,200,409),(302,196,212,419),
         (263,180,187,528),(215,162,160,648),(164,129,128,759),
         (171,139,134,785),(165,137,128,842),(177,149,136,865),
         (198,172,135,945),(210,148,121,1028),(175,118,104,1096),
         (202,154,142,1157),(183,132,121,1170),(80,82,82,1137),(62,63,59,1176)]
    rows=[]
    for i,(rx,rf,rb,h) in enumerate(sec):
        r={}
        for j in range(-12,12):
            k=abs(j)
            if 9<=i<=10 and 4<k<8:continue
            a=j*pi/12
            u=sin(a);v=cos(a)
            # Irregular pleats flare from the cinched waist
            a+=.047*sin(a*3+.39) * (i<=4)
            if i<6 and k==1:a*=.67
            d=(.66*cos(a*7+.2)+.36*sin(5*a-.1))*(.068 if i<=5 else .059 if i in (8,9) else .007)
            if k==0 and i<=3:d=-.045
            x=rx*power(sin(a),.94)*(1+d)
            y=-(rf if v>=0 else rb)*power(cos(a),.94)*(1+d)
            z=h
            if i<=4:
                z+=v*13+7*sin(a*3+.7)+(24 if k==0 and i<=2 else 0)
                y+=max(0,4-i)*4
                x+=max(0,4-i)*2.6
            if i in (5,8,9):z+=7*sin(a*5-i)
            if i in (6,7):z+=5*sin(a+.4);y-=4*max(v,0)
            if i==8 and k in (3,9):z+=29
            if i==8 and 4<=k<=8:
                z=931-13*abs(k-6);x*=.84;y*=.93
            if 9<=i<=11 and k in (4,8):
                y*=1.21 if i!=11 else 1.34
            if i==9 and k in (4,8):z+=13
            if i==10:
                z-=16*abs(u);y-=8
            if i==11:
                z-=max(v,0)**5*50
                x*=1+.06*abs(u)
                if k in (5,7):y*=1.57
            if i==12 or i==13:
                z-=(1 if i==12 else .88)*max(v,0)**9*110
                z-=1+8*max(-v,0);z+=12*max(v,0)**2; y+=8*sm(k,0,5)
                if k==0:y=-127 if i==12 else -111
                if k==1:x*=1.12;y-=6
            if i==11 and k<=2:
                y-=(26 if k==0 else 18 if k==1 else 9)
            if i==14:
                z-=max(v,0)**6*28
            if i>=14:y-=5
            if i==15:z=1216-2*v;y-=4; x*=1.02;y*=1.11
            w=skirt_w(x,z)
            if 8<=i<=11:
                w=mix(w,name('arm',x),sm(abs(x),91,207)*[.26,.54,.67,.43][i-8])
            if i>=12:w=mix('chest','neck',(.11,.17,.58,.8)[i-12])
            r[j]=pt(x,y,z,w)
        r[12]=r[-12];rows.append(r)
    for i in range(15):
        for j in range(-12,12):
            if 8<=i<=10 and (4<=j<8 or -8<=j<=-5):continue
            if i==6 and j==2:continue
            def edge(a):
                return [(rows[a][k],(k,a)) for k in (j,j+1)]
            bridge('coat',edge(i),edge(i+1),flip=[0] if j<0 else [])
    for s in [-1,1]:
        path=[(9,4),(10,4),(11,4),(11,5),(11,6),(11,7),(11,8),(10,8),(9,8),(8,8),(8,7),(8,6),(8,5),(8,4)]
        root=[rows[i][s*k] for i,k in path]
        sleeve(s,root)
    telescope([rows[6][2],rows[6][3],rows[7][3],rows[7][2]])
    # Join both legs into a single open waist with a shared inseam.
    r=rows[0]
    front=pt(0,-52,478,skirt_w(0,478))
    back=pt(0,60,479,skirt_w(0,479))
    for s in [-1,1]:
        top=[r[s*j] for j in range(3,13)]+[back,front]+[r[s*j] for j in range(3)]
        leg(s,top)
    return [rows[-1][j] for j in range(-6,18) if j<=11]+[rows[-1][j] for j in range(-12,-6)]
def leg(s,top):
    # Splayed toe, heavy tread, slouched shin and folded trousers
    cuts=[(0,94,231,97),(41,98,233,101),(53,92,223,96),
          (93,90,214,86),(121,84,191,75),(143,69,118,70),
          (168,64,77,70),(285,84,91,81),(301,82,89,83),
          (305,64,68,66),(337,87,98,91),(379,82,95,90),(414,79,83,77)]
    rs=[]
    for i,(h,w,f,b) in enumerate(cuts):
        r=[]
        for j in range(12):
            a=j*pi/6
            u,v=sin(a),cos(a)
            if i<6:
                # Sculpt the ball and toe of the shoe independently from the ankle
                conv=(1,.84,.36,-.13,-.56,-.87,-1)[min(j,12-j)]
                U=(0,.69,.96,.89,.80,.61,0)[min(j,12-j)]*copysign(1,u)
                k=sm(i,2,6)
                v=conv*(1-k)+v*k
                u=U*(1-k)+u*k
            z=h
            if i in (3,4,5):z+=v*4*sin(i*3)-11*max(0,v)**3
            if i in (6,7,8,9):z+=4*sin(a-.6)
            q=(.085*cos(4*a+1.4*s+i)+.08*sin(a*3+i)) if i>=10 else 0
            if i>=10:z+=sin(a*3+i)*10
            y=(b-f)/2-v*(f+b)/2-10*sm(z,120,290)
            x=102+w*u*(1+q)-y*(.125*sm(i,7,1))+(i==10)*4
            if i>=10:y+=q*85
            r.append(pt(s*x,y,z,leg_w(s,z)))
        rs.append(r)
    rs.append(top)
    strip(name('leg',s),rs)
    disk(name('sole',s),rs[0],None)
def arm_w(s,t):
    return mix(mix(name('arm',s),name('fore',s),.5*sm(t,86,334)+.5*max(0,min(1,(t-96)/231))),name('hand',s),sm(t,365,451))
def limb(s,t,u,v,w=None):
    # t along arm, u normal to upper arm in frontal plane, v forward
    x=175+.566*t+.824*u+sm(t,40,290)*(40-9*sm(t,384,554))
    z=1040-.824*t+.566*u
    y=-.11*max(0,t-213)-v
    return pt(s*x,y,z,arm_w(s,t) if w is None else w)
def sleeve(s,root):
    rs=[root]
    for i,(t,w,d) in enumerate([(73,90,92),(119,86,86),(171,83,81),(199,80,80),(228,80,83),(258,76,78),(305,72,73),(311,90,90),(386,87,86),(398,78,77),(385,46,47)]):
        r=[]
        for j in range(10):
            a=2*pi*(j-.33)/10
            u,v=sin(a),cos(a)
            b=.044*sin(a*3+i*2) if i<7 else .013*cos(a*2)
            step=(sin(a*2+i*1.1)*6-11*u) if 1<=i<=5 else 0
            l=t+step+[49,31,12,4,0,0,0,0,0,0,0][i]*max(0,-u)
            wt=arm_w(s,l)
            if i<2:wt=mix(wt,'chest',(.30 if i==0 else .118)*(1-.45*u))
            r.append(limb(s,l,w*u*(1+b)+[18,32,31,23,14,5,0,0,0,0,0][i]*max(0,-u)+[6,3,-1,3,0,1,0,0,0,0,0][i],d*v*(1+b),wt))
        rs.append(r)
    strip(name('arm',s),rs)
    hands(s,rs[-1])
def hands(s,r):
    # Palm oriented inward, knuckles gently turning toward coat.
    rows=[r]
    for i,(t,offset,rad,length) in enumerate([(415,0,32,43),(452,2,35,55),(491,4,31,59),(532,-5,24,54),(561,-27,20,48),(576,-44,16,40)]):
        row=[]
        for j in range(10):
            a=(j-.33)*pi/5
            u,v=sin(a),cos(a)
            l=t-(15*v**2-6*v)*(i>=2)+3*sin(3*a)*sm(i,2,5)
            row.append(limb(s,l,offset+rad*power(u,.84)+.11*length*v,length*power(v,.89)+9+6*sm(i,0,3)))
        rows.append(row)
    tag=name('palm',s)
    for i in range(len(rows)-1):
        bridge(tag,line(loop(rows[i]),i),line(loop(rows[i+1]),i+1),skip=[8,9] if i in (1,2) else [])
    c=limb(s,587,-53,17)
    for j in range(10):
        tri(tag,(rows[-1][j],(j*.1,6)),(rows[-1][(j+1)%10],((j+1)*.1,6)),(c,(.5,6.55)))
    rr=[[rows[i][j] for i,j in [(1,8),(1,9),(1,0),(2,0),(3,0),(3,9),(3,8),(2,8)]]]
    for i,(t,u,v,r) in enumerate([(459,-41,71,20),(489,-59,74,17),(509,-61,68,13)]):
        row=[]
        for j in range(6):
            a=(j-1.8)*pi/3
            row.append(limb(s,t+r*sin(a)*.48,u+r*(sin(a)*.65+cos(a)*.61),v+r*(cos(a)*.79-sin(a)*.53)))
        rr.append(row)
    # Ease the web and first thumb joint into the metacarpals
    for ring,amount in [(rr[0],.29),(rr[1],.23)]:
        tab={j:set() for j in ring}
        for f in F[-132:]:
            for j in f:
                if j in tab:tab[j].update(set(f)-{j})
        for p in ring:
            if tab[p]:
                P[p]=tuple((1-amount)*np.array(P[p])+amount*np.mean([P[m] for m in tab[p]],0))
    strip(name('thumb',s),rr)
    c=limb(s,519,-60,68)
    for j in range(6):
        tri(name('thumb',s),(rr[-1][j],(j/6,3)),(rr[-1][(j+1)%6],((j+1)/6,3)),(c,(.5,3.5)))

def head(neck):
    # Chin, jaw, lip roll, nose undercut, alae, bridge, orbits, brow and hairline.
    # The first seven columns of the half-face give depth across the cheeks.
    sections=[
    # y(portrait), halfwidth, depth at centre to outer edge
    (730,99,[136,134,130,124,120,104,79,42,-4]),
    (703,111,[163,162,158,153,134,109,82,44,-6]),
    (654,120,[165,164,160,154,137,109,82,44,-7]),
    (607,127,[180,179,174,161,140,114,88,47,-8]),
    (556,136,[177,173,168,156,139,117,90,51,-9]),
    (532,141,[200,196,184,159,144,125,98,54,-9]),
    (504,145,[204,201,184,164,152,134,99,55,-10]),
    (473,147,[191,181,168,161,153,133,99,54,-10]),
    (435,148,[181,164,157,157,149,128,91,49,-10]),
    (391,148,[174,160,160,159,150,127,86,46,-10]),
    (348,148,[178,173,171,166,155,134,91,49,-10]),
    (304,149,[182,180,176,169,156,135,99,53,-10]),
    (244,152,[174,173,170,165,153,133,103,55,-10]),
    (176,157,[163,164,163,157,149,135,104,58,-10]),
    (105,162,[161,161,160,154,140,123,98,57,-10])]
    r=[]
    for i,(py,width,depths) in enumerate(sections):
        row=[]
        for j in range(-8,9):
            k=abs(j);s=-1 if j<0 else 1
            x=s*width*[0,.131,.255,.431,.622,.805,.939,1,.976][k]
            z=1198+(730-py)*.575
            y=-depths[k]
            if i<=3:z+=(k/8)**2*[64,57,39,21][i]
            if i==0:z-=4-6*(k/8)
            if i>=11:z-=(k/8)**3*[6,19,37,59][i-11]
            # sweep the wave of the forelock out over the temple
            bang=sm(i,10.2,12.6)*sm(-j,-2,1)*sm(j,-8,-5)
            y-=16*bang
            if j>=5 and i>=11:x+=sm(i,10,12)*sm(i,14,12)*9
            if k==8 and 4<=i<=9:y+=2
            if k==7 and 4<=i<=9:y+=12;x-=s*6
            if i>=9:z=min(z,1480-.37*y-(14-i)*19)
            if j==-6 and i==10: y=-109;z=1422
            row.append(pt(x,y,z,'head'))
        r.append(row)
    for i in range(len(r)-1):
        bridge('face',line(r[i],i,-8,8),line(r[i+1],i+1,-8,8),skip=[0,15] if 4<=i<9 else [14,15] if i==9 else [0,1,14,15] if 10<=i<12 else [],flip=range(8,16))
    base=[r[9][14],r[9][15],r[9][16],r[10][16],r[11][16],r[12][16],r[12][15],r[12][14],r[11][14],r[10][14]]
    windlock(base)
    silver=[r[10][2],r[10][1],r[10][0],r[11][0],r[12][0],r[12][1],r[12][2],r[11][2]]
    wave('silver',silver,[(161,-80,1434,36,25,-.46),(177,-91,1421,30,22,-.48),
                          (194,-77,1413,24,18,-.24),(201,-55,1409,18,15,.04)],(-199,-31,1410),-1)
    for s in [-1,1]:
        # Concha, curved raised rim and lobe are part of the same surface.
        a,b=(15,16) if s>0 else (1,0)
        base=[r[i][a] for i in range(4,10)]+[r[i][b] for i in range(9,3,-1)]
        rim=[]
        for x,y,z in [(148,-36,1295),(145,-45,1309),(146,-51,1331),(148,-54,1355),
                      (151,-50,1369),(157,-42,1379),(170,-29,1380),(181,-19,1373),
                      (187,-14,1355),(184,-15,1333),(175,-20,1312),(162,-26,1297)]:
            rim.append(pt(s*x,y,z,'head'))
        ear=name('ear',s)
        def uv(k,d):
            a=(k-2.45)*pi/6
            return (.5+d*cos(a),.5+d*sin(a))
        for i in range(12):
            j=(i+1)%12
            bridge(ear,[(base[i],uv(i,.5)),(base[j],uv(j,.5))],[(rim[i],uv(i,.365)),(rim[j],uv(j,.365))],flip=[0] if i==5 else [])
        center=pt(s*158,-27,1343,'head')
        for i in range(12):
            j=(i+1)%12
            tri(ear,(rim[i],uv(i,.365)),(rim[j],uv(j,.365)),(center,(.5,.5)))
    # The cut follows the jaw, rolls in under the ears, then flares out to
    # her left. Take density from under the flap to draw the two blown ends.
    sections=[
        [(133,-49,1234),(146,37,1222),(115,88,1230),(87,106,1230),(52,117,1230),
         (0,121,1233),(-45,117,1236),(-74,106,1236),(-97,88,1229),(-121,38,1220),(-129,-53,1234)],
        [(151,-63,1221),(176,-43,1215),(196,-6,1222),(171,96,1227),(110,142,1224),(46,160,1227),
         (-35,156,1230),(-99,143,1224),(-138,102,1227),(-171,11,1228),(-163,-30,1220),(-144,-62,1222)],
        [(229,-60,1231),(216,25,1241),(198,93,1241),(129,157,1243),(60,184,1246),
         (-45,178,1246),(-111,161,1243),(-168,103,1242),(-193,9,1246),(-177,-41,1231)],
        [(198,8,1306),None,(201,104,1294),(115,166,1280),(0,196,1279),
         (-99,174,1280),(-163,116,1286),(-206,28,1277),(-203,4,1304)],
        [(195,14,1361),(214,51,1351),(170,129,1333),(80,179,1317),
         (-48,182,1317),(-132,139,1330),(-181,86,1355),(-192,15,1364)],
        [(182,22,1423),(144,108,1387),(64,178,1353),(-62,178,1353),(-144,108,1387),(-174,22,1423)],
        []]
    for k in range(1,12):
        y=34 if k in (1,11) else 8+157*sin(k*pi/12)-(6 if k in (2,10) else 0)
        sections[-1].append((161*power(cos(k*pi/12),.78),y,1476-.52*y))
    hair=[[pt(*p,'head') if p else None for p in row] for row in sections]
    for i,(b,e) in enumerate(zip([0,1,3,6,9,12],[1,3,6,9,12,14])):
        start=2 if i in (2,3) else 0
        bridge('hair',line(hair[i],i,1,11)[start:],line(hair[i+1],i+1,1,11)[start:])
        for k,j,p,q in [(0,16,0,1),(-1,0,12,11)]:
            m,n=hair[i][k],hair[i+1][k]
            B=(m,(q,i));E=(n,(q,i+1))
            def L(h):return (r[h][j],(p,i+(h-b)/(e-b)))
            for h in range(b,e):tri('hair',L(h),L(h+1),B if h-b<(e-b)/2 else E)
            tri('hair',L(b+ceil((e-b)/2)),B,E)
    # Lower curl grows directly from an opening in the side of the bob.
    base=hair[2][:3]+[hair[3][2]]+hair[4][:3][::-1]+[hair[3][0]]
    curl_sections=[
        [(233,-69,1279),(221,16,1253),(230,72,1285),(236,48,1332),(237,-21,1324)],
        [(249,-63,1263),(232,-2,1258),(249,41,1266),(259,25,1307),(268,-31,1290)],
        [(251,-51,1246),(228,-10,1246),(250,32,1249),(279,11,1271),(275,-28,1253)],
        [(232,-28,1233),(222,-14,1234),(236,16,1238),(245,18,1221),(266,-11,1234),(250,-29,1221)]]
    finish_wave('turn',[base]+[[pt(*p,'head') for p in row] for row in curl_sections],(215,-7,1224))
    jaw=r[0]+hair[0]
    bridge('neck',line(loop(neck),0),line(loop(jaw),1))
    top=r[-1]+hair[-1]
    hat(top)
def windlock(base):
    sweep=[
        [(159,-111,1418),(162,-66,1396),(174,-24,1419),(182,-40,1454),(172,-95,1449)],
        [(180,-115,1384),(170,-79,1366),(187,-49,1386),(205,-56,1424),(196,-107,1416)],
        [(206,-105,1351),(195,-79,1341),(205,-44,1356),(222,-55,1392),(219,-99,1386)],
        [(242,-92,1333),(230,-69,1324),(230,-44,1339),(243,-53,1373),(247,-89,1365)],
        [(274,-73,1331),(263,-53,1319),(261,-36,1333),(263,-44,1360),(270,-73,1358)],
        [(292,-53,1336),(287,-38,1326),(279,-24,1341),(281,-36,1354),(288,-53,1356)]]
    finish_wave('curl',[base]+[[pt(*p,'head') for p in row] for row in sweep],(304,-30,1348))
def wave(tag,base,sections,tip,s=1):
    rows=[base]
    for l,(x,y,z,d,h,slope) in enumerate(sections):
        rr=[]
        yaw=[0,.14,.66,1.29][l]
        for k in range(5):
            a=(k-1)*2*pi/5
            r=h*cos(a)*slope
            depth=h*sqrt(1-slope*slope)
            rr.append(pt(s*(x+r*cos(yaw)-d*sin(a)*sin(yaw)),y+d*sin(a)*cos(yaw)+r*sin(yaw),z-depth*cos(a),'head'))
        rows.append(rr)
    finish_wave(tag,rows,tip)
def finish_wave(tag,rows,tip):
    bridge(tag,line(loop(rows[0]),0),line(loop(rows[1]),1),flip=[len(rows[0])-1])
    strip(tag,rows[1:],range(1,len(rows)))
    end=pt(*tip,'head')
    n=len(rows)-1
    count=len(rows[-1])
    for i in range(count):
        tri(tag,(rows[-1][i],(i/count,n)),(rows[-1][(i+1)%count],((i+1)/count,n)),(end,(.5,n+1)))
def hat(top):
    # Roll front up clear of the face, then sharply extend over nape.
    rows=[top]
    for i,(rx,rf,rb,h,slope) in enumerate([
        (235,220,227,1441,149),(292,284,294,1381,187),(297,288,298,1405,189),
        (254,237,252,1467,163),(202,191,196,1526,80),
        (195,181,185,1561,61),(173,163,167,1592,40),(128,117,123,1637,20),(68,64,64,1661,6)]):
        r=[]
        N=24 if i<7 else (16 if i==7 else 12)
        for j in range(N):
            a=(j-N//2)*2*pi/N
            u,v=sin(a),cos(a)
            b=[.44,1,1,.57,0,0,0,0,0][i]
            x=rx*u*(1+b*.05*sin(3*a+.55))-b*10
            y=-(rf if v>=0 else rb)*v+b*13*u+3
            z=h+slope*v+b*(13*sin(3*a+.55)+9*cos(6*a)+15*u)-b*12
            if v<0:
                x+=b*52*v**3
                z+=b*(27*sin(3*a-1.2)-12)*(-v)**2
                y+=b*26*v**2
            r.append(pt(x,y,z,'head'))
        rows.append(r)
    # anchor the front of the brim over the nose
    rows[0]=top[22:]+top[:22]
    strip('hat',rows)
    disk('crown',rows[-1],pt(0,0,1670,'head'))
def telescope(anchor):
    # tapered brass draw tube in dark leather jacket
    r=[]
    for i,(x,y,h,w) in enumerate([(108,-148,831,19),(115,-154,781,19),(121,-162,758,17),(131,-169,716,23),
        (140,-168,696,33),(169,-185,585,37),(174,-189,566,40),(178,-191,551,38)]):
        row=[]
        for j in range(9):
            a=(j-4.5)*2*pi/9
            dx=w*sin(a);dy=-w*cos(a)
            row.append(pt(x+dx,y+dy,h+.26*dx-.16*dy,torso_w(h)))
        r.append(row)
    bridge('tube',line(loop(r[0]),0),line(loop(r[1]),1),skip=[0,8])
    strip('tube',r[1:],range(1,8))
    # Return the leather keeper directly into the belt panel.
    br=[[r[1][1],r[1][0],r[1][8]],[r[1][8],r[0][8]],[r[0][8],r[0][0],r[0][1]],[r[0][1],r[1][1]]]
    for j in range(4):
        bridge('keeper',line([anchor[j],anchor[(j+1)%4]],0,j,j+1),line(br[j],1,j,j+1))
    disk('glass',r[-1],pt(176,-190,560,'hips'))
    disk('tab',r[0],None)
def make():
    neck=coat()
    head(neck)
    print(len(P),'control points',len(F),'triangles',Counter(T))
