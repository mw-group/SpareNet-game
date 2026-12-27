"""Hand laid sections and joint loops. Design space in millimetres, +Y forward."""
import numpy as np
from math import sin,cos,sqrt,pi,radians
V=lambda *a:np.array(a,dtype=float)
X,Y,Z=np.eye(3)
def unit(d):return d/max(1e-10,np.linalg.norm(d))
def lerp(a,b,t):return a+t*(b-a)
def pair(a,b,t):return {a:1-t,b:t}
sides={'L':1,'R':-1}
class Skin:
    def __init__(self,name):
        self.name=name
        self.p=[];self.w=[];self.f=[];self.st=[];self.zone=[];self.uv=[]
    def vert(self,p,w):
        self.p.append(np.array(p,dtype=float));self.w.append({k:q for k,q in w.items() if q>0})
        return len(self.p)-1
    def tri(self,i,st,zone,uv):
        self.f.append(list(i));self.st.append(st);self.zone.append(zone);self.uv.append(uv)
    def join(self,A,B,zone,rect,y1,y2,k,skip=(),shift=0):
        x,y,w,h=rect
        n=len(A)
        assert n==len(B)
        for j in range(n):
            if j in skip:continue
            a,b,c,d=A[j],A[(j+1)%n],B[(j+1)%n],B[j]
            u=((j+shift+n//2)%n)/n
            t=j*2*pi/n
            inds=[a,b,c,d]
            st=[[t,k-1],[t+2*pi/n,k-1],[t+2*pi/n,k],[t,k]]
            uv=[[x+u*w,y+h*y1],[x+(u+1/n)*w,y+h*y1],[x+(u+1/n)*w,y+h*y2],[x+u*w,y+h*y2]]
            ac=np.linalg.norm(self.p[c]-self.p[a]);bd=np.linalg.norm(self.p[d]-self.p[b])
            for r in ([(0,1,2),(0,2,3)] if ac<bd else [(0,1,3),(1,2,3)]):
                self.tri([inds[q] for q in r],[st[q] for q in r],zone,[uv[q] for q in r])
    def cap(self,A,zone,rect,k,point,w):
        x,y,W,H=rect
        c=self.vert(point,w);n=len(A)
        def pt(j):
            t=j*2*pi/n
            return [x+W*(.5+.5*sin(t)),y+H*(.5+.5*cos(t))]
        for i,a in enumerate(A):
            t=2*pi/n
            self.tri([a,A[(i+1)%n],c],[[i*t,k],[(i+1)*t,k],[(i+.5)*t,k+1]],zone,[pt(i),pt(i+1),[x+W*.5,y+H*.5]])
    def finish(self):
        # propagate winding over the welded cage, remove unused vertices at sockets
        ii,F=np.unique(np.array(self.f).flatten(),return_inverse=True)
        self.f=F.reshape(-1,3);self.p=np.array(self.p)[ii];self.w=[self.w[i] for i in ii]
        self.st=np.array(self.st,float);self.uv=np.array(self.uv,float);self.zone=np.array(self.zone)
        edges={}
        for i,f in enumerate(self.f):
            for a,b in zip(f,np.roll(f,1)):edges.setdefault((min(a,b),max(a,b)),[]).append((i,a>b))
        adj=[[] for _ in self.f]
        for (i,d),(j,e) in edges.values():
            adj[i].append((j,d==e));adj[j].append((i,d==e))
        sign={0:False};stack=[0]
        for i in stack:
            for j,b in adj[i]:
                if j in sign:assert sign[j]==(sign[i]^b)
                else:stack.append(j);sign[j]=sign[i]^b
        flips=np.array([sign[i] for i in range(len(adj))])
        v=self.p[self.f];c=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        if np.sum((c*v[:,0]).sum(axis=1)*(1-2*flips))<0:flips=~flips
        for a in (self.f,self.st,self.uv):a[flips]=a[flips,::-1]
        n=normals(self.p,self.f)
        self.N=n
        print(self.name,len(self.p),len(self.f),'bounds',np.round(self.p.min(0)),np.round(self.p.max(0)))
        return self
def normals(p,f):
    a,b,c=p[f].transpose(1,0,2)
    D=np.cross(b-a,c-a)
    N=np.zeros_like(p)
    for i in range(3):
        e=p[f[:,i-1]]-p[f[:,i]];g=p[f[:,(i+1)%3]]-p[f[:,i]]
        np.add.at(N,f[:,i],D/np.maximum(1e-9,np.linalg.norm(e,axis=1)*np.linalg.norm(g,axis=1))[:,None])
    return N/np.maximum(1e-9,np.linalg.norm(N,axis=1))[:,None]
hips=V(0,-43,531)
def legpts(s):
    return V(100*s,-43,531),V(211*s,103,294),V(149*s,-20+s*24,84)
def armpts(s):
    return V(s*264,130,855),V(s*395,77,607),V(s*403,248+s*17,424)
def tool(s):
    # The cutting edges are level. Cant the steel about the vertical to open its silhouette.
    r=radians(-22 if s>0 else 37)
    W=V(s*cos(r),s*sin(r),0);B=V(-sin(r),cos(r),0)
    angle=radians(15 if s>0 else 19)
    d=sin(angle)*B-cos(angle)*Z
    return W,B*cos(angle)+Z*sin(angle),d,420 if s>0 else 291
def build():
    m=Skin('body')
    # upper torso changes from vertical stance into a forward facing neck opening
    trunk=[(478,-20,208,144,166,0),(525,-32,220,163,173,0),(556,-19,236,173,174,0),
           (585,-8,207,173,164,0),(638,16,221,186,157,0),(689,48,232,191,169,0),
           (751,83,253,189,179,0),(807,112,265,181,188,0),(875,127,265,169,186,0),
           (948,142,235,146,162,0),(931,204,164,103,115,31),(867,271,114,76,102,72)]
    T=[];vlist=[1,.93,.88,.83,.75,.65,.54,.43,.32,.2,.095,0]
    for i,(z,y,w,fd,bd,dip) in enumerate(trunk):
        A=[]
        for j in range(20):
            t=j*pi/10;u,l=sin(t),cos(t);s=1 if u>0 else -1;k='L' if s>0 else 'R'
            dep=l*(fd if l>0 else bd)
            xx=w*u;yy=y+dep*cos(radians(dip));zz=z-dep*sin(radians(dip))
            if i==0:zz-=34*l**6
            if i==2:zz+=14*sin(5*t+.4)+8*sin(9*t-.29);xx*=1+.05*sin(t*7)
            if i in [1,2,3,4,5]:yy+=7*sin(5*t+i*.16)
            if 5<=i<=9:
                if j in (4,6,14,16):
                    yy+=l*[50,109,153,152,94][i-5]
                    xx-=s*[8,20,28,30,7][i-5]
                if i==9:zz+=21*l*l-8*u**8
                if i>=6 and l>0:
                    zz-=[24,65,116,170][i-6]*l**2
                    yy-=[32,58,74,68][i-6]*l**3
            if i==10:zz-=68*l;yy-=41*max(l,0)**3+32*u**4
            if i==11:zz-=31*max(l,0)**3;yy-=25+13*u**4
            if i==10: zz-=12*max(-l,0); yy+=14*max(-l,0)
            if i in [8,9,10]: zz-=max(-l,0)**2*9
            if 8<=i<=10:zz+=max(0,1-abs(u))*[4,13,12][i-8]*max(0,-l)
            if 4<=i<=9:yy-=max(0,-l)**3*[10,21,23,20,18,12][i-4]
            if i<=6:wt=pair('hips','spine',[0,0,.06,.18,.55,.78,.51][i]) if i<=5 else pair('spine','chest',.55)
            else:wt={'chest':1}
            if 5<=i<=10 and abs(u)>.55:
                b=np.clip((abs(u)-.55)*2.3,0,1)*[.33,.6,.76,.8,.85,.44][i-5]
                wt=pair('chest','shoulder'+k,b)
                if i in (5,6,7):
                    q=[.72,.41,.18][i-5]
                    wt={a:g*(1-q) for a,g in wt.items()};wt['spine']=q
            if i==11:wt=pair('chest','neck',.8)
            A.append(m.vert([xx,yy,zz],wt))
        if i:m.join(T[-1],A,'chest',(317,365,410,224),vlist[i-1],vlist[i],i,(4,5,14,15) if 6<=i<=9 else [])
        T.append(A)
    bridge=m.vert([0,-21,413],{'hips':1})
    for k,s in sides.items():
        leg='leg'+k;shin='shin'+k;foot='foot'+k
        # inner thigh joins a shared saddle from perineum to seat
        prev=[T[0][((j+2)*s)%20] for j in range(9)]+[bridge,T[0][0],T[0][s]]
        legrows=[(423,143,13,117,133),(367,181,69,110,122),(344,203,91,112,121),(318,208,100,104,113),
         (288,211,99,87,96),(245,205,83,80,85),(212,197,47,81,88),(171,175,22,67,76),(121,156,-10,58,56),
         (83,149,-10,63,76),(51,148,35,82,135),(23,146,40,85,147),(0,146,40,80,142)]
        vs=[0,.105,.211,.258,.305,.36,.44,.51,.585,.672,.741,.86,.938,1]
        for i,(z,x,y,w,d) in enumerate(legrows):
            A=[]
            for j in range(12):
                t=pi*j/6;u,l=sin(t),cos(t);xx=x+w*u;yy=y+d*l;zz=z
                if i<3:
                    zz+=-l*(28-i*12)+u*(21-i*6)
                    xx+=10*u*l+9*max(0,-u)**2
                if i==3:
                    zz+=4*sin(5*t+1.3*s)+4*sin(3*t+.2)
                    xx+=u*(6+7*sin(t*5))
                if i in (6,8):zz+=7*sin(2*t+i+s)
                if 4<=i<=9:zz+=l*[0,6,11,11,6,0][i-4]
                yy+=s*24*min(1,.09*i+.12)
                if i>=9:
                    xx=x+w*u*(1+.20*l)+max(0,l)*[6,26,40,40][i-9]
                    yy+=max(0,l)*[-3,20,37,32][i-9]-u*15
                    if i<12:zz-=max(0,l)**2*[1,8,4][i-9]
                    if i>=10:xx+=11*u*l
                if i<2:wt=pair('hips',leg,[.59,.87][i])
                elif i<8:
                    wt=pair(leg,shin,lerp([.04,.24,.47,.78,.97,1][i-2],[.19,.31,.48,.66,.84,.99][i-2],max(l,0)))
                    if i<5:
                        zz+=max(l,0)*[10,0,-5][i-2]
                        yy+=max(l,0)*[-6,4,-5][i-2]
                else:wt=pair(shin,foot,[.35,.79,1,1,1][i-8])
                A.append(m.vert([xx*s,yy,zz],wt))
            m.join(prev,A,leg,(520 if s>0 else 775,602,241,415),vs[i],vs[i+1],i+1)
            prev=A
        m.cap(A,'sole',(743 if s>0 else 835,263,80,155),13,[s*149,43+24*s,0],{foot:1})
        # radial arm opening follows deltoid and armpit
        prev=[T[q][(r*s)%20] for q,r in [(7,4),(8,4),(9,4),(9,5),(9,6),(8,6),(7,6),(6,6),(5,6),(5,5),(5,4),(6,4)]]
        arm='arm'+k;fore='fore'+k;blade='blade'+k
        S,E,B=armpts(s);W,H,D,length=tool(s)
        # perpendicular axes flow from shoulder over rolled cuff, into the flat tool
        rings=[(279,121,815,129,141,49,2),(323,105,773,131,131,35,-2),(359,99,710,112,112,21,0),
               (371,98,677,127,127,15,9),(381,104,645,124,121,13,15),(389,96,630,87,90,9,21),
               (397,89,598,81,77,5,26),(401,130,550,77,83,4,35),(408,181,496,68,70,2,34),
               (403,235,440,67,60,1,30)]
        vs=[0,.082,.158,.23,.28,.333,.366,.41,.475,.545,.61,.644,.707,.919,.968,1]
        for i in range(15):
            if i==2:continue
            A=[]
            for j in range(12):
                t=j*pi/6;u,l=sin(t),cos(t)
                if i<10:
                    x,y,z,w,d,a,b=rings[i]
                    a,b=radians(a),radians(b)
                    G=V(s*cos(a),0,sin(a))
                    J=V(-s*sin(a)*sin(b),cos(b),cos(a)*sin(b))
                    shape=(1+.05*sin(4*t+.64*s+i*.27)) if i<5 else (1+.025*sin(3*t+i*.4))
                    p=V(s*x,y+s*17*max(0,(i-5)/4),z)+(G*u*w+J*l*d)*shape
                    if i==0:p=lerp(p,m.p[prev[j]],.2)
                    if i in [0,1,2,3,4]:p+=X*s*max(0,-u)**3*[39,30,15,16,13][i]
                    if i in (1,2,3,4):p-=X*s*[0,3,6,13,15][i]*max(0,u)**2
                    if i in (3,4):p+=Z*(11*sin(t*5+s)+7*sin(t*3-s))*(1 if i==4 else .42)
                    if i>=8:
                        r=[.21,.57][i-8];p=lerp(p,B+W*(u*w)+H*l*d-D*[96,27][i-8],r)
                    if i<=2:wt=pair('shoulder'+k,arm,[.28,.65,.96][i])
                    elif i<=8:wt=pair(arm,fore,[0,.055,.14,.39,.77,.98][i-3])
                    else:wt=pair(fore,blade,.45)
                else:
                    a=i-10
                    f=[0,.14,.845,.94,1][a];ww=[65,85,155,168,170][a]
                    if s<0:ww*=.92
                    hh=[50,32,19,16,7][a]
                    U=lerp(u,[0,.65,.94,1,.94,.65,0,-.65,-.94,-1,-.94,-.65][j],min(1,a*.6))
                    L=lerp(l,[1,.9,.72,0,-.72,-.9,-1,-.9,-.72,0,.72,.9][j],min(1,a*.6))
                    p=B+D*(f*length)+W*(ww*U)+H*(hh*L)
                    if a in (2,3):p+=D*(sin(t*3+s)*[6,3][a-2])
                    wt=pair(fore,blade,.87 if i==10 else 1)
                A.append(m.vert(p,wt))
            m.join(prev,A,arm,(6 if s>0 else 263,603,244,412),vs[2 if i==3 else i],vs[i+1],i+1)
            if i==3:
                for st in m.st[-24:]:
                    for q in st:
                        if q[1]==3:q[1]=2
            prev=A
        m.cap(A,'edge',(745,438 if s>0 else 467,260,15),15,B+D*length,{blade:1})
    head(m,T[-1])
    soften(m,T)
    return m.finish()
def soften(m,T):
    # Ease the socket transitions on both the cage and the weight field.
    adj=[set() for _ in m.p]
    for f in m.f:
        for a,b,c in [f,f[1:]+f[:1],f[2:]+f[:2]]:adj[a].update([b,c])
    for _ in range(3):
        newp=list(m.p);neww=list(m.w)
        for i,(p,neighbours) in enumerate(zip(m.p,adj)):
            if not neighbours:continue
            x,y,z=p
            shoulder=abs(x)>164 and 620<z<948 and y<265
            pelvis=393<z<559 and abs(x)<275 and y<214
            nape=abs(x)<149 and 744<z<979 and 205<y<296
            if not (shoulder or pelvis or nape or (260<z<386 and abs(x)<334 and y>60 and abs(x)>55)):continue
            b=.34 if pelvis else (.15 if z<386 else .24)
            newp[i]=lerp(p,np.mean([m.p[j] for j in neighbours],axis=0),b)
            q={}
            for j in [i,*neighbours]:
                for n,w in m.w[j].items():q[n]=q.get(n,0)+w*(.54 if j==i else .46/len(neighbours))
            q=dict(sorted(q.items(),key=lambda a:-a[1])[:4])
            neww[i]={n:w/sum(q.values()) for n,w in q.items() if w>0}
        m.p=newp;m.w=neww
def head(m,prev):
    # oblique sections from nape to the very tip of a downward-hooked nose
    rows=[(309,818,102,85,121),(339,796,106,110,142),(378,782,115,138,158),
          (416,778,118,148,157),(447,773,116,153,151),(480,765,107,147,146),
          (506,754,86,132,137),(522,746,62,95,92),(531,730,34,36,57),(552,724,22,24,39)]
    T=[prev]
    vs=[0,.095,.18,.27,.355,.45,.544,.634,.747,.88,1]
    for i,(y,z,w,d,h) in enumerate(rows,1):
        A=[]
        for j in range(20):
            t=pi*j/10;u,l=sin(t),cos(t)
            xx=w*u*(1-(.18 if i<8 else -.1)*max(l,0)**1.5)
            zz=z-l*(d if l>0 else h)
            yy=y+(.15 if i<6 else .125)*(zz-z)
            if i in (4,5,6,7,8):
                yy+=max(l,0)**10*[16,24,35,29,2][i-4]
                yy+=6*sin(3*t+.74)+3*sin(7*t+i)
                yy-=max(0,-l)**3*[0,0,3,6,10][i-4]
                xx+=4*sin(4*t+.9)
            if i>=7:yy+=5*abs(u)**5
            if i>2:
                yy+=max(0,l)**9*[-6,-6,-7,-13,-16,-10,-4,0][i-3]
                zz+=max(l,0)**4*[18,7,3,1,1,1,0,0][i-3]
                yy+=max(-l,0)**3*[0,10,11,8,13,12,6,1][i-3]
                xx*=1-.08*max(-l,0)**2
            if i==9:yy+=14*abs(u)**5
            if i==10:yy+=21*max(0,l)+6*max(0,-l)
            if i<6:yy-=max(l,0)*max(0,4-i)*3
            A.append(m.vert([xx-9,yy-43+max(0,3-i)*14,zz+11],pair('neck','head',[.40,.78,.98,1,1,1,1,1,1,1][i-1])))
        m.join(prev,A,'head',(6,365,300,221),vs[i-1],vs[i],i,range(3,7) if i in [3,4] else ())
        T.append(A);prev=A
    m.cap(A,'head',(933,311,73,36),10,[-6,539,728],{'head':1})
    # the lone auricle, flared and scooped
    prev=[T[i][j] for i,j in [(4,5),(4,6),(4,7),(3,7),(2,7),(2,6),(2,5),(2,4),(2,3),(3,3),(4,3),(4,4)]]
    for i in range(2):
        A=[]
        for j,(x,y,z) in enumerate([(118,420,782),(119,423,808),(139,419,837),(165,400,846),
          (181,387,839),(185,380,817),(181,378,789),(168,376,767),(159,377,741),(148,389,730),(130,408,732),(119,420,756)]):
            p=V(x,y,z)
            if i:p=(p-V(148,398,787))*.72+V(152,411,790)
            A.append(m.vert(p+V(0,-43,11),{'head':1}))
        m.join(prev,A,'ear',(631,264,96,86),i*.32,(i+1)*.32,i+1)
        prev=A
    m.cap(A,'ear',(934,358,69,64),2,V(140,351,794),{'head':1})
def sack(flat=False):
    m=Skin('flat' if flat else 'sack')
    # height, half width, depth along seam at front, rear, side, centre shift
    rows=[(475,137,-233,-436,-331,-25),(513,270,-242,-537,-354,-14),
          (604,360,-202,-612,-359,5),(736,398,-135,-643,-343,15),
          (871,403,-98,-626,-302,21),(1001,371,-23,-552,-232,15),
          (1104,280,99,-412,-140,6),(1170,163,125,-213,-46,-7),
          (1196,84,64,-107,-24,-15),(1226,83,60,-97,-20,-16),
          (1272,138,120,-150,1,-6),(1323,158,119,-144,16,13)]
    if flat:
        rows=[(429,196,-231,-297,-256,-10),(512,267,-221,-324,-269,2),(666,315,-174,-292,-238,20),
              (829,294,-134,-231,-176,17),(994,217,-52,-161,-117,-12),(1050,132,39,-80,-19,-20),
              (1086,57,53,-53,0,-33),(1122,83,93,-80,10,-30),(1162,147,124,-117,22,-19)]
    n=16 if flat else 20
    vs=[0,.117,.331,.533,.734,.824,.874,.925,1] if flat else [0,.115,.233,.363,.486,.605,.729,.808,.859,.89,.949,1]
    for i,(z,w,front,rear,side,cx) in enumerate(rows):
        A=[]
        for j in range(n):
            t=2*pi*j/n;u,l=sin(t),-cos(t)
            # back is t=0
            q=1+.045*sin(5*t+i*.47)+.022*sin(8*t-i*.2)
            if flat and i<6:q=1+.018*sin(5*t+i*.3)
            if i>=len(rows)-2:q+=.21*cos(n//2*t)+.06*sin(3*t)
            if i in [len(rows)-3,len(rows)-4]:q=1+.062*sin(t*5)
            xx=cx+w*u*q
            yy=side+l*(front-side if l>0 else side-rear)*q
            if not flat:
                yy+=max(l,0)*[0,0,-6,3,10,-1,28,65,53,42,36,38][i]+max(l,0)*u*u*(92+max(0,1-abs(i-4)/2.4)*99)
                if i>=6:yy+=max(0,min(1,(i-6)*.61))*(1-max(l,0))*43
                if i in [6,7,8,9,10,11]:xx-=[8,9,11,18,23,30][i-6]
            else:
                yy-=max(l,0)*[0,30,32,8,4,0,0,0,0][i]
                if i>=5:yy+=[29,52,56,61][i-5]
            zz=z+12*sin(3*t+.26*i)+5*cos(6*t+i)
            if not flat:
                if i<=2:
                    corner=max(0,cos(t+1.1))**24
                    zz-=corner*[22,53,9][i]
                    xx-=corner*[40,68,15][i]; yy-=corner*36
                if i<8:zz+=u*(25*sin(i*.64+.47))+l*max(0,(5-i)*7)
                if i in (8,9):zz=z+9*sin(t+.32)
            elif i<6:
                yy-=[98,56,0,0,0,0][i]
                yy+=(14*sin(t*6+.19*i)+7*sin(t*4))*(1 if i<5 else .55)
                zz-=max(0,cos(t+1.07))**16*max(0,37-12*i)+ (22*cos(4*t) if i==0 else 0)
            if i==len(rows)-1:
                zz=z+18*sin(t*3+.52)+16*cos(6*t)-7+9*sin(9*t)
                if j==3 and not flat:zz=1350
                zz=min(1350,zz)
            A.append(m.vert([xx,yy,zz],pair('sack','sack2',max(0,min(1,(910-z)/390)))))
        zone=m.name
        if i:
            m.join(prev,A,zone,(630,6,388,246) if flat else (6,6,611,346),1-vs[i-1],1-vs[i],i)
        else:
            bottom=A
            m.cap(A,zone+'Base',(744,557,148,28) if flat else (744,501,141,45),0,[cx,side-(98 if flat else 0),z-(58 if flat else 21)],{'sack2':1})
        prev=A
    m.cap(A,zone+'Top',(904,500,105,87) if not flat else (926,263,84,36),i,[cx-30,side+(61 if flat else 43),z-21],{'sack':1})
    return m.finish()
def allskins():
    return build(),sack(),sack(True)
if __name__=='__main__':allskins()
