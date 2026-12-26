"""Surface construction for the Low Pan keeper. Coordinates in metres, front -Y."""
import numpy as np, math, random
from math import pi,sin,cos,sqrt,radians
from collections import defaultdict,Counter
X,Y,Z=np.eye(3); O=np.zeros(3); I=np.eye(3)
def v(*p):return np.array(p,float)
def unit(q):return q/max(1e-10,np.linalg.norm(q))
def blend(a,b,t):return a+(b-a)*t
def sm(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def w(a,b,t):return {a:1-t,b:t}
def rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
sides={'L':1,'R':-1}
def polar(i,n):return sin(2*pi*i/n),-cos(2*pi*i/n)
def cycle(r,start,n,step=1):return [r[(start+j*step)%len(r)] for j in range(n)]
def compact(d):
    t=sorted(((p,k) for k,p in d.items() if p>1e-6),reverse=True)[:4]
    return {k:p/sum(a for a,b in t) for p,k in t}
class Mesh:
    def __init__(self,name):
        self.name=name;self.V=[];self.W=[];self.F=[];self.U=[];self.tags=[];self.charts={};self.key='';self.groups={}
    def add(self,p,wt):
        self.V.append(np.asarray(p,float)); self.W.append({wt:1} if isinstance(wt,str) else compact(wt))
        return len(self.V)-1
    def region(self,name,width,height,tag=None):
        self.key=name;self.charts[name]=(width,height,tag or name)
    def tri(self,inds,uv):
        self.F.append(list(inds));self.U.append(uv);self.tags.append(self.key)
    def quad(self,ids,uv):
        a,b,c,d=[self.V[i] for i in ids]
        # shortest diagonal, including puckered hems
        for ii in ([(0,1,2),(0,2,3)] if (a-c)@(a-c)<=(b-d)@(b-d) else [(0,1,3),(1,2,3)]):
            self.tri([ids[j] for j in ii],[uv[j] for j in ii])
    def strip(self,rows,start=0,n=None,t=None,u=None,skip=None):
        n=n or len(rows[0]);t=t if t is not None else np.linspace(0,1,len(rows))
        u=u if u is not None else np.linspace(0,1,n+1)
        for k,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                j=start+i
                if skip and skip(k,j%len(a)):continue
                self.quad([a[j%len(a)],a[(j+1)%len(a)],b[(j+1)%len(b)],b[j%len(b)]],
                   [(u[i],t[k]),(u[i+1],t[k]),(u[i+1],t[k+1]),(u[i],t[k+1])])
    def cap(self,r,size,tag,shift=None,method='fan'):
        self.region('cap'+str(len(self.charts))+self.name,size,size,tag)
        a=np.mean([self.V[i] for i in r],0)
        if shift is not None:a+=shift
        c=self.add(a,self.W[r[0]]);n=len(r)
        uv=[(.5+.5*sin(2*pi*i/n),.5-.5*cos(2*pi*i/n)) for i in range(n)]
        for j,i in enumerate(r):self.tri((r[j-1],i,c),(uv[j-1],uv[j],(.5,.5)))
    def finish(self):
        ids=sorted(set(a for t in self.F for a in t));lookup={a:i for i,a in enumerate(ids)}
        P=self.V=np.array([self.V[i] for i in ids]);self.W=[self.W[i] for i in ids]
        self.U=np.array(self.U); F=self.F=np.array([[lookup[i] for i in tri] for tri in self.F],int)
        edges=defaultdict(list)
        for i,f in enumerate(F):
            for a,b in zip(f,[*f[1:],f[0]]):edges[min(a,b),max(a,b)].append((i,a<b))
        bad=[(e,t) for e,t in edges.items() if len(t)!=2]
        if bad:print('boundary!',len(bad),bad[:5])
        nbr=defaultdict(list)
        for pair in edges.values():
            if len(pair)==2:
                (a,s),(b,t)=pair;nbr[a].append((b,t==s));nbr[b].append((a,t==s))
        flip={};self.shells=[]
        for i in range(len(F)):
            if i in flip:continue
            shell=[i];flip[i]=False
            for j in shell:
                for k,f in nbr[j]:
                    if k not in flip:flip[k]=flip[j]^f;shell.append(k)
                    else:assert flip[k]==flip[j]^f
            a,b,c=P[F[shell]].transpose(1,0,2)
            neg=(np.sum(np.cross(a,b)*c,1)*np.array([(-1 if flip[j] else 1) for j in shell])).sum()<0
            for j in shell:
                if neg^flip[j]:F[j]=F[j,::-1];self.U[j]=self.U[j,::-1]
            self.shells.append(shell)
        a,b,c=P[F].transpose(1,0,2);N=np.cross(b-a,c-a)
        self.NF=N/np.maximum(1.e-10,np.linalg.norm(N,axis=1)[:,None])
        N=self.N=np.zeros_like(P)
        for i in range(3):np.add.at(N,F[:,i],self.NF)
        N/=np.maximum(1.e-10,np.linalg.norm(N,axis=1)[:,None])
        print(self.name,len(P),len(F),'triangles',len(self.shells),'shells','charts',len(self.charts),P.min(0).round(3),P.max(0).round(3))
        return self

def body():
    m=Mesh('body');T=[]
    # Underfold, torn return and bell, waist, thorax, yoke, throat
    profiles=[
    (1.965,.693,.478,.47),(1.78,.819,.595,.593),(1.534,.859,.619,.603),(1.539,.902,.661,.649),
    (1.777,.864,.63,.635),(2.01,.806,.604,.581),(2.177,.744,.57,.528),(2.209,.767,.577,.544),
    (2.388,.751,.579,.538),(2.442,.766,.57,.517),(2.555,.837,.618,.574),(2.79,.891,.644,.607),
    (3.045,.939,.65,.594),(3.235,.965,.607,.605),(3.467,.943,.579,.57),(3.636,.899,.48,.497),
    (3.765,.758,.372,.368),(3.783,.478,.352,.239),(3.725,.298,.40,.115),(3.746,.25,.518,.057)]
    for i,(z,wide,fr,ba) in enumerate(profiles):
        r=[]
        for j in range(24):
            u,a=polar(j,24)
            x=u*wide;y=(ba if a>0 else fr)*a;h=z
            if i==0:h-=.105*(1-abs(u))
            if 1<=i<=6:
                rag=[-.16,.025,-.081,.113,-.025,.053,-.14,.021,-.12,.044,-.013,-.218,-.093,-.18,.127,-.021,.017,-.095,.032,.127,-.055,-.16,.094,-.016][j]
                h+=rag*[0,.45,1,1,.4,.2,.05][i]+.043*u
                d=sin(j*2.68+.6)*.044*([0,.5,1,1,1,.5,.1][i]);x+=u*d;y+=a*d
            if 6<=i<=9:
                h+=.053*u+.038*a+.024*sin(j*.524*3)
                if 2<=j<=4:x+=.038;y-=.043
            if 10<=i<=16:
                x+=.018*sin(j*2.1+i*.39)
                if a<0:y+=.023*cos(j*2.6+.67*i)+.023*sin(i*1.8)
                # Uninterrupted, worn saddle with raised lips around the imprint
                if a>0:
                    b=sqrt((u/.81)**2+((h-3.056)/.68)**2)
                    y+=.077*math.exp(-((b-1)/.19)**2)-.33*sm((1.03-b)/.58)
            if i==16:h+=.083*abs(u)**2
            if i>=16:
                h-=.097*abs(u)**3*(i==16)+.089*max(0,-a)**2
                if i==18:y-=.044;h+=.053
                if i==19:y=-.349+(.206 if a<0 else .196)*a;h=3.814+.024*a
            if i<=5:
                k='L' if u>=0 else 'R';coat='coatB' if a>0 else 'coatF'
                wt={'hips':[.43,.14,.075,.075,.17,.49][i],'leg'+k:[.57,.83,.76,.76,.53,.34][i]*sm(abs(u)*3),
                    coat:[0,.105,.36,.36,.31,.16][i]*(1-.48*abs(u))+.31*sm(1-abs(u)*3)*(i>0)}
                if not abs(u) and i==0:wt={'hips':1}
            elif i<=11:wt=w('hips','spine',sm((z-2.20)/.48))
            elif i<=17:
                g=sm((z-2.74)/.55);q=sm((abs(u)-.38)/.6)*[.13,.28,.62,.78,.81,.35][i-12]
                wt={'chest':(1-q)*g,'spine':(1-q)*(1-g),'shoulder'+('L' if u>0 else 'R'):q}
            else:wt=w('chest','neck',.54 if i==18 else .91)
            r.append(m.add(v(x,y,h),wt))
        T.append(r)
    for side,start in [('front',-6),('back',6)]:
        m.region(side,279,268,'cloth')
        m.strip(T,start,12,t=[0,.05,.104,.119,.202,.29,.36,.377,.454,.478,.52,.611,.7,.776,.845,.9,.942,.968,.986,1],
            skip=lambda i,j:i in range(12,16) and j in (4,5,6,7,16,17,18,19))
    for k,s in sides.items():
        cen=s*6; jj=lambda i,j:T[i][j%24]
        # Rectangular openings in the yoke become anatomical arm loops, top is outer
        hole=[jj(16,cen+d*s) for d in range(-2,3)]+[jj(i,cen+2*s) for i in (15,14,13)]+[jj(12,cen+d*s) for d in (2,1,0,-1,-2)]+[jj(i,cen-2*s) for i in (13,14,15)]
        arm(m,k,s,cycle(hole,-2,16))
    bridge=[T[0][0]]+[m.add([0,y,1.794+.032*abs(y)/.26],'hips') for y in (-.24,0,.24)]+[T[0][12]]
    for k,s in sides.items():leg(m,k,s,cycle(T[0],0,13,s)+bridge[1:4][::-1])
    head(m,T[-1])
    # Relax the shoulder and hip bridges within the connected surface
    adj=defaultdict(set)
    for tri in m.F:
        for a in tri:adj[a].update(tri)
    for it in range(3):
        Q=np.array(m.V)
        for j,(x,y,z) in enumerate(Q):
            if not adj[j]:continue
            if (abs(x)>.64 and 2.79<z<3.95) or (abs(x)>.22 and 1.722<z<1.968):
                m.V[j]=blend(Q[j],Q[list(adj[j])].mean(0),.39 if z>2.5 else .12)
    from adapt import reduce_body
    return reduce_body(m.finish())

def head(m,neck):
    # Longitudinal sections of the portrait. Vertical coordinates of brows, lids,
    # nostrils and mouth refer to the corresponding rows of the portrait study.
    face=[]
    specs=[ # row, z, width, cheek/temple plane, protrusion at nose, ear line, occiput
      (516,3.705,.326,-.626,.037,-.292,.032),(480,3.762,.348,-.642,.04,-.269,.057),
      (452,3.803,.353,-.641,.074,-.25,.087),(427,3.842,.358,-.636,.158,-.237,.096),
      (399,3.884,.357,-.642,.149,-.224,.099),(375,3.921,.363,-.645,.102,-.219,.111),
      (350,3.957,.365,-.625,.084,-.219,.117),(334,3.983,.365,-.62,.074,-.217,.127),
      (313,4.014,.371,-.648,.045,-.21,.131),(285,4.056,.372,-.682,.003,-.208,.13),
      (256,4.098,.369,-.637,.007,-.205,.134),(208,4.165,.361,-.619,.008,-.207,.135),
      (167,4.218,.353,-.608,.024,-.218,.129),(125,4.275,.314,-.562,.03,-.222,.086),
      (82,4.324,.259,-.485,.02,-.222,.023),(48,4.37,.153,-.399,.01,-.234,-.098)]
    ctrl=[0,.111,.185,.277,.416,.588,.759,.914,1]
    for i,(row,z,wi,depth,nose,ear,back) in enumerate(specs):
        ring=[]
        for j in range(-8,16):
            h=z
            if j<=8:
                a=abs(j);u=ctrl[a]*(1 if j>=0 else -1)
                x=wi*u;y=depth+(ear-depth)*(1-sqrt(max(0,1-u*u)))
                y-=nose*([1,.86,.35,.14,0,0,0,0,0][a])
                if 3<=i<=5 and a in [2,3]:y-=(.033 if a==3 else -.005)*[.57,1,.58][i-3]
                if i==3 and a<=1:h-=.009
                if 5<=i<=10:
                    if a in (4,5):
                        y+=[-.026,.005,.024,.009,-.023,0][i-5];h-=.021*(a-3)*(.75 if i==9 else .41)
                    if a==6:y-=.035
                if i<=4 and a>4:h+=(4-i)*.038*(a-4)/4
                if a>=6:
                    y+=.021*sin(i*.86+j*4)
                    if a==8 and i in (2,5,10,13):x*=1.125;h-=.024
                if i>=11:
                    y+=.019*cos(j*1.72+.4*i);h+=.013*cos(i-j*1.8)
                    if i==14 and j in (-7,-3,3,6):x*=1.083;h+=.021
                if i==15:h+=.021*sin(j*1.9);x-=.021
                if i==14 and j==-7:x-=.066;h+=.021
                if i==13 and j in (7,-8):x+=.054*np.sign(j);h+=.016
                if i==10 and j==-8:x-=.043;h+=.074
                if i in (2,6,9) and a==8:x+=np.sign(j)*.025;y-=.038
                if i==12 and j==7:x+=.072;h+=.02
                if i==13 and j==-3:h+=.021;x-=.039;y-=.059
                if i==12 and j==-5:x-=.061;y-=.068
                if i==9 and j==-6:x-=.019;y-=.044
            else:
                t=(j-8)*pi/8;x=wi*cos(t);y=ear+(back-ear)*sin(t)
                if i<4:h+=(4-i)*.038
                y+=.026*cos(2.7*j+.5*i)
                if i in (2,6,11,14) and j%2==0:y+=.055;h-=.019
            wt=w('neck','head',.66 if i==0 and j>8 else .93 if i<2 else 1)
            if j<=8 and i<2:wt=w('head','jaw',(.89 if i==0 else .48)*(1-abs(j/10)**2))
            ring.append(m.add([x,y,h],wt))
        face.append(ring)
    # throat to back of hair; leave the front open for a hanging beard
    N=cycle(neck,-8,24)
    m.region('hair',123,121,'hair')
    m.strip([N]+face,16,8)
    m.region('temples',92,14,'hair')
    m.strip([N,face[0]],0,16,skip=lambda i,j:2<=j<14)
    m.region('portrait',277,261,'portrait')
    m.strip(face,0,16,t=[(516-a[0])/468 for a in specs],u=[.5+.5*ctrl[abs(i)]*np.sign(i) for i in range(-8,9)])
    m.cap(face[-1],51,'hair',v(-.046,0,.023))
    # bearded lower face grows from the jaw, stitched into the neckline
    B=[face[0][2:15]+N[2:15][::-1]]
    for i,(z,wi,front,ba) in enumerate([(3.64,.284,-.721,-.56),(3.499,.317,-.786,-.633),(3.336,.253,-.866,-.674),(3.198,.19,-.87,-.687),(3.035,.144,-.868,-.728)]):
        r=[]
        for j in range(26):
            f=j<=12;t=(j if f else 25-j)/12;u=sin(pi*(t-.5))
            x=wi*(.53*u+.47*(t*2-1))+.016*sin(i*1.54+t*6)+.011*i
            y=blend(front+.044*abs(u)**2,ba-.012*abs(u)**2,0 if f else 1)
            h=z+.024*abs(u)+.012*cos(3*(j if f else 25-j)+.23*i)
            if i==4:h+=.025*abs(u)-.041*(j in (2,6,10,18))
            if i==3 and j in [0,3,9,12]:h-=.054
            if f:y+=(.015 if i<4 else .005)*sin(j*3-.62*i)
            if 0<i<4 and j in (0,12):x*=1.069
            r.append(m.add([x,y,h],w('jaw','head',.84)))
        B.append(r)
    m.region('whiskers',221,173,'beard')
    m.strip(B,0,12,t=[0,.112,.33,.558,.808,1])
    m.region('chin',145,110,'chin');m.strip(B,12,14,u=[0,*np.linspace(.26,.74,13),1])
    m.cap(B[-1],34,'chin',v(.018,-.053,-.159))

A0=v(1.015,0,3.465)
D0=ry(-20)@-Z;D1=ry(-14)@-Z
E0=A0+D0*1.096;W0=E0+D1*1.067
def reflect(p,s):return p*v(s,1,1)
def arm(m,k,s,root):
    rows=[root];u='arm'+k;f='fore'+k;b='hand'+k
    # distance down the arm, cross-section, extensor offset, forward bow
    for i,(t,wid,d,dx,y) in enumerate([
      (.018,.416,.421,.076,.005),(.142,.438,.445,.045,0),(.33,.407,.412,.019,-.015),
      (.355,.353,.363,.013,-.01),(.42,.323,.34,.018,-.006),(.544,.317,.359,.019,-.025),
      (.756,.309,.336,-.016,-.019),(.932,.247,.253,-.008,.014),(1.075,.232,.25,.01,.026),
      (1.19,.247,.243,.017,.032),(1.336,.292,.299,.031,.015),(1.515,.31,.298,.012,-.012),
      (1.737,.259,.264,-.014,-.021),(1.979,.211,.21,-.008,0),(2.157,.173,.186,0,0)]):
        r=[]
        for j in range(16):
            l,a=polar(j,16)
            c=A0+D0*min(1.096,t)+D1*max(0,t-1.096)
            angle=blend(-20,-14,sm((t-.875)/.39))
            B=ry(angle);dx1=dx;z=0
            if i<4:
                # the lower armhole sits below the shoulder centre
                z-=max(0,-l)**2*[.398,.296,.158,.144][i]
                z+=.032*sin(3*j+.7)*(i>=2)+.031*a
                dx1+=.04*min(l,0)
            if i==8:z+=.043*a
            if i in (6,10,11,12):dx1+=.018*sin(j*1.62-i*.78)
            pos=c+B@v(dx1+wid*l,y+d*a,z)
            wt=w('shoulder'+k,u,[.18,.48,.8,.92][i]) if i<4 else (w(f,b,sm((t-2.01)/.318)) if i>12 else w(u,f,sm((t-.822)/.557)))
            if i<8:
                q=sm((.47-l)/1.35)
                pos[0]=blend(pos[0], [.983,1.,1.032,1.06,1.045,1.037,1.022,1.075][i]+.25*(l+1),q)
                pos[2]=blend(pos[2],[3.029,2.986,2.926,2.915,2.879,2.788,2.632,2.45][i]+.169*(l+1),q)
                if i<4:pos[2]+=max(0,l)*[.078,.018,-.014,-.031][i]
            r.append(m.add(reflect(pos,s),wt))
        rows.append(r)
    m.region('sleeve'+k,231,273,'arm');m.strip(rows,-4,16,t=[0,.061,.121,.204,.221,.251,.311,.388,.45,.509,.563,.629,.718,.812,.916,1])
    # hand in neutral rotation, palm toward the body
    R=ry(-14)
    def p(x,y,t):return reflect(W0+R@v(x,y,-t),s)
    palm=[rows[-1]]
    for i,(t,th,d) in enumerate([(.083,.172,.231),(.192,.155,.282),(.314,.136,.329),(.421,.126,.322),(.501,.094,.308)]):
        r=[]
        for j in range(16):
            l,a=polar(j,16);x=th*l;y=d*a;h=t
            if i>=1:
                flat=[0,.4,.74,1,1][i]
                x=blend(x,th*np.sign(l)*(1.0-.166*abs(a))*(1.06 if j%2 else .86),flat)
                if j in (0,8):x=0
                y=blend(y,d*((j if j<=8 else 16-j)/4-1),flat)
                if j in (0,8):y*=1-.063*flat
                h-=.056*(a+.21)**2*flat
                if i==4 and j%2==0:h-=.038
            if 12<=j<=15:x-=.043*sin(pi*(i+1)/6)
            if j in (15,0) and i in (1,2):y-=.006
            wt=w(f,b,.8 if i==0 else 1)
            if i>=3:wt=w(b,'fingers'+k,[.047,.35][i-3])
            r.append(m.add(p(x,y,h),wt))
        palm.append(r)
    m.region('palm'+k,173,114,'hand')
    m.strip(palm,-8,16,skip=lambda i,j:i in (1,2) and j in (14,15))
    fingerBase=palm[-1]
    webs=[fingerBase[0]]+[m.add(p(-.003,.154*i,.457-.022*i),'hand'+k) for i in (-1,0,1)]+[fingerBase[8]]
    for digit in range(4):
        j=2*digit;r=[webs[digit]]+cycle(fingerBase,j+(j==0),3-(j==0)-(j==6))+[webs[digit+1]]
        r+=cycle(fingerBase,-j-2+(j==6),3-(j==0)-(j==6))
        # Six vertices for the outside fingers and eight between two webs
        assert len(r) in (6,8)
        # sample ellipses at the number of web vertices
        digitrows=[r];L=[.438,.478,.433,.354][digit];radius=[.073,.076,.07,.061][digit]
        for a,(q,fat) in enumerate([(.12,1),(.404,.97),(.61,.944),(.872,.854),(.987,.63)]):
            r=[]
            for jj in range(len(digitrows[0])):
                l,h=polar(jj,len(digitrows[0]))
                y=(digit-1.5)*(.154+.045*q)+h*radius*fat
                x=.004+radius*fat*l*1.15-.104*q**2
                z=.499-.05*((digit-1.5)/2+.21)**2+L*q-.026*max(0,-l)*q
                wt=w('fingers'+k,'fingers2'+k,sm((q-.296)/.393))
                if a==0:wt=w(b,'fingers'+k,.735)
                r.append(m.add(p(x,y,z),wt))
            digitrows.append(r)
        m.region(k+'digit'+str(digit),58,77,'digit');m.strip(digitrows)
        m.cap(r,20,'tip',reflect(R@v(-.02,0,-.022),s))
    thumb=[ [palm[1][j] for j in (14,15,0)]+[palm[2][0],palm[3][0],palm[3][15],palm[3][14],palm[2][14]] ]
    for i,(x,y,d,th) in enumerate([(-.224,-.31,.226,.087),(-.274,-.391,.296,.087),(-.301,-.451,.393,.098),(-.314,-.472,.489,.092),(-.31,-.472,.542,.066)]):
        r=[]
        for j in range(8):
            a=(j-3)*pi/4;h=sin(a);l=cos(a)
            r.append(m.add(p(x+th*(.83*l+.32*h),y+th*(-.53*l+.53*h),d+th*.79*h),w(b,'thumb'+k,[.89,1,1,1,1][i])))
        thumb.append(r)
    m.region('thumb'+k,80,70,'digit');m.strip(thumb);m.cap(r,19,'tip',reflect(R@v(0,0,-.027),s))

def leg(m,k,s,root):
    rows=[root]
    for i,(z,x,y,wi,d) in enumerate([
      (1.788,.368,.002,.314,.376),(1.574,.397,-.013,.338,.381),(1.316,.414,-.043,.31,.326),
      (1.161,.429,-.074,.279,.307),(1.074,.436,-.056,.286,.291),(.965,.435,-.033,.275,.274),
      (.821,.444,.023,.305,.328),(.668,.437,.051,.316,.333),(.459,.432,.052,.254,.25),
      (.319,.435,.022,.225,.217),(.241,.437,-.021,.245,.282),(.176,.439,-.127,.302,.431),
      (.108,.452,-.189,.335,.51),(.046,.453,-.199,.343,.524),(0,.454,-.19,.319,.487)]):
        r=[]
        for j in range(16):
            a=(j-2)*pi/8;l,b=sin(a),-cos(a)
            xx=x+wi*l;yy=y+d*b;h=z
            if i<3:
                h+=.056*max(-l,0)**2;xx+=.027*max(0,-l)
            if i==4:h+=.027*sin(a+.5)
            if 6<=i<=9:xx+=.019*cos(3*a-i*.64)
            if i>9:
                a=(j-2)*pi/8
                xx+=.014-max(0,-b)*.036
                if b<0:
                    xx+=wi*l*b*b*.51
                    yy-=max(0,-b)**2*(.023-.076*l)
                    if i in (10,11):h-=.056*b*b
                else:xx-=.15*wi*l*b
                if i==12:h+=.035*max(0,b)
            wt=w('leg'+k,'shin'+k,sm((1.346-z)/.51))
            if i<2:wt=w('hips','leg'+k,.766 if i==0 else .978)
            if i>7:wt=w('shin'+k,'foot'+k,sm((.394-z)/.218))
            r.append(m.add([s*xx,yy,h],wt))
        rows.append(r)
    m.region('leg'+k,195,250,'leg')
    m.strip(rows,-2,16,t=[0,.09,.197,.30,.372,.41,.462,.534,.609,.703,.778,.822,.866,.942,.979,1])
    m.cap(rows[-1],62,'sole')

if __name__=='__main__':body()
