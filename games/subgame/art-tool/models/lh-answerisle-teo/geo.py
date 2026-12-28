# Ring and patch cage for Teo. Dimensions in mm.
import math, numpy as np
from math import sin, cos, pi, exp, sqrt, copysign
tau=2*pi
V=[]; W=[]; F=[]; C=[]; UV=[]
def point(p,w='head'):
    V.append(tuple(p))
    if type(w)==str:w={w:1}
    s=sum(w.values())
    W.append({k:x/s for k,x in w.items() if x>0})
    return len(V)-1
def face(f,c,uv):
    F.append(tuple(f)); C.append(c); UV.append(uv)
def patch(c,grid,u0=0,v0=0,hole=lambda u,v:False):
    for j,(A,B) in enumerate(zip(grid,grid[1:]),v0):
        for i in range(len(A)-1):
            t=i+u0
            if hole(t,j):continue
            face([A[i],A[i+1],B[i+1],B[i]],c,[(t,j),(t+1,j),(t+1,j+1),(t,j+1)])
def tube(c,rows,v0=0,hole=lambda u,v:False):
    patch(c,[list(r)+[r[0]] for r in rows],0,v0,hole)
def rim(grid,u,v,w,h):
    return [grid[v][t] for t in range(u,u+w)]+[grid[t][u+w] for t in range(v,v+h)]+[grid[v+h][t] for t in range(u+w,u,-1)]+[grid[t][u] for t in range(v+h,v,-1)]
def end(c,row,v,center,weight='head'):
    k=point(center,weight)
    for i,t in enumerate(row):
        face([t,row[(i+1)%len(row)],k],c,[(i,v),(i+1,v),(i+.5,v+1)])
def blend(a,b,f):
    return np.array(a)*(1-f)+np.array(b)*f
def sp(x,p=.8):
    return copysign(abs(x)**p,x)
def ga(x):
    return exp(-x*x)
def loop(rows,start,count):
    return [[row[t%len(row)] for t in range(start,start+count+1)] for row in rows]

# Parting, ridge and tips of the two large swept bangs. Rows cover the
# turned-under hem through the crown. Columns run from the part to temple.
bangs=[
[(0,288,1381),(73,282,1367),(156,255,1320),(226,212,1282),(264,160,1276),(283,98,1272)],
[(0,310,1387),(83,309,1366),(165,285,1311),(228,243,1260),(290,177,1258),(317,103,1265)],
[(0,325,1409),(89,340,1402),(170,327,1320),(238,274,1252),(321,218,1258),(354,107,1255)],
[(0,339,1430),(91,368,1442),(179,351,1350),(247,299,1275),(337,227,1278),(366,113,1270)],
[(0,327,1450),(94,356,1480),(192,335,1403),(269,293,1325),(353,225,1317),(372,118,1306)],
[(0,296,1473),(92,320,1501),(203,296,1451),(279,260,1374),(343,191,1346),(366,106,1350)],
[(0,245,1490),(85,265,1510),(187,249,1479),(264,202,1416),(313,146,1379),(346,90,1381)],
[(0,178,1510),(75,197,1522),(153,188,1501),(223,151,1462),(265,106,1431),(302,70,1428)],
[(0,119,1524),(59,129,1531),(113,125,1520),(170,100,1504),(210,72,1481),(228,42,1474)],
[(0,62,1533),(37,70,1536),(74,68,1532),(106,52,1525),(137,41,1514),(154,26,1510)]]
# intermediate control at the flipped end
tips=[(275,131,1274),(306,142,1261),(353,166,1285),(380,169,1321),(398,158,1368),(374,143,1357),(332,119,1373),(286,90,1430),(221,59,1477),(146,33,1511)]
def bang(k,i,s):
    a=bangs[k]
    if i==9:q=tips[k]
    elif i%2==0:q=a[i//2]
    else:
        n=i//2
        q=(9*(np.array(a[n])+a[n+1])-a[max(n-1,0)]-a[min(5,n+2)])/16
    x,y,z=q
    if i==1 and k in range(2,7):y+=10;z+=10
    if i>=6 and k<=1:
        x+= (i-5)*[3,4][k];y+=min(i-5,3)*[5,7][k];z+=14
    d=s*sin(pi*i/10)
    return (x*s+3*d,-y+4*d+(-3 if s<0 and i==9 else 0),z+d*8)
profiles=[ # z xdepth ydepth yoffset
(932,93,84,0),(938,141,152,-34),(964,219,219,-24),
(1009,274,264,-13),(1066,306,288,-8),(1107,316,301,-6),
(1138,315,304,-5),(1169,311,305,-4),(1210,307,304,-2),
(1255,305,299,-1),(1290,300,295,0)]
# lower locks. cheek and nape meet just behind the ears
back=[(932,93,84,0),(940,155,162,4),(953,230,230,20),
 (985,278,285,25),(1038,317,320,28),(1099,344,338,28),
 (1149,353,347,27),(1183,350,350,26),(1206,345,348,25),
 (1219,345,338,24),(1230,349,340,24),
 (1244,354,350,25),(1225,379,371,25),(1219,398,378,25),
 (1254,400,380,25),(1303,387,368,26),(1368,362,341,26),
 (1426,313,297,26),(1470,247,239,27),(1506,167,164,28),(1526,98,100,29)]
def hairback(j,i,s):
    z,r,d,cy=back[j]
    a=math.radians(180-(24-i)*110/14)
    t=i-10
    l=(1-cos(t*pi/2))*.5
    strength=[0,0,6,14,18,14,12,8,4,4,4,6,21,23,19,14,10,8,6,3,1][j]
    # sculpt the locks into an S, alternating the direction of the tips
    turn=[0,0,1,4,2,-1,-2,0,1,1,0,-1,-4,-5,-3,1,4,4,2,0,0][j]
    a+=math.radians(turn*(.9*cos((t-2)*pi/4)+.32*s))
    dr=(l*1.65-1)*strength
    z-=(l-.5)*[0,0,22,30,16,5,0,0,0,0,0,17,40,47,32,20,10,3,0,0,0][j]
    z+=3*s*sin((24-i)*.6)
    if 11<=j<=16:
        z+=ga((t-2)/2)*[9,29,48,32,14,5][j-11]
        dr+=ga((t-2)/1.0)*[0,7,18,11,1,0][j-11]
    return np.array([(r+dr)*sin(a)*s,cy-(d+dr)*cos(a),z])
def hp(j,t):
    s=1 if t>=0 else -1
    i=abs(t)
    if j>=11:
        if i<=10:return bang(j-11,i,s)
        v=hairback(j,i,s)
        if i==11:v=blend(v,bang(j-11,10,s),.25)
        return v
    z,r,d,y=profiles[j]
    a=math.radians(i*7 if i<=10 else 70+(i-10)*110/14)
    if j==0:return (s*r*sin(a),-d*cos(a),z)
    # rounded cheek plane and jaw
    p=np.array([s*r*sin(a),y-d*sp(cos(a),.80),z],float)
    if i<=10:
        p[1]+=8*ga((i-3)/1.65)*ga((j-7.4)/1.2)-7*ga((i-5)/2.8)*ga((j-5)/1.8)
        p[2]+=min(j/3,1)*max(1-j/6,0)*16*(i/10)**2
        if j==10:p[2]+=24*cos(i*pi/10)-10*ga((i-9)/2)
        if j==9:p[2]-=20*(i/10)**2
        if i in (8,9,10) and j>=5:
            p+=np.array([s*14,-9,0])*[.2,1,.32][i-8]*[.2,.72,1,1,.94,1][j-5]
        if i==10 and j>=8:
            p[0]+= [9,12,10][j-8]*s
    elif i<14:
        q=hairback(j,i,s)
        p=blend(p,q, [.07,.28,.65][i-11] if j<8 else [.55,.91,1][i-11])
        if j==8:p[2]=1205
        if j==9:p[2]=1225
        if j==10:p[2]=1239
    else:p=hairback(j,i,s)
    return p
H=[[point(hp(j,t if t<=24 else t-48)) for t in range(48)] for j in range(21)]
def skinhole(t,j):
    return (-1<=t<1 and 5<=j<7) or (10<=abs(t+.5)<14 and j>=4)
patch('face',loop(H[:12],-14,28),-14,hole=skinhole)
patch('nape',loop(H[:12],14,20),14)
patch('temple',loop(H[8:12],10,4),10,8)
patch('templeL',loop(H[8:12],-14,4),-14,8)
patch('fringe',loop(H[11:],-10,20),-10,11)
patch('mane',loop(H[11:],10,28),10,11)
# nose bridge and soft tip
n=[rim(H,-1,5,2,2)]
for x,d,z,h in [(30,319,1138,25),(24,334,1139,18)]:
    n.append([point((x*sin((i-1)*pi/4),-d,z-h*cos((i-1)*pi/4))) for i in range(8)])
tube('nose',n);end('nose',n[-1],2,(0,-338,1139))
for s in (1,-1):
    e=[rim(H,10 if s==1 else -14,4,4,4)]
    if s<0:e[0]=[e[0][(4-i)%16] for i in range(16)]
    for x,y,z,r,h,sl in [(333,-33,1134,72,67,.15),(353,-36,1135,64,63,.28),(370,-35,1135,47,55,.27)]:
        e.append([point((s*(x+sl*r*sin(a)),y+r*sin(a),z-h*cos(a))) for a in [(i-2)*pi/8 for i in range(16)]])
    tube('ear'+str(s),e)
    end('ear'+str(s),e[-1],3,(s*382,-33,1135))
# bridge from crown to rising tufts
top=[point((74*sin(t*tau/24),29-68*cos(t*tau/24),1532+4*cos(t*tau/24))) for t in range(24)]
for i in range(24):
    a=2*i;b=(a+1)%48;c=(a+2)%48
    for f,u in [([H[20][a],H[20][b],top[i]],[(a,0),(a+1,0),(a,1)]),
                ([H[20][b],top[(i+1)%24],top[i]],[(a+1,0),(a+2,1),(a,1)]),
                ([H[20][b],H[20][c],top[(i+1)%24]],[(a+1,0),(a+2,0),(a+2,1)])]:
        face(f,'whorl',u)
mid=point((0,26,1536))
for k,idx in enumerate([0,8,16]):
    base=[top[t%24] for t in range(idx-4,idx+5)]+[mid]
    a0=idx*tau/24
    rows=[base]
    for j,(r,z,w,h) in enumerate([(55,1550,49,32),(82,1581,46,30),(118,1608,38,24),(151,1620,24,16),(178,1623,17.5,14.5)]):
        if k==0:
            x=[-2,6,23,42,59,67][j]
            y=[-10,-18,-26,-34,-42,-46][j]
            z=[1554,1587,1613,1624,1629,1641][j]
            w,h=w*.94,h
        else:
            x=(r if k==1 else -r);y=53+r*.19
            z-= (8 if k==1 else 28)*j/5
        ring=[]
        for i in range(10):
            a=(i-4)*tau/10
            b=[.2,.52,.79,1.03,1.34,1.67][j]
            t=w*sin(a);v=h*cos(a)
            if k==0:
                p=(x+t*cos(b),y-v,z-t*sin(b))
                if j==5:p=(x+t*.12,y-v,min(1644.53125,z-t))
            else:
                sign=1 if k==1 else -1
                p=(x+sign*cos(b)*v,y+sign*t,z-v*sin(b))
            ring.append(point(p))
        rows.append(ring)
    tube('sprout'+str(k),rows)
    end('sprout'+str(k),rows[-1],5, (x+(25 if k!=2 else -25),y,z-4))
print('head',len(V))
# Torso shaped across shoulder saddle, bloused waist, rolled ribbing and scarf
T=[]
baset=[(350,212,158),(383,225,172),(403,219,168),
       (404,260,208),(415,272,222),(442,267,216),(460,264,213),
       (534,237,187),(663,207,165),(760,214,169),(838,204,142),
       (849,160,134),(853,181,155),(883,172,148),(898,155,135),(906,159,135),(914,131,113),(920,92,85)]
def torso(t,j):
    z,r,d=baset[j]
    a=pi*t/10
    # folds
    swing=sin(a*9+.45*sin(3*a)+j*.2)*.6+cos(a*6-j*.28)*.63
    if 3<=j<=9:
        z+=swing*[5,6,6,5,4,2,0][j-3]
        dr=[9,11,10,10,6,2,0][j-3]*swing
        r+=dr;d+=dr
    if j==10:
        z-=ga((cos(a+.08)-1)/.29)*78+ga((cos(a)+1)/.29)*49
        d=146
    if j==9:z-=ga((cos(a+.08)-1)/.29)*47+ga((cos(a)+1)/.29)*24
    if j>=11:
        z-=ga((cos(a+.08)-1)/.29)*[73,74,53,32,21,12,0][j-11]
        z-=ga((cos(a)-(-1))/.29)*[40,42,32,24,12,4,0][j-11]
        z+=sin(a*3)*[7,8,9,5,6,3,0][j-11]
        d+=ga((a+.07)/.5)*[17,32,27,22,14,7,0][j-11]
    if j in (11,12,13):z+=ga((abs(sin(a))-1)/.13)*[9,16,7][j-11]
    if j in (11,12):d+=9
    x=r*sin(a);y=-d*sp(cos(a),.88)
    k=abs(t)
    if 8<=j<=10 and 3<=k<=7:
        x=copysign(([155,167,180],[173,215,228],[158,199,228])[j-8][2-abs(k-5)],t)
        y=([88,51,0],[104,70,0],[91,66,0])[j-8][2-abs(k-5)]*np.sign(k-5)
        if j==8:z+=[69,54,39][2-abs(k-5)]
        if j==10:z+= [1,9,12][2-abs(k-5)]
    w=[0,0,0,.04,.05,.09,.14,.45,.86,1,1,1,1,1,1,1,1,1][j]
    arm=0;head=0;leg=0
    if j<=6:
        f=min(1,(cos(a)+1)*.80)
        leg=[.36,.25,.19,.09,.05,.01,0][j]*(1-f)+[.81,.75,.72,.64,.57,.50,.39][j]*f
        leg*=min(1,abs(x)/65) if f<.5 else 1
        if abs(x)<.01:
            return point((x,y,z),{'hips':1-w-leg,'chest':w,'legL':leg/2,'legR':leg/2})
    if 8<=j<=11:arm=[.27,.34,.28,.04][j-8]*max(0,min(1,(abs(x)-104)/49))
    if j>=14:head=[.08,.2,.32,.58][j-14]
    side='L' if x<0 else 'R'
    return point((x,y,z),{'hips':1-w-leg,'chest':w-head-arm,'head':head,'arm'+side:arm,'leg'+side:leg})
T=[[torso(t,j) for t in range(-10,10)] for j in range(len(baset))]
patch('coat',loop(T,0,20),-10,hole=lambda t,j: 3<abs(t+.5)<7 and 8<=j<10 or (1<=t<3 and 12<=j<15))
# join throat to head
throat=[T[-1][(i+10)%20] for i in range(20)]
a=b=0
while a<20 or b<48:
    if (a+.5)*48<(b+.5)*20:
        face([throat[a%20],throat[(a+1)%20],H[0][b%48]],'neck',[(a,0),(a+1,0),(b*20/48,1)])
        a+=1
    else:
        face([throat[a%20],H[0][(b+1)%48],H[0][b%48]],'neck',[(a,0),((b+1)*20/48,1),(b*20/48,1)])
        b+=1
# knotted kerchief. two tips from the same gathered fold
K=[rim(T,11,12,2,3)]
for x,y,z,r,h in [(112,-163,847,49,47),(126,-187,848,44,40),(134,-201,849,32,31)]:
    K.append([point((x+r*.86*sin(a),y+r*.5*sin(a),z-h*cos(a)),'chest') for a in [(i-1)*tau/10 for i in range(10)]])
tube('knot',K,hole=lambda i,j: i<4 and j>0)
for k in (0,1):
    row=[rim(K,k*2,1,2,2)]
    paths=[[(119,-193,787,31,17),(132,-206,758,38,18),(152,-209,727,34,16),(178,-205,701,19,12),(191,-201,690,10,8)],
           [(178,-171,819,25,17),(201,-177,806,27,17),(212,-189,785,23,14),(222,-195,764,16,11),(269,-122,762,10,8)]]
    for j,(x,y,z,w,d) in enumerate(paths[k][:-1]):
        ring=[]
        for i in range(8):
            a=pi*(i-1)/4
            u=w*sin(a)
            v=d*cos(a)
            b=([.32,.52,.68,.77,.83] if not k else [1.25,1.13,1.04,.96,.92])[j]
            ring.append(point((x+u*cos(b)-v*.42,y+v+u*[.27,.04][k],z+u*sin(b)), 'chest'))
        row.append(ring)
    tube('tie'+str(k),row);end('tie'+str(k),row[-1],4,(x+(22 if not k else 4),y+7,z-20),'chest')
end('knot',K[-1],3,(141,-211,850),'chest')
# cuffs, trousers and plimsolls
crotch=[T[0][10]]+[point((0,y,z),'hips') for y,z in ((-87,302),(0,289),(87,302))]+[T[0][0]]
def leg(s):
    nm='leg'+('L' if s<0 else 'R')
    start=[T[0][(10+s*t)%20] for t in range(11)]+crotch[-2:0:-1]
    start=start[1:]+start[:1]
    L=[start]
    legs=[ # z,x,y,rx,ry
        (318,119,0,105,124),(271,121,-4,103,106),(238,125,-6,95,104),(224,126,-4,94,100),
        (213,126,-4,103,106),(175,127,-3,101,104),(170,127,-4,92,94),(170,128,-4,63,65),
        (141,129,0,62,65),(145,130,0,87,86),(131,130,-2,97,99),
        (102,131,-24,104,130),(84,131,-53,108,156),(48,131,-50,112,162),
        (40,131,-50,115,165),(9,131,-50,114,165),(0,131,-50,106,156)]
    for j,(z,x,y,r,d) in enumerate(legs,1):
        row=[]
        for i in range(14):
            a=(i-.5)*pi/7
            f=cos(a)
            dz=0; dx=0
            if j<5:
                dx=sin(3*a+j*.92)*[0,3,4,6,4][j]
                dz=sin(a*2)*5-((1-sin(a))/2)**5*[0,42,13,0,0][j]
            if j==4:dz*=.25;dx=0
            if 5<=j<=8:dz=sin(a)*(-4)+cos(a)*2
            if j>=10:
                dz+=max(0,f)**2*{10:11,11:13,12:10,13:4}.get(j,0)-max(0,-f)*{10:2,11:5}.get(j,0)
                dx+=4*f
            xx=sp(sin(a),.85 if j>=11 else .97)*(r+dx)
            yy=-sp(f,.82 if j>=11 else .93)*(d+dx)
            weight=min(1,[.4,.74,.92,1][min(j,3)]+sin(a)*.075+f*.11) if j<=2 else 1
            if j==1:weight-=.36*max(0,-sin(a))**7
            row.append(point((s*(x+xx-(.052*yy if j>=10 else 0)),y+yy,z+dz),{nm:weight,'hips':1-weight}))
        L.append(row)
    tube(nm,[r[11:]+r[:11] for r in L])
    ordered=L[-1][11:]+L[-1][:11]
    end('sole'+str(s),ordered,0,(s*131,-50,0),nm)
for s in (-1,1):leg(s)
print('torso legs',len(V))
def arm(s):
    nm='arm'+('L' if s<0 else 'R')
    A=[rim(T,13 if s==1 else 3,8,4,2)]
    if s<0:A[0]=[A[0][(4-i)%12] for i in range(12)]
    # local frame along the sleeve and hand
    def at(d,t,b,w=1):
        q=max(0,min(1,(d-112)/250))
        d+=q*26
        t-=q*65+22*ga((d-242)/83)
        b-=q*56
        a=d*.571-.04*b
        z=800-d*.819+.05*b
        return point((s*(220+a+.821*t),-d*.064+b,z+.57*t),{nm:w,'chest':1-w})
    for j,(d,r,dep,w) in enumerate([(70,86,86,.49),(133,77,83,.82),(196,76,79,.98),(242,78,77,1),(276,83,80,1),(293,80,77,1),(296,67,67,1),(331,68,65,1),(338,55,54,1),(357,54,54,1)]):
        ring=[]
        for i in range(12):
            a=(i-2)*pi/6
            ripple=sin(a*5+j*.75+s*.4)
            dr=ripple*[1,3,5,6,5,3,0,0,0,0][j]
            t=-(r+dr)*cos(a)
            b=(dep+dr)*sin(a)
            dl=[-36,-11,0,0,0,0,0,0,0,0][j]*(-cos(a))**2 if t<0 else [-14,-6,0,0,0,0,0,0,0,0][j]*(-cos(a))**2
            if j<=1 and t<0:dl*=-.36
            if j==0: t+=21*max(0,cos(a))**2
            if j>=1:
                t+=29*max(0,cos(a))**2*ga((d-240)/114)
            if j==0:
                w=.53+.04*cos(a)-.045*sin(a)
            if j==1:
                w=.77+.02*cos(a)+.06*sin(a)
            if j>1:
                w=(.975 if j==2 else 1)-ga((d-258)/92)*.118*(.66-.34*cos(a))
            ring.append(at(d+dl+dr,t,b,w))
        A.append(ring)
    tube(nm,[r[2:]+r[:2] for r in A])
    M=[A[-1][-1:]+A[-1][:-1]]
    for j,(d,r,h) in enumerate([(380,52,63),(411,44,65),(430,31,60)]):
        m=[]
        for i in range(12):
            x,y=[(-1,-.5),(-1,0),(-1,.5),(-.67,1),(0,1),(.67,1),(1,.5),(1,0),(1,-.5),(.67,-1),(0,-1),(-.67,-1)][i]
            if j==2:x*=.69 if abs(y)<1 else .96
            m.append(at(d-6*y*y+3*(-y),x*r+4-j*2,y*h+3))
        M.append(m)
    tube('hand'+nm,M,hole=lambda i,j:i in (10,11) and j in (0,1))
    # thumb
    thumb=[rim(loop(M,0,12),10,0,2,2)]
    for j,(d,u,b,w) in enumerate([(389,-52,-66,22),(413,-62,-78,21),(430,-64,-74,15)]):
        ring=[]
        for i in range(8):
            a=(i-1)*pi/4
            t=-w*sin(a)
            ring.append(at(d-cos(a)*w*[.71,.35,0][j],u+t*.81-cos(a)*w*.55,b-t*.59-cos(a)*w*[.57,.77,.81][j]))
        if j==0:
            for i,p in enumerate(ring):
                V[p]=tuple(blend(V[p],V[thumb[0][i]],.36))
        thumb.append(ring)
    tube('thumb'+nm,thumb);end('thumb'+nm,thumb[-1],3,V[at(438,-61,-70)],nm)
    # fingers with shared webbing at their base
    mid=[M[-1][10]]+[at(425,0,t+3) for t in (-30,0,30)]+[M[-1][4]]
    inner=[M[-1][i] for i in (11,0,1,2,3)]
    outer=[M[-1][i] for i in (9,8,7,6,5)]
    for k in range(4):
        l=[inner[k],mid[k],outer[k],outer[k+1],mid[k+1],inner[k+1]]
        f=[l]; oy=-42+30*k
        for step,(d,t,r) in enumerate([(446,-1,17),(469,-10,15),(479,-17,10)]):
            ring=[]
            for i in range(6):
                a=(i-1)*pi/3
                u=r*sin(a)
                b=-r*.84*cos(a)
                ring.append(at(d+[0,5,-2,-13][k]+u*[.09,.37,.63][step],t+u,oy+b+(k-1.5)*[1,2,3][step]))
            f.append(ring)
        name=nm+'digit'+str(k)
        tube(name,f)
        end(name,f[-1],3,V[at(485+[0,5,-2,-13][k],-22,oy+(k-1.5)*3)],nm)
for s in (-1,1):arm(s)
def clean():
    used=sorted(set(t for f in F for t in f))
    ren={v:i for i,v in enumerate(used)}
    V[:]=[V[i] for i in used]
    W[:]=[W[i] for i in used]
    F[:]=[tuple(ren[t] for t in f) for f in F]
for j in range(5):
    for t,idx in enumerate(H[j]):
        p=V[idx]
        m=max(0,min(1,p[1]/100))*[.44,.41,.36,.20,.05][j]
        W[idx]={'head':1-m,'chest':m}
clean()
# spread edge loops locally where two folds run together
edges=sorted(set(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])))
pos=np.array(V,dtype=float)
# Soften the junction of the yoke, upper sleeve and underarm.
for side in ('armR','armL'):
    # Relax the palm into the thumb pad and the edge of the wrist
    ids={t for f,uv,c in zip(F,UV,C) if c in ('hand'+side,'thumb'+side) for t,(u,v) in zip(f,uv) if v<2}
    temp=pos.copy()
    for i in ids:
        linked=[b if a==i else a for a,b in edges if a==i or b==i]
        temp[i]=blend(pos[i],pos[linked].mean(0),.23)
    pos=temp
    for _ in range(2):
        ids={t:v for f,uv,c in zip(F,UV,C) if c==side for t,(u,v) in zip(f,uv) if v<=3}
        temp=pos.copy()
        for i,j in ids.items():
            linked=[b if a==i else a for a,b in edges if a==i or b==i]
            mean=pos[linked].mean(0)
            temp[i]=blend(pos[i],mean,[.25,.31,.19,.105][j])
        pos=temp
# Round the outer face of the ear.
for s in [-1,1]:
    ids={t:v for f,uv,c in zip(F,UV,C) if c=='ear'+str(s) for t,(u,v) in zip(f,uv) if v in [2,3]}
    for i,j in ids.items():
        a=(pos[i,2]-1135)/65
        pos[i,0]-=s*a*a*11
# A gentle twist through the wrist shows the fingers from the front.
for s,side in [(-1,'armL'),(1,'armR')]:
    for i,wt in enumerate(W):
        if side not in wt:continue
        x,y,z=pos[i]
        r=(x*s-220)*.57-(z-800)*.82
        a=.49*max(0,min(1,(r-285)/125))
        if a==0:continue
        d=.821*(s*x-220)+.57*(z-800)+64
        b=y+.064*r+56
        t=cos(a)*d+sin(a)*b-d
        pos[i]=(x+s*(.821*t+a*12),y-sin(a)*d+cos(a)*b-b,z+.57*t)
for _ in range(7):
    a,b=np.array(edges).T
    d=pos[b]-pos[a];r=np.linalg.norm(d,axis=1)
    for i in np.where(r<8.05)[0]:
        v=d[i]/r[i]*(8.07-r[i])*.5
        pos[b[i]]+=v;pos[a[i]]-=v
pos[pos[:,2]>1510,2]=1510+(pos[pos[:,2]>1510,2]-1510)*134.04296875/(pos[:,2].max()-1510)
V[:]=[tuple(p) for p in pos]
print('final',len(V),sum(len(f)-2 for f in F))
