"""The pattern is described in bind space, in millimetres. Convert to Blender axes at assembly."""
from rig import *
from math import sin,cos,pi,sqrt,exp
hero=File('refs/sw-hero.glb')
TAU=2*pi
def mix(a,b,t):return a*(1-t)+b*t
def clamp(t):return min(max(t,0),1)
def wt(**w):
 w={k:v for k,v in w.items() if v>1e-6}
 s=sum(w.values())
 assert 0<len(w)<=4
 return {k:v/s for k,v in w.items()}
def blend(a,b,t):
 return wt(**{k:mix(a.get(k,0),b.get(k,0),t) for k in dict.fromkeys([*a,*b])})
def side(s):return 'L' if s==1 else 'R'
def uvrect(x,y,w,h):
 return lambda u,v:(x+u*w,y+v*h)
def source(i):
 m=hero.mesh(i);idx,f=weld(m['POSITION'],m['f'])
 return m['POSITION'][idx].astype(float)*1000,[{hero.joints[j]:float(v) for j,v in zip(joints,weights) if v>0} for joints,weights in zip(m['JOINTS_0'][idx],m['WEIGHTS_0'][idx])],f,m['TEXCOORD_0'][m['f']]*1024
class Model:
 def __init__(self,name):
    self.name='coat-'+name;self.p=[];self.w=[];self.f=[];self.uv=[];self.tags=[]
 def add(self,p,w):
    self.p.append(np.array(p,dtype=float));self.w.append(w if type(w)!=str else {w:1.})
    return len(self.p)-1
 def face(self,F,T,tag,rev=False):
    if rev:F=F[::-1];T=T[::-1]
    if len(F)==4:
        a,b,c,d=(self.p[q] for q in F)
        if np.linalg.norm(d-b)<np.linalg.norm(c-a):
            F=list(F[1:])+[F[0]];T=list(T[1:])+[T[0]]
    for j in range(2,len(F)):
        self.f.append([F[0],F[j-1],F[j]])
        self.uv.append([T[0],T[j-1],T[j]])
        self.tags.append(tag)
 def strip(self,A,B,uv,t0,t1,tag,rev=False,loop=True,span=(0,1),skip=()):
    if loop:A=A+[A[0]];B=B+[B[0]]
    m,n=len(A)-1,len(B)-1;i=j=0
    def T(u,t):return uv(mix(*span,u),t)
    while i<m or j<n:
        a,b=(i+1)/m,(j+1)/n
        F=[A[i]];U=[T(i/m,t0)];start=i
        if a<=b+1e-7:
            i+=1;F.append(A[i]);U.append(T(a,t0))
        if b<=a+1e-7:
            F.append(B[j+1]);U.append(T(b,t1))
        F.append(B[j]);U.append(T(j/n,t1))
        if b<=a+1e-7:j+=1
        if start not in skip:self.face(F,U,tag,rev)
 def cap(self,r,center,size,tag,rev=False,peak=None):
    def T(i):
        t=TAU*i/len(r);return (center[0]+size[0]*sin(t),center[1]+size[1]*cos(t))
    if peak!=None:
        for j in range(len(r)):self.face([r[j-1],r[j],peak],[T(j-1),T(j),center],tag,rev)
    else:
        l,h=0,len(r)-1
        while h-l>1:
            if (h-l)%2:ii=[l,l+1,h];l+=1
            else:ii=[l,h-1,h];h-=1
            self.face([r[i] for i in ii],[T(i) for i in ii],tag,rev)
 def finish(self):
    self.p=np.asarray(self.p);self.f=np.asarray(self.f);self.uv=np.asarray(self.uv);self.tags=np.array(self.tags)
    assert len(np.unique(self.f))==len(self.p)
    self.j=np.zeros((len(self.p),4),'u1');self.v=np.zeros((len(self.p),4),'f')
    for i,w in enumerate(self.w):
        for k,(b,val) in enumerate(w.items()):
            self.j[i,k]=hero.joints.index(b);self.v[i,k]=val
    return self

copies={}
def portrait():
 m=Model('head');p,w,f,uv=source(0)
 order={}
 for i,q in enumerate(p):
    if 480<=i<576:continue
    if 446<=i<474:
        # lift the root of the hair inside the sweatband
        t=(i-446)*TAU/28
        q[:]=[-106*sin(t),1711+16*cos(t),119*cos(t)+3*max(cos(t),0)]
    order[i]=m.add(q,w[i])
 for face,T in zip(f,uv):
    if any(j not in order for j in face):continue
    k=max(face)
    if k<390:tag='face';box=(5,7,391,216);dst=(4,472,310,174)
    elif 576<=k<=607:
        j=int(k>591)
        if T[:,0].min()>=990:
            tag='earcap'+str(j);box=(991,997-32*j,28,22);dst=(402+22*j,520,14,12)
        else:tag='ear'+str(j);box=(812+59*j,471-351*j,57,49);dst=(322+40*j,520,32,32)
    else:tag='hair';box=(270,342.5,331,65.5);dst=(322,472,162,40)
    copies[tag]=(box,dst)
    m.face([order[i] for i in face],(T-box[:2])/box[2:]*dst[2:]+dst[:2],tag)
 # The shaped brim is listed clockwise from the lifted front in bind space.
 rim=[
    (0.0, 1742.47, 214.0),
    (44.721, 1739.992, 205.467),
    (78.325, 1731.389, 189.395),
    (110.662, 1712.675, 170.25),
    (151.486, 1699.965, 139.244),
    (178.237, 1686.907, 104.044),
    (186.758, 1682.741, 62.492),
    (192.353, 1678.777, -12.063),
    (188.98, 1678.452, -71.424),
    (168.621, 1681.709, -113.852),
    (135.561, 1677.127, -142.627),
    (96.796, 1673.244, -162.916),
    (51.295, 1667.257, -182.665),
    (-0.0, 1662.373, -200.091),
    (-52.927, 1661.634, -203.461),
    (-102.5, 1667.553, -187.733),
    (-144.454, 1675.682, -157.623),
    (-185.065, 1680.355, -106.874),
    (-202.223, 1678.66, -76.345),
    (-215.0, 1673.034, -40.041),
    (-218.534, 1676.305, 6.283),
    (-210.548, 1679.627, 53.741),
    (-191.665, 1687.437, 102.895),
    (-159.265, 1695.489, 147.182),
    (-114.419, 1705.873, 182.936),
    (-57.193, 1731.554, 204.903),
 ]
 old=[446]+list(range(473,446,-1));U=uvrect(4,654,360,110)
 # The brim doubles back on itself. The outside edge is fine felt, not a separate trim.
 V=[0,.15,.32,.36,.71,.849,.931,1]
 for j,n in enumerate([26,26,26,26,22,18,16]):
    r=[]
    for i in range(n):
        t=i*TAU/n; c=cos(t);s=sin(t)
        # A quiet, slightly sagged felt disc with a hand-worn lift across the front third.
        wave=3.2*sin(3*t+.5)+2.4*cos(5*t-.25)+1.6*sin(7*t+.5)
        x=[162*s,rim[i][0],rim[i][0],107*s,105*s-2,91*s-4,63*s-5][j]
        z=[170*c,rim[i][2],rim[i][2],119*c,115*c-2,98*c-4,67*c-4][j]
        y=[1705+19*c+.56*wave,rim[i][1],rim[i][1]+12.3,1724+15*c,1751+12*c,1769+9*c+.26*wave,1781+6*c+.3*wave][j]
        if j>=3:x+=s*wave*.29;z+=c*wave*.27
        r.append(m.add((x,y,z),'head'))
    if j==3:
        # Interpolate the lining of the felt from the outer fold to the
        # sweatband. Its winding follows the root of the hero's hair.
        for k in range(n):
            base=m.p[r[k]]
            m.p[526+k]=mix(base,m.p[578+k],.52)-[0,15,0]
    m.strip(old,r,U,V[j],V[j+1],'felt')
    old=r
 m.cap(old,(427,709),(54,54),'crown',False,m.add((-9,1792,1),'head'))
 return m.finish()

def sleeveUV(s):return uvrect(492 if s==-1 else 632,4,132,292)
def armplace(s,d,a,r,zr=None):
    if zr==None:zr=r
    z=-8+8*abs(d-315)/310
    return np.array([s*(168+.766044*d+.64279*r*sin(a)),1455-.64279*d+.766044*r*sin(a),z+zr*cos(a)])
def arms():
 m=Model('arms');p,w,f,uv=source(2)
 for s,offset in [(-1,0),(1,228)]:
    U=sleeveUV(s);S=side(s)
    # Fist and wrist rings are the unchanged grip geometry.
    rows=[(10,1,.425),(12,.935,.439),(24,1.30,.46),(36,1.29,.533),(48,1.215,.573),(60,1.156,.613),(84,1.19,.678),(96,1.15,.731),(108,1.53,.754),(120,1.68,.79)]
    old=None
    for j,(start,k,v) in enumerate(rows+[(132+12*i,1,.834+i*.0237) for i in range(7)]):
        a=offset+(start if j else 0)
        C=p[a:a+12].mean(0);r=[]
        for t in range(12):
            i=(t+9)%12;b=a+i
            q=p[b];ang=i*TAU/12
            if j==0:q=C+(q-C)*.86
            if j==9:q=C+(q-C)*k
            if j==8:q=q-np.array([.766*s,-.643,0])*6
            if 4<=j<9:
                wave=sin(ang*3+j*1.9)+sin(5*ang-.51*j+s)
                q=C+(q-C)*(k+(.026 if j in (7,8) else .044)*wave)
                q=q+np.array([.766*s,-.643,0])*2.5*wave
            if j in (1,2,3):
                axis=np.array([.766044*s,-.642788,0])
                origin=np.array([s*168,1455,-7])
                radial=np.array([s*.642788*sin(ang),.766044*sin(ang),cos(ang)])
                leng=[0,259,278.5,318][j]+[0,-6,-6,-5][j]*cos(ang)+[0,1,0,0][j]*sin(ang)
                if j==2:leng=max(leng,275+2*cos(ang))
                rad=[0,42.63,52.4,52.3][j]+[0,.62,1.35,2.1][j]*sin(3*ang+s+j)
                if j==1:rad+=1.35*max(0,cos(ang))
                q=axis*leng+radial*rad+origin
                q=p[b]+(q-p[b])*min(1,24.95/np.linalg.norm(q-p[b]))
            weights=w[b]
            if j==2:weights={'arm'+S:.89,'fore'+S:.11}
            if j==10:weights={'hand'+S:.805,'fore'+S:.195}
            if j==9:weights={'hand'+S:.16,'fore'+S:.84}
            r.append(m.add(q,weights))
        if old!=None:m.strip(old,r,U,v0,v,'sleeve'+S,s==1)
        old=r;v0=v
    rr=[m.add(p[offset+216+(i+9)%12],w[offset+216+(i+9)%12]) for i in range(12)]
    m.strip(r,rr,U,v0,1,'sleeve'+S,s==1)
    m.cap(rr,(418+(s+1)*17,546),(12,6),'glove'+S,s==1)
 return m.finish()

def legs():
 m=Model('legs');p,w,f,uv=source(3)
 # One continuous fork across the seat and inseams
 for i in range(41):
    q=p[i].copy()
    if i>=20:q[[0,2]]*=.936
    if i==40:q[1]=864
    m.add(q,w[i])
 m.strip(list(range(20)),list(range(20,40)),uvrect(492,708,168,56),0,1,'hip')
 for s in (-1,1):
    S=side(s);a=41 if s<0 else 317
    U=uvrect(492 if s==-1 else 632,304,132,396)
    old=([40]+list(range(20,31))) if s<0 else ([40,20]+list(range(39,29,-1)))
    v0=0
    for j in (0,1,2,3,5,6,8,9):
        r=[]
        for i in range(12):
            b=a+j*12+i;q=p[b].copy()
            t=i*TAU/12
            q[0]=s*89+(q[0]-s*89)*(.91+.035*sin(3*t+j))
            if j==0:q[1]=828+5*cos(t)
            if j==1:q[1]=765+8*cos(t)
            q[2]*=.87+.05*cos(4*t-j)
            if 1<=j<=5:q[1]+=(4*sin(3*t+j))
            r.append(m.add(q,w[b]))
        v=[.061,.118,.19,.253,.302,.33,.364,.391,.416,.444][j]
        m.strip(old,r,U,v0,v,'leg'+S,s>0);old=r;v0=v
    # Soft folded shaft into instep, then a turned, slightly sprung double sole.
    for j,(height,rx,front,heel,v) in enumerate([
      (414,53,42,-63,.46),(405,62,53,-69,.475),(379,62,53,-72,.51),
      (282,58,45,-74,.596),(218,48,35,-60,.66),(191,53,46,-66,.69),(159,48,40,-58,.723),
      (138,53,48,-61,.746),(106,48,58,-62,.78),(81,49,92,-65,.811),(64,55,160,-67,.86),
      (47,58,196,-68,.906),(32,58,200,-67,.931),(23,62,206,-71,.956),(3,60,204,-69,1)]):
        r=[]
        for i in range(12):
            t=(i-2)*TAU/12;c=cos(t);b=sin(t);wr=sin(2*t+j*1.8+s*.7)+.65*sin(4*t-j*.7)
            x=88+rx*b; y=height;z=mix(heel,front,(1+c)*.5)
            if j<8:
                x+=b*wr*(2 if j<5 else 5);z+=c*wr*(3 if j<4 else 6)
                y+=wr*(4 if j<5 else 8)+b*4
            else:
                fac=clamp((j-8)/3)
                x+=fac*(7*c+np.sign(b)*abs(c)*abs(b)*15)
                z+=fac*c*(1-abs(c))*53
                y+=max(c,0)**2*[7,6,2,1,1,3,6][j-8]
                if j==14:y-=3
            alpha=clamp((151-y)/82);toe=clamp((z-100)/82)
            D=wt(**{'shin'+S:1-alpha,'foot'+S:alpha*(1-toe),'toe'+S:alpha*toe})
            r.append(m.add((x*s,y,z),D))
        m.strip(old,r,U,v0,v,'leg'+S,s>0)
        old=r;v0=v
    m.cap(old,(690+48*(s>0),736),(19.8,28),'sole'+S,s>0)
 # Taper the soft shaft underneath the knee and cut down the fullness of
 # the trousers where the turned-back vents brush against the inner thigh.
 m.finish()
 x,y,z=m.p.T
 taper=np.interp(y,[185,230,280,370,403,421,560,672,750,826,870],[0,.095,.21,.22,.16,.13,.06,.10,.127,.05,0])
 x-=(x-89*np.sign(x))*taper
 z-=(z+np.interp(y,[190,405,560],[10,10,0]))*(taper+np.interp(y,[200,270,380,410],[0,.06,.062,0]))
 return m

def body():
 m=Model('body')
 U=uvrect(4,4,480,460)
 # 40 meridians. Keep the armhole edge as a shared set of vertices.
 rows=[]; waist=0
 for j,(y,rx,rz,cy,v) in enumerate([
 (1511,68,73,-1,0),(1513,89,82,-1,.021),(1503,171,100,-5,.052),
 (1464,179,109,-1,.081),(1413,176,112,3,.118),(1351,168,110,1,.165),
 (1298,169,105,-1,.207),(1206,164,108,-1,.274),(1143,165,110,0,.326),
 (1106,165,111,0,.358),(1088,159,104,0,.374),(1079,164,111,0,.383),
 (1063,164,111,0,.396),(1053,162,106,0,.404)]):
    r=[]
    for i in range(40):
        if 2<j<6 and min(i,abs(i-20),40-i)<2:r.append(None);continue
        t=(i-10)*TAU/40;c=cos(t);b=sin(t);a=abs(b)
        x=rx*b;z=rz*c+cy;h=y
        if j>=2:
            z+=c*(a**2)*(41 if j<7 else 25)
            x+=b*(1-a)*(28 if j<7 else 16)
        if j in (1,2,3):
            h+=max(0,1-a**2)*[3,12,9][j-1]-max(c,0)*[14,34,19][j-1]-a**6*[6,9,0][j-1]
        if j in (2,3): h-=a**3*12+8*a
        if j in (4,5,6): x-=b*a**4*[10,19,17][j-4]
        if j==0:h+=8*max(-c,0)**2
        if j in (0,1): h+=max(-c,0)*[25,13][j]+a**2*17-max(c,0)*[3,5][j]
        if j==2 and min(i,40-i,abs(i-20))<3:h+=12
        # Raised fronts of the turned lapel, diagonal drag around the ribs.
        fold=sin(10*t+.45*j)+.65*sin(6*t-.69*j+.2)
        amp=[0,.6,1,1,1.4,2,2.5,3,4,4,1,0,0,1][j]
        x+=amp*fold*b;z+=amp*fold*c
        h+=amp*.64*fold+sin(2*t-.7)*clamp((j-5)/4)*8
        if 2<=j<=9 and abs(t)<.95:
            z+=12*exp(-((t-(.53-.125*(j-2)))/.19)**2)+10*exp(-((t+(.51-.107*(j-2)))/.21)**2)*clamp((6-j)*.5)
        S=side(1 if b>0 else -1)
        sh=clamp((abs(x)-72)/107)*[0,.3,.87,.95,1,.85,.38,0,0,0,0,0,0,0][j]
        D=blend({'chest':1.},{'shoulder'+S:1},sh)
        if j>=5:
            D=blend(D,{'spine':1},[.12,.43,.92,1,1,1,1,1,1][j-5])
            D=blend(D,{'hips':1},[0,0,.2,.59,.84,.92,.964,.989,1][j-5])
        if j>=7 and i>=20 and i<=32:
            # The cord rises to the rear of the belt and lifts it with the flask
            pickup=exp(-((i-25.8)/3.4)**2)*[.05,.26,.56,.71,.8,.86,.94][j-7]
            D=blend(D,{'skirtB':1},pickup)
        r.append(m.add((x,h,z),D))
    if j:
        skip=[38,39,0,1,18,19,20,21] if 2<j<=6 else []
        m.strip(rows[-1],r,U,v0,v,'trunk',True,skip=skip)
    rows.append(r);v0=v
 for s in (-1,1):
    S=side(s);A=sleeveUV(s)
    def get(j,a):return rows[j][(10+10*s-s*a)%40]
    old=[get(j,i) for j,i in [(6,0),(6,1),(6,2),(5,2),(4,2),(3,2),(2,2),(2,1),(2,0),(2,-1),(2,-2),(3,-2),(4,-2),(5,-2),(6,-2),(6,-1)]]
    v0=0
    for j,(d,ra,rz,v,frac) in enumerate([(66,72,69,.095,.42),(102,69,63,.157,.74),(150,64,63,.235,.95),(184,63,61,.293,1),(212,63,60,.343,1),(235,62,61,.369,1),(258,62,61,.393,1)]):
        r=[]
        for i in range(12):
            t=(i-3)*TAU/12
            w=sin(3*t+1.24*j+s)+.63*cos(4*t-.94*j)
            a=[1,2,3,4,2,1,1][j]
            q=armplace(s,d+w*a,t,ra+w*a,rz+w*a)
            if j in (1,2,3,4):
                q+=np.array([-s*.64*sin(t),-.766*sin(t),-cos(t)])*([0,6,6,4,2][j]+max(0,-sin(t))*3)
            if j>=3 and i in (2,3,4): q[2]+=max(0,51-q[2])
            D=blend({'shoulder'+S:.72,'chest':.28},{'arm'+S:1},frac)
            if j<=1:
                q[1]+=max(0,-sin(t))*[22,9][j]
                q[0]+=s*max(0,-sin(t))*[19,10][j]
                q[1]+=max(0,sin(t))*[13,9][j]
                q-=np.array([s*.643,.766,0])*max(0,sin(t))**2*[11,5][j]
            if j<=1:
                q[0]-=s*max(0,sin(t))**1.4*[20,5][j]
                q[1]-=max(0,sin(t))**1.6*[1,6][j]
            if j>=4:
                ax=np.array([s*.766044,-.642788,0])
                origin=np.array([s*168,1455,-7])
                radial=np.array([s*.642788*sin(t),.766044*sin(t),cos(t)])
                bend=-6*cos(t)+1.5*sin(2*t+s)
                d2=[213,236,257.8][j-4]+bend
                ra2=[58.5,57.8,54.57][j-4]+[1.4,1,.4][j-4]*w+1.25*max(0,cos(t))
                if j==6:
                    d2+=1.6*max(0,sin(t))+1.5*cos(t)
                    ra2+=1.5*max(0,-cos(t))
                q=origin+ax*d2+ra2*radial
            if s==1 and j in (3,4,5) and i in (8,9,10):
                # Clear the crown on the overhead wind-up.
                q[2]+=[3.6,5,2][j-3]*(1 if i==9 else .74)
            r.append(m.add(q,D))
        m.strip(old,r,A,v0,v,'upper'+S,s==1)
        old=r;v0=v
 # Skirt. The first and last two stitches of the width are the reverse folds of the vents.
 waist=rows[-1];seat={}
 m.drops={}
 for s in (-1,1):
    S=side(s)
    old=[waist[(10+i*s)%40] for i in range(21)]
    oldv=.404;allrows=[old];returns={}
    # front and back returns end independently so the vent can open all the way
    for j,(y,rx,front,back,v) in enumerate([
       (1003,170,126,117,.443),(947,182,131,124,.482),(886,191,136,132,.527),
       (825,193,146,145,.577),(761,194,149,157,.626),(696,195,145,158,.68),
       (612,196,147,156,.744),(527,198,150,161,.812),(449,199,146,156,.873),
       (364,203,143,150,.937),(305,204,149,154,.98),(283,203,147,150,1)]):
        r=[]
        for i in range(21):
            t=i*pi/20;c=cos(t);b=sin(t);a=abs(c);u=i/20
            hem=clamp((j-1)*.12)
            gap=(7+hem*14) if i<10 else (0 if j<3 else 6.2+clamp((j-3)*.16)*3)
            # Cut the volume slightly square around the twin knees
            flare=b**.93
            x=s*(gap*(1-flare)+rx*flare)
            z=(front if c>0 else back)*c*(1+.32*b*b)
            drag=sin(6*t+.55*s+.16*j)+.6*cos(11*t-.15*j+.3*s)
            depth=(3+3*hem)*drag
            h=y+(8*sin(3*t-.7*s)+7*cos(7*t+.2*s)+11*s*c)*(hem**2)+4*drag
            x+=s*depth*b;z+=depth*c
            if i>10:
                z-=max(0,(i-14)/6)*[16,20,27,24,20,22,18,20,27,27,21,21][j]
            if i>10 and s>0:
                # the rear right of the pattern lies flat beneath the bottle
                z+=max(0,1-abs(x-128)/94)*[12,17,19,9,0,0,0,0,0,0,0,0][j]
            # Split below the seat. Move into the knee and out again at the shin.
            thigh=[.096,.29,.53,.78,.91,.94,.95,.95,.94,.94,.94,.94][j]
            skirt=[.13,.33,.35,.2,.09,.06,.05,.05,.06,.06,.06,.06][j]*a**2
            if s>0 and i>11 and j<4:
                k=clamp((abs(x)-40)/45)*clamp((i-11)/4)
                thigh*=1-k*[.8,.87,.82,.36][j]
                skirt=mix(skirt,[.41,.73,.82,.45][j],k)
            if i>=11:
                f=clamp((i-10)/8)
                skirt=mix(skirt,[.28,.54,.67,.71,.62,.48,.39,.325,.28,.227,.185,.18][j],f)
                thigh*=1-f*[.76,.76,.6,.39,.25,.12,.07,0,0,0,0,0][j]
            if s>0 and j<3 and i>10:
                skirt=mix(skirt,.92,exp(-((i-15.45)/3.1)**2)*[1,.51,.09][j])
            thigh=min(thigh,1-skirt)
            shin=[0]*8+[.44,.72,.81,.81]
            shin[6:8]=[.075,.24]
            if i>=11:
                z-=clamp((i-11)/5)*[0,0,0,0,0,10,16,19,24,24,22,23][j]
                shin[j]=mix(shin[j],[0,0,0,0,0,0,.01,.09,.38,.72,.84,.88][j],clamp((i-11)/4))
            D=wt(**{'hips':1-thigh-skirt,'leg'+S:thigh*(1-shin[j]),'shin'+S:thigh*shin[j],('skirtF' if c>0 else 'skirtB'):skirt})
            if i==20 and j<3:
                D={'hips':1-skirt,'skirtB':skirt}
                if s<0: seat[j]=m.add((0,y,z),D)
                r.append(seat[j])
            else:r.append(m.add((x,h,z),D))
        # two halves of the unwrap meet down the centre lines
        for k in range(2):
            a,b=k*10,k*10+10;u0=(10+s*a)%40;u1=u0+s*10
            if u1<0:u0+=40;u1+=40
            # allow a narrow band of lining at the two vents
            def span(t):
                return ((u0+(1 if k==0 else 0)*s*t)/40,(u1-(1 if k==1 else 0)*s*t)/40)
            U0=span(int(j>(3 if k else 0)));U1=span(int(j>=(3 if k else 0)))
            for l in range(10):
                t0,t1=l/10,(l+1)/10
                m.face([old[a+l],old[a+l+1],r[a+l+1],r[a+l]],[U(mix(*span0,t),vv) for span0,t,vv in [(U0,t0,oldv),(U0,t1,oldv),(U1,t1,v),(U1,t0,v)]],'skirt'+S,s>0)
        for i,step in [(0,1),(20,-1)]:
            if i==20 and j<3:continue
            q=m.p[r[i]].copy()
            q[0]-=s*(1+hem*3);q[2]-=step*(13+hem*12);q[1]+=3
            extra=(i==20 and s<0) or (i==0 and s>0)
            if extra:q[2]-=step*(11+hem*8)
            rr=m.add(q,m.w[r[i]])
            u0=(10+i)/40;u1=u0+s*step/40
            first=(3 if i==20 else 0)
            if extra:
                ubase=u0;u0+=s*step/100
                p=q.copy()
                p[0]=-s*([9,17,20,23,26,29,31,34,39,46,52,56][j]) if not i else -s*[0,0,0,11,20,23,25,29,31,36,37,38][j]
                p[1]+=8+hem*20
                bone='skirtB' if i else 'skirtF'
                # return passes underneath the opposite front at rest
                p[2]-=step*(6 if not i else 5)
                D2=blend(m.w[rr],{bone:1}, .038 if i else .035)
                ext=m.add(p,D2)
                if j==first:
                    m.face([old[i],rr,ext],[U(ubase,oldv),U(u0,v),U(ubase,v)],'lining'+S,s*step>0)
                else:
                    m.face([ext0,returns[i],rr,ext],[U(ubase,oldv),U(u0,oldv),U(u0,v),U(ubase,v)],'lining'+S,s*step>0)
                ext0=ext
            if j==first:
                m.face([old[i],r[i],rr],[U((10+i)/40,oldv),U(u1,v),U(u0,v)],'lining'+S,s*step>0)
            else:
                m.face([returns[i],old[i],r[i],rr],[U(u0,oldv),U(u1,oldv),U(u1,v),U(u0,v)],'lining'+S,s*step>0)
            returns[i]=rr
        old=r;oldv=v;allrows.append(r)
    # Four off-grain linen bags, pitched with the fold they are resting on.
    for back in (0,1):
        code=2*back+int(s>0);A=uvrect(322+42*code,560,34,86)
        # Bilinear evaluation also transfers the support weights.
        def under(row,col):

            a=int(row);b=int(col);R=[]
            for h in (a,a+1):
                k,l=allrows[h][b:b+2];R.append((mix(m.p[k],m.p[l],col-b),blend(m.w[k],m.w[l],col-b)))
            return mix(R[0][0],R[1][0],row-a),blend(R[0][1],R[1][1],row-a)
        m.drops[code]=[]
        for j,v in enumerate([0,.13,.36,.64,.89,1]):
            r=[]
            for i in range(7):
                u=i/6
                # Both bags are cut into the side, with a high inside corner.
                # Their far corners just turn the side seam onto the back.
                if back:
                    inside=[4.29,4.47,4.66,4.71,4.85,5.52][j]
                    outside=[12.79,13.13,13.68,13.98,13.99,13.33][j]
                    b=4.72+2.37*v+u*mix(.05,-.23,v)-.18*sin(pi*u)+.09*sin(11*u-s)
                else:
                    inside=[2.89,3.05,3.28,3.63,4.09,4.64][j]
                    outside=[11.99,12.35,12.83,13.36,13.84,13.35][j]
                    b=.41+3.56*v+u*mix(1.42,-.39,v)+.37*sin(pi*u)+.1*sin(u*11)
                b+=.052*s+.066*sin(8*u+2*s)
                c=mix(inside,outside,u)
                q,D=under(b,c)
                # Location on the underlying pattern for the pocket bag contact wash.
                col=1+.9*c if c<10 else 10+.9*(c-10)
                uv_y=np.interp(b,np.arange(13),[.404,.443,.482,.527,.577,.626,.68,.744,.812,.873,.937,.98,1])
                m.drops[code].append((120+s*12*col,uv_y*460))
                a=c*pi/20;d=[14,15,17,18,21,18][j]+sin(u*pi*3+s*.4+v)*4.2
                q+=d*np.array([s*sin(a),0,cos(a)])
                r.append(m.add(q,D))
            if j:m.strip(prev,r,A,v0,v,'linen'+str(code),s>0,False)
            prev=r;v0=v
 return m.finish()
def build():return portrait(),body(),arms(),legs()
