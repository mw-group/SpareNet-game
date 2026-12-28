"""One connected cage, designed from the joints out. Surface design dimensions in mm."""
from math import *
import numpy as np
P=[]; W=[]; F=[]; UV=[]; NAME=[]
D={}
def v(p,w):
    i=len(P); P.append(np.array(p,dtype=float)); W.append({w:1} if isinstance(w,str) else {k:val for k,val in w.items() if val>1.e-6});return i
def mix(a,b,t):
    t=max(0,min(1,t))
    return {a:1-t,b:t}
def bell(t):return exp(-t*t)
def clamp(t):return max(0,min(1,t))
def face(key,points,uv):
    F.append(tuple(points));UV.append(np.array(uv));NAME.append(key)
def line(key,lower,upper,h0,h1,shift=0,closed=True,omit=(),us=None,ut=None):
    # Preserve common longitudinal edges, including through changes of density
    n=len(lower)-int(not closed);m=len(upper)-int(not closed)
    if us is None: us=[k/n for k in range(n+1)]
    if ut is None: ut=[k/m for k in range(m+1)]
    shift0,shift1=shift if isinstance(shift,tuple) else (shift,shift)
    i=j=0
    while i<n or j<m:
        a=us[i+1] if i<n else 2;b=ut[j+1] if j<m else 2
        adv0=a<b+.45/max(n,m);adv1=b<a+.45/max(n,m)
        vs=[lower[(i+shift0)%len(lower)]]
        uv=[(us[i],h0)]
        if adv0:
            vs.append(lower[(i+1+shift0)%len(lower)]);uv.append((a,h0))
        if adv1:
            vs.append(upper[(j+1+shift1)%len(upper)]);uv.append((b,h1))
        vs.append(upper[(j+shift1)%len(upper)]);uv.append((ut[j],h1))
        if (i+shift0)%len(lower) not in omit:face(key,vs,uv)
        i+=adv0;j+=adv1
def cap(key,loop,t,h,shift=0,center=None,weight=None):
    if center is None:center=np.mean([P[i] for i in loop],axis=0)
    idx=v(center,weight or W[loop[0]])
    n=len(loop)
    for k in range(n):face(key,[loop[(k+shift)%n],loop[(k+shift+1)%n],idx],[(k/n,t),((k+1)/n,t),(.5,h)])
    return idx
def spin(n):
    for i in range(n):
        a=i*2*pi/n;yield i,sin(a),-cos(a)
def count(tag):
    D[tag]=len(P)
def patch(r,a,b,c,d): # border of cut between columns a,b rows c,d
    return ([r[c][i] for i in range(a,b)]+[r[j][b] for j in range(c,d)]+[r[d][i] for i in range(b,a,-1)]+[r[j][a] for j in range(d,c,-1)])
def build():
    # z, width radius, forward depth, back depth
    body=[(704,189,99,109),(754,187,118,132),(805,170,112,122),(831,161,106,107),
          (839,174,113,116),(869,167,110,111),(913,145,101,101),(957,139,98,96),(1000,147,102,100),
          (1022,153,113,106),(1053,162,129,110),(1098,169,153,113),
          (1138,167,149,113),(1190,171,124,109),(1242,184,88,92),(1288,161,70,73),
          (1304,88,66,68),(1315,62,58,60),(1344,61,55,61)]
    trunk=[]
    tv=[0,.065,.125,.158,.183,.226,.286,.343,.394,.424,.473,.539,.59,.655,.712,.765,.89,.952,1]
    for j,(z,rx,fr,bk) in enumerate(body):
        row=[]
        for i,s,c in spin(20):
            q=min(i,20-i)
            if j in (13,14) and 3<q<7: row.append(None);continue
            x=s*rx;y=c*(fr if c<0 else bk);h=z
            if j<=3:
                y*=1+.12*sin(2*pi*i/10)**2
                if j==0:h+=16*abs(s)
            if 3<=j<=8:
                h+=-6*cos(3*pi*i/10)-4*s+5*sin(i*pi/5+j*.71)
                if j==4:h-=5*sin(i*pi/5+j*.71);h+=5*sin(i*pi/5+3*.71)
                x+=s*4*sin(4*pi*i/10+j)
            if 9<=j<=12:
                y+=bell(s/.24)*(6 if c<0 else -3)
                h-=5*abs(s)
            if j>=12 and j<=15:
                # cut for the deltoid
                if q in (3,7):x=(133,135,134,127)[j-12]*np.sign(s);y=(1 if q==7 else -1)*(73,84,79,62)[j-12]
                if q in (4,5,6):
                    if j==12:
                        x=np.sign(s)*(154 if q!=5 else 171);y=44*(q-5);h=1127 if q!=5 else 1120
                    if j==15:
                        x=np.sign(s)*(165 if q!=5 else 180);y=45*(q-5);h=1285 if q!=5 else 1289
                if q in (1,2,8,9):x*=1.10
                if j==15:
                    h-=12 if c<-.7 else 0
                    if q in (2,8):x*=.90
                if j in (13,14) and q in (2,8):x*=.88
            if j==16:h-=22*max(0,-c)**3
            if j>=17:h+=9*c
            w=mix('hips','chest',(z-824)/160)
            if j<=2:
                power=[.53,.25,.06][j]
                t=clamp(.5+x/145)
                w={'hips':1-power,'legR':power*t,'legL':power*(1-t)}
            if 12<=j<=15 and 3<=q<=7:
                w=mix('chest','arm'+('R' if s>0 else 'L'),.05 if q in (3,7) else ((.085 if q==5 else .054) if j==12 else .06 if q==5 else .069))
            if j>=16:w=mix('chest','head',(z-1299)/58)
            row.append(v((x,y,h),w))
        if j:line('core',trunk[-1],row,tv[j-1],tv[j],10,omit=[3,4,5,6,13,14,15,16] if 13<=j<=15 else [])
        trunk.append(row)
    count('core')
    # continuous gusset shared by both leg openings
    mid=[v((0,y,h),{'hips':.52,'legR':.24,'legL':.24}) for y,h in [(-54,677),(3,673),(60,687)]]
    for sign in [1,-1]:
        S='R' if sign==1 else 'L'
        edge=[trunk[0][sign*i] for i in range(11)]+mid[::-1]
        leg(edge,S,sign)
        count('leg'+S)
        edge=patch(trunk,3,7,12,15) if sign==1 else patch([r[::-1][-1:]+r[::-1][:-1] for r in trunk],3,7,12,15)
        arm(edge,S,sign)
        count('arm'+S)
    head(trunk[-1])
    relax()
    maxheight=max(q[2] for q in P)
    for p in P:p[2]*=1747.55875/maxheight
    print('sections',D,'vertices',len(P),'triangles',sum(len(f)-2 for f in F))
def leg(edge,S,sign):
    rows=[(668,98,92,-3,107,0),(624,102,91,-2,104,.05),(545,110,94,-5,97,.17),
           (493,113,96,-5,96,.29),(477,114,94,-6,95,.34),(481,114,67,-5,72,.392),
           (454,114,61,-4,65,.435),(422,115,56,-6,61,.48),(391,117,54,0,54,.525),
           (346,123,62,9,62,.59),(300,127,63,13,62,.65),(248,129,53,10,51,.72),
           (180,129,40,5,40,.8),(127,130,35,1,36,.87),(94,130,38,-1,42,.92),
           (70,131,43,-8,57,1),(54,133,50,-27,82,.19),(44,139,59,-48,111,.42),
           (28,140,62,-48,116,.59),(10,140,63,-46,116,.76),(0,140,57,-46,109,.89)]
    prev=edge
    for j,(h,X,rx,Y,ry,t) in enumerate(rows):
        row=[]
        for i,s,c in spin(14):
            x=rx*s;y=ry*c;z=h
            if j<=4:
                x*=1+.026*sin(5*i+h*.08)
                y*=1+.03*sin(4*i+h*.09)
                z+=-9*s+4*c+4*sin(3*i*pi/7+.4)
                if j<2 and s<-.7:x=max(x,7-X)
            elif j<=14:
                if j in (6,7,8):y-=5*max(0,-c)**4
                if j in (9,10):x+=3*c
                if j==14:z+=6*s
            else:
                # broad toe box, narrow heel, instep and lateral arch
                if j>=16:
                    x=x*(.82-.23*c)*(1+.12*abs(c))
                    y=ry*(1 if c>0 else -1)*abs(c)**(.55 if c<0 else .9)
                    x-=c*(12 if j>16 else 5)
                    if c<0:y+=s*(12 if j>16 else 5)
                    if j==17:z+=9*c
                    if j==18:z+=3*c
                    if j>18:z+=9*max(0,-s)**4
                    if j==19:x*=.93
                    if j==20:x*=.88
                    if j>16:z+=max(0,-c)*(2-6*s)
                    if j>16 and c<0 and s>.7:x-=6
                    if j==20:z=9*max(0,-s)**4
                    if j==17:
                        y-=7*max(0,c)
                        z-=6*max(0,c)
                    if j==18:
                        y-=4*max(0,c)
                    if j>=17:
                        x*=1.065
                        if c<0:x-=4
            w=mix('leg'+S,'shin'+S,clamp((488-h)/133))
            if j==0:
                alpha=max(0,-s)**3
                w={'leg'+S:.76-.27*alpha,'hips':.24+.16*alpha,'leg'+('L' if S=='R' else 'R'):.11*alpha}
            if j==1:w=mix('hips','leg'+S,.92-.10*max(-s,0))
            if j>=3 and j<=8:
                power=[.038,.109,.119,.258,.486,.74][j-3]+max(0,c)*[.065,.067,.068,.024,-.003,-.045][j-3]
                w=mix('leg'+S,'shin'+S,power)
            row.append(v((sign*(X+x),Y+y,z),w))
        if j==0:
            # front seam on the inside of thigh to inside of leg
            line('pant'+S,edge,row,0,.19,(12,10))
        else:
            key='pant' if j<6 else ('foot' if j>=16 else 'shin')
            prevT=.19 if j==1 else (0 if j in (6,16) else rows[j-1][5])
            if j<6:t=[0,.34,.67,.88,.94,1][j]
            if j==2:prevT=.34
            if j==3:prevT=.67
            if j==4:prevT=.88
            if j==5:prevT=.94
            if 6<=j<16:
                prevT=(481-rows[j-1][0])/411;t=(481-h)/411
            line(key+S,prev,row,prevT,t,10 if j<16 else 7)
        prev=row
    cap('foot'+S,prev,.89,1,7,(140*sign,-43,0))
def arm(edge,S,sign):
    prev=edge
    # shoulder seam rolls out into the upper arm, with the inner crease lower
    armrows=[(226,1196,29,76,64,0),(227,1157,51,70,60,0),
           (236,1099,60,62,19,-2),(248,1027,48,50,11,-2),
           (254,985,45,44,9,-3),(260,954,47,47,7,-4),
           (270,906,51,51,7,-7),(279,843,43,45,7,-10),
           (286,787,35,38,6,-12),(286,780,43,45,7,-12),
           (293,728,39,40,6,-14),(294,721,31,32,6,-14),
           (296,710,31,32,6,-15)]
    for j,(X,h,rx,ry,slope,Y) in enumerate(armrows):
        row=[]
        n=14 if j<2 else 12
        for i in range(n):
            theta=(i/n-5.5/14)*2*pi
            s,c=sin(theta),cos(theta)
            x=X+rx*s;y=Y+ry*c;z=h+slope*s
            if j==0:
                x+=6*s*s
                z+=3*c*c
            if j==3:y-=6*max(0,-c)
            if j<2:w=mix('chest','arm'+S,(.209-.052*s if j==0 else .864-.043*s))
            elif j<7:w=mix('arm'+S,'fore'+S,(1041-h)/118)
            else:w=mix('fore'+S,'hand'+S,(744-h)/68)
            row.append(v((sign*x,y,z),w))
        t=[.125,.20,.32,.437,.51,.568,.65,.758,.85,.87,.955,.975,1][j]
        line('arm'+S,prev,row,0 if j==0 else tlast,t,(2,2))
        tlast=t;prev=row
    # palm: u across knuckles, v through palm. Thumb has its own saddle.
    def hand(u,y,h,tilt=0):
        x=296+(710-h)*.19+.825*u-.565*y
        return v((sign*x,-15+.565*u+.825*y,h+tilt*u),'hand'+S)
    palm=[]
    for j,(h,rx,ry) in enumerate([(691,39,27),(672,44,26),(655,44,23),(638,43,18)]):
        row=[]
        for i in range(12):
            u=[-1,-.93,-.49,0,.49,.93,1,.93,.49,0,-.49,-.93][i]
            y=[0,-.71,-.94,-1,-.96,-.69,0,.69,.96,1,.94,.71][i]
            if i==0 and j==1:row.append(None);continue
            row.append(hand(u*rx,y*ry,h+(4*u*u if j==3 else 0),.12))
        if j==0:
            # arm ring index 0 is inner front, index 1 inner, 2 inner rear
            line('hand'+S,[prev[(1-i)%12] for i in range(12)],row,0,.24,6)
        else:line('hand'+S,palm[-1],row,j*.24,(j+1)*.24,6,omit=[11,0] if j<=2 else [])
        palm.append(row)
    thumb=patch([{i:r[i] for i in range(-1,2)} for r in palm],-1,1,0,2)
    # thumb hole order: near-front top to back top then down and front
    prev=thumb
    for j,(u,y,h,rx,ry) in enumerate([(-60,2,665,15,15),(-72,4,648,12,13),(-75,8,634,12,12),(-79,11,624,10.5,11)]):
        row=[]
        for i,s,c in spin(8):
            s,c=cos((i-1)*pi/4),-sin((i-1)*pi/4)
            row.append(hand(u-.58*rx*s,y+ry*c,h+.81*rx*s))
        line('thumb'+S,prev,row,j*.218,(j+1)*.218,4)
        prev=row
    cap('thumb'+S,prev,.872,1,4)
    base=palm[-1];bridges=[base[0]]+[hand(u,0,640+.13*u) for u in (-22,0,22)]+[base[6]]
    for k in range(4):
        prev=[bridges[k],base[1+k],base[2+k],bridges[k+1],base[10-k],base[11-k]]
        t0=0
        for j,f in enumerate([.225,.55,.815,1.]):
            length=[62,70,65,51][k]
            u=(k-1.5)*(21.5+5*f)
            y=2*f+11*f*f
            h=638+.11*u-length*f
            r=[10.5,10.5,9.8,8.25][j]*(.92 if k==3 and j<3 else 1)
            row=[hand(u+r*c,y-r*s*1.15,h-s*4*f) for i,s,c in spin(6)]
            line('digit'+S+str(k),prev,row,t0,.945*f,0)
            prev=row;t0=.945*f
        cap('digit'+S+str(k),prev,t0,1)
def head(edge):
    # angled jawline, softened cheeks, lips, nasal bridge and tip, eye sockets
    rings=[(1351,77,114,72,8),(1356,94,139,88,16),(1374,119,155,109,15),(1396,141,163,127,14),
           (1413,151,166,138,11),(1431,159,162,143,8),(1445,164,159,153,5),
           (1457,166,158,154,4),(1473,167,159,158,4),(1506,165,161,166,0),
           (1540,163,165,167,0),(1576,163,166,168,0),(1607,158,161,166,0),(1633,148,148,159,0)]
    A=[0,5,10.5,17,24,32,41,52,64,78,92,105,119,133,149,165,180]
    r=[]
    for j,(h,rx,fr,bk,slope) in enumerate(rings):
        row={}
        for i in range(-15 if j<=3 else -12,17 if j<=3 else 13):
            k=abs(i)
            if j in (6,7,8) and k in (10,11):row[i]=None;continue
            a=A[k]
            if k>=9 and j>=4 and j<=10:
                a-=[1,3,8,12][k-9]*bell((j-7)/3.4)
            if j>=9 and k>=6:
                a+=max(0,k-6)/6*([0,-7,-20,-31,-37][j-9])
            a=radians(a);s=sin(a);c=cos(a)
            x=rx*s;y=-c*(fr if c>0 else bk)
            z=h+slope*(1-c)
            if j in (5,9) and k in (9,10,11,12):
                z+=(-1 if j==5 else 1)*([-3,4,3,-4][k-9])
                x+=(-2 if k in (10,11) else 0)
            if k>=9 and j>8:z-=max(0,k-8)/4*[0,9,20,28,28][j-9]
            if j==13:z-=9*s*s+5*bell(x/26)+5*(1-cos(i*pi/2))
            if c>0:
                y-=13*bell((x-86)/49)*bell((z-1466)/42)
                y-=7*bell((x-67)/48)*bell((z-1518)/35)
                y+=6*bell((x-57)/47)*bell((z-1541)/14)
                y+=6*bell((x-57)/42)*bell((z-1482)/9)
                y-=bell(x/16)*([0,0,0,0,1,4,20,28,17,8,3,0,0,0][j])
                y-=bell((x-21)/11)*bell((z-1450)/11)*14
                y-=bell(x/54)*bell((z-1416)/30)*6
                y+=8*bell((x-58)/20)*bell((z-1425)/20)
                if j==0:z-=4*bell(x/61)
                if j==6:z+=2*bell(x/18)
                if j==7:z+=1*bell(x/18)
            if i<0:x=-x
            row[i]=v((x,y,z),mix('chest','head',.89 if j==0 else .98 if j==1 else 1))
        def full(d):return [d[i] for i in range(-12,17)]+[d[i] for i in (-15,-14,-13)]
        if j==0:line('jaw',edge,full(row),0,1,(10,28))
        else:
            T=[0,.085,.17,.25,.31,.365,.415,.47,.53,.635,.74,.84,.92,1]
            a=[r[-1][i] for i in range(-12,13)];b=[row[i] for i in range(-12,13)]
            line('face',a,b,T[j-1],T[j],closed=False,omit=[0,1,2,21,22,23] if 6<=j<=9 else [])
            if j<=3:
                def back(d):return (full(d)+[d[-12]])[24:]
                line('nape',back(r[-1]),back(row),T[j-1]*4,T[j]*4,closed=False)
        r.append(row)
    count('head')
    for sign,S in [(1,'R'),(-1,'L')]:
        e=patch([{i:d[i*sign] for i in range(9,13)} for d in r],9,12,5,9)
        # shell of ear facing out and forward
        for j,(X,Y,rx,rz) in enumerate([(181,1,32,40),(191,-7,26,34),(191,-14,16,23)]):
            up=[]
            for i in range(14 if j==0 else 10):
                t=2*pi*(i/(14 if j==0 else 10)-1.5/14)
                p=rx*sin(t);z=-rz*cos(t)
                up.append(v((sign*(X+.62*p+.19*z),Y+.77*p+.11*z,1478+z),'head'))
            line('ear'+S,e,up,j*.26,(j+1)*.26,(-2,-2 if j==0 else -1) if j<=1 else -1)
            e=up
        cap('ear'+S,e,.78,1,-1,(sign*179,-6,1475))
    count('ears')
    rim=[r[13][i] for i in range(12)]+[r[j][12] for j in range(13,3,-1)]+[r[3][i] for i in [12,13,14,15,16,-15,-14,-13]]+[r[j][-12] for j in range(3,13)]+[r[13][i] for i in range(-12,0)]
    hair(rim)
def hair(rim):
    # each quarter section of this swept cap follows one side of a raised flat twist
    center=np.array([0,6,1539])
    radii=np.array([174,182,182])
    axis=np.array([0,.863,.505]);north=np.array([0,-.505,.863]);east=np.array([1.,0,0])
    prev=rim
    for j,t in enumerate([.04,.125,.32,.55,.765,.93,1.]):
        row=[]
        for i,p in enumerate(rim):
            n=(P[p]-center)/radii
            length=np.linalg.norm(n);n/=length
            start=atan2(n[0],np.dot(n,north))
            end=2*pi*i/52
            angle=end+atan2(sin(start-end),cos(start-end))*(1-t)**1.8+.08*sin(t*pi)
            d=acos(np.dot(n,axis))*(1-t)+.357*t**1.65
            normal=cos(d)*axis+sin(d)*(north*cos(angle)+east*sin(angle))
            ridge=sin(i*pi/4)**2
            height=[3,8,10,10,7,3,1][j]+[7,14,17,16,14,9,5][j]*ridge
            xyz=center+normal*(radii*(1+(length-1)*(1-t)**5)+height)
            row.append(v(xyz,'head'))
        line('hair',prev,row,0 if j==0 else last,t,24)
        last=t;prev=row
    count('hair')
    row=prev
    for j,(d,rad) in enumerate([(196,59),(232,66),(245,47)]):
        row=[v(center+np.array([0,0,[5,14,8][j]])+axis*d+rad*(-c*north+s*east),mix('head','tail',[.03,.07,.13,.23][j])) for i,s,c in spin(20)]
        line('tie',prev,row,j/3,(j+1)/3,(26,10) if not j else 10)
        prev=row
    count('tie')
    # Tied roots divide naturally into three locks
    # loop 0 top,5 right,10 bottom,15 left
    a=v(center+axis*246+east*15,mix('head','tail',.3))
    b=v(center+axis*246-east*15,mix('head','tail',.3))
    for side,base in [(1,[row[i] for i in range(1,10)]+[a]),(-1,[row[-i] for i in range(1,10)]+[b]),(0,[row[0],row[1],a,row[9],row[10],row[11],b,row[19]])]:
        # local x is across, local up is toward crown transitioning to rear
        prev=base
        end=1267+abs(side)*34+side*10
        lock=[(52,245,1664,24,.38),(76,271,1642,31,-.39),(86,283,1603,38,-1.25),
              (92,284,1557,40,-1.57),(96,282,1510,39,-1.57),(101,278,1465,36,-1.57),
              (105,276,1426,33,-1.57),(101,270,(1426+end+46)*.5,30,-1.57),
              (96,263,end+49,25,-1.57),(96,263,end+39,28,-1.57),(95,262,end+9,26,-1.57),(95,262,end,20,-1.57)]
        for j,(X,Y,Z,rad,theta) in enumerate(lock):
            if side==0:
                Y+=min(28,14+j*4);Z+=max(0,15-j*11)
            else:Z-=max(0,15-j*4)
            local=np.array([0,-sin(theta),cos(theta)])
            now=[]
            for i,s,c in spin(8):
                phase=i*2*pi/8
                phi=phase+(.0 if not side else -.15)
                u=rad*(1+(.15*cos(2*phi-j*2.32) if j<9 else 0))
                q=np.array([X*side,Y,Z])+u*((side if side else 1)*sin(phi)*(.64 if j==0 else .87 if j==1 else 1)*east+cos(phi)*local)
                now.append(v(q,mix('head','tail',(.41,.7,.91,1)[min(j,3)])))
            line('lock'+str(side),prev,now,j/12.5,(j+1)/12.5,(len(prev)//2,4))
            prev=now
        cap('lock'+str(side),prev,.96,1,4)
    count('locks')


def relax():
    # Regularize short cage edges and narrow corners on the fingers and lock roots.
    V=np.array(P)
    edge=set();corners=[]
    for f in F:
        for i,b in enumerate(f):
            edge.add(tuple(sorted((f[i-1],b))))
            corners.append((f[i-1],b,f[(i+1)%len(f)]))
    u,h=np.array(sorted(edge)).T
    a,b,c=np.array(corners).T
    def length(p):return np.sqrt(np.sum(p*p,axis=1))
    for _ in range(48):
        d=V[c]-V[a];e=V[b]-V[a]
        t=np.clip((e*d).sum(axis=1)/(d*d).sum(axis=1),0,1)
        vec=e-t[:,None]*d
        l=length(vec);sel=l<4.95
        move=.43*(4.95/l[sel]-1)[:,None]*vec[sel]
        np.add.at(V,b[sel],move)
        np.add.at(V,a[sel],-(1-t[sel,None])*move)
        np.add.at(V,c[sel],-t[sel,None]*move)
        d=V[u]-V[h];l=length(d);sel=l<8.2
        move=.34*(8.2/l[sel]-1)[:,None]*d[sel]
        np.add.at(V,u[sel],move)
        np.add.at(V,h[sel],-move)
    P[:]=list(V)
