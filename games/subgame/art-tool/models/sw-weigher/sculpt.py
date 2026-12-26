"""Hand lofted form. The UV coordinates also define the direction of paint flow."""
from controls import *
class Mesh:
    def __init__(self,name):
        self.name=name;self.verts=[];self.weights=[];self.faces=[];self.zones={}
    def add(self,p,w):
        self.verts.append(p)
        w={w:1} if type(w)==str else {k:a for k,a in w.items() if a>0}
        assert len(w)<=4
        self.weights.append({k:a/sum(w.values()) for k,a in w.items()})
        return len(self.verts)-1
    def band(self,a,b,key,size,va,vb,skip=(),off=0):
        N=len(a);assert len(b)==N,(key,len(b),N)
        self.zones[key]=size
        for i in range(N):
            if i in skip:continue
            j=(i+1)%N;u=((i-off)%N)/N
            self.faces.append(([a[i],a[j],b[j],b[i]],key,[(u,va),(u+1/N,va),(u+1/N,vb),(u,vb)]))
    def cap(self,a,key,size=(20,20)):
        self.zones[key]=size
        self.faces.append((a,key,[(.5+.5*sin(t*tau/len(a)),.5+.5*cos(t*tau/len(a))) for t in range(len(a))]))
    def taper(self,a,b,key,size,va,vb,off=0):
        N=len(a);M=len(b)
        self.zones[key]=size
        i=j=0
        while i<N or j<M:
            t=(i+1)*M-(j+1)*N
            ids=[a[i%N]];uv=[(i/N,va)]
            if t<=0:
                i+=1;ids.append(a[i%N]);uv.append((i/N,va))
            if t>=0:
                ids.append(b[(j+1)%M]);uv.append(((j+1)/M,vb))
            ids.append(b[j%M]);uv.append((j/M,vb))
            if t>=0:j+=1
            self.faces.append((ids,key,uv))
    def summary(self):
        print(self.name,len(self.verts),'verts',sum(len(f)-2 for f,k,u in self.faces),'triangles')
        from collections import Counter
        c=Counter(tuple(sorted((i,j))) for f,k,u in self.faces for i,j in zip(f,f[1:]+f[:1]))
        print('edge valence',Counter(c.values()),'atlas area',sum(w*h for w,h in self.zones.values()))
        print('by patch',{a:sum(len(f)-2 for f,k,u in self.faces if k==a) for a in self.zones})
def wt(a,b,f):return {a:1-f,b:f}
def body():
    m=Mesh('body')
    T=[]
    # Rotating transverse sections follow a long arc from sacrum to nape
    for i,(y,z,w,d,r,weights,uv) in enumerate([
        (-75,1452,215,160,0,'hips',1),(-78,1570,191,133,5,wt('hips','spine',.22),.89),
        (-52,1740,181,129,13,'spine',.73),(-5,1895,193,148,23,wt('spine','chest',.38),.59),
        (64,2030,209,158,34,wt('spine','chest',.86),.45),(157,2157,212,164,47,'chest',.32),
        (276,2240,210,147,63,'chest',.19),(372,2281,185,128,74,'chest',.1),
        (413,2289,139,121,79,'chest',.065),(461,2296,156,158,83,wt('chest','neck',.28),.016),
        (481,2299,154,156,84,wt('chest','neck',.4),0),
        (463,2299,83,83,83,wt('chest','neck',.6),.45),(518,2302,69,70,88,'neck',.73)]):
        a=[]
        for j in range(16):
            t=tau*j/16;u,h=sin(t),cos(t)
            R=weights
            p=v(0,y,z)+X*w*u+pitch(r)@Y*d*h
            if 2<=i<=7:
                if h>.5:p[1]-=7*h**18
                if 4<=i<=7 and abs(u)>.5:
                    f=[.15,.48,.68,.56][i-4]*abs(u)**4
                    R=wt('chest','shoulder'+('R' if u>0 else 'L'),f)
            if i in (8,9,10):
                p[1]+=(-24 if h>.95 else 4)*((i-8)/2)
                p[2]+=12*max(0,-h)
            if i in (5,6) and j in (4,12):
                a.append(-1);continue
            a.append(m.add(p*.001,R))
        if i:
            if i<=10:m.band(T[-1],a,'chest',(354,310),prev,uv,[3,4,11,12] if 5<=i<=7 else [],8)
            else:m.band(T[-1],a,'neck',(170,57),prev,uv,off=8)
        T.append(a);prev=uv
    coat(m,T[0])
    for k,s in sides.items():
        # perimeter of cut shoulder socket, from front underarm towards back
        rail=[T[4][j*s] for j in (3,4,5)]+[T[i][5*s] for i in (5,6)]+[T[7][j*s] for j in (5,4,3)]+[T[i][3*s] for i in (6,5)]
        sleeve(m,rail[-2:]+rail[:-2],k,s)
    portrait(m,T[-1])
    scales(m)
    return m
def coat(m,root):
    a=root
    rag=[84,-42,43,-39,82,-26,23,-67,115,-36,21,-114,53,-72,29,-103]
    for i,(z,y,w,d,t) in enumerate([(1320,-64,239,193,.18),(1100,-48,261,236,.54),(909,-53,284,249,.84),(808,-64,274,243,1)]):
        b=[]
        for j in range(16):
            h=tau*j/16
            u,g=sin(h),cos(h)
            f=1+(.028+.033*t)*cos(h*7+.6*t)*t
            p=v(w*u*f+10*t,y+d*g*f,z+rag[j]*t**5+u*18*t)
            q=smooth(.5+g*1.76)
            frot=min(1,t*5.0)*(1-.56*u**20)
            W={"hips":1-frot,"coatF":q*frot,"coatB":(1-q)*frot}
            b.append(m.add(p*.001,W))
        m.band(a,b,'skirt',(380,222),0 if not i else prev,t,off=8)
        prev=t;a=b
    # Deep return of the cloth leads to the branching trouser loops
    b=[]
    for j in range(16):
        h=tau*j/16
        b.append(m.add(v(.187*sin(h),-.060+.144*cos(h),1.396-.027*abs(cos(h))+.032*max(cos(h),0)),{'hips':.8,'coatF':.2*max(cos(h),0),'leg'+('R' if j<8 else 'L'):.18*abs(sin(h))}))
    m.band(a,b,'lining',(174,86),1,0)
    c=m.add(v(0,-.053,1.322),'hips')
    for k,s in sides.items():
        a=[b[j*s] for j in range(9)]+[c]
        # front of the ankle and the instep advance into a soft, splayed shoe
        L,S,G=[n+k for n in ('leg','shin','foot')]
        for i,(z,x,y,w,d,h,wg,t) in enumerate([
         (1263,100,-49,51,57,55,wt('hips',L,.75),.04),
         (1080,111,-10,53,63,58,L,.2),(852,115,24,49,56,51,L,.36),
         (774,115,35,51,60,46,wt(L,S,.5),.419),(707,117,22,43,42,46,S,.469),
         (574,121,-4,46,48,59,S,.57),(298,132,-37,29,32,34,S,.75),
         (179,132,-43,28,32,33,S,.83),(139,131,-44,38,43,41,wt(S,G,.18),.86),
         (111,130,-43,39,52,54,wt(S,G,.65),.89),(90,130,-34,53,109,81,G,.14),
         (70,130,18,70,203,146,G,.49),(44,130,23,71,237,152,G,.7),
         (17,130,24,74,238,155,G,.88),(0,130,24,67,212,151,G,1)]):
            if i in (6,8,12):continue
            b0=[]
            for j in range(10):
                h0=(j-2)*tau/10
                u,g=sin(h0),cos(h0)
                xx=x+w*u; yy=y+(d if g>0 else h)*g; zz=z
                if i>=10:
                    xx+=.188*(yy+45)+11*sin(h0*2)
                    if i in (11,12):zz-= (34 if i==11 else 18)*max(0,g)**2
                    if i in (13,14):zz+=11*max(g,0)**5
                b0.append(m.add(.001*v(s*xx,yy,zz),wg))
            m.band(a,b0,('shoe' if i>=10 else 'hose')+k,(120,66) if i>=10 else (94,286),0 if i in (0,10) else prev,t/.89 if i<10 else t,off=7)
            prev=t/.89 if i<10 else t;a=b0
        m.cap(a,'sole'+k,(32,66))
def sleeve(m,rail,k,s):
    A,E=bones['arm'+k][1:];W=bones['fore'+k][2]
    a=rail;prev=0
    U,D,H='arm'+k,'fore'+k,'hand'+k
    for i,(x,y,z,w,d,angle,weight,t) in enumerate([
     (268,231,2219,75,116,8,wt('shoulder'+k,U,.44),.076),
     (291,241,2122,87,96,0,wt('shoulder'+k,U,.85),.2),
     (323,230,1910,68,75,4,U,.408),(327,232,1825,82,80,7,wt(U,D,.11),.49),
     (335,241,1765,76,85,13,wt(U,D,.54),.56),(343,273,1708,69,74,25,wt(U,D,.94),.624),
     (350,323,1619,64,73,26,D,.731),(361,390,1453,68,69,25,D,.898),
     (365,423,1394,83,82,24,wt(D,H,.16),.968),(366,431,1374,77,77,24,wt(D,H,.27),1)]):
        b=[]
        if i==8:continue
        for j in range(10):
            h=(j-1)*tau/10;u=-cos(h);g=-sin(h)
            q=v(s*x,y,z)+w*u*v(s,0,.22 if i<5 else .063)+d*g*pitch(-angle)@Y
            if i==0:
                q[0]-=s*9*max(0,u)+s*16*min(0,u)
                q[2]+=103*u+12*(1-u*u);q[1]+=16*u
            if i==1:q[2]+=24*u
            if i in (3,5):q[2]+=16*sin(h*2+.68)
            if i in (8,9):q[2]+=11*cos(4*h+.9*s)
            b.append(m.add(q*.001,wt("shoulder"+k,U,.149) if i==0 and u>.78 else weight))
        m.band(a,b,'sleeve'+k,(151,288),prev,t,off=1)
        prev=t;a=b
    if s==1:hook(m,a,W)
    else:hand(m,a,W)
def hook(m,a,w):
    # Five-sided sickle section, rotated so the opening reads from front and profile
    Q=unit(X+.74*Y);R=unit(Y-.74*X)
    prev=0
    for i,(x,z,r,t) in enumerate([(0,0,41,.06),(0,62,47,.148),(0,88,35,.19),
       (0,249,28,.47),(12,302,31,.55),(50,340,31,.625),(101,344,30,.708),
       (146,311,26,.793),(157,261,19,.87),(142,213,13,.95),(120,196,8.4,1)]):
        path=[0,0,0,4,30,68,110,146,182,219,243][i]
        q=Q*cos(radians(path))+Z*sin(radians(path))
        b=[]
        for j in range(6):
            ang=(j-.6)*tau/6
            b.append(m.add(w+.001*(Q*x-Z*z-r*(q*cos(ang)+.87*R*sin(ang))),wt('foreR','handR',.5) if i==0 else 'handR'))
        if i==0:m.taper(a,b,'ferrule',(56,22),0,1)
        else:m.band(a,b,'hook',(90,213),(prev-.06)/.94,(t-.06)/.94)
        a=b;prev=t
    m.cap(a,'hookcut',(10,10))
def hand(m,a,w):
    prev=0
    for i,(x,y,z,r,d,t) in enumerate([(0,0,0,29,35,0),(0,15,51,28,32,.28),(3,34,97,36,53,.51),(8,41,144,35,58,.78),(5,48,171,30,52,1)]):
        b=[]
        for j in range(8):
            ang=(j-.8)*tau/8
            u,g=cos(ang),-sin(ang)
            thumb=max(0,u+g*.69)*[0,0,15,18,3][i]
            b.append(m.add(w+.001*v(-x+u*r+thumb,y+g*d+thumb*.41,-z+(6*g if i>2 else 0)),wt('foreL','handL',.5) if not i else 'handL'))
        if i==0:m.taper(a,b,'cuffL',(57,20),0,1)
        else:m.band(a,b,'palm',(106,101),prev,t,skip=[7] if i==3 else [])
        if i==3:
            ring=[a[7],a[0],b[0],b[7]]
            c=[m.add(w+.001*v(*q),'handL') for q in [(39,137,-140),(60,113,-142),(52,113,-169),(29,139,-163)]]
            m.band(ring,c,'thumb',(61,50),0,1)
            tip=m.add(w+.001*v(40,145,-174),'handL')
            m.zones['thumbtip']=(34,34)
            uvs=[(0,0),(1,0),(1,1),(0,1)]
            for j in range(4):
                m.faces.append(([c[j],c[(j+1)%4],tip],'thumbtip',[uvs[j],uvs[(j+1)%4],(.5,.5)]))
        a=b;prev=t
    # one extended index and the remaining fingers curled together
    for i,rings in enumerate([[(6,84,192,15,17), (11,104,241,12,14),(8,140,288,11,11),(6,158,303,8,9)],
      [(9,21,195,24,31),(6,27,223,20,23),(-7,42,240,16,21),(-30,67,226,13,18)]]):
        b=[a[j%8] for j in ([5,6,7,0,1] if i==0 else [1,2,3,4,5])]
        v0=0
        for h,(x,y,z,r,d) in enumerate(rings):
            c=[]
            for j in range(5):
                an=(j-2)*tau/5
                q=pitch(0)@lean(([-4,-13,-36,-66][h] if i else 0))@X
                p=w+.001*(v(-x,y,-z)+(q if i==0 else -q)*sin(an)*r+(Y if i==0 else -Y)*cos(an)*d)
                c.append(m.add(p,'handL'))
            m.band(b,c,'digits'+str(i),(52,80),v0,(h+1)*.25)
            v0=(h+1)*.25;b=c
        m.cap(b,'nail'+str(i),(14,14))
def portrait(m,neck):
    # Coordinates calibrated from front & profile gouache. Sculpt the brow,
    # temples and cheeks explicitly. The back opening turns into the neck.
    rows=[];prev=0
    data=[
    # row, width, brow, temple, back
    (42,92,1032,1138,1244),(100,156,961,1130,1318),(193,191,911,1114,1351),
    (273,193,888,1103,1355),(346,184,855,1097,1344),(402,181,903,1090,1332),
    (451,163,897,1092,1302),(509,137,919,1089,1261),(553,128,927,1073,1198),
    (608,133,872,1039,1110),(677,168,840,1012,1043),(704,152,850,987,1026)]
    def xyz(px,py,pz):return v(px*.00049,.717-(py-1030)*.00049,2.5-(pz-18)*.00049)
    for i,(z,w,f,d,b) in enumerate(data):
        a=[]
        for j in range(16):
            l=min(j,16-j)
            if (3<i<7 and l>6) or (5<=i<=7 and l==0):
                a.append(-1);continue
            k=1 if j<=8 else -1
            h=pi*l/8
            x=w*sin(h);y=d-(d-f if l<4 else b-d)*cos(h);zz=z
            if 3<=i<=9:
                if l==1:
                    x=[51,41,38,46,43,31,33][i-3];y=f+[6,4,0,4,3,4,6][i-3]
                if l==2:
                    x=w*.607;y=f+[26,14,21,17,58,71,29][i-3]
                if l==3:
                    x=w*.88;y=f+[58,94,88,75,106,116,97][i-3]
                if l==4:
                    x*=1.03 if i in (5,6) else .91
            # irregular swept masses over the ears
            if l in (4,5,6,7) and 2<=i<=7:
                mul=1 if l==5 else .53 if l==4 else .38
                surge=[16,104,31,121,48,6][i-2]
                if l==5 and i in (3,5):
                    y+=95+27*k;zz-=34 if i==3 else 4
                if l in (4,5):
                    x+=(surge+9*k)*mul
                    if i==6 and l==4:x+=19
                if l==6 and i==2:y+=54
            if i>=8 and l>3:zz-=max(0,1-(i-8)/3)*(l-3)*5
            if i>=10 and i==11:zz+=3*sin(3*h+.4*k)
            a.append(m.add(xyz(k*x,y,zz),'head'))
        if i:
            m.band(rows[-1],a,'face',(425,275),prev,(z-42)/662,
                   (list(range(6,10)) if 4<=i<=7 else [])+([15,0] if 5<=i<=8 else []),8)
        prev=(z-42)/662;rows.append(a)
    m.cap(rows[0],'pate',(64,64))
    m.cap(rows[-1],'brush',(66,34))
    rail=[rows[7][j] for j in (8,7,6)]+[rows[i][6] for i in (6,5,4)]+[rows[3][j] for j in (6,7,8,9,10)]+[rows[i][10] for i in (4,5,6)]
    rail+=[rows[7][10],rows[7][9]]
    m.band(neck,rail,'neck',(170,57),.73,1,off=8)
    # Ridge and wings of nose then long needle descending away from moustache
    for i,(z,y,w) in enumerate([(402,866,24),(451,831,32),(509,813,37)]):
        b=[rows[5+i][15]]+[m.add(xyz(r*w,y+(17 if r else 0),z),'head') for r in [-1,0,1]]+[rows[5+i][1]]
        if not i:m.taper([rows[4][j] for j in [15,0,1]],b,'bridge',(69,24),0,1) # remove closing back
        else:m.band(a,b,'bill',(88,55),.5*(i-1),.5*i,skip=(4,))
        if not i:m.faces.pop()
        a=b
    a=a+[rows[8][j] for j in [1,0,15]]
    t0=0
    for i,(z,y,w,h,t) in enumerate([(581,829,32,39,.16),(705,794,24,33,.45),(950,753,15,15,1)]):
        b=[m.add(xyz(w*sin((j-2)*pi/4),y-h*cos((j-2)*pi/4),z),'head') for j in range(8)]
        m.band(a,b,'nose',(64,133),t0,t,off=6)
        a=b;t0=t
    m.cap(b,'nib',(11,11))
    for k,s in sides.items():
        loops=[]
        for j in range(10):
            h=tau*j/10;c=cos(h);g=sin(h)
            q=v(s*(.04+.026*c),.809-.014*c,2.303+.026*g)
            d=unit(v(s*c,-.36*c,g))
            loops.append([m.add(q+.0081*(d*cos(t*tau/3)+unit(v(.36*s,1,0))*sin(t*tau/3)),'head') for t in range(3)])
        for j in range(10):
            m.band(loops[j],loops[(j+1)%10],'specs'+k,(18,86),j/10,(j+1)/10,skip=[0] if j==4 else [])
        a=[loops[4][0],loops[5][0],loops[5][1],loops[4][1]]
        if k=='L':m.band(b,a,'bow',(21,12),0,1)
        b=a
def scales(m):
    for i,(y,z,w,d,r,k) in enumerate([
        (-213,1541,218,138,7,1),(-187,1727,241,155,16,1),(-147,1917,259,161,28,2),(-70,2090,286,167,44,3),(92,2309,217,141,65,3)]):
        # the interior and exterior of each pan are one hollow swept lip
        U=pitch(r)@Z;D=pitch(r)@-Y
        org=v(0,y,z)*.001
        V=D*.95-U*1.09;B=U+.24*D
        ctr=org+.001*(d+[-2,7,23,43,-2][i])*D+.036*U
        prev=0
        for l,(r0,height,t) in enumerate([(.48,-135,0),(.82,-79,.19),(1,0,.375),(.95,17,.43),(.43,-112,.79)]):
            a=[]
            for j in range(11):
                h=j*tau/11;u=sin(h);g=cos(h)
                p=ctr+.001*(r0*(u*X*w+g*V*d)+height*B+(u*.058*w*(-1)**i+sin(3*h+i)*4)*B+U*(r0**2*27*u*u-39*max(g,0)**2*r0))
                p-=.001*D*max(0,-g)**2*(1-r0)*[31,46,46,70,37][i]
                a.append(m.add(p,'pans' +str(k)))
            if l==0:m.cap(a,'panfoot'+str(i),(48,32))
            else:m.band(b,a,'scale'+str(i),(230,85),prev/.79,t/.79,off=6)
            prev=t;b=a
        m.cap(a,'panwell'+str(i),(57,38))
def beam():
    m=Mesh('beam')
    prev=0
    for i,(y,r,z,t) in enumerate([(-1560,1.12,8,0),(-1474,1.12,5,.03),(-1462,.87,0,.04),
        (41,1.12,3,.47),(1827,.8,5,.959),(1843,1.02,8,.965),(1940,1.05,15,1)]):
        b=[]
        for j,(u,h) in enumerate([(-.71,1),(.69,1),(1,.64),(1,-.8),(.63,-1),(-.75,-1),(-1,-.63),(-1,.71)]):
            b.append(m.add(pivot+spar@v(.049*u*r,y*.001,.061*h*r+.001*z),'beam'))
        if i:m.band(a,b,'wood',(120,557),prev,t)
        else:m.cap(b,'end0',(40,40))
        prev=t;a=b
    m.cap(a,'end1',(40,40))
    def lathe(n,key,size,rows,N):
        p=bones[n][1]
        for i,(z,r,t) in enumerate(rows):
            a=[m.add(p+.001*(yaw(j*360/N)@Y*r-Z*z),n) for j in range(N)]
            if i:m.band(b,a,key,size,prev,t)
            else:m.cap(a,key+'top',(85,85) if n=='dish' else (20,20))
            prev=t;b=a
        m.cap(a,key+'btm',(75,75) if n=='dish' else (56,56))
    lathe('dish','tray',(325,86),[(798,159,0),(726,284,.46),(723,300,.52),(803,258,.76),(831,173,1)],16)
    for i in range(3):
        top=bones['dish'][1]
        u=yaw(i*120+7)@Y
        for j,(r,z) in enumerate([(15,57),(291,717)]):
            a=[m.add(top+u*r*.001-z*.001*Z+.012*(u*cos(h*tau/3)+np.cross(Z,u)*sin(h*tau/3)),'dish') for h in range(3)]
            k='chain'+str(i)
            if not j:m.cap(a,k+'t',(7,7))
            else:m.band(b,a,k,(17,190),0,1)
            b=a
        m.cap(a,k+'b',(7,7))
    lathe('poise','lead',(167,128),[(65,27,0),(104,18,.09),(157,21,.184),(167,58,.22),(221,101,.344),(424,145,.844),(469,143,.95),(485,118,1)],8)
    return m
if __name__=='__main__':
    for m in [body(),beam()]:m.summary()
