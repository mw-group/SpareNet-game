import numpy as np, math
from math import sin,cos,radians,pi
V=[];W=[];F=[];UV=[];parts={}
def pt(p,w):
    V.append(tuple(float(t)*.001 for t in p))
    if type(w)==str:w={w:1}
    w={k:v for k,v in w.items() if v>.0001}
    W.append({k:v/sum(w.values()) for k,v in w.items()})
    return len(V)-1
def mix(a,b,q):
    q=min(1,max(0,q))
    return {a:1-q,b:q}
def lerp(x,a,b):return min(1,max(0,(x-a)/(b-a)))
def region(name,x,y,w,h,umin,umax,vmin,vmax):
    parts[name]=(x,y,w,h,umin,umax,vmin,vmax)
region('coat',5,5,625,374,-6,18,117,608)
region('face',5,390,625,315,-16,16,0,800)
region('leg',642,5,376,604,-4,12,579,1180)
region('arm',5,717,327,301,-3,9,188,534)
region('hand',344,717,283,120,-4,12,508,618)
region('fing',344,850,280,63,0,24,0,1)
region('roll',642,622,376,256,-8,8,-1,1)
region('disk',642,892,126,126,-1,1,-1,1)
region('sole',782,892,236,126,-1,1,-1,1)
region('crown',344,926,92,92,-1,1,-1,1)
region('crotch',448,926,80,92,-1,1,-1,1)
region('thumb',540,926,90,92,0,6,0,1)
zones=[]
def face(name,ids,coords):
    F.append(ids);UV.append(coords)
    zones.append(name+('R' if sum(V[i][0] for i in ids)<0 else 'L') if name in ['leg','arm','thumb','fing','hand','sole','disk','bridge'] else name)
def stitch(name,A,B,a,b,start=0,n=1):
    # Two ordered rings. Seam at first point. Allow transitions.
    i=j=0;m=len(A);k=len(B)
    while i<m or j<k:
        f=[A[i%m]];uv=[(start+n*i/m,a)]
        ua=(i+1)/m;ub=(j+1)/k
        if ua<=ub+1.e-7:
            i+=1;f.append(A[i%m]);uv.append((start+n*i/m,a))
        if ub<=ua+1.e-7:
            f.append(B[(j+1)%k]);uv.append((start+n*(j+1)/k,b))
            f.append(B[j%k]);uv.append((start+n*j/k,b));j+=1
        else:
            f.append(B[j%k]);uv.append((start+n*j/k,b))
        face(name,f,uv)
def join(name,rows):
    p=parts[name]
    for (a,ra),(b,rb) in zip(rows,rows[1:]):stitch(name,ra,rb,a,b,p[4],p[5]-p[4])
def cap(name,R,coords=None):
    if coords is None:coords=[(sin(2*pi*i/len(R)),cos(2*pi*i/len(R))) for i in range(len(R))]
    face(name,R,coords)
def spans(name,a,b,t0,t1,start,n,skip=()):
    for i in range(start,start+n):
        if i%n in skip:continue
        face(name,[a[i%n],a[(i+1)%n],b[(i+1)%n],b[i%n]],[(i,t0),(i+1,t0),(i+1,t1),(i,t1)])
def mark(label):
    print(label,len(V),'verts',sum(len(f)-2 for f in F),'tris')
# All dimensions below in rest space millimetres. Rings follow the seams of the garments.
# scanline on painting, height, width radius, front/back extents, corner profile.
trunk=[
(608,831,202,87,102,'fork'),(576,878,208,114,133,'cotton'),(538,938,212,123,146,'cotton'),
(504,995,202,122,136,'cotton'),(493,1012,201,120,126,'cotton'),
(489,1017,223,127,132,'case'),(479,1034,228,136,137,'case'),
(448,1082,227,136,137,'case'),(437,1093,217,127,132,'case'),
(435,1099,188,119,122,'gut'),(427,1106,192,146,134,'hem'),(415,1128,192,149,136,'hem'),
(359,1214,190,155,140,'plate'),(338,1249,191,159,142,'plate'),
(307,1293,197,164,143,'plate'),(269,1352,198,167,142,'plate'),
(228,1403,199,147,132,'plate'),(201,1432,180,105,104,'yoke'),
(188,1445,121,94,97,'yoke'),(181,1451,98,103,89,'collar'),
(169,1477,96,108,89,'collar'),(150,1504,94,110,83,'collar'),(143,1512,91,105,77,'collar'),
(136,1510,80,94,67,'collar'),(117,1494,71,80,60,'neck')]
def torso():
    rings=[]
    for r,(v,z,rx,fr,bk,k) in enumerate(trunk):
        row=[]
        for i in range(24):
            side=1 if i<=12 else -1
            j=min(i,24-i);m=min(j,12-j);back=j>6
            if 13<r<17 and 4<j<8:row.append(None);continue
            dx,dy=sin(m*pi/12),cos(m*pi/12)
            if k in ('plate','hem','case','gut','yoke'):
                t=.44 if k=='yoke' else .89
                dx=dx*(1-t)+t*[0,.301,.579,.765,.911,.978,1][m]
                dy=dy*(1-t)+t*[1,.999,.98,.908,.746,.44,0][m]
            x,y,h=rx*dx,dy*(bk if back else -fr),z
            if k=='fork':
                x=[0,48,94,136,173,195,202][m];y=[.76,.96,1,.93,.75,.43,0][m]*(bk if back else -fr)
                h+= (10 if back else 26)*dy
            if k=='cotton':
                if back and m==0:y-=9
                if r==2 and not back:h+=10*dx;y-=6*sin(4*m)*dx
            if k=='case':
                if m>=3:
                    x+=[0,0,0,-8,6,2,0][m]
                    y+=(1 if back else -1)*[0,0,0,19,16,7,0][m]
                    h+= [-11,-9,4,8][r-5]*min(1,(m-2)*.8)
                if m<2 and not back:y-=5
                if m==2:x-=9
            if r==16 and back:y-=7
            if k=='plate':
                if m==4 and r>13:x-=18
                if m==3 and r>14:y+=10 if back else -10
                h-=(5*dx**3)
            if k=='yoke' and r==18:
                y*=1.09
                h-=6*dx
            if k=='yoke': 
                h-=dx*8 if r==17 else 0
                if m==3 and r==17 and not back:y-=17;h+=9
            if k=='collar':
                h+=dy*(4 if back else -10)
                if r==19 and not back:y*=.92
                if r>=20:h+=4
            if k=='cotton' and r==3 and m>=4:x-=7
            if k=='case' and m>=4:
                x-=[7,27,33][m-4]
            if z<=1000:w=mix('hips','spine',lerp(z,927,1078)*.62)
            elif z<=1099:w=mix('hips','spine',.63)
            elif z<=1250:w=mix('chest','chest2',lerp(z,1120,1320));w={a:t*.83 for a,t in w.items()};w['spine']=.17*(1-lerp(z,1100,1210))
            else:
                w=mix('chest','chest2',lerp(z,1150,1290))
                if r>=19:w=mix('chest2','neck',.17*lerp(h,1440,1510) if r<24 else .68)
                elif j>=3 and j<=9 and r>=14:
                    w=mix('chest2','clavicle.'+('L' if side==1 else 'R'),min(.8,lerp(z,1260,1440)*(.24+.58*lerp(m,3,6))))
            if r<3 and i%12!=0:
                q=[.63,.40,.125][r]*min(1,m*.56)
                w=mix('hips','leg1.'+('L' if side>0 else 'R'),q)
            row.append(pt((x*side,y,h),w))
        if r:spans('coat',rings[-1],row,trunk[r-1][0],v,-6,24,skip=(4,5,6,7,16,17,18,19) if 14<=r<=17 else ())
        rings.append(row)
    return rings
T=torso()
mark('trunk')
def head():
    # Frontal landmarks on portrait with hand-sculpted sagittal depths.
    # v, image elevation, half-width, front to back depth samples across forehead, eyes, cheek, nose, beard
    brow=[
    (216,230,214,[874,877,882,888,906,949,997,1060,1115],1380),
    (253,264,217,[864,871,877,883,893,932,987,1053,1113],1395),
    (284,292,217,[852,858,862,865,877,914,984,1050,1114],1398),
    (303,310,216,[848,862,880,886,886,914,980,1050,1114],1398),
    (322,331,215,[848,876,891,886,891,914,985,1050,1114],1398),
    (344,352,215,[832,875,889,891,890,910,981,1049,1114],1398),
    (365,377,216,[810,860,882,876,877,906,982,1049,1114],1395),
    (386,398,217,[796,823,862,868,874,917,986,1049,1116],1391),
    (409,420,217,[792,810,835,868,887,930,988,1052,1117],1383),
    (427,439,218,[816,833,846,869,898,940,994,1056,1118],1374),
    (442,454,219,[829,829,844,876,897,944,1002,1061,1124],1360),
    (467,478,219,[806,813,824,860,900,956,1002,1063,1125],1347),
    (485,497,219,[819,817,830,858,901,959,1008,1069,1126],1335),
    (501,511,217,[814,816,835,856,902,960,1015,1076,1128],1328),
    (523,534,216,[820,818,835,862,902,962,1018,1084,1130],1324),
    (557,568,212,[790,796,813,844,903,973,1034,1097,1135],1318),
    (600,612,202,[780,786,804,846,920,996,1054,1106,1142],1310),
    (639,654,189,[792,800,820,861,935,1014,1065,1118,1144],1306),
    (673,685,172,[839,849,864,890,958,1046,1096,1132,1150],1303)]
    rows=[]
    def put(x,y,z,w='head'):
        return pt((x*.393,(y-1120)*.39-17,1780-(z-8)*.388),w)
    # rolled rim sweeps down at the temples, dome has a shallow raised spine
    for v,z,rx,f,b,drop in [(7,12,48,1061,1180,0),(20,25,102,999,1230,1),(42,55,162,938,1296,4),
          (77,106,214,881,1361,14),(117,160,245,849,1390,40),(144,186,260,824,1403,84),
          (162,193,276,806,1414,142),(184,215,281,797,1426,169),(198,232,274,812,1419,172),
          (208,238,237,855,1392,157)]:
        row=[]
        for j in range(-16,16):
            i=abs(j);a=j*pi/16
            x=sin(a)*rx
            t=[0,.01,.022,.054,.102,.33,.74,.96,1,1,1,.98,.96,.94,.92,.92,.92][i]
            y=1115-cos(a)*(1115-f if i<8 else b-1115)
            h=z+t*drop
            if v==7:
                x*=1.20
                y=1115+(y-1115)*1.22
            if i<=1 and v<=117:y-=(8 if i==0 else 4);h-=4
            if i in (7,8) and v in (144,162):x*=1.014
            row.append(put(x,y,h))
        rows.append((v,row))
    cap('crown',rows[0][1])
    for v,z,rx,profile,rear in brow:
        row=[]
        for j in range(-16,16):
            i=abs(j);t=lerp(z,518,685)
            if i<=8:
                x=[0,27,51,84,123,159,191,207,218][i]*rx/218
                y=profile[i]
                h=z+(max(0,405-z)*[0,.02,.06,.16,.34,.68,.88,1,1][i] if z<405 else 0)
                h-=t*[0,2,5,10,22,39,47,45,40][i]
                if 411<z<455 and i==2:h-=4
                if 300<z<360 and i==4:h-=5
            else:
                a=(16-i)*pi/16
                x=rx*sin(a);y=profile[-1]+cos(a)*(rear-profile[-1]);h=max(404,z)-40*t
            t=[0,.01,.022,.054,.102,.33,.74,.96,1,1,1,.98,.96,.94,.92,.92,.92][i]
            g=lerp(i,4,7)
            h1=243+t*169
            h2=685-[0,2,5,10,22,39,47,45,40][min(i,8)]
            h=h1+(h2-h1)*((z-230)/455*(1-g)+g*(brow.index((v,z,rx,profile,rear))/18))
            if z<376 and i==4:h-=4
            if z<=331 and i in (2,3,4):y += (4 if z==310 else -2)
            if z==420 and i==2:y+=6
            if 475<=z<=511 and i>=3:y+=2
            if z<400 and i>=5:
                x+=(1-lerp(z,230,400))*[0,0,0,0,0,5,9,13,10,9,6,4,3,2,1,0,0][i]
            w=mix('head','neck',.56*lerp(z,507,680)*lerp(i,4,10))
            row.append(put(x if j>=0 else -x,y,h,w))
        rows.append((v,row))
    rows.append((716,[pt((65*sin(i*pi/16),-17-67*cos(i*pi/16),1511+9*min(1,abs(i)/6)),mix('head','neck',.58)) for i in range(-16,16)]))
    rows.append((799,T[-1][12:]+T[-1][:12]))
    join('face',rows)
head()
mark('head')
# trouser volume, drape above joint, molded kneecap, boot blousing and toe roll
# y source, z, x, y, width, fore, aft, fold amplitude, direction
pants=[
(612,806,100,2,99,119,124,6,-.9),(638,770,103,1,103,119,120,5,.6),
(674,714,110,-4,106,115,115,9,1.7),(709,666,114,-5,102,103,104,8,2.4),
(720,651,115,-8,91,96,95,9,-2.7),(737,628,115,-11,94,102,99,12,-3.2),
(749,615,117,-11,83,94,89,6,-3.1),(758,599,121,-13,83,105,84,0,0),
(782,569,123,-13,80,109,77,0,0),(814,530,127,-12,77,108,73,0,0),
(844,493,130,-7,74,99,76,0,0),(869,469,132,-2,73,93,82,5,.6),
(881,456,133,3,75,80,87,5,.6),(896,429,135,10,80,85,94,7,-1),
(925,379,138,17,86,87,95,14,-2.3),(941,362,138,17,78,81,84,9,-2.3),
(954,341,142,19,80,84,88,9,-1.7),(965,324,145,19,70,73,78,6,-1.6),
(979,307,147,21,81,85,77,5,.3),(993,289,148,22,75,76,72,5,1.9),
(998,281,149,22,65,65,65,3,2.5),(1002,278,149,22,58,61,58,2,2),
(1010,258,151,22,57,61,58,0,0),(1048,193,156,25,48,59,53,4,-.6),
(1068,156,161,24,52,62,55,6,1),(1080,138,163,22,52,73,58,4,.2),
(1096,109,164,21,57,100,62,0,0),(1110,87,165,22,61,156,69,0,0),
(1120,79,165,22,63,198,72,0,0),(1138,53,165,22,66,213,74,0,0),
(1145,36,165,22,68,220,77,0,0),(1150,28,165,22,70,223,79,0,0),
(1163,6,165,22,70,221,79,0,0),(1172,0,165,22,67,216,76,0,0)]
def leg(s,suf,crotch):
    thigh='leg1.'+suf; shin='leg2.'+suf;boot='foot.'+suf;toe='toe.'+suf
    ring=[T[0][i*s%24] for i in range(13)]+crotch
    # -2 is center of the fork
    ring=ring[-2:]+ring[:-2]
    rows=[(580,ring)]
    for r,(v,z,cx,cy,rx,fr,bk,amp,th) in enumerate(pants):
        row=[]
        for i in range(-4,12):
            a=i*pi/8; m=min(abs(i),abs(i-8))
            fx=sin(a);fy=-cos(a)
            shift=amp*(.62*sin(2*a+th)+.55*sin(3*a+th*1.7+s*1.2))
            x=(rx+shift*.66)*fx;y=((fr if fy<0 else bk)+shift*.68)*fy
            h=z+amp*(sin(a+th)+.56*sin(2*a+th+s))
            if v<750:
                if 2<=i<=6:
                    pocket=lerp(v,586,621)*(1-lerp(v,708,720))
                    x+=pocket*[0,7,10,7,0][i-2]
                    y+=pocket*[-2,-16,0,16,2][i-2]
                if i<0 or i>8:x=max(x,5-cx)
                if i in (-3,-4,11) and v<630:h-=12
            if 737<=v<=881 and m<=3 and fy<0:
                dome=min(lerp(v,739,771),lerp(v,880,848))
                y-=dome*[6,13,19,0][m]
                x+=dome*fx*[0,2,4,0][m]
                h+=(-1 if v<813 else 1)*[0,3,12,9][m]*max(0,1-abs(v-813)/100)
            if v>=1080:
                g=lerp(v,1096,1120)
                dx=[0,.58,.88,1,.92,.87,.78,.54,0][abs(i) if i<=8 else 16-i]
                dy=[-1,-.965,-.839,-.62,-.285,.23,.74,.96,1][abs(i) if i<=8 else 16-i]
                x=x*(1-g)+rx*dx*g*(1 if fx>=0 else -1)
                y=y*(1-g)+g*dy*(fr if dy<0 else bk)
                if v>=1110:
                    h-=lerp(v,1100,1120)*(1-lerp(v,1120,1145))*9*max(0,-fy)
                    h+=lerp(v,1115,1150)*(14*max(0,1-abs(y+61)/57)+8*max(0,(-y-166)/57))
            cxx=cx-.132*y if v>=998 else cx
            if v<747 and 2<=i<=6:
                x-=max(0,(5-abs(4-i)*2))*lerp(v,712,693)
            if v<749:w=mix('hips',thigh,lerp(v,546,642)-.13*lerp(v,675,611)*lerp(-fx,.7,1))
            elif v<880:
                w=mix(thigh,shin,.50+.48*max(-1,min(1,(547-h)/(135 if fy<-.4 else 89))))
            elif v<1080:w=mix(shin,boot,lerp(h,231,115)*.85)
            else:
                w=mix(boot,toe,lerp(y,-86,-178))
                if h>108:w=mix(shin,boot,lerp(h,240,112))
            row.append(pt(((cxx+x)*s,cy+y,h),w))
        rows.append((v,row))
    join('leg',rows)
    cap('sole',rows[-1][1],[((V[i][1]+.046)/.149,(s*V[i][0]-.165+.132*(V[i][1]-.022))/.070) for i in rows[-1][1]])
C=[pt((0,y,z),'hips') for y,z in [(36,826),(0,819),(-31,829)]]
for s,suf in [(1,'L'),(-1,'R')]:leg(s,suf,C)
mark('legs')

def arm(s,suf):
    up,lo,hand,cl=['%s.%s'%(k,suf) for k in ['arm1','arm2','hand','clavicle']]
    def at(r,j):return T[r][s*j%24]
    # medial seam (low armpit), moving around toward front of bicep
    opening=[at(13,6),at(13,5),at(13,4),at(14,4),at(15,4),at(16,4),at(17,4),at(17,5),
             at(17,6),at(17,7),at(17,8),at(16,8),at(15,8),at(14,8),at(13,8),at(13,7)]
    rows=[(188,opening)]
    # Hanging sleeve follows the flexion plane, then changes section at the cuff
    for v,cx,cy,z,rx,ry,tilt,fold,phase in [
    (226,211,4,1351,81,99,46,0,0),(248,220,6,1321,85,96,33,1,1),
    (272,225,9,1293,82,89,24,3,.7),(297,235,12,1259,78,87,23,4,.4),
    (337,246,16,1216,73,81,21,7,.1),(351,250,19,1201,75,78,20,5,.6),
    (366,258,19,1178,65,72,17,5,1.8),(383,266,14,1153,78,77,19,8,1.1),
    (397,270,10,1138,69,72,21,5,1.2),(414,284,0,1114,73,77,23,6,.3),
    (429,293,-12,1093,64,71,23,7,2.6),(449,304,-22,1066,68,69,24,6,2.7),
    (468,316,-30,1042,60,62,24,4,3.9),(480,323,-36,1027,62,64,23,4,4.2),
    (493,334,-44,1008,53,56,21,3,4.3),(498,337,-45,1003,47,49,20,1,4),
    (507,341,-49,993,46,50,18,1,4),(524,350,-55,969,43,48,16,0,0),
    (530,353,-57,963,39,43,13,0,0)]:
        row=[]
        for i in range(-3,9):
            a=i*pi/6; p=sin(a);q=-cos(a)
            t=radians(tilt);ff=fold*(sin(3*a+phase+s)+cos(a+phase))
            pocket=7*lerp(v,246,272)*lerp(v,350,333) if 2<=i<=4 else 0
            x=(rx+ff+pocket)*p
            y=(ry+ff*.8)*q
            h=z+x*sin(t)+fold*sin(a+phase*2)*1.6-y*.23*lerp(v,345,422)
            xx=cx+x*cos(t)
            if 340<v<451:
                h=.62*h+.38*(z+x*sin(t)-y*.21)
            if v<300 and p<0:
                xx=max(197+lerp(v,226,340)*7,xx)
                h-=10*abs(p)
            if 226<=v<=337:
                t=lerp(v,337,226)
                h-=max(0,p)*(29*t**1.8)
                xx-=max(0,p)*6*t
                if i in (-3,-2,8):
                    h=[1236,1221,1208,1194,1177][[226,248,272,297,337].index(v)]+(17 if i!=-3 else 0)
                    xx=max(xx,201+lerp(v,226,338)*10)
                    if i!=-3:xx+=4
            if v==226 and i in (0,6):h+=6
            if 300<=v<470 and p<0:
                if i in (-3,-2,8) and v>=351:
                    h=([1152,1136,1119,1104,1088][[351,366,383,397,414].index(v)] if v<=414 else h)+(12 if i!=-3 else 0)
                xx=max(xx,202+18*lerp(v,343,390))
                if v>343:xx=max(xx,223 if v>380 else 214)
            if 337<=v<=449 and p>0:
                xx=(xx+cx+rx*.92*p)*.5
            if v<294:
                f=min(.99,.47+.52*lerp(v,225,287)+.14*p)
                w={up:f,cl:(1-f)*.63,'chest2':(1-f)*.37}
            elif v<489:w=mix(up,lo,lerp(v,298,437))
            else:w=mix(lo,hand,.27*lerp(v,493,530))
            if p<0 and 351<=v<=480:
                xx+=9*p*p*lerp(v,351,387)*lerp(v,480,429)
            row.append(pt((xx*s,y+cy,h),w))
        rows.append((v,row))
    join('arm',rows)
    return rows[-1][1]
def glove(s,suf,base):
    palm='hand.'+suf
    lo='arm2.'+suf
    rows=[]
    # base of the thumb is actually a hole in this surface
    for k,(v,z,cx,cy,rx,ry) in enumerate([(526,954,357,-59,37,42),(544,935,361,-63,35,43),
            (555,915,361,-68,33,45),(577,884,364,-71,32,51),(598,865,366,-73,29,53),(614,851,367,-73,24,52)]):
        R=[]
        for j in range(-4,12):
            x=sin(j*pi/8);y=-cos(j*pi/8)
            t=lerp(k,0,5)
            x=(1-t)*x+t*min(1,max(-1,x*1.37))
            y=(1-t)*y+t*[0,-.5,-.9,-.99,-1,-1,-.91,-.5,0,.5,.92,.99,1,.99,.92,.5][j+4]
            h=z+4*x+t*8*y-4*lerp(k,1,0)-y*9*lerp(k,1,0)
            if j==-3 and k==3:x=-1.04
            w=mix(lo,palm,lerp(z,973,917))
            if k==5:
                w=mix(palm,('index1.' if y<-.48 else 'fingers1.')+suf,.45)
                x*=.84
            R.append(pt(((cx+x*rx-4*y)*s,cy+ry*y,h),w))
        if k:
            for j in range(16):
                if k in (3,4) and j in (1,2):continue
                face('hand',[rows[-1][1][j],rows[-1][1][(j+1)%16],R[(j+1)%16],R[j]],
                     [(j-4,v0),(j-3,v0),(j-3,v),(j-4,v)])
        else:stitch('hand',base,R,508,v,-4,16)
        rows.append((v,R));v0=v
    A,B,D=[r[1] for r in rows[2:5]]
    R=[A[1],A[2],A[3],B[3],D[3],D[2],D[1],B[1]]
    # thumb
    for k,(x,y,z,r) in enumerate([(325,-127,875,17),(317,-132,858,19),(322,-141,832,16),(331,-145,814,12)]):
        ring=[]
        for i in range(6):
            a=(i-.76)*pi/3
            w=mix('thumb1.'+suf,'thumb2.'+suf,[0,.52,1,1][k])
            q=cos(a);d=sin(a)
            if k==0:dx,dy,dz=-.48*q+.60*d,-.36*q-.80*d,.80*q
            elif k==1:dx,dy,dz=-.59*q+.76*d,-.76*q-.59*d,.28*q+.23*d
            else:dx,dy,dz=-.42*q+.87*d,-.90*q-.42*d,-.19*q+.21*d
            ring.append(pt(((x+r*dx)*s,y+r*dy,z+r*dz),w))
        stitch('thumb',R,ring,k/5,(k+1)/5,0,6)
        R=ring
    face('thumb',R,[(3+2.6*sin(i*pi/3),.91+.08*cos(i*pi/3)) for i in range(6)])
    bridges=[pt(((367-4*d)*s,-73+52*d,850+9*d),palm) for d in [-.5,0,.5]]
    palmR=rows[-1][1]
    for finger in range(4):
        i=7+finger
        j=1-finger
        R=([4,5,6,7] if finger==0 else [i-1,i])
        R=[palmR[a] for a in R]+([] if finger==3 else [bridges[finger]])+[palmR[a] for a in ([11,12,13,14,15] if finger==3 else [j,j+1] if finger else [1,2,3])]
        if finger:R.append(bridges[finger-1])
        bone='index' if not finger else 'fingers'
        for k,(x,z,rx,ry) in enumerate([(371,832,16,13),(365,809,15,12),(353,790,14,11),(340,777,10,9)]):
            ring=[]
            for l in range(6):
                a=(l-(.1 if finger==0 else -1.))*pi/3
                xx=x+4-finger*3 +rx*sin(a)
                yy=-112+26*finger+min(0,1-k)*1.7-ry*cos(a)
                h=z+[0,-2,2,10][finger]+rx*sin(a)*[.07,-.2,-.52,-.71][k]
                w=mix(bone+'1.'+suf,bone+'2.'+suf,[0,.49,1,1][k])
                ring.append(pt((s*xx,yy,h),w))
            stitch('fing',R,ring,k*.215,(k+1)*.215,finger*6,6);R=ring
        face('fing',R,[(6*finger+3+2.5*sin(i*pi/3),.936+.061*cos(i*pi/3)) for i in range(6)])
for s,suf in [(1,'L'),(-1,'R')]:
    glove(s,suf,arm(s,suf))
mark('arms and gloves')
def pack():
    rings=[]
    for x,r in [(-232,54),(-226,67),(-211,74),(-185,73),(-164,72),(-147,72),(-139,78),(-112,77),(-104,70),(-89,71),(-70,72),(-46,72),(-23,71),(0,72),(23,71),(46,72),(70,72),(89,71),(104,70),(112,77),(139,78),(147,72),(164,72),(185,73),(211,74),(226,67),(232,54)]:
        ring=[]
        for j in range(-8,8):
            a=j*pi/8;rad=r*(1+.021*sin(a*3+x/120)+.016*cos(5*a))
            ring.append(pt((x,199+cos(a)*rad+10*max(-cos(a),0)**2-9*(x/232)**2,1446+sin(a)*rad*.99-12*(x/232)**2),'chest2'))
        rings.append((x/232,ring))
    join('roll',rings)
    for v,ring in (rings[0],rings[-1]):
        for rad in [.78,.51,.26]:
            inner=[];tc=[]
            for j in range(16):
                a=(j-8)*pi/8
                inner.append(pt(((234-rad*2)*v,190+cos(a)*54*rad,1434+sin(a)*54*rad),'chest2'))
                tc.append((sin(j*pi/8),cos(j*pi/8)))
            prev=1 if rad==.78 else .78 if rad==.51 else .51
            for j in range(16):
                ids=[ring[j-1],ring[j],inner[j],inner[j-1]]
                face('disk',ids,[(tc[k][0]*r,tc[k][1]*r) for k,r in [(j-1,prev),(j,prev),(j,rad),(j-1,rad)]])
            ring=inner
        cap('disk',ring,[(a*.26,b*.26) for a,b in tc])
pack()
# The two keepers on the roll continue into the yoke. Opposite sides of each
# contact patch are cut away before the four walls are stitched in.
for sign,begin,end in [(1,19,20),(-1,7,6)]:
    A=[T[r][sign*j%24] for r,j in [(16,10),(16,9),(17,9),(17,10)]]
    B=[3527+ii*16+jj for ii,jj in [(begin,1),(end,1),(end,0),(begin,0)]]
    for f in (A,B):
        k=next(i for i,q in enumerate(F) if set(q)==set(f))
        for arr in (F,UV,zones):del arr[k]
    stitch('bridge',A,B,0,1,0,4)
mark('complete')
# omit the two unused control points inside the thumb openings
ids=sorted({i for f in F for i in f}); remap={i:k for k,i in enumerate(ids)}
V=[V[i] for i in ids]; W=[W[i] for i in ids]; F=[[remap[v] for v in f]for f in F]
