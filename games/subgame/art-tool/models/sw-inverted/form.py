"""Section drawings of the figure. Adjacent regions share their boundary loops."""
from motion import *
from collections import Counter
def wt(n,m,x):return {n:1-x,m:x}
def mixrot(a,b,t):
    u,_,v=np.linalg.svd(mix(a,b,t))
    return u@v
def swivel(a,b):
    a,b=unit(a),unit(b)
    x,y,z=np.cross(a,b)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+K+K@K/(1+a@b)
class Figure:
    def __init__(self):
        self.p=[]; self.w=[]; self.f=[]; self.group=[];self.st=[]; self.seams=set();self.region=[]
    def add(self,p,w,st=(0,0)):
        self.p.append(p);self.w.append({w:1} if type(w)==str else w);self.st.append(st);self.region.append(self.name)
        return len(self.p)-1
    def face(self,*q):
        self.f.append(q);self.group.append(self.name)
    def cut(self,*q):
        self.seams.update(tuple(sorted(a)) for a in zip(q,q[1:]))
    def loop(self,q):self.cut(*q,q[0])
    def sew(self,a,b,seams=(),skip=()):
        i=j=0
        while i<len(a) or j<len(b):
            x,y=(i+1)/len(a),(j+1)/len(b)
            A,B=a[i%len(a)],b[j%len(b)]
            if i in seams:self.cut(A,B)
            q=[A]
            if x<=y+1.e-7:i+=1;q.append(a[i%len(a)])
            if y<=x+1.e-7:j+=1;q.append(b[j%len(b)])
            q.append(B)
            if (i-1) not in skip:self.face(*q)
    def clean(self):
        use=sorted(set(i for q in self.f for i in q))
        ids={k:i for i,k in enumerate(use)}
        self.f=[tuple(ids[k] for k in q) for q in self.f]
        self.seams={(ids[i],ids[j]) for i,j in self.seams if i in ids and j in ids}
        self.p=np.array([self.p[i] for i in use])
        self.st=np.array([self.st[i] for i in use])
        self.region=np.array([self.region[i] for i in use])
        self.w=[self.w[i] for i in use]
        edges=Counter(tuple(sorted(a)) for q in self.f for a in zip(q,q[1:]+q[:1]))
        print(len(use),'points',sum(len(q)-2 for q in self.f),'triangles',Counter(self.region),'open',[(e,v) for e,v in edges.items() if v!=2][:12])
    def deformed(self,f):
        return np.array([sum(x*(f.p[n]+f.r[n]@bind.r[n].T@(p-bind.p[n])) for n,x in w.items()) for p,w in zip(self.p,self.w)])
def trunk(m):
    m.name='robe'
    T=[]
    for i,(z,w,F,B) in enumerate([
        (912,145,79,94),(981,157,90,108),(1045,123,79,83),(1102,95,72,67),
        (1142,101,74,70),(1181,95,74,66),(1248,115,83,75),(1331,137,96,88),(1414,152,99,101),
        (1460,151,92,105),(1525,150,78,89),(1561,145,66,73),(1585,82,57,61),(1608,52,50,51),
        (1664,42,46,44),(1690,44,52,48),
        (1706,53,69,74),(1733,73,79,94),(1779,85,89,101),(1827,88,96,96),(1869,71,74,80),(1893,46,48,57)]):
        if i==15:m.name='veil'
        row=[]
        for j in range(16):
            t=j*pi/8;x=cos(t); y=sin(t)
            u=w*x;v=(F if y<0 else B)*y;h=z
            if i==0:h-=10*abs(y)**5
            if i<=3:v-=3*y**7
            if 5<=i<=11:
                # hollow at spine, two angular projecting shoulderblades
                fold=sin(5*t+.3*i)*3
                v+=y*fold
                if y>0:v+=(-9*y**22+7*sin(2*t)**2)*min(1,(i-4)*.28)
                else:v-=6*sin(2*t)**2
            if i in (10,11,12):h-=abs(x)**5*[0,5,9][i-10]
            if i==16:h-=15*max(y,0)**3
            if i==18 and y>0:v-=7*sin(2*t)**2
            if i==17:v+=2*abs(y)**8
            if i<6:a,b='hips','spine';r=smooth((h-1050)/158)
            elif i<=11:a,b='spine','chest';r=smooth((h-1235)/143)
            elif i<14:a,b='chest','neck';r=smooth((h-1564)/68)
            else:a,b='neck','head';r=smooth((h-1648)/57)
            weights=wt(a,b,r)
            if 8<=i<=12:
                r=smooth((abs(u)-38)/112)*[.3,.65,.89,.94,.62][i-8]
                weights=wt('chest','shoulder'+('L' if x>0 else 'R'),r)
            pos=sum(bind.pt(n,u*.001,v*.001,h*.001-heights.get(n,1.536))*fac if n in heights else
                    bind.pt(n,(u-34*np.sign(x))*.001,v*.001,(h-1522)*.001)*fac for n,fac in weights.items())
            row.append(m.add(pos,weights,(u*.001,h*.001)))
        if i:
            m.sew(T[-1],row,(0,8) if i not in (9,10,11) else (),[15,0,7,8] if i in (9,10,11) else [])
        T.append(row)
        if i in (11,15,21):m.loop(row)
    for s in [0,8]:
        m.cut(*[T[i][s] for i in range(11,16)])
    return T
def shift(q,k):
    k=k%len(q);return q[k:]+q[:k]
def trunk_openings(m,T):
    side={}
    for k,s in sides.items():
        m.name='robe'
        def r(j,i=0):return T[i][(j if s==1 else 8-j)%16]
        side[k]=[r(3)]+[m.add(bind.pt('hips',s*u*.001,v*.001,-.094),'hips',(s*u*.001,.893)) for u,v in [(50,41),(43,2),(49,-39)]]+[r(-3)]
        leg=[r(j) for j in range(-3,4)]+side[k][1:-1]
        arm=[r(j,8) for j in [-1,0,1]]+[r(1,i) for i in [9,10]]+[r(j,11) for j in [1,0,-1]]+[r(-1,i) for i in [10,9]]
        for row in [leg,arm]:m.loop(row)
        limb(m,k,s,shift(arm,1),True)
        limb(m,k,s,shift(leg,3),False)
    return [T[0][4]]+side['L']+[T[0][12]]+side['R'][::-1]
def limb(m,k,s,opening,arm):
    n,e,w,j=[r+k for r in (['arm','fore','hand','fingers'] if arm else ['leg','shin','foot','toes'])]
    U,L,D=[bind.r[a][:,0] for a in [n,e,w]]
    A,E,B=[bind.p[a] for a in [n,e,w]]
    l,b=(AH,BH) if arm else (AL,BL)
    m.name=n
    # transported coordinates around the bend, starting towards the armpit/upper thigh
    a0=bind.r['chest'] if arm else bind.r['hips']
    C=swivel(a0@(s*X if arm else -Z),U)@a0
    G=(C@-Z if arm else C@(s*X))
    Q=C@Y
    # increasing around ring goes towards back 
    T=swivel(U,L)
    # palm width and palm normal
    width,N=bind.r[w].T[1:]
    fin=swivel(L,D)@T
    mid=fin@G
    sign=np.sign(np.cross(fin@G,fin@Q)@D)
    t0=np.arctan2(mid@N,mid@width)
    start=int(np.rint(t0*12/(2*pi)))
    twist=2*pi*start/12-t0
    prev=opening
    if arm:
        sections=[(.031,71,70),(.081,77,71),(.133,81,75),(.181,42,41),(.29,29,30),
            (l,35,34),(l+.071,33,34),(l+.112,36,34),(l+.209,26,26),(l+b-.057,20,21)]
    else:
        sections=[(.085,80,80),(.149,83,78),(.214,93,85),(.258,55,51),(.336,47,46),(.408,36,36),
            (l,44,43),(l+.082,35,36),(l+.135,43,41),(l+.226,38,37),(l+.319,26,28),(l+b-.063,22,24)]
    for i,(d,h,g) in enumerate(sections):
        if d<l:centre=A+d*U;M=I
        elif d>l:centre=E+(d-l)*L;M=T
        else:centre=E;M=swivel(U,U+L)
        offset=smooth((d-l)/b)*twist*sign
        row=[]
        for z in range(10):
            t=z*pi/5+offset;u,v=cos(t),sin(t)
            offset3=(G*u*h+Q*v*g)*.001
            pos=centre+M@offset3
            if i<3:
                if i==0:
                    pos=mix(m.p[opening[z]],pos,.66 if (arm and u>.4 or not arm and u<-.4) else .88)
                flare=max(0,-v+.1)+.25*max(u,0)
                pos-=Z*flare*(.018 if i==1 else .067 if i==2 else .008)
                if i==2:
                    rip=[.022,-.022,.031,-.021,.017,-.016,.035,-.023,.041,-.016][z]
                    pos+=U*rip-Z*max(0,-v)*rip+G*u*max(0,rip)*.62
                weights=wt('shoulder'+k if arm else 'hips',n,[.31,.87,1][i])
            else:
                weights=wt(n,e,smooth((d-l+.063)/.126))
                if d==l:
                    ax=unit(U-L)
                    pos+=ax*max(0,ax@(pos-E))*.24
                if abs(abs(d-l)-.073)<.016:
                    pos+=unit(U-L)*.016
                if i==8 and not arm:pos+=T@Q*.009
            row.append(m.add(pos,weights,(d,0)))
        m.sew(prev,row,(0,5))
        prev=row
    # wrist
    row=[]
    for z in range(10):
        u,v=cos(z*pi/5+twist*sign),sin(z*pi/5+twist*sign)
        base=swivel(L,L+D)@T
        pos=B+base@(G*u*(.026 if arm else .03)+Q*v*.025)
        row.append(m.add(pos,wt(e,w,.55),(l+b,0)))
    m.sew(prev,row,(0,5));m.loop(row)
    palm(m,w,j,k,arm,row,start,int(sign))
def palm(m,n,j,k,arm,opening,start,sign):
    m.name=n
    # 5 open webs; bulbs flattened on one face by the timber
    r=.046 if arm else .05
    a=.106 if arm else .148
    prev=opening
    for i in [0,1,2]:
        q=[]
        for t in range(12):
            u,v=cos(t*pi/6),sin(t*pi/6)
            if i<2:
                x=[.037,a-.034][i];y=u*[.04,.066][i];z=r-.002-(1-v)*[.022,.018][i]
            else:
                num=t if t<6 else 11-t
                y=(2.5-num)*.031
                x=a-.021*(y/.0775)**2
                z=r-(.002 if t<6 else .026)
            pos=bind.pt(n,x,y,z)
            q.append(m.add(pos,wt(n,j,.28 if i==2 else 0),(x,y)))
        if i==0:
            q0=[q[(start+sign*x)%12] for x in range(12)]
            m.sew(prev,q0,(0,5))
            m.loop(q)
        else:
            m.sew(prev,q,(0,6))
        prev=q
    for i in range(5):
        q=[prev[i],prev[i+1],prev[10-i],prev[11-i]]
        if i:m.cut(q[0],q[3])
        if i%2 or m.name=='mane':m.loop(q)
        direction=[60,27,4,-18,-47][i]
        d=[.103,.149,.169,.153,.117][i]
        if (sides[k]>0) != arm:direction=-[60,27,4,-18,-47][4-i]; d=[.103,.149,.169,.153,.117][4-i]
        if not arm:d*=.84
        d*=1+.082*sin(i*5+sides[k])
        base=a-.021*((2-i)/2.5)**2
        lat=(2-i)*.031
        for t,(u,g) in enumerate([(.432,.0105),(.876,.0165)]):
            row=[]
            ang=radians(direction+(i-2)*t*4.1+sin(i*4+3*sides[k])*5.2*(1-t))
            for y,v in [(1,1),(-1,1),(-1,-1),(1,-1)]:
                x=base+cos(ang)*d*u-y*g*sin(ang)
                z=lat+sin(ang)*d*u+y*g*cos(ang)
                p=bind.pt(n,x,z,r-(.0015 if v==1 else .021+t*.003))
                row.append(m.add(p,j,(x,z)))
            m.sew(q,row,(0,2));q=row
        end=[]
        for y in [1,-1]:
            x=base+cos(ang)*d-y*.0085*sin(ang)
            z=lat+sin(ang)*d+y*.0085*cos(ang)
            end.append(m.add(bind.pt(n,x,z,r-.012),j,(x,z)))
        m.face(q[0],q[1],end[1],end[0]);m.face(q[1],q[2],end[1]);m.face(q[2],q[3],end[0],end[1]);m.face(q[3],q[0],end[0])
        m.cut(q[0],end[0],end[1],q[2])
def fray(m,r,fn,sections):
    for i in range(5):
        q=[r[i],r[i+1],r[10-i],r[11-i]]
        if i:m.cut(q[0],q[3])
        if i%2 or m.name=='mane':m.loop(q)
        for t in range(sections):
            row=[fn(i,t,u,v) for u,v in [(-1,1),(1,1),(1,-1),(-1,-1)]]
            m.sew(q,row,(0,2));q=row
        m.face(*q);m.cut(q[0],q[1],q[2])
def gown(m,opening):
    m.name='skirt'
    prev=shift(opening,10);m.loop(opening)
    origin=bind.p['gownB']
    def pt(x,y,z,t,u,v):
        z+=.008*sin(7*u+2*t)
        p=origin+V(x,y,z)
        return m.add(p,wt('gownF','gownB',.92 if v<0 else .08),(u,y))
    for i,(x,y,z,w,h) in enumerate([(-.004,.079,.013,.085,.051),(-.009,.145,.061,.116,.042),(-.016,.235,.123,.165,.031),(-.055,.406,.165,.212,.022)]):
        row=[]
        for j in range(12):
            u=((j if j<6 else 11-j)-2.5)*.4
            v=1 if j<6 else -1
            row.append(pt(x+w*u,y-.018*u*u,z+v*h*(1-.37*u*u),i*.12,u,v))
        m.sew(prev,row,(0,6));prev=row
    def tip(i,t,u,v):
        a=(i-2)*.4
        reach=[.126,.211,.089,.155,.066][i]
        fac=(.47 if t==0 else 1)
        x=-.055+a*.212+u*(.027 if not t else .009)+fac*(-.019-.008*cos(4*i)+a*.042)
        y=.406-.018*a*a+fac*reach+u*(.004 if not t else .006)
        return pt(x,y,.17+v*(.016 if not t else .009),.6,a+u*(.16 if not t else .03),v)
    fray(m,prev,tip,2)
def hair(m,opening):
    m.name='mane'
    prev=opening
    # locks fan, roll over and curl at the ends
    origin=bind.p['hair1']
    def vert(x,y,z,d,u,v,fac):
        return m.add(origin+V(x,y,z),wt('hair1','hair2',fac),(u,d))
    for i,(x,y,z,w,h,a,d) in enumerate([
        (.001,-.045,.017,.075,.051,0,.04),(.007,-.142,.063,.096,.053,15,.12),
        (.078,-.24,.109,.127,.048,43,.21),(.178,-.321,.124,.148,.039,66,.33),
        (.288,-.34,.12,.154,.04,87,.46),(.419,-.318,.132,.164,.032,100,.59)]):
        row=[]
        for j in range(12):
            u=(2.5-(j if j<6 else 11-j))*.4;v=1 if j<6 else -1
            q=radians(a)
            # varied silhouette break-up through the swept mass
            if i>=3:
                w1=(.015*sin(4.3*j+2*i)+.014*sin(2*i+u))*abs(u)
            else:w1=.0
            row.append(vert(x+cos(q)*(w+w1)*u,y+sin(q)*(w+w1)*u,z+h*v*(1-.47*u*u)+.009*cos(u*8-d*8),d,u,v,[0,.22,.75,1,1,1][i]))
        m.sew(prev,row,(0,8) if i==0 else (0,6));prev=row
    def tip(i,t,u,v):
        a=(2-i)*.4
        x0=.424+cos(radians(109))*a*.151
        y0=-.223+sin(radians(109))*a*.151
        x,y=[[(.46,-.017),(.444,.054),(.383,.103)],[(.514,-.083),(.598,.013),(.575,.101)],[(.559,-.148),(.701,-.163),(.797,-.22)],[(.569,-.239),(.662,-.252),(.733,-.314)],[(.548,-.35),(.646,-.409),(.678,-.462)]][i][t]
        tilt=radians([63,43,16,-6,-18][i]+t*[33,27,-22,-14,-31][i])
        w=[.032,.023,.0068][t]
        return vert(x+sin(tilt)*w*u,y-.13-cos(tilt)*w*u,.136+.012*cos(i+t*1.3)+v*[.024,.016,.009][t],.69+.09*t,a-u*w*6,v,1)
    fray(m,prev,tip,3)
def model():
    m=Figure()
    T=trunk(m)
    bottom=trunk_openings(m,T)
    gown(m,bottom)
    hair(m,T[-1])
    # relax the surface over the junctions before painting
    near=[set() for _ in m.p]
    for q in m.f:
        for a,b in zip(q,q[1:]+q[:1]):near[a].add(b);near[b].add(a)
    for it in range(6):
        prev=np.array(m.p)
        for i,p in enumerate(prev):
            if not near[i]:continue
            n=m.region[i];a,b=m.st[i]
            rate=0
            if n=='robe' and b<1.04:rate=.46 if b<.94 else .23
            if n=='robe' and 1.4<b<1.61:rate=.36 if it<3 else 0
            if n=='skirt' and b<.18:rate=.5 if b<.1 else .31
            if n.startswith('leg') and a<.18:rate=.59 if a<.09 else .21
            if n.startswith('arm') and a<.11:rate=.27 if it<3 else .06
            if n.startswith(('leg','arm')) and it==0 and a>.24:rate=.14
            if rate:m.p[i]=mix(p,prev[list(near[i])].mean(0),rate)
    m.clean()
    return m
if __name__=='__main__':model()
