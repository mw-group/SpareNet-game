"""The Hand-over-Hand. Longitudinal landmarks in metres, h measured down from the beam.
Each port shares its boundary vertices. No embedded primitives or internal clothing."""
from math import pi,sin,cos,sqrt,radians
import numpy as np
def V(*x):return np.array(x,float)
X,Y,H=I=np.eye(3)
O=V(0,0,0)
def unit(v):return v/max(np.linalg.norm(v),1e-8)
def mix(a,b,f):return a+(b-a)*f
def rot(j,a):
    r=I.copy()
    a=radians(a);i,k=(j+1)%3,(j+2)%3
    r[i,i]=r[k,k]=cos(a);r[i,k]=-sin(a);r[k,i]=sin(a)
    return r
def orient(t,b=0,p=0):return rot(2,t)@rot(1,b)@rot(0,p)
def basis(t,side=X):
    t=unit(t); y=unit(np.cross(t,side))
    return np.column_stack((np.cross(y,t),y,t))
def pair(a,b,r):return {a:1-r,b:r}
def sides():
    return [('R',-1),('L',1)]
def weight(w):
    if isinstance(w,str):return {w:1.}
    return {n:f for n,f in w.items() if f>1e-6}
# Center lines: beam, three fused holds and lowest pair of wrists
anchor=[O,V(-.123,-.106,1.897),V(.130,.019,3.737),V(-.046,.135,5.562),V(.01,-.11,7.20225)]
skew=[(0,0,0),( .206,-.045, .043),(.191,.08,-.048),(.158,-.058,.05),(.297,.015,-.019)]
def hold(i,s):return anchor[i]+V(*skew[i])*s
hips=[V(.021,-.161,.387),V(-.192,.036,2.315),V(.224,-.12,4.140),V(-.115,.010,5.989)]
chests=[V(-.045,-.050,.89),V(.018,.124,2.778),V(.090,-.058,4.610),V(-.008,.084,6.455)]
hpS=[(.28,.197,-8,5),(.176,.133,23,-9),(.256,.192,-19,-7),(.181,.136,15,11)]
chS=[(.325,.204,-14,-6),(.211,.146,27,12),(.345,.23,10,9),(.222,.148,-18,-9)]
elbows=[
 [(-.479,-.079,1.375),(.307,-.185,1.334)],
 [(-.184,-.147,3.250),(.402,.152,3.194)],
 [(-.367,-.170,5.141),(.458,.170,5.074)],
 [(-.296,.130,6.837),(.355,-.120,6.857)]]
def elbow(i,s):return V(*elbows[i][int(s>0)])
def body(i,t):
    a,b=hpS[i],chS[i]
    # flexed back curves, strong rotation between pelvis and shoulders
    p=mix(hips[i],chests[i],t)+sin(pi*t)*V([.044,-.042,.039,-.024][i],[.085,.067,.095,.052][i],0)
    return p,mix(np.array(a[:2]),np.array(b[:2]),t),orient(mix(a[2],b[2],t),mix(a[3],b[3],t))
def shoulder(i,s):
    c,d,M=body(i,1)
    return c+M@V(s*d[0]*.91,0,.012)
def skull(i):
    c,d,M=body(i,1)
    return c+M@V([.035,-.016,-.026,.006][i],-d[1]*.56,.097),orient([-28,39,-15,-8][i],[10,-13,-16,9][i],[11,8,15,-9][i])
def neck(i):
    c,Q=skull(i)
    return c
class Surface:
    def __init__(self,name):
        self.name=name; self.v=[];self.w=[];self.f=[];self.tags=[];self.seams=set();self.notes=[]
    def point(self,p,w,tag=''):
        self.v.append(np.array(p));self.w.append(weight(w));self.notes.append(tag)
        return len(self.v)-1
    def mark(self,*vs):
        self.seams.update(tuple(sorted((j,k))) for j,k in zip(vs,vs[1:]))
    def split(self,r):
        self.mark(*r,r[0])
    def emit(self,*f):
        self.f.append(f);self.tags.append(self.tag)
    def band(self,a,b,cut=(),skip=()):
        # zipper of two sections keeping the meridians aligned
        j=k=0;n=len(a);m=len(b)
        while j<n or k<m:
            x,y=a[j%n],b[k%m]
            if j in cut and round(j*m/n)==k:self.mark(x,y)
            if abs((j+1)/n-(k+1)/m)<1e-5 or (j<n and k<m and round((j+1)*m/n)==k+1 and round((k+1)*n/m)==j+1):
                if j not in skip:self.emit(x,a[(j+1)%n],b[(k+1)%m],y)
                j+=1;k+=1
            elif (j+1)/n<(k+1)/m:
                self.emit(x,a[(j+1)%n],y);j+=1
            else:
                self.emit(x,b[(k+1)%m],y);k+=1
    def ring(self,c,M,w,d,n,wt,offset=None):
        r=[]
        for j in range(n):
            t=2*pi*j/n; x=sin(t);y=-cos(t)
            loc=V(w*x,d*y,0)
            if offset is not None:loc=offset(loc,j,x,y)
            r.append(self.point(c+M@loc,wt if not callable(wt) else wt(j,x,y),self.tag))
        return r
    def cap(self,r):
        self.split(r);self.emit(*r)
    def tidy(self):
        used=sorted(set(k for f in self.f for k in f));d={k:i for i,k in enumerate(used)}
        self.v=np.array([self.v[k] for k in used]);self.w=[self.w[k] for k in used]
        self.notes=[self.notes[k] for k in used]
        self.f=[tuple(d[k] for k in f) for f in self.f];self.seams={(d[j],d[k]) for j,k in self.seams if j in d and k in d}
        print(self.name,len(self.v),'points',sum(len(f)-2 for f in self.f),'triangles')
        # diffuse weights on the actual surface
        adj=[set() for v in self.v]
        for f in self.f:
            for j,k in zip(f,f[1:]+f[:1]):adj[j].add(k);adj[k].add(j)
        for phase in range(3):
            vs=self.v.copy()
            for j,a in enumerate(adj):
                tag=self.notes[j]
                i='abcd'.index(tag[0])
                height=vs[j,2]; t=height-chests[i][2]; h=height-hips[i][2]
                r=0.
                if ('arm' in tag or 'coat' in tag) and -.2<t<.19:r=.425
                if ('leg' in tag or 'coat' in tag) and -.174<h<.035:r=.36
                if 'head' in tag and t<.205 and i!=3:r=.27
                if i>0 and 'leg' in tag:
                    s=-1 if '-1' in tag else 1
                    dist=height-hold(i,s)[2]
                    if dist>.128:r=max(r,.23)
                if i<3 and 'arm' in tag:
                    s=-1 if '-1' in tag else 1
                    dist=hold(i+1,s)[2]-height
                    if .031<dist<.137:r=.239
                if phase>1:r*=.57
                if r>0:self.v[j]=mix(vs[j],vs[list(a)].mean(0),r)
        for _ in range(2):
            w1=[]
            for j,a in enumerate(adj):
                q={}
                fall=.22 if 'digit' not in self.notes[j] else .04
                for k in [j,*a]:
                    for n,w in self.w[k].items():q[n]=q.get(n,0)+w*(1-fall if j==k else fall/len(a))
                q=dict(sorted(q.items(),key=lambda p:-p[1])[:4]);den=sum(q.values())
                w1.append({n:w/den for n,w in q.items()})
            self.w=w1
def trunk(m,i):
    a='abcd'[i]
    m.tag=a+' coat'
    T=[]
    # crotch, hip swell, gathered waist, sash, underarm, shoulder, neck
    sections=[
    [(0,.94,.94),(.15,.961,1.03),(.32,.841,.93),(.42,.808,.9),(.676,.71,.86),(.978,.84,1.),(1.166,.547,.625)],
    [(0,1,1),(.163,1,1.02),(.36,.71,.79),(.509,.91,.978),(.704,.815,.899),(.99,.95,1.12),(1.207,.58,.735)],
    [(0,1.,1.),(.184,1.08,1.09),(.302,.88,.92),(.45,.913,.94),(.627,.743,1),(.977,.868,1.06),(1.161,.473,.57)],
    [(0,.94,1),(.136,1.079,1.02),(.293,.815,.79),(.47,1.023,1.012),(.686,.8,1.),(.969,.904,1.019),(1.166,.535,.727)]][i]
    for k,(t,sx,sy) in enumerate(sections):
        c,d,M=body(i,t);w,r=d*V(sx,sy)
        if k==6:c=neck(i)+M@V(0,.040,.001)
        def sculpt(p,j,x,y):
            if k==0:p[2]-=.059*(1-abs(x))**2
            if k==1:p[2]+=.019*x
            if k in (2,3):
                p[2]+=[.028,-.034,.043,-.031][i]*x+.02*y
            if k==4:p[2]+=.027*abs(x)**4
            if k==5:
                p[2]-=.029*abs(x)
                p[1]+=y*(.026*abs(x)**.5-.029*abs(y)**9)
            if k==6:p[2]-=.014*abs(x)**2
            scallop=.055*sin(j*4.7+i+k*.5)+.035*cos(2.48*j+k)
            p[:2]*=1+scallop
            return p
        def W(j,x,y):
            wt=[a+'hips',pair(a+'hips',a+'spine',.24),pair(a+'hips',a+'spine',.68),a+'spine',pair(a+'spine',a+'chest',.61),a+'chest',pair(a+'chest',a+'head',.32)][k]
            if k==5 and abs(x)>.8:wt=pair(a+'chest',a+'arm'+('L' if x>0 else 'R'),.235)
            return wt
        R=m.ring(c,M,w,r,12,W,sculpt)
        if k:m.band(T[-1],R,[1,7],(2,3,8,9) if k>=5 else ())
        T.append(R)
    # one crotch saddle shared by the two trouser tubes
    bridge=m.point(hips[i]-H*.085,a+'hips',m.tag)
    ports={}
    for suffix,s in sides():
        legs=([T[0][j] for j in range(7)]+[bridge]) if s>0 else [T[0][0],bridge]+T[0][6:]
        j=3*s
        arm=[T[5][j-1],T[4][j-1],T[4][j],T[4][j+1],T[5][j+1],T[6][j+1],T[6][j],T[6][j-1]]
        if s<0:arm=arm[4:]+arm[:4]
        ports[s]=legs,arm
        m.split(legs);m.split(arm)
    m.split(T[-1])
    return ports,T[-1]

def head(m,i,r):
    a='abcd'[i]
    m.tag=a+' head'
    c,M=skull(i)
    if i!=3:
        for k,(z,w,d,dy) in enumerate([(.061,.113,.109,-.019),(.132,.135,.141,-.016),(.218,.114,.128,-.022),(.266,.064,.087,-.012)]):
            def folds(p,j,x,y):
                p[2]+=(.014*x-.008*y)*[-.87,1,1][i]
                if k>=2:p[2]+=.022*sin(j*4.3+i)*(.5 if k==2 else 1)
                if k==3 and j==(1,6,7)[i]:p[2]+=.067;p[0]+=.021
                p[1]+=y*.014*cos(j*4+i+.6*k)
                return p
            n=8
            R=m.ring(c+M@V(0,dy,z),M,w*[1,.91,1.06][i],d,n,pair(a+'chest',a+'head',.83 if k==0 else 1),folds)
            m.band(r,R,(3,9) if len(r)==12 else (2,6))
            r=R
        m.cap(r)
    else:
        # The bottom man's face. Meridians trace beard, lips, tip of nose,
        # eye sockets, brow ridge, hairline and the uneven fall of the hair.
        for k,(z,w,front,back) in enumerate([
        (.035,.081,.132,.080),(.080,.091,.127,.092),(.114,.100,.147,.11),(.158,.101,.122,.13),
        (.191,.11,.123,.137),(.238,.128,.126,.128),(.317,.048,.054,.052)]):
            def shape(p,j,x,y):
                if y<0:
                    p[1]=y*front
                    if j in (1,11):
                        p[0]*=.75
                        p[1]-=[.01,.011,-.009,.000,.013,.006,0,0][k]
                    if j in (2,10):p[1]-=.010
                    if j==0:
                        p[2]+=[-.02,0,0,0,-.009,-.023,0,0][k]
                        p[1]-=[.011,0,.009,0,0,0,0,0][k]
                if j in (3,9) and k==2:p[0]*=1.13
                if k>4:
                    p[0]-=.011*(k-4)
                    p[2]+=.032*sin(j*3.76+k*.47)
                    p[1]+=.024*sin(j*4.25+k)
                return p
            R=m.ring(c+M@V(0,-.034,z),M,w,back,12,a+'head',shape)
            m.band(r,R,(3,9));r=R
        m.cap(r)

def hooks(m,s,r):
    m.tag='a knee'+str(s)
    # Ankles curl back over the bar. The bare toes turn down and in.
    rows=[
    (.191,-.186,.263, .142,.161, 4),
    (.211,-.146,.177, .129,.122, 17),
    (.197,-.117,.107, .091,.09, 34),
    (.185,-.051,.069, .079,.067, 66),
    (.183,.043,.074, .080,.069, 116),
    (.176,.123,.142, .080,.087, 151),
    (.164,.203,.282, .073,.073, 165),
    (.156,.252,.394, .049,.047, 181),
    (.150,.242,.449, .061,.062, 224),
    (.131,.195,.475, .067,.042, 260),
    (.103,.147,.465, .048,.024, 282)]
    for k,(x,y,h,w,d,angle) in enumerate(rows):
        M=rot(0,angle)
        c=V(s*x+.021*(1-k/10),y+(.025*s if k>5 else 0),h+.021*s*(1 if k in (0,1,7,8,9,10) else 0))
        wt=pair('ahips','alegs',.48 if k==0 else .94 if k==1 else 1)
        R=m.ring(c,M,w,d,8,wt)
        m.band(r,R,(2,6));r=R
        if k in (2,5,8):m.split(r)
    m.cap(r)
def trousers(m,i,s,r,grip):
    a='abcd'[i]
    m.tag=a+' leg'+str(s)
    start=hold(i,s)
    c,M=hips[i],body(i,0)[2]
    end=c+M@V(s*hpS[i][0]*.57,0,-.015)
    knee=mix(start,end,.55)+V(s*[0,.041,.058,.027][i],[-.09,-.11,-.093,-.072][i],0)
    if i==1:
        g=m.ring(start+H*.0005,I,.051,.050,8,'ahands',lambda p,j,x,y:p+H*(.21*s*p[0]-.14*p[1]))
        m.cap(g);grip=g
    m.split(grip)
    for k,(f,w,d) in enumerate([(.236,.076,.079),(.55,.108,.126),(.78,.114,.129)]):
        p=mix(start,knee,f/.55) if f<=.55 else mix(knee,end,(f-.55)/.45)
        Q=orient(mix(0,hpS[i][2],f),0,[-10,-3,11][k])
        def shape(q,j,x,y):
            q[2]+=.009*sin(4*j+s+i+k)+.009*s*x
            q[0]*=1+.096*cos(j*4+s*k+i)
            return q
        b=[1,.855,1.087,.81][i]
        R=m.ring(p,Q,b*w,b*d,8,pair('abc'[i-1]+'hands',a+'legs',[.86,1,1][k]) if k<2 else pair(a+'legs',a+'hips',.78),shape)
        m.band(grip,R,(2,6));grip=R
    m.band(grip,r,(2,6))
def arm(m,i,s,suffix,r):
    a='abcd'[i];A,E,B=shoulder(i,s),elbow(i,s),hold(i+1,s)
    U=a+'arm'+suffix;F=a+'fore'+suffix
    m.tag=a+' arm'+str(s)
    # Humerus, flexor, elbow, brachioradialis, wrist, fused palm and heel.
    profiles=[
    [(.137,.139),(.18,.113),(.34,.089),(.49,.071),(.62,.092),(.803,.052),(.89,.075),(.943,.106),(1,.076)],
    [(.15,.092),(.31,.099),(.394,.066),(.513,.057),(.605,.075),(.834,.047),(.898,.076),(.96,.104),(1,.075)],
    [(.147,.147),(.326,.161),(.401,.153),(.446,.102),(.533,.09),(.652,.094),(.822,.058),(.88,.079),(.934,.11),(1,.083)],
    [(.14,.116),(.25,.084),(.36,.079),(.52,.056),(.64,.076),(.865,.045),(1,.051)]][i]
    for k,(f,w) in enumerate(profiles):
        t=[.487,.506,.526,.49][i]
        p=mix(A,E,f/t) if f<t else mix(E,B,(f-t)/(1-t))
        Q=basis(mix(unit(E-A),unit(B-E),np.clip((f-.32)/.32,0,1)),orient(chS[i][2]*(1-f))@X)
        if f>.88:Q=basis(mix(Q[:,2],H,(f-.88)/.12))
        def shape(q,j,x,y):
            q[0]*=1+.074*sin(k*2.1+j+i)
            q[1]*=1+.092*sin(j*3+s*k)
            if k==0:q[2]+=-s*x*.036+.022*cos(3*j+i)
            if k in (1,2,3) and i in (1,2):q[2]+=.018*x*s+.017*sin(j*2+s)
            if f>.868 and i<3:
                # One rounded, grown-over heel inside each hand. The long
                # outer plane of the palm curls around it, obliquely.
                inner=max(0,-x*s)
                if f<.92:
                    q[0]-=.040*s*inner**1.65
                    q[1]-=.015*inner
                    q[2]+=.012*s*x+.013*y+.008*sin(j+i+s)
                if .92<f<1:
                    q[0]+=.011*s*(1+.32*y)
                    q[2]-=.004*s*x+.002*j/8
                if f==1 and i!=0:
                    q[0]-=.008*s
                    q[2]+=.016*sin(j*1.56+i)
            if f>.92 and i<3:
                q[0]-=.013*s*max(0,-x*s)**2*(.25 if i==0 and f==1 else 1)
                if f<1:q[2]+=.018*x*s-.016*y+.008*sin(j*3+i)
                if f<1 and f>.91:q[1]*=1+.105*sin(j*3+s)
                if f==1 and i==0:q[2]=.21*q[0]*s-.14*q[1]
            return q
        if f<.32:wt=pair(a+'chest',U,.735 if k==0 else 1.)
        elif f<.7:wt=pair(U,F,np.clip(.5+(f-t)*4.7,0,1))
        elif i<3:wt=pair(F,a+'hands',max(0,min(1,(f-.835)/.133)))
        else:wt=pair(F,'hand'+suffix,max(0,(f-.87)*3.75))
        R=m.ring(p,Q,w,w*(.772 if f==1 and i==3 else 1.04),8,wt,shape)
        m.band(r,R,(2,6));r=R
    if i==0:m.cap(r)
    elif i==3:openpalm(m,r,suffix,s)
    return r
def openpalm(m,r,suffix,s):
    m.tag='d palm'+str(s)
    B=hold(4,s)
    Q=orient(-s*9,s*12,10 if s<0 else 4)
    h='hand'+suffix;d='fingers'+suffix
    # local rows with edges enclosing the thumb and four separate finger roots
    m.split(r)
    def row(z,w,t):
        R=[]
        for j in range(8):
            x=[0,.68,1,.68,0,-.68,-1,-.68][j]
            y=[-1,-.88,0,.88,1,.88,0,-.88][j]
            R.append(m.point(B+Q@V(w*x,y*t,z),h,m.tag))
        return R
    b=row(.065,.089,.048);m.band(r,b,(2,6))
    j0=2*s
    edge=[b[j0-1],b[j0],b[j0+1]]
    c=row(.121,.094,.034)
    m.band(b,c,(2,6),((j0-1)%8,j0%8))
    thumb=edge+[c[j0+1],c[j0],c[j0-1]]
    m.tag='d digit'+str(s)
    m.split(thumb)
    for k,(x,y,z,w) in enumerate([(.127,-.031,.103,.031),(.162,-.061,.145,.019)]):
        T=[]
        for j in range(6):
            t=j*pi/3
            T.append(m.point(B+Q@V(s*(x+w*.56*cos(t-pi/3)),y+w*sin(t-pi/3)*s,z-w*.86*cos(t-pi/3)),h,m.tag))
        m.band(thumb,T,(0,3));thumb=T
    m.cap(thumb)
    m.tag='d palm'+str(s)
    grid=[]
    for y in [-1,1]:
        grid.append([m.point(B+Q@V(.044*u,y*.024,.158-.007*u*u),pair(h,d,.24),m.tag) for u in range(-2,3)])
    end=grid[0][2:]+grid[1][::-1]+grid[0][:2]
    m.band(c,end,(2,6))
    m.tag='d digit'+str(s)
    for j in range(4):
        r=[grid[0][j],grid[0][j+1],grid[1][j+1],grid[1][j]]
        m.split(r)
        u=j-1.5;l=[.098,.128,.141,.127][j if s==1 else 3-j]
        for k,(f,w) in enumerate([(.565,.019),(1.,.013)]):
            C=V(u*(.044+.026*f),-.004*f-.041*f*f+.009*u*s*f,.158-.007*u*u+l*f)
            R=[m.point(B+Q@(C+V(x*w,y*w,-(.34*y-.105*x)*w*f)),pair(h,d,.897 if k==0 else 1),m.tag) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            m.band(r,R,(0,2));r=R
        m.cap(r)
def build():
    upper=Surface('upper');lower=Surface('lower')
    grips={}
    for i in range(4):
        m=lower if i else upper
        ports,r=trunk(m,i);head(m,i,r)
        for suffix,s in sides():
            leg,opening=ports[s]
            if i==0:hooks(m,s,leg)
            else:trousers(m,i,s,leg,grips[s])
            grips[s]=arm(m,i,s,suffix,opening)
    # Tattered fabric is part of the silhouette and grows out of the coat itself
    for m in (upper,lower):m.tidy()
    def flap(m,tag,index,mid,end,width=.58):
        f=[j for j,t in enumerate(m.tags) if t==tag][index]
        r=m.f[f];assert len(r)==4
        vs=list(m.v); m.v=vs
        p=np.array([vs[k] for k in r]);o=p.mean(0)
        m.tag=tag[0]+' rag'
        m.split(r)
        m.f[f]=r[0],r[1],r[2]
        tri=[r[0],r[2],r[3]]
        t=[m.point(o+V(*mid)+(vs[k]-o)*width,m.w[k],m.tag) for k in tri]
        m.band(tri,t,(0,1));j=m.point(o+V(*end),m.w[r[2]],m.tag)
        for k in range(3):m.emit(t[k-1],t[k],j)
        m.mark(t[0],j,t[1]);m.v=np.array(m.v)
    flap(upper,'a head',27,(-.048,-.046,.108),(.028,-.087,.283),.84)
    flap(upper,'a coat',52,(.037,.114,.118),(-.017,.128,.361))
    flap(lower,'b coat',32,(-.148,.042,.056),(-.255,.037,.152),.85)
    flap(lower,'b coat',44,(-.155,.004,.128),(-.212,-.105,.347),.94)
    flap(lower,'b coat',41,(-.046,.095,.174),(-.142,.104,.392),.78)
    flap(lower,'b head',21,(.045,-.062,.088),(.038,-.047,.201))
    flap(lower,'c coat',26,(.121,.055,.048),(.167,.055,.187),.87)
    flap(lower,'c coat',39,(.122,.141,.134),(.230,.180,.214),.83)
    flap(lower,'c head',32,(-.013,-.047,.065),(.01,-.01,.151))
    flap(lower,'d coat',38,(.123,-.012,.109),(.184,-.039,.225),.91)
    flap(lower,'d coat',44,(-.114,.063,.139),(-.197,.028,.225),.9)
    flap(lower,'d coat',52,(.029,.081,.14),(.019,.09,.34))
    flap(lower,'d head',70,(-.059,-.056,.068),(-.063,-.077,.137),.72)
    # Both perimeters of the detachable joint are locked to the same moving frame.
    for m,tag in [(upper,'a arm'),(lower,'b leg')]:
        for j,lab in enumerate(m.notes):
            if lab.startswith(tag):
                s=-1 if '-1' in lab else 1
                x,y,h=m.v[j]-hold(1,s)
                if abs(h-.21*s*x+.14*y)<.003:m.w[j]={'ahands':1.}
    for m in (upper,lower):print('final',m.name,len(m.v),sum(len(f)-2 for f in m.f))
    return upper,lower
if __name__=='__main__':build()
