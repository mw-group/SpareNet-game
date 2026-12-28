"""Retopology cage. Coordinates are in the front plate's units, x right, d back, y down."""
import numpy as np
from math import *
V=[]; F=[]; T=[]; UV=[]; W=[]; charts={}; groups={}
def mark(k):groups[k]=len(V)
def vert(p,w='head'):
    V.append(np.array(p,float))
    if type(w)==str:w={w:1.0}
    W.append({b:f for b,f in w.items() if f>1e-6})
    return len(V)-1
def mix(b,c,a):
    a=max(0,min(1,a));return {b:1-a,c:a}
def blend(w,v,f):
    return {b:w.get(b,0)*(1-f)+v.get(b,0)*f for b in w.keys()|v.keys()}
def smooth(lo,hi,x):
    t=min(1,max(0,(x-lo)/(hi-lo)));return t*t*(3-2*t)
def chart(k,width,height):
    charts[k]=[width,height];return k
def poly(k,indices,uv):
    if len(indices)==4:
        a,b,c,d=[V[i] for i in indices]
        if (a-c)@(a-c)>(b-d)@(b-d):
            indices=indices[1:]+indices[:1];uv=uv[1:]+uv[:1]
    for j in range(1,len(indices)-1):
        F.append((indices[0],indices[j],indices[j+1]))
        UV.append((uv[0],uv[j],uv[j+1]));T.append(k)
def loft(k,rows,sz,closed=True,vs=None,us=None,omit=None):
    chart(k,*sz);n=len(rows[0]);N=n if closed else n-1
    if vs is None:vs=np.arange(len(rows))
    vv=np.array(vs)/vs[-1]
    if us is None:us=np.arange(N+1)
    uu=np.array(us)/us[-1]
    assert len(vv)==len(rows) and len(uu)==N+1
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        assert len(a)==n==len(b)
        for i in range(N):
            if omit and omit(j,i): continue
            ii=(i+1)%n
            poly(k,[a[i],a[ii],b[ii],b[i]],[(uu[i],vv[j]),(uu[i+1],vv[j]),(uu[i+1],vv[j+1]),(uu[i],vv[j+1])])
def trans(k,a,b,sz):
    chart(k,*sz)
    n=len(a);m=len(b);i=j=0
    while i<n or j<m:
        add=(i+1)*m<=(j+1)*n;addb=(i+1)*m>=(j+1)*n
        ids=[a[i%n]];uv=[(i/n,0)]
        if add:i+=1;ids.append(a[i%n]);uv.append((i/n,0))
        if addb:ids.append(b[(j+1)%m]);uv.append(((j+1)/m,1))
        ids.append(b[j%m]);uv.append((j/m,1))
        if addb:j+=1
        poly(k,ids,uv)
def disk(k,rows,sz,rs=None,center=None):
    chart(k,*sz);n=len(rows[0])
    if rs is None:rs=np.linspace(1,.44,len(rows))
    def uv(i,r):return (.5+.5*r*sin(2*pi*i/n),.5-.5*r*cos(2*pi*i/n))
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            l=(i+1)%n
            poly(k,[a[i],a[l],b[l],b[i]],[uv(i,rs[j]),uv(l,rs[j]),uv(l,rs[j+1]),uv(i,rs[j+1])])
    if center!=None:
        for i in range(n):
            poly(k,[rows[-1][i],rows[-1][(i+1)%n],center],[uv(i,rs[-1]),uv(i+1,rs[-1]),(.5,.5)])
    else:poly(k,rows[-1],[uv(i,rs[-1]) for i in range(n)])
def roll(a,i):return a[i:]+a[:i]
def oval(n,x,d,y,w,r,wt):
    return [vert([x+w*sin(i*tau/n),d-r*cos(i*tau/n),y],wt) for i in range(n)]
def head():
    mark('face')
    # Planes around the orbit, raised cheeks, nose, lip and jaw.
    rows=[]
    def slice(y,x,d,back,by=None,dy=None,bx=None):
        if dy is None:dy=[0]*9
        if by is None:by=y
        row=[]
        for i in range(24):
            j=min(i,24-i);s=1 if i<12 else -1
            if j<=8:
                p=s*x[j],d[j],y+dy[j]
            else:
                a=(j-8)*pi/8
                p=s*(x[-1] if bx==None else bx)*cos(a),d[-1]+(back-d[-1])*sin(a), (y+dy[-1])*cos(a)**2+by*sin(a)**2
            row.append(vert(p))
        rows.append(row)
    slice(100,[0,14,28,43,56,69,80,88,93],[-94,-94,-92,-88,-81,-73,-57,-38,-8],85,188,[0,0,1,3,10,16,31,48,61],96)
    slice(131,[0,13,26,40,54,68,78,88,94],[-102,-102,-101,-97,-90,-78,-58,-34,-6],87,193,[0,0,0,1,4,11,18,27,39])
    slice(154,[0,13,25,39,55,67,78,86,91],[-100,-99,-99,-96,-89,-76,-60,-35,-5],88,201,[0,0,-2,-5,-2,1,3,13,10])
    slice(175,[0,12,23,40,55,67,78,86,90],[-103,-101,-102,-101,-93,-77,-61,-37,-6],87,205,[0,0,0,0,0,1,2,3,3])
    slice(189,[0,13,24,40,54,68,78,85,90],[-122,-117,-105,-100,-93,-81,-66,-43,-8],85,211,[0,0,1,1,0,0,0,1,3])
    slice(201,[0,14,25,39,55,68,78,84,88],[-130,-126,-111,-102,-96,-85,-69,-46,-9],82,219,[0,0,0,0,0,0,0,2,5])
    slice(211,[0,14,24,39,55,68,78,84,87],[-126,-123,-115,-110,-98,-85,-70,-48,-10],78,228,[0,-2,0,2,-4,1,2,6,8])
    slice(221,[0,13,25,39,53,66,76,82,84],[-116,-121,-119,-113,-102,-84,-69,-46,-10],72,240,[0,0,0,0,-3,0,1,5,9])
    slice(231,[0,14,25,39,51,64,73,78,80],[-106,-105,-104,-101,-93,-80,-67,-45,-10],64,250,[0,0,-1,-3,-2,1,3,7,8])
    slice(239,[0,14,26,38,51,62,70,74,76],[-107,-106,-104,-99,-92,-79,-65,-44,-10],55,258,[0,0,-1,-2,0,3,5,7,9])
    slice(255,[0,13,24,36,47,55,61,65,67],[-100,-99,-97,-92,-84,-73,-61,-43,-10],46,264,[0,0,0,0,1,2,3,4,3])
    slice(269,[0,11,21,31,39,46,51,55,57],[-86,-85,-83,-78,-72,-62,-53,-40,-10],36,270,[0,0,0,0,0,-1,-1,-2,-2])
    slice(278,[0,9,17,25,31,36,40,44,46],[-64,-63,-62,-59,-55,-50,-43,-32,-9],31,274,[0,0,0,0,-1,-1,-2,-3,-4])
    for k,row in enumerate(rows[:5]):
        for i in range(9,16):
            V[row[i]][2]=[188,194,200,206,212][k]-min(abs(12-i),3)**1.7*[4.5,3.5,3,2.7,1.8][k]
    for row in rows[4:8]:
        for i in (7,-7):
            V[row[i]][0]*=.945
    # ear socket spans rows 3..8 between columns 7..9

    # Rim of the ear socket follows the temporal bone
    border=[(81,-43,206),(82,-40,191),(84,-35,182),(88,-23,179),(91,-8,185),(92,0,192),(91,3,202),(89,4,212),(86,2,221),(83,-5,230),(81,-17,235),(79,-32,233),(80,-39,226),(81,-42,218)]
    for s in (-1,1):
        ring=[rows[i][s*7] for i in (5,4,3)]+[rows[3][8*s]]+[rows[i][s*9] for i in (3,4,5,6,7,8)]+[rows[8][8*s]]+[rows[i][7*s] for i in (8,7,6)]
        for j,(x,d,y) in zip(ring,border):
            V[j]=np.array((x*s,d,y),float)
    loft('visage',[r[-7:]+r[:8] for r in rows],(356,288),False,[0,31,54,75,89,102,113,125,136,145,162,178,195],
            [0,16,29,44,60,77,91,107,123,137,154,170,185,198,214])
    loft('nape',[r[7:18] for r in rows],(275,113),False,[0,9,17,26,34,40,46,52,59,65,76,86,96],
            omit=lambda j,i:3<=j<8 and (i<2 or i>=8))
    mark('ears')
    for s in [-1,1]:
        # 14 point helical rim, concha and lobule
        base=[rows[i][s*7] for i in (5,4,3)]+[rows[3][8*s]]+[rows[i][s*9] for i in (3,4,5,6,7,8)]+[rows[8][8*s]]+[rows[i][7*s] for i in (8,7,6)]
        rim=[(84,-46,206),(87,-45,193),(94,-40,181),(105,-32,180),(113,-22,187),(116,-15,198),(115,-13,209),(112,-13,220),(106,-16,229),(99,-21,235),(90,-30,236),(84,-40,233),(82,-45,226),(82,-47,216)]
        rr=[vert((s*(x+3),d+1,y)) for x,d,y in rim]
        # form disk tipped towards front
        inner=[vert((s*(99+(x-96)*.71),d*.64-20,207+(y-207)*.76)) for x,d,y in rim]
        loft('earback'+str(s),[base,rr],(89,26))
        disk('ear'+str(s),[rr,inner],(52,68),[1,.77],vert((s*99,-30,209)))
    mark('jaw')
    neck=oval(12,0,-3,281,33,33,mix('head','neck',.06))
    trans('underchin',rows[-1],neck,(167,43))
    return rows[0],neck

def headdress(base):
    mark('hair')
    # Front bang curls flow continuously into the side locks
    out=[base]
    for v in range(3):
        rr=[]
        for i in range(24):
            j=min(i,24-i);s=1 if i<=12 else -1
            if j<=8:
                line=[
                  [(0,-109,117),(13,-108,104),(27,-101,99),(43,-98,101),(60,-89,107),(74,-84,123),(82,-72,156),(91,-55,168),(101,-18,172)],
                  [(0,-124,100),(15,-118,88),(30,-107,88),(46,-99,92),(62,-90,100),(78,-89,119),(87,-78,143),(99,-58,156),(103,-20,152)],
                  [(0,-112,76),(15,-108,77),(31,-102,82),(49,-94,91),(65,-85,97),(78,-75,106),(90,-63,115),(96,-43,126),(100,-16,143)]
                ][v]
                if s<0:
                    line=[
                    [(0,-109,117),(15,-110,107),(32,-108,117),(49,-105,127),(69,-99,124),(85,-86,116),(90,-68,145),(105,-54,174),(114,-31,172)],
                    [(0,-124,100),(15,-120,94),(35,-119,104),(52,-115,116),(76,-105,114),(90,-92,96),(98,-74,143),(110,-58,161),(124,-40,153)],
                    [(0,-112,76),(17,-112,73),(36,-108,85),(56,-102,100),(73,-94,103),(83,-86,94),(93,-69,123),(99,-52,140),(106,-24,147)]
                    ][v]
                x,d,y=line[j];p=[s*x,d,y]
            else:
                a=(j-8)*pi/8
                p=[s*[100,104,100][v]*cos(a),-8+[101,110,107][v]*sin(a),[173,161,145][v]+[20,29,40][v]*sin(a)]
            rr.append(vert(p))
        out.append(rr)
    loft('lock',[roll(r,12) for r in out],(491,78),vs=[0,17,39,61])
    mark('wrap')
    cap=[out[-1]]
    for v,(rx,ry,center,front,side,back) in enumerate([(110,117,-1,74,143,191),(116,125,1,62,119,177),(108,115,2,58,90,143),(88,97,0,49,68,104),(58,68,-4,42,49,67)]):
        rr=[]
        for i in range(24):
            j=min(i,24-i);s=1 if i<=12 else -1
            a=(j*pi/16 if j<=8 else pi/2+(j-8)*pi/8)
            h=side+(front-side)*max(0,cos(a))**1.35+(back-side)*max(0,-cos(a))
            h+=[1,1,.8,.45,.15][v]*sin(3*a+s*1.4)*5
            if j<8 and v==0:
                x,d,y=V[out[-1][i]];p=[x*1.04,d-5,y-5]
            else:
                p=[s*rx*sin(a)-v*1.25,center-ry*cos(a),h]
            rr.append(vert(p))
        cap.append(rr)
    loft('wrap',cap,(600,154),vs=[0,10,35,66,103,142],omit=lambda j,i: (1<=j<4 and 3<=i<6) or (j<2 and 11<=i<13))
    top=oval(12,-3,-3,40,32,36,'head')
    trans('top',cap[-1],top,(270,34))
    disk('crown',[top],(55,55),[1],vert((-1,-2,37)))
    mark('daisy')
    # Pin is rooted in a window in the wrap; not a stack of disks.
    socket=[cap[4][4],cap[4][5],cap[4][6],cap[3][6],cap[2][6],cap[1][6],cap[1][5],cap[1][4],cap[1][3],cap[2][3],cap[3][3],cap[4][3]]
    C=np.array([78,-90,86]);N=np.array([.63,-.724,-.295]);N/=np.linalg.norm(N)
    X=np.array([.724,.63,0]);X/=np.linalg.norm(X); Y=np.cross(N,X)
    def fl(i,r,z):
        a=i*pi/12-pi/12
        return vert(C+X*(r*sin(a))-Y*(r*cos(a))+N*z)
    rim=[fl(i,38 if i%3!=2 else 30,8) for i in range(24)]
    rr=[fl(i,34 if i%3!=2 else 28,17 if i%3!=2 else 12) for i in range(24)]
    mid=[fl(i*3+.5,15,18) for i in range(8)]
    trans('daisybase',socket,rim,(148,28))
    k=chart('daisy',126,126)
    def duv(i,r):return (.5+r*sin(i*pi/12),.5-r*cos(i*pi/12))
    center=fl(0,0,29)
    for i in range(24):
        j=(i+1)%24
        poly(k,[rim[i],rim[j],rr[j],rr[i]],[duv(i,.5),duv(j,.5),duv(j,.445),duv(i,.445)])
    for t in range(8):
        i=3*t;j=(t+1)%8
        p=duv(i+.5,.18);q=duv(i+3.5,.18)
        poly(k,[mid[t],rr[i-1],rr[i],rr[i+1],rr[i+2]],[p]+[duv(n,.445) for n in range(i-1,i+3)])
        poly(k,[mid[t],rr[i+2],mid[j]],[p,duv(i+2,.445),q])
        poly(k,[mid[t],center,mid[j]],[p,(.5,.5),q])
    mark('ties')
    # knot extends to a pair of wide, ridged fabric leaves
    a=[cap[2][12],cap[2][11],cap[1][11],cap[0][11],cap[0][12],cap[0][13],cap[1][13],cap[2][13]]
    def knot(d,w,h,y):return [vert([w*sin(i*pi/4),d,y-h*cos(i*pi/4)]) for i in range(8)]
    b=knot(130,21,18,188); c=knot(143,16,16,192)
    loft('knot',[a,b,c],(122,39))
    # use shared centre vertex to split knot
    z=vert((0,146,189))
    for s in [1,-1]:
        ring=[c[i*s] for i in range(5)]+[z]
        rows=[ring]
        for x,d,y,w,t in [(20,158,206,12,9),(33,158,226,21,12),(45,150,251,16,9),(54,147,266,5,5)]:
            r=[]
            for i in range(6):
                a=pi*i/3.-2.28
                l=w*cos(a);r.append(vert((s*(x+l*.91),d-t*sin(a),y-l*.45+(-3 if s<0 else 0))))
            rows.append(r)
        loft('tie'+str(s),rows,(83,80))
        disk('tieend'+str(s),[rows[-1]],(12,12))
def torso(neck):
    mark('torso')
    r=[neck]
    for y,w,d,wt in [(294,32,32,.68),(292,39,39,.66),(311,42,42,.33)]:
        rr=oval(12,0,-2,y,w,d,mix('chest','neck',wt))
        for j in range(12):V[rr[j]][2]+=max(0,cos(j*pi/6))*7 - 4
        r.append(rr)
    loft('collar',[roll(i,6) for i in r],(192,46))
    R=[]
    def band(y,x,d,dy=None):
        if dy==None:dy=[0]*9
        row=[]
        for i in range(16):
            j=min(i,16-i);s=1 if i<8 else -1
            zz=y+dy[j];xx=s*x[j]
            w=blend(mix('spine','chest',smooth(494,376,zz)),{'hips':1},smooth(466,574,zz))
            if zz<360:w=blend(w,{'neck':1},.15*smooth(370,316,zz)*smooth(80,35,abs(xx)))
            if j in (3,4,5) and len(R)<=3:
                w=blend(w,{'arm'+('R' if s>0 else 'L'):1}, [.32,.32,.26,.23][len(R)]*(1 if j==4 else .68))
            row.append(vert((xx,d[j],zz),w))
        R.append(row)
    band(331,[0,31,54,79,108,78,55,31,0],[-58,-55,-49,-34,0,35,47,54,56],[3,0,-6,-4,1,-5,-9,-13,-14])
    band(363,[0,33,58,78,92,77,54,30,0],[-71,-69,-64,-52,0,51,58,61,62],[-4,-4,-2,-7,0,-7,-9,-10,-10])
    band(394,[0,35,60,77,89,77,54,31,0],[-76,-74,-69,-51,0,49,59,65,67],[0,0,0,5,4,4,0,0,0])
    band(425,[0,36,64,77,81,74,54,31,0],[-79,-76,-70,-45,0,40,58,66,68],[0,0,-1,-7,-4,-6,0,0,0])
    band(457,[0,39,67,81,87,80,60,34,0],[-81,-78,-72,-50,1,45,63,70,70],[1,0,3,6,-4,-2,3,4,0])
    band(475,[0,40,69,76,79,73,59,31,0],[-82,-79,-72,-39,0,42,59,64,64],[1,0,-1,0,1,-3,-5,-1,-3])
    band(485,[0,42,73,84,89,83,63,34,0],[-87,-85,-76,-47,0,47,65,73,79])
    band(500,[0,43,75,86,91,85,63,35,0],[-89,-87,-78,-49,1,49,70,80,88],[0,0,0,0,0,1,10,3,0])
    band(512,[0,38,68,81,87,81,62,34,0],[-71,-70,-61,-41,0,44,65,75,78],[0,0,0,0,1,4,11,5,2])
    band(542,[0,38,68,84,91,85,65,34,0],[-69,-69,-59,-39,0,41,66,74,78],[0,0,1,4,2,-1,0,0,0])
    band(565,[0,38,69,86,94,87,68,35,0],[-70,-69,-60,-41,1,43,68,78,80],[0,0,0,-1,-3,-4,-1,0,0])
    band(575,[0,37,66,82,89,82,63,32,0],[-64,-62,-54,-37,0,39,62,71,72])
    band(601,[0,39,68,84,93,87,67,34,0],[-63,-63,-56,-39,0,42,66,74,70],[8,1,0,-6,-10,-6,0,3,10])
    band(628,[0,37,67,85,94,88,68,36,0],[-41,-60,-56,-40,0,42,65,67,42],[8,0,-4,-9,-11,-8,-3,2,10])
    for row,amt in zip(R[-4:],[.055,.12,.34,.65]):
        for i,q in enumerate(row):
            x,d,y=V[q]
            if x!=0:W[q]=mix('hips','leg'+('R' if x>0 else 'L'),amt*(.80+.2*abs(x)/90))
            else:W[q]={'hips':1-amt*.42,'legR':amt*.21,'legL':amt*.21}
    trans('yoke',r[-1],R[0],(310,60))
    loft('tunic',[roll(r,8) for r in R],(533,308),vs=[0,39,77,112,148,169,183,199,219,244,269,281,308,338],
          omit=lambda j,i:(j<3 and i in [3,4,11,12]) or (j==7 and 5<=i<11))
    mark('apron')
    # Two vents from a common waist. The underside is continuous all the way round.
    split=vert((0,-79,507),W[R[7][0]])
    for s in [1,-1]:
        side='R' if s>0 else 'L'
        skirt=[[R[7][j*s] for j in range(4)]+[R[8][j*s] for j in (3,2,1,0)]+[split]]
        for l,(y,x,d) in enumerate([(519,[2,41,77,90],[-93,-91,-80,-51]),(564,[3,44,81,98],[-96,-93,-83,-54]),(624,[5,48,88,106],[-96,-94,-82,-54]),(665,[7,51,92,112],[-94,-91,-79,-52]),(676,[8,52,93,110],[-92,-89,-77,-52])]):
            row=[]
            for j in range(9):
                u=min(j,7-j) if j<8 else 0
                wt=blend(W[R[7][s*u]],{'leg'+side:1},[.0,.11,.67,.91,.94][l])
                dy=[0,0,2,5][u]*(-1 if l<2 else -1.3)
                if j==8:p=[s*(x[0]-.8),d[0]+6,y+dy]
                else:p=[s*(x[u]-(5 if j>=4 and u==3 else 0)),d[u]+(11 if j>=4 else 0),y+dy]
                row.append(vert(p,wt))
            skirt.append(row)
        loft('panel'+side,[r[:4] for r in skirt],(126,210),False,vs=[0,19,64,124,165,176],us=[0,42,80,111])
        loft('lining'+side,[r[3:]+r[:1] for r in skirt],(87,108),False,vs=[0,19,64,124,165,176],us=[0,13,44,80,118,125,132])
        k=chart('hem'+side,78,12);r=skirt[-1]
        for j in range(3):
            ids=[j,j+1,6-j,7-j]
            uvs=[(j/3,0),((j+1)/3,0),((j+1)/3,1),(j/3,1)]
            if j==0:
                ids.append(8);uvs.append((0,.5));uvs[0]=(.04,0);uvs[-2]=(.04,1)
            poly(k,[r[i] for i in ids],uvs)
    mid=vert((0,-2,647),{'hips':.52,'legL':.24,'legR':.24})
    for s in [1,-1]:
        leg(s,[R[-1][j*s] for j in range(9)]+[mid])
        arm(s,[R[1][3*s],R[0][3*s],R[0][4*s],R[0][5*s],R[1][5*s],R[2][5*s],R[3][5*s],R[3][4*s],R[3][3*s],R[2][3*s]])

def leg(s,start):
    side='R' if s>0 else 'L';mark('leg'+side)
    R=[start]
    # pleats at the knees, turn-down, vamp, toe box, welt and outsole
    for i,(y,x,d,w,r) in enumerate([
        (652,48,0,46,60),(703,50,-5,43,48),(733,52,-8,41,43),(749,52,-9,43,45),(767,52,-6,48,47),(780,52,-5,45,43),(790,52,-5,37,37),
        (794,52,-5,45,43),(803,52,-5,48,47),(827,52,-4,47,46),(834,52,-3,43,42),(836,52,-3,37,37),
        (866,52,-2,35,38),(882,52,-4,38,41),(895,52,-17,42,60),(906,53,-29,46,69),(918,53,-31,47,74),(931,53,-31,46,73),(936,53,-31,44,71),(939,53,-31,48,75),(952,53,-31,48,75),(957,53,-31,45,72)]):
        row=[]
        for j in range(10):
            a=(j-1.5)*tau/10
            if i==0:a=(j-1.55)*tau/10
            
            xx=sin(a);dd=-cos(a)
            if i>=14:
                power=[.84,.71,.67,.69,.69,.63,.63,.66][i-14]
                xx=copysign(abs(xx)**power,xx)*(1-.1*dd)
                dd=copysign(abs(dd)**power,dd)
            yy=y
            if i<7:yy+=[-2,3,4,6,7,4,0][i]*sin(2*a+s*.74+i*.7)
            if 7<=i<=11: yy+=sin(a+s*.4)*2.6
            if i==13:yy+=-3*cos(a)
            if 14<=i<=15:yy+=[-6,-4][i-14]*max(0,-dd)
            if 17<=i<21:yy+=1.6*dd
            if i>=19:yy-=4.5*exp(-((dd-.31)/.31)**2)
            f=smooth(704,791,yy)
            wts=mix('leg'+side,'shin'+side,f)
            if i==0:wts=mix('hips','leg'+side,.87)
            if i>=12:wts=mix('shin'+side,'foot'+side,[.16,.39,.76,.93,1,1,1,1,1,1][i-12])
            row.append(vert([s*(x+w*xx-(4*dd if i>=14 else 0)), d+r*dd,yy],wts))
        R.append(row)
    del R[19]
    loft('leg'+side,[roll(r,7) for r in R[:8]],(241,139),vs=[0,33,86,116,134,155,171,184])
    loft('boot'+side,[roll(r,7) for r in R[7:]],(285,181),vs=[0,10,21,45,55,63,91,108,140,161,178,195,210,226,233])
    disk('sole'+side,[R[-1]],(68,101))
def arm(s,start):
    side='R' if s>0 else 'L';mark('arm'+side)
    # Offset the bridge by one column for the large shoulder twist in cheer.
    R=[roll(start,1)]
    # elbow = (168,465), wrist (230,555)
    for i,(x,y,d,w,h) in enumerate([(118,386,0,51,54),(137,410,0,47,49),(146,428,0,45,45),(153,439,0,39,40),
                (155,443,0,47,47),(161,452,-1,51,49),(174,471,-2,50,48),(180,479,-3,44,42),(179,481,-3,34,33),
                (195,503,-5,31,30),(219,538,-8,22,22),(230,555,-9,18,20)]):
        row=[]
        for j in range(10):
            a=(j+.5)*tau/10
            xx=sin(a); dd=-cos(a)
            l=w*xx
            off=[4,4,5,3,2,1,2,2,1,1,0,0][i]*sin(2*a+s*1.4+i*.86)
            if i<=1:off+=5*xx
            if i==0:off+=14-11*xx
            p=[s*(x+.82*l+.57*off),d+h*dd,y-.57*l+.82*off]
            wt=mix('arm'+side,'fore'+side,smooth(79,195,.57*(x-100)+.82*(y-366)+off))
            if i==0:wt=mix('chest','arm'+side,.75+.14*xx)
            if i>=10:wt=mix('fore'+side,'hand'+side,[.10,.43][i-10])
            row.append(vert(p,wt))
        R.append(row)
    loft('sleeve'+side,[roll(r,7) for r in R],(223,189),vs=[0,27,56,82,95,104,115,139,150,161,189,229,249])
    hand(s,side,R[-1])

def hand(s,side,wrist):
    mark('hand'+side)
    w='hand'+side
    # palm turned slightly in, relaxed arc of digits from index to pinky
    def pt(x,d,y,wt=w):return vert((s*x,d,y),wt)
    R=[wrist]
    for i,(x,y,width,thick) in enumerate([(237,571,25,19),(241,588,29,17),(243,600,28,15)]):
        row=[]
        for j in range(10):
            a=(j+.5)*tau/10
            t=sin(a);z=-cos(a)
            if i>0:
                t=copysign(.84 if j%5 in (0,4) else 1,t)
                z=[-1,-.5,0,.5,1,1,.5,0,-.5,-1][j]
            row.append(pt(x+thick*t+z*5,-10+z*width-t*4,y-.22*thick*t-z*3-(4*z*z if i>0 else 0),mix('fore'+side,w,.83) if not i else w))
        R.append(row)
    loft('palm'+side,[roll(r,4) for r in R],(122,48),omit=lambda j,i: j in [0,1] and i in [4,5])
    thumb=[[R[i][j] for i,j in [(0,8),(0,9),(0,0),(1,0),(2,0),(2,9),(2,8),(1,8)]]]
    for i,(x,d,y,r) in enumerate([(216,-44,580,11),(211,-49,592,10),(211,-49,602,7)]):
        row=[]
        for j in range(6):
            a=(j-1)*tau/6
            row.append(pt(x+r*sin(a),d-r*cos(a),y-r*cos(a)*(.56 if i<2 else 0)))
        thumb.append(row)
    trans('thumbroot'+side,thumb[0],thumb[1],(65,21))
    loft('thumb'+side,thumb[1:],(53,23))
    disk('nail'+side,[thumb[-1]],(12,12))
    b=R[-1]
    for j in range(4):
        rows=[[b[j],b[j+1],b[8-j],b[9-j]]]
        for l in range(3):
            z=(j-1.5)*[15.9,16,17][l]
            x=[245,242,236][l]+z*.14
            y=[614,627,634][l]+[0,3,-1,-9][j]
            a=[10,8,5.5][l];r=[6.05,5.65,4.6][l]
            rows.append([pt(x+a*u,-10+z+r*v-u*2,y+a*u*.21) for u,v in [(1,-1),(1,1),(-1,1),(-1,-1)]])
        loft('digit'+side+str(j),rows,(42,37),us=[0,12,32,44,64],vs=[0,13,29,37])
        disk('tip'+side+str(j),[rows[-1]],(10,10))
def create():
    a,b=head()
    headdress(a)
    torso(b)
    import tailor,sys
    tailor.shape(sys.modules[__name__])
    # Discard construction points at the cut-outs before building the Blender mesh.
    used=sorted(set(np.asarray(F).ravel()))
    index={v:i for i,v in enumerate(used)}
    F[:]=[tuple(index[v] for v in tri) for tri in F]
    V[:]=[V[i] for i in used]
    W[:]=[W[i] for i in used]
    print(len(V),'welded points',len(F),'triangles')
    return np.array(V),np.array(F),np.array(UV)
if __name__=='__main__':create()
