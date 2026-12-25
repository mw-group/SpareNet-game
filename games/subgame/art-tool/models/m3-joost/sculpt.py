"""Joost. Continuous control cage in mm. Coordinates across, forward, up."""
import math,os
from math import cos,sin,pi,sqrt
import bpy,bmesh,numpy as np
from collections import Counter, defaultdict
import rig
P=[];W=[];T=[];UV=[];G=[]
# Top left corner and extent of each chart, in texels
boxes={'face':(6,6,460,368),'mane-1':(476,6,154,275),'mane1':(640,6,154,275),
 'nape':(804,6,214,172),'ear-1':(804,188,102,93),'ear1':(916,188,102,93),
 'cap':(6,384,500,138),'crown':(516,384,164,138),'collar':(476,291,204,83),
 'jacket':(6,532,545,324),'oar':(496,866,522,83)}
for s in (-1,1):
 for label,box in [('boot',(690,291,159,231)),('trouser',(6,866,235,152)),('arm',(561,532,224,192)),('hand',(561,734,224,122)),('thumb',(496,959,78,59)),('sole',(672,959,168,59))]:
    x,y,w,h=box;boxes[label+str(s)]=(x+(s>0)*(w+10),y,w,h)

def v(p,w):
    P.append(tuple(p));W.append({w:1} if isinstance(w,str) else w)
    return len(P)-1
def tri(tag,*a):
    ids,uv=zip(*a)
    if len(set(ids))<3:return
    T.append(ids);UV.append(uv);G.append(tag)
def quad(tag,a,b,c,d,flip=None):
    if flip is None:flip=math.dist(P[a[0]],P[c[0]])>math.dist(P[b[0]],P[d[0]])
    if flip:tri(tag,a,b,d);tri(tag,b,c,d)
    else:tri(tag,a,b,c);tri(tag,a,c,d)
def bridge(tag,a,b,ya,yb,close=True,xb=None,xa=None):
    # Stitch contours of unequal resolution
    if close:a=a+a[:1];b=b+b[:1]
    if xa is None:xa=np.linspace(0,1,len(a))
    if xb is None:xb=np.linspace(0,1,len(b))
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        A=(a[i],(xa[i],ya));B=(b[j],(xb[j],yb))
        dx=xa[i+1] if i<len(a)-1 else 10
        dy=xb[j+1] if j<len(b)-1 else 10
        if abs(dx-dy)<.00001:
            quad(tag,A,(a[i+1],(dx,ya)),(b[j+1],(dy,yb)),B)
            i+=1;j+=1
        elif dx<dy:tri(tag,A,(a[i+1],(dx,ya)),B);i+=1
        else:tri(tag,A,(b[j+1],(dy,yb)),B);j+=1
def disk(tag,rings,mid,radii):
    for i,row in enumerate(rings):
        def pt(j,i=i,row=row):
            a=j*2*pi/len(row)
            return (row[j%len(row)],(.5+.5*radii[i]*sin(a),.5-.5*radii[i]*cos(a)))
        if i:
            for j in range(len(row)):quad(tag,prev(j),prev(j+1),pt(j+1),pt(j))
        prev=pt
    for j in range(len(row)):tri(tag,pt(j),pt(j+1),(mid,(.5,.5)))
def sat(x):return min(1,max(0,x))
def mix(a,b,k):return a+(b-a)*k
def part(a,b,k):
    k=sat(k)
    return {a:1-k,b:k}
def headpoint(x,y,u):
    return (x*.722,46+(1400-u)*.707,1940-y*.765)
# Control contours in front / profile space. Starting at the hairline,
# bending around the orbital rims, nose, moustache and lower lip.
front=[
([0,45,75,110,139,164,184,204,230,264],[181,176,174,175,181,190,202,217,235,255],[1100,1101,1106,1112,1122,1136,1160,1190,1240,1290]),
([0,40,69,101,130,158,184,202,233,279],[254,226,217,224,246,276,305,322,328,338],[1088,1086,1080,1092,1113,1140,1186,1227,1260,1304]),
([0,32,62,94,125,150,176,202,227,258],[309,299,292,286,296,324,354,370,368,370],[1089,1124,1130,1140,1153,1178,1203,1243,1269,1320]),
([0,34,51,82,113,138,160,202,226,247],[361,358,353,350,355,369,376,391,393,402],[1064,1117,1126,1121,1136,1183,1202,1245,1272,1316]),
([0,41,58,85,119,146,176,208,226,250],[391,394,389,395,393,389,399,412,420,424],[970,1003,1091,1125,1141,1162,1200,1243,1271,1321]),
([0,48,72,88,118,154,186,211,231,257],[431,426,431,439,417,412,419,442,453,464],[953,967,1037,1116,1115,1140,1180,1234,1261,1320]),
([0,41,67,86,123,159,187,211,239,275],[478,475,464,466,451,453,457,476,493,493],[972,996,1076,1112,1124,1150,1196,1221,1251,1330]),
([0,35,72,109,143,175,197,217,247,297],[506,497,492,501,515,518,503,516,522,532],[1010,1003,1001,1016,1087,1130,1172,1195,1226,1314]),
([0,31,66,103,144,174,198,227,257,304],[541,535,533,522,534,543,520,544,555,564],[1024,1014,1011,1037,1084,1132,1188,1180,1210,1290]),
([0,37,75,109,157,185,221,241,280,319],[570,570,560,541,555,568,560,570,582,604],[1015,1023,1038,1070,1081,1116,1143,1140,1188,1264]),
([0,51,93,126,172,207,250,271,303,337],[645,634,631,632,618,635,626,617,637,644],[956,965,991,1014,1041,1056,1089,1137,1185,1248]),
([0,52,95,133,176,208,254,275,307,328],[749,737,729,737,729,715,704,692,683,672],[934,955,1008,994,1016,1053,1106,1168,1195,1279]),
([-16,43,87,134,180,201,231,258,282,300],[827,808,795,809,791,769,757,737,709,692],[988,1025,1075,1058,1090,1135,1176,1208,1297,1348]),
([-36,26,74,111,155,182,210,238,252,269],[861,854,820,833,820,800,764,749,711,700],[1075,1121,1199,1154,1195,1283,1301,1334,1377,1406]),
]
# Hair wrapped around the back. Curved rows indexed from front of ear to nape.
side=[
([278,289,290,272,215,121,0],[282,315,354,392,414,435,447],[1352,1409,1477,1544,1607,1640,1657]),
([315,331,327,293,211,119,0],[343,352,362,392,426,451,468],[1365,1436,1499,1562,1632,1669,1686]),
([303,306,318,296,223,121,0],[377,364,377,406,450,478,491],[1371,1441,1517,1581,1648,1698,1710]),
([266,278,298,283,234,128,0],[403,386,404,440,476,505,519],[1362,1441,1513,1576,1653,1695,1702]),
([257,271,292,277,220,111,0],[431,424,444,469,503,523,542],[1354,1440,1519,1577,1636,1686,1694]),
([254,266,295,288,214,115,0],[465,460,485,512,530,553,562],[1352,1440,1517,1586,1639,1676,1699]),
([259,267,282,313,237,127,0],[498,503,530,544,571,575,593],[1362,1438,1497,1590,1650,1706,1718]),
([288,272,284,330,248,138,0],[533,552,568,566,598,616,622],[1380,1438,1488,1574,1662,1686,1705]),
([304,277,275,324,222,113,0],[566,576,585,603,617,651,656],[1383,1425,1488,1579,1634,1650,1683]),
([321,300,286,298,227,120,0],[599,608,621,634,646,671,677],[1368,1434,1522,1567,1609,1646,1662]),
([328,318,312,295,235,124,0],[619,636,650,664,673,682,704],[1340,1442,1520,1563,1613,1649,1669]),
([307,306,295,268,201,110,0],[648,673,685,691,695,708,714],[1366,1441,1524,1562,1612,1630,1643]),
([292,277,251,228,188,92,0],[683,701,711,714,713,719,729],[1400,1466,1512,1550,1585,1607,1615]),
([252,242,217,186,148,76,0],[706,716,726,730,733,741,745],[1438,1477,1519,1546,1569,1579,1587])]
def coords(i,j):
    s=1 if j>=0 else -1;k=abs(j)
    x,y,u=(front[i][b][k] if k<10 else side[i][b][k-10] for b in range(3))
    if k and k<10:x=s*x+front[i][0][0]*max(0,1-k/3)
    elif k:x*=s
    if i<=2:
        rise=[0,17,33,51,65,78,87,91,85,73,59,48,35,22,12,6,0][k]*(1 if s<0 else -.16)
        y+=rise*[1,.32,.07][i]
        if i==0 and k<10:u+=max(0,rise)*.37
    if i==0 and k>=6:y=min(y,coords(1,j)[1]-36)
    if i==1 and k>=9:y=min(y,coords(2,j)[1]-17)
    if i==0:y-=21*sat((11-k)/5)
    if i==13:y-=([0,-2,15,0,-2,11,0,7,2,10,1,6,0,4,1,4,0][k])
    return x,y,u
fy=[0,.115,.18,.258,.32,.39,.457,.515,.57,.62,.717,.82,.92,1]
def head():
    rows=[]
    for i in range(14):
        line=[None]*32;rows.append(line)
        for j in range(-15,17):
            if abs(j)==11 and 3<i<8:continue
            line[j]=v(headpoint(*coords(i,j)),'head')
        if not i:continue
        for j in range(-16,16):
            a=min(abs(j),abs(j+1))
            if a in (10,11) and 3<i<=8:continue
            tag='face' if a<8 else 'mane'+str(1 if j>=0 else -1) if a<13 else 'nape'
            def node(l,k):
                if tag=='face':x=.5+k/16
                elif tag=='nape':x=(k%32-13)/6
                else:x=(abs(k)-8)/5
                return rows[l][k],(x,fy[l] if tag=='face' else l/13)
            quad(tag,node(i-1,j),node(i-1,j+1),node(i,j+1),node(i,j))
    # The raised helix and the recessed bowl of each ear grow from one oval opening
    for s in (-1,1):
        chain=[(3,11)]+[(i,12) for i in range(3,9)]+[(8,11)]+[(i,10) for i in range(8,2,-1)]
        rim=[rows[i][j*s] for i,j in chain]
        loops=[rim]
        for level in (0,1):
            edge=[];loops.append(edge)
            for j in range(len(rim)):
                a=j*2*pi/len(rim)
                t=sin(a);h=cos(a)
                x=335+44*t+9*h+(8 if level else 0)
                u=1437+72*t+12*h-(26 if level else 0)
                y=481-85*h
                if level:x-=12*t;u-=20*t;y+=21*h
                edge.append(v(headpoint(s*x,y,u),'head'))
        disk('ear'+str(s),loops,v(headpoint(s*307,486,1410),'head'),[1,.82,.57])
    # Six targeted bevels to turn the ridge of the nose.
    for i in [4,5]:
        for j in (0,1,-1):
            p=rows[i][j];q=rows[i+1][j]
            xyz=np.array(P[p])*.5+np.array(P[q])*.5
            xyz[1]+=7 if j else 9
            if j:xyz[0]+=3*j
            m=v(xyz,'head')
            for h,f in enumerate(T[:]):
                if p not in f or q not in f:continue
                l=f.index(p);r=f.index(q)
                uv=UV[h]
                new=(m,tuple(np.mean([uv[l],uv[r]],0)))
                pts=list(zip(f,uv));nxt=pts[:]
                pts[l]=new;nxt[r]=new
                T[h],UV[h]=zip(*pts)
                tri(G[h],*nxt)
    cap(rows[0])
    return rows[-1]
def cap(edge):
    # Variable pitch around a low, overhanging bill. Crown displaced over the left ear.
    rows=[edge]
    for i,(rx,rd,cx,cd,cz,roll,pitch,peak) in enumerate([
      (216,223,-7,51,1691,39,66,51),(225,231,-9,53,1712,43,74,54),
      (211,217,-10,50,1721,45,71,41),(259,248,-35,37,1725,57,80,0),
      (277,271,-37,33,1792,54,80,0),(246,238,-29,36,1862,43,48,0),
      (163,167,-5,54,1912,22,20,0)]):
        line=[]
        for j in range(24):
            a=j*pi/12;c=cos(a);t=sin(a)
            p=np.array([cx+rx*t,cd+rd*c+peak*max(c,0)**4,cz+roll*t+pitch*c])
            if i<4:
                f=j*32/24;k=int(f)
                ref=mix(np.array(P[edge[k]]),np.array(P[edge[(k+1)%32]]),f-k)
                brim=max(0,c)**3
                pos=ref+np.array([t*[12,19,4,33][i],c*[14,20,1,34][i]+brim*[55,62,26,1][i],[3,20,29,47][i]+brim*[0,1,0,0][i]])
                p=mix(pos,p,[0,0,.04,.18][i])
            line.append(v(p,'head'))
        rows.append(line)
    def turn(r):return r[len(r)//2:]+r[:len(r)//2]
    for i,(a,b) in enumerate(zip(rows,rows[1:6])):
        y=[1,.86,.77,.68,.53,.29,0]
        bridge('cap',turn(a),turn(b),y[i],y[i+1])
    disk('crown',rows[5:],v((37,81,1940),'head'),[1,.77,.47])
def trunk(z):
    if z<805:return part('hips','spine',(z-703)/102)
    if z<963:return part('spine','chest',(z-805)/158)
    if z<1230:return part('chest','neck',(z-1120)/160)
    return part('neck','head',(z-1220)/118)
def link(s):return 'R' if s>0 else 'L'

ty=[1,.954,.913,.868,.723,.587,.453,.324,.202,.107,.05,0]
def body(beard):
    rows=[]
    # Top of trousers, hem turn, belly, break in the lapel, back yoke, collar.
    for i,(z,rx,rf,rb) in enumerate([
       (553,237,170,177),(612,244,194,186),(602,279,231,210),(642,276,234,206),
       (756,270,242,194),(856,280,261,201),(942,289,271,213),(1036,299,262,222),
       (1128,300,231,227),(1202,276,201,221),(1242,217,178,208),(1255,222,196,207),
       (1273,202,174,167),(1296,176,152,128),(1318,145,133,96)]):
        line=[None]*24;rows.append(line)
        for j in range(-11,13):
            k=abs(j);s=1 if j>=0 else -1
            if 5<k<8 and 6<i<9:continue
            a=k*pi/12
            w=cos(a)
            x=rx*sin(a)
            d=(rf if w>0 else rb)*w
            h=z
            if i<=1:
                if i==0:
                    h-=55*abs(w)**9
                    d*=.92
                if k==2:x*=.93
            if 2<=i<=11:
                if k<=4:
                    # Jacket turns out and down over the jumper
                    edge=[111,108,108,110,112,112,107,102,108,128][i-2]
                    side=[162,158,157,159,162,178,221,191,215,183][i-2]
                    x=[0,edge*.85,edge,side,rx*.862][k]
                    if i==10 and k==4:x=201
                    if i==10 and k==3:x=183
                    d=rf*sqrt(max(.01,1-(x/rx)**2))
                    if k==2:d+=[16,20,21,25,25,24,24,29,33,19][i-2]
                    if k==3:d+=[10,9,9,8,13,30,54,32,54,31][i-2]
                    if k<=1:
                        if i==2:h+=19;d-=16
                        if i==4:d-=11
                        if i==5:d-=4
                    if k==3 and i==8:h+=11
                    if k==3 and i==9:h-=6
                h+=(-9*w if i<9 else -18*w)
                if i==9:h+=14*sin(a)
                if i in [10,11] and k>=4:
                    h-=(26 if i==11 else 39)*sin(a)
                if i==11 and k<=3:h-=17*cos(a)
            if i>=12:
                h-=12*cos(a)
            if 5<=k<=8 and i in (6,7,8,9):
                if i==6:
                    d=[108,52,-32,-93][k-5];x=[245,264,268,244][k-5];h=[962,948,950,977][k-5]
                elif i==9:
                    d=[111,51,-42,-95][k-5];x=[226,247,246,221][k-5];h=[1197,1219,1223,1205][k-5]
                elif k==5:x=246;d=146 if i==7 else 150
                elif k==8:x=239;d=-130 if i==7 else -132
            wgt=trunk(h)
            if 5<=k<=8 and 6<=i<=9:
                wgt=part('chest','arm'+link(s),.34 if k in (6,7) else .19)
            line[j]=v((s*x,d,h),wgt)
        if 1<=i<=11:
            for j in range(-12,12):
                if 5<=min(abs(j),abs(j+1))<8 and 6<i<=9:continue
                def pt(l,k):return rows[l][k],(.5+np.sign(k)*np.interp(abs(k),[0,2,4,6,9,12],[0,.115,.226,.299,.391,.5]),ty[l])
                quad('jacket',pt(i-1,j),pt(i-1,j+1),pt(i,j+1),pt(i,j))
    def turn(row):return row[len(row)//2:]+row[:len(row)//2]
    for i,(a,b) in enumerate(zip(rows[11:],rows[12:]+[beard])):
        yt=[1,.81,.56,.32,0]
        bridge('collar',turn(a),turn(b),yt[i],yt[i+1])
    crotch=v((0,-2,484),'hips')
    for s in (-1,1):
        top=[rows[0][k*s] for k in range(13)]+[crotch]
        leg(s,top)
        rim=[(6,6),(6,5),(7,5),(8,5),(9,5),(9,6),(9,7),(9,8),(8,8),(7,8),(6,8),(6,7)]
        sleeve(s,[rows[i][s*j] for i,j in rim])
def leg(s,top):
    suffix=link(s)
    prev=top
    for i,(z,cx,rx,f,b) in enumerate([
       (487,131,123,151,139),(431,137,118,147,119),(405,137,111,130,110),
       (380,139,120,138,107),(350,142,99,101,98),
       (346,144,116,119,112),(321,145,123,123,115),(259,146,129,131,119),
       (265,146,99,108,93),(202,146,88,111,87),(170,147,95,131,96),
       (151,148,104,226,103),(108,149,110,270,106),(55,149,111,280,109),
       (43,149,115,286,114),(0,149,116,289,115)]):
        row=[]
        for j in range(10):
            a=j*pi/5;c=cos(a);t=sin(a)
            x=rx*t;d=(f if c>0 else b)*c
            h=z
            if i==0 and j>=6:
                x=max(x,-108);h-=38*abs(t)
            if i<5:h+=sin(a*2+i*.81)*[9,14,17,13,6][i]
            if 5<=i<=8:h+=(10*c-6*t+5*cos(2*a))
            if 9<=i<=11:h-=11*c
            if i>=11:
                if c>=0:
                    d=f*abs(c)**.48
                    x=rx*math.copysign(abs(t)**.64,t)
                else:d=-b*abs(c)**.84
                if i in (11,12):h-=max(0,c)*[14,6][i-11]
                if i==13:h+=7*c
                if i==14:h+=6*c
                if i==15 and j in (2,8):h=10
            if z>=420:wgt=part('leg'+suffix,'hips',(z-433)/168)
            elif z>=240:wgt=part('shin'+suffix,'leg'+suffix,(z-342)/98)
            else:wgt=part('foot'+suffix,'shin'+suffix,(z-85)/105)
            row.append(v((s*(cx+x+d*.125),d,h),wgt))
        name=('trouser' if i<5 else 'boot')+str(s)
        y=([0,.24,.46,.64,.83,1] if i<5 else [0,.06,.14,.3,.37,.48,.56,.71,.805,.866,.91,1])
        j=i if i<5 else i-5
        def turn(r):return r[len(r)//2:]+r[:len(r)//2]
        bridge(name,turn(prev),turn(row),y[j],y[j+1])
        prev=row
    disk('sole'+str(s),[row],v((158*s,74,6),'foot'+suffix),[1])
def sleeve(s,rim):
    suffix=link(s)
    # Inner elbow to front to upper outside, around the back.
    prev=rim
    for i,(cx,cd,z,r,dep,angle) in enumerate([
        (320,-7,1114,128,143,.97),(368,-10,1023,109,124,.82),
        (408,-10,949,100,93,.63),(422,-12,918,105,94,.61),
        (436,-12,887,94,87,.58),(447,-13,874,108,100,.55),
        (493,-11,803,102,96,.53),(497,-8,788,100,92,.51),
        (489,-4,801,70,66,.50),(505,5,768,62,58,.53)]):
        row=[]
        for j in range(10):
            a=j*pi/5+.37;t=-cos(a);f=sin(a)
            dx=t*r;d=dep*f
            dz=sin(2*a+.4)*[2,8,16,15,10,8,5,4,0,0][i]
            x=cx+dx*cos(angle)+dz*sin(angle)
            h=z+dx*sin(angle)-dz*cos(angle)
            if i==0:h+=t*21
            if s>0 and i==8 and j in (0,1,9):x-=6;h+=5
            if s>0 and i in (6,7) and j in (0,1):h-=7
            if s>0 and i in (6,7) and j==0:x-=7;d+=14
            if i==0 and j==0:x+=74
            if s<0 and i>=5:x+=24*sat(-t)*sat((i-4)/2)
            w=part('arm'+suffix,'fore'+suffix,[0,.12,.41,.62,.83,.87,1,1,1,1][i])
            if i==0:w=part('chest','arm'+suffix,.68)
            if i>=8:w=part('fore'+suffix,'hand'+suffix,.09 if i==8 else .37)
            if i>=1:
                skin=[0,.37,.27,.27,.255,.25,.22,.21,.21,.20][i]*sat((.22-t)*.93)*(1 if s>0 else sat((z-806)/140))
                w={k:val*(1-skin) for k,val in w.items()}
                w['chest']=skin
            row.append(v((s*x,d+cd,h),w))
        y=[0,.145,.33,.47,.555,.625,.697,.865,.91,.965,1]
        bridge('arm'+str(s),prev,row,y[i],y[i+1]);prev=row
    hand(s,row)
def hand(s,wrist):
    name='hand'+link(s)
    tag='hand'+str(s)
    x0,y0,w,h=boxes[tag]
    boxes[tag]=(x0,y0,w,65)
    # Radiating from the wrist, with thumb set into the radial side of the palm.
    rings=[wrist[-2:]+wrist[:-2]]
    for i,(cx,z,rwid,thick) in enumerate([(513,731,72,46),(536,691,88,48),(550,649,80,42)]):
        row=[];rings.append(row)
        for k in range(10):
            j=min(k,9-k)
            f=(j-2)*.5
            side=(1 if k>=5 else -1)*(1-.32*f*f)
            x=cx+side*thick*.91-f*4
            h=z+side*thick*.42+f*f*(i*7)-f*6
            d=24+f*rwid-8*side
            row.append(v((x*s,d,h),part('fore'+link(s),name,.81 if i==0 else 1)))
    for i in range(3):
        for k in range(10):
            if k==4 and i<2:continue
            def pt(l,k):return (rings[l][k%10],(k/10,l/3))
            quad(tag,pt(i,k),pt(i,k+1),pt(i+1,k+1),pt(i+1,k))
    thumb=[rings[0][4],rings[1][4],rings[2][4],rings[2][5],rings[1][5],rings[0][5]]
    for i,(x,d,h,rad) in enumerate([(487,134,694,28),(481,148,639,23)]):
        row=[]
        for j in range(6):
            a=pi*j/3-1.05
            row.append(v((s*(x-rad*cos(a)),d-rad*.88*sin(a),h-rad*.51*sin(a)+rad*.19*cos(a)),name))
        bridge('thumb'+str(s),thumb,row,i*.38,.38*(i+1));thumb=row
    bridge('thumb'+str(s),thumb,[v((472*s,141,614),name)],.76,1)
    last=rings[-1]
    for k in range(4):
        label='finger'+str(s)+'_'+str(k)
        boxes[label]=(x0+k*58,y0+75,50,47)
        base=[last[k],last[k+1],last[8-k],last[9-k]]
        row=[]
        longest=[588,570,563,573][k]
        center=24+(k-1.5)*41
        for j in range(4):
            q=1 if j>=2 else -1
            d=center+(18 if j in (1,2) else -18)
            row.append(v(((558+24*q-5*abs(k-2))*s,d-q*6,longest+32+q*3),name))
        bridge(label,base,row,0,.59)
        tips=[]
        for j in range(4):
            q=1 if j>=2 else -1
            d=center+(14 if j in (1,2) else -14)
            tips.append(v(((537+14*q-5*abs(k-2))*s,d-q*5,longest-q*4+1),name))
        bridge(label,row,tips,.59,.79)
        quad(label,*[(p,([0,.25,.5,.75][j],[1,.79,.79,1][j])) for j,p in enumerate(tips)])
def oar():
    prev=None
    ys=[0,.051,.27,.36,.41,.905,.94,.986,1]
    for i,(z,xr,dr) in enumerate([(4,49,12),(21,68,16),(362,69,17),(439,51,18),(494,26,19),(1801,21,20),(1878,32,24),(1929,34,27),(1940,23,20)]):
        row=[]
        for j in range(6):
            a=j*pi/3+pi/6
            row.append(v((424+xr*sin(a),161-.028*z+dr*cos(a),z),'root'))
        if i:
            a=prev[3:]+prev[:3];b=row[3:]+row[:3]
            bridge('oar',a,b,ys[i-1]*.96+.02,ys[i]*.96+.02)
        else:bridge('oar',[v((424,161,4),'root')],row[3:]+row[:3],0,.02)
        prev=row
    bridge('oar',row[3:]+row[:3],[v((424,107,1940),'root')],.98,1)
def relax():
    adj=[set() for p in P];tags=[set() for p in P]
    for f,g in zip(T,G):
        for k in f:
            adj[k].update(set(f)-{k});tags[k].add(g.rstrip('-1'))
    for n in range(8):
        new=list(P)
        for k,(x,d,z) in enumerate(P):
            patch=tags[k]
            factor=0
            if 'arm' in patch and z>872:
                factor=.42*sat((z-872)/82)*sat((413-abs(x))/112)
            if 'arm' in patch and 'jacket' in patch:factor=.62
            if 'jacket' in patch and 'collar' in patch:factor=.39 if n<3 else 0
            if 'ear' in patch and 'mane' in patch:factor=.32 if n<3 else 0
            if 'mane' in patch and 'cap' in patch:factor=.3 if n<2 else 0
            if 'thumb' in patch and n<3:factor=.24
            if 'mane' in patch and n<2:factor=max(factor,.36)
            if 'arm' in patch and 'jacket' not in patch and z>1100:factor=.20 if n<5 else 0
            if 'nape' in patch and n<3:factor=max(factor,.39)
            if 'ear' in patch and 'mane' in patch and n==3:factor=.52
            if (patch=={'hand'} or 'finger' in patch) and n==0:factor=.19
            if factor:new[k]=tuple(mix(np.array(P[k]),np.mean([P[l] for l in adj[k]],0),factor))
        P[:]=new
def tailor():
    for k,(x,d,z) in enumerate(P):
        if 'head' in W[k] and W[k]['head']==1:
            P[k]=(x*1.04,d+13,z-68)
        if 'neck' in W[k]:
            z-=sat((z-1240)/95)*49
            P[k]=(x,d,z)
        if z>620 and z<1240 and 'root' not in W[k] and not 'head' in W[k] and not any(g.startswith(('arm','fore','hand')) for g in W[k]):
            x*=1-.055*sat((abs(x)-210)/50)*sat((986-z)/88)
            d*=1+.18*math.exp(-((z-927)/241)**2)
            P[k]=(x,d,z)
        if any(g.startswith(('arm','fore')) for g in W[k]):
            s=np.sign(x)
            # round the deltoid and put ease on the inside of the sleeve
            x0=abs(x)
            x0+=max(0,1-abs(z-886)/178)*max(0,1-abs(x0-351)/112)*53
            if z>1090:
                z+=sat((z-1090)/88)*(27-34*sat((x0-296)/89))
            P[k]=(s*x0,d,z)
    # Set back the oar-side cuff.
    for k,(x,d,z) in enumerate(P):
        if x>0 and ('armR' in W[k] or 'handR' in W[k] or 'foreR' in W[k]):
            f=sat((1030-z)/214)
            P[k]=(x,d-107*f-22*sat((837-z)/110),z)
            wt=W[k]
            if 'foreR' in wt or 'handR' in wt:
                hand=wt.get('handR',0)
                amt=sat((x-319)/119)*.98
                r=.30
                target={'chest':.36,'armR':.43,'foreR':.21*(1-hand),'handR':.21*hand}
                W[k]={g:mix(wt.get(g,0),a,amt) for g,a in target.items()}

        if ('armR' in W[k] or 'armL' in W[k]) and 270<abs(x)<368 and z<999:
            a,h,c=P[k];P[k]=(a+np.sign(a)*6*sat((999-z)/60),h,c)
        if W[k].get("handR",0)>0 or "handL" in W[k]:
            a,h,c=P[k]
            sg=1 if x>0 else -1
            t=sat((792-z)/100)
            angle=(.90 if sg>0 else -.57)*t
            cx=516;u=abs(x)-cx;e=d-19
            P[k]=(sg*(cx+u*cos(angle)+e*sin(angle)+t*(47 if sg>0 else 14)),h-e+e*cos(angle)-u*sin(angle),c)
def resolve():
    adj=[set() for p in P];tags=[set() for p in P]
    for f,g in zip(T,G):
        for k in f:
            adj[k].update(set(f)-{k});tags[k].add(g)
    # Let the heavy cloth hang out over the hips, and draw the hem upwards at the spine.
    for k,(x,d,z) in enumerate(P):
        if 'root' in W[k]:continue
        scale=1+.106*sat((z-390)/222)*sat((1380-z)/263)
        if x>0:scale=1+(scale-1)*sat((600-x)/290)
        x*=scale
        if 'jacket' in tags[k]:
            if z>600:
                x*=1+.105*sat((abs(d)-81)/90)*sat((z-591)/182)*sat((1180-z)/175)
            z+=sat((752-z)/129)*sat((z-530)/65)*(-36+51*sat((55-d)/269))
            if 630<z<980:
                d*=1+.056*sat((abs(d)-95)/110)*sat((981-z)/137)
            if z<890 and z>599:
                x*=1+.051*sat((890-z)/119)*sat((z-599)/65)
        if "arm1" in tags[k] and "jacket" not in tags[k]:
            if x<358 and 885<z<993:x+=11
            d-=38*sat((d-23)/66)*sat((x-297)/83)*sat((z-810)/114)
        if 'arm-1' in tags[k] and 840<z<940 and x>-366:x-=9
        if 'jacket' in tags[k] and 876<z<951 and abs(d)<75:x*=.924
        if 'arm1' in tags[k] or 'arm-1' in tags[k]:
            k0=math.exp(-((abs(x)-340)/81)**2-(d/101)**2-((z-954)/78)**2)
            z-=40*k0
            if x<0 and z<851:x+=8*sat((851-z)/52)
            if x>0:
                cuff=sat((904-z)/104)*sat((z-689)/75)
                d+=cuff*85-37*math.exp(-((z-859)/59)**2)*sat((d+99)/86)*sat((x-386)/47)
                wt=W[k]
                if 'foreR' in wt and 'chest' in wt:
                    t=cuff*.62
                    W[k]={g:a*(1-t)+t*(g=='chest') for g,a in wt.items()}
        P[k]=x,d,z
    # Diffuse per-bone influences across the shoulder (including inside the armhole)
    for step in range(6):
        w2=W[:]
        for k,(x,d,z) in enumerate(P):
            tag=tags[k]
            if not ('jacket' in tag or 'arm1' in tag or 'arm-1' in tag):continue
            factor=.55*sat((abs(x)-185)/108)*sat((508-abs(x))/107)*sat((z-737)/93)*sat((1251-z)/92)
            if x>0:factor*=.66
            if not factor:continue
            nb=adj[k]
            gs={g for l in nb|{k} for g in W[l]}
            norm=sum(1/(14+math.dist(P[l],P[k])) for l in nb)
            w2[k]={g:mix(W[k].get(g,0),sum(W[l].get(g,0)/(14+math.dist(P[l],P[k])) for l in nb)/norm,factor) for g in gs}
        W[:]=w2
def create(arm):
    body(head());oar();relax();tailor();resolve()
    print('initial',len(P),len(T),Counter(G))
    me=bpy.data.meshes.new('body')
    me.from_pydata([(x*.001,-d*.001,z*.001) for x,d,z in P],[],T)
    me.update()
    info=me.attributes.new('cloth','INT','FACE')
    info.data.foreach_set('value',np.array([list(boxes).index(g) for g in G],np.int32))
    layout=me.uv_layers.new(name='Paint')
    coords=[]
    for g,triuv in zip(G,UV):
        x,y,w,h=boxes[g]
        for a,b in triuv:
            if g=='oar':a,b=b,a
            coords.append(((x+w*a)/1024,1-(y+h*b)/1024))
    layout.data.foreach_set('uv',np.asarray(coords,dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold for e in bm.edges),[([v.index for v in e.verts],len(e.link_faces)) for e in bm.edges if not e.is_manifold][:30]
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    me.update()
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new('body',me)
    bpy.context.scene.collection.objects.link(ob)
    for bone in arm.data.bones:ob.vertex_groups.new(name=bone.name)
    for i,wt in enumerate(W):
        for g,a in wt.items():
            if a>0:ob.vertex_groups[g].add([i],a,'REPLACE')
    rig.bind(ob,arm)
    return ob
