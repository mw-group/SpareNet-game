"""Low poly control cages for the garden. All dimensions in metres in Blender axes."""
from math import pi,tau,sin,cos
from mathutils import Vector as V
import numpy as np
from paint import uv
Z=V((0,0,1))
O=V((0,0,0))
def D(a):return V((cos(a),sin(a),0))
def T(a):return V((-sin(a),cos(a),0))
def cycle(a,i):return a[i%len(a)]

class Garden:
    def __init__(self):
        self.xyz=[];self.tris=[];self.coords=[];self.keys=[]
    def pt(self,v):
        self.xyz.append(V(v))
        return len(self.xyz)-1
    def face(self,verts,k,tex):
        self.tris.append(tuple(verts))
        self.coords.append([uv(k,*t) for t in tex]);self.keys.append(k)
    def quad(self,verts,k,tex,diag=False):
        for seq in ([(0,1,3),(1,2,3)] if diag else [(0,1,2),(0,2,3)]):
            self.face([verts[j] for j in seq],k,[tex[j] for j in seq])
    def ring(self,org,r,n,phase=pi/2,axis=Z):
        ax=axis.normalized()
        x=D(phase);x=(x-ax*ax.dot(x)).normalized()
        y=ax.cross(x)
        return [self.pt(org+r*(x*cos(tau*i/n)+y*sin(tau*i/n))) for i in range(n)]
    def loft(self,A,B,k,v0,v1,holes=()):
        n,m=len(A),len(B)
        if n==m:
            for i in range(n):
                if i in holes:continue
                a,b,c,d=A[i],cycle(A,i+1),cycle(B,i+1),B[i]
                self.quad([a,b,c,d],k,[(i/n,v0),((i+1)/n,v0),((i+1)/n,v1),(i/n,v1)],(self.xyz[a]-self.xyz[c]).length>(self.xyz[b]-self.xyz[d]).length)
        elif n==1 or m==1:
            P,R=(A[0],B) if n==1 else (B[0],A)
            l=len(R)
            for i in range(l):
                a,b=R[i],cycle(R,i+1)
                if n==1:self.face([b,a,P],k,[((i+1)/l,v1),(i/l,v1),((i+.5)/l,v0)])
                else:self.face([a,b,P],k,[(i/l,v0),((i+1)/l,v0),((i+.5)/l,v1)])
        else:
            i=j=0
            while i<n or j<m:
                if (i+.5)*m<(j+.5)*n:
                    self.face([cycle(A,i),cycle(A,i+1),cycle(B,j)],k,[(i/n,v0),((i+1)/n,v0),(j/m,v1)])
                    i+=1
                else:
                    self.face([cycle(A,i),cycle(B,j+1),cycle(B,j)],k,[(i/n,v0),((j+1)/m,v1),(j/m,v1)])
                    j+=1
    def disk(self,R,k,v,flip=False):
        n=len(R)
        for i in range(1,n-1):
            idx=(0,i+1,i) if flip else (0,i,i+1)
            self.face([R[j] for j in idx],k,[(.5+.45*cos(j*tau/n),v+.02*sin(j*tau/n)) for j in idx])
    def blade(self,A,o,a,k,steps,tip,bend=0.,curl=0.,twist=0.,start=0.,half=.009):
        # Cross axis, dorsal fold, cross axis, ventral fold.
        # Step = centre distance, height, halfwidth, optional offset of rolled edges
        d=D(a);t=T(a)
        U=[1,.5,0,.5,1]
        r0,z0=0,0
        prev=start
        for j,(r,z,w,*add) in enumerate(steps):
            r2,z2=steps[j+1][:2] if j+1<len(steps) else tip
            f=(j+1)/(len(steps)+1)
            N=(Z*(r2-r0)-d*(z2-z0)).normalized()
            side=t*cos(twist*f)+N*sin(twist*f)
            N=N*cos(twist*f)-t*sin(twist*f)
            h=half*(1.2-.34*f)
            E=add[0] if add else curl*w
            M=o+d*r+Z*z+t*(bend*f*f)
            # Last shoulders roll into the tip. Stagger them for a softer,
            # asymmetric outline, especially on broad leaves.
            lead=O
            if j==len(steps)-1 and k not in ('spear','ice') and len(steps)<5:
                lead=(d*(tip[0]-r)+Z*(tip[1]-z)+t*bend*(1-f*f))*(.04 if w>.1 else .08 if k=='heart' else .17)
                w*=.95
            B=[self.pt(M+x) for x in [side*w+N*E+lead*1.18,N*h,-side*w+N*E+lead*.88,-N*h]]
            v=f
            for i in range(4):
                verts=[A[i],cycle(A,i+1),cycle(B,i+1),B[i]]
                self.quad(verts,k,[(U[i],prev),(U[i+1],prev),(U[i+1],v),(U[i],v)],i in (0,2))
            prev=v;A=B;r0=r;z0=z
        P=self.pt(o+d*tip[0]+Z*tip[1]+t*bend)
        for i in range(4):self.face([A[i],cycle(A,i+1),P],k,[(U[i],prev),(U[i+1],prev),(.5,1)])
    def rosette(self,c,a,n,r,b,drop=.025,off=0):
        # split the shoulder loop into interlocking leaf bases, no internal caps
        R=self.ring(c,r,n*2,a-pi/n)
        self.loft([self.pt(c-Z*drop)],R,b,.045,.119)
        return self.split(R,c+Z*off)
    def split(self,R,c):
        P=self.pt(c);n=len(R)//2
        return [[cycle(R,2*i+2),P,R[2*i],R[2*i+1]] for i in range(n)]
    def rooted(self,c,a,typ):
        if typ=='sprout':
            a+=pi/2-.25
            o=c+Z*.216
            A=self.ring(c+Z*.149,.014,4,a-pi/2)
            self.disk(A,'lime',.18,True)
            B=self.ring(o,.019,4,a-pi/2)
            self.loft(A,B,'lime',.15,.54)
            L=self.split(B,o+Z*.012)
            for i in range(2):
                self.blade(L[i],o,a+i*pi,['lime','pea'][i],[(.033,.047,.037),(.077,.077-i*.012,.054),(.104,.08-i*.021,.041)][:3-i],(.124,.067-i*.025),.009,.04,.23-i*.52,.13,.008)
        elif typ=='young':
            o=c+Z*.18
            L=self.rosette(o,a,4,.039,'jade',.031,.02)
            for i in range(4):
                q=[.93,.81,1,.78][i]
                self.blade(L[i],o,a+i*pi/2,['honey','jade','lime','vine'][i],[(.04,.078,.033),(.076,.164*q,.07),(.133,.241*q,.076)],(.185,.278*q),.026,-.18,.28*(-1)**i,half=.013)
        elif typ=='c-spinach':
            o=c+Z*.135
            L=self.rosette(o,a,6,.056,'forest',.03,.015)
            for i in range(6):
                if i%2:
                    self.blade(L[i],o,a+i*pi/3,'chard',[(.068,.054,.024),(.117,.106,.068),(.184,.124,.095),(.217,.114,.076)],(.235,.076),-.014,.23,.23,half=.011)
                else:
                    self.blade(L[i],o,a+i*pi/3,['forest','jade','chard'][i//2],[(.052,.077,.020),(.084,.145,.051),(.118,.197,.066)],(.141,.228),.029,.10,-.26,half=.011)
        else:
            leek=typ=='c-leek'
            prof=([(.11,.057,.06),(.196,.072,.26),(.385,.051,.8)] if leek else [(.076,.017,.095),(.12,.094,.266),(.197,.135,.49),(.264,.116,.696),(.3,.039,.965)])
            A=None
            for z,r,v in prof:
                o=c+Z*z
                B=self.ring(o,r,8 if leek else { .076:6, .197:10 }.get(z,8),a-pi/4)
                label='white' if leek else 'radish'
                if A:self.loft(A,B,label,last,v)
                else:
                    if leek:self.disk(B,label,.08,True)
                    else:self.loft([self.pt(o+V((.042,-.009,-.023)))],B,label,.02,.10)
                last=v;A=B
            L=self.split(B,o+Z*(.022 if leek else .014))
            for i in range(4):
                d=a+pi*.5*i
                if leek:
                    profile=[[(.052,.112,.042),(.09,.223,.054),(.126,.278,.043)],[(.058,.147,.043),(.088,.267,.052)],[(.058,.104,.047),(.116,.194,.056),(.167,.228,.039)],[(.059,.135,.042),(.086,.26,.05)]][i]
                    self.blade(L[i],o,d,'spear',profile,[(.163,.315),(.091,.38),(.205,.212),(.135,.35)][i],.02,-.19,.32,half=.013)
                else:
                    h=[.91,.76,1.,.84][i]
                    self.blade(L[i],o,d,['honey','vine','crisp','jade'][i],[(.033,.067,.022),(.069,.153*h,.054),(.11,.21*h,.067),(.152,.228*h,.062)],(.185,.217*h),.02,.12,(-1)**i*.29,half=.011)
    def mushrooms(self,c,a):
        for i in range(2):
            n=[9,7][i];s=[1,.655][i]
            d=D(a);o=c+d*.242*i+Z*.14
            # turn the caps away from each other, raise the inside of the brim
            tilt=[-.185,.25][i]
            def pos(r,z,b):
                return o+s*(d*(tilt*min(.18,z)+r*cos(b))+T(a)*r*sin(b)+Z*(z-tilt*r*cos(b)*min(1,z/.117)))
            A=[self.pt(pos(0,0,0))];prev=0
            for r,z,v in [(.071,.037,.13),(.048,.135,.33),(.153,.148,.505),(.168,.199,.641),(.106,.273,.827),(0,.305,1)]:
                B=[self.pt(pos(r*(1+.032*sin(j*4.32)),z+.003*sin(j*6.9),tau*j/n+pi/2+(1.41 if i else .17)+.5*sin(6*a))) for j in range(n if r else 1)]
                self.loft(A,B,'cap',prev,v);prev=v;A=B
    def ground(self,c,a,name):
        berry=name=='c-strawberry'
        if berry:
            o=c+Z*.135
            L=self.rosette(o,a,6,.047,'forest',.032,.014)
            # open out a small crown between the three trusses, carrying the blossom
            H=[L[0][1]]
            self.xyz[H[0]]=o+D(a+pi/6)*.016+Z*.048
            H.extend(self.pt(o+D(a+pi/6+tau*i/3)*.016+Z*.048) for i in (1,2))
            for i in range(6):
                L[i][1]=H[i//2]
                if i%2:
                    self.face([L[i][0],cycle(H,i//2+1),H[i//2]],'forest',[(.5,0),(.26,.35),(.74,.35)])
            P=o+Z*.201
            B=[self.pt(P+D(a+pi/6+i*pi/3)*.063+Z*(.005+.018*sin(a+pi/6+i*pi/3))) for i in range(6)]
            self.loft(H,B,'trim',0,1)
            Q=self.pt(P)
            for i in range(6):
                A=[B[i],cycle(B,i+1),Q]
                self.face(A,'flower',[(.5+.48*cos(t*pi/3),.5+.48*sin(t*pi/3)) for t in (i,i+1)]+[(.5,.5)])
            for i in range(6):
                b=a+i*pi/3
                if i%2==1:
                    self.blade(L[i],o,b,['forest','jade','vine'][i//2],[(.065,.067,.025),(.119,.13,.06),(.182,.175,.084),(.223,.18,.058)],(.243,.153),-.006,-.18,.15,half=.011)
                else:
                    d=D(b);t=T(b)
                    ax=(Z*.72-d*.69).normalized()
                    p=o+d*.207+Z*(.089+.011*cos(i*3))
                    # fruit grows from arch of short outward petiole
                    R=L[i];last=1
                    for j,(r,z,v) in enumerate([(.016,.11,.995),(.025,.082,.952),(.072,.054,.742),(.08,-.002,.51),(.047,-.069,.229),(0,-.104,0)]):
                        n=[4,4,8,8,6,1][j]
                        if j==0:
                            A=[self.pt(o+d*.084+Z*.161+r*w) for w in [t,Z*.65-d*.76,-t,d*.76-Z*.65]]
                        else:
                            A=[self.pt(p+ax*z+r*(t*cos(tau*l/n)+(d*.72+Z*.69)*sin(tau*l/n))) for l in range(n)]
                        self.loft(R,A,'berry',last,v);R=A;last=v
        else:
            # heart-shaped, fanning vine, with a pendent curved tuber in the front gap
            a-=pi/2
            o=c+Z*.129
            L=self.rosette(o,a,6,.061,'ivy',.033,.014)
            for i in range(1,6):
                b=a+i*pi/3+(.08 if i==1 else -.08 if i==5 else 0)
                self.blade(L[i],o,b,['ivy','heart','jade','heart','ivy'][i-1],[(.069,.066,.031),(.126,.139,.059),(.192,.159+.022*sin(i),.095)],(.27,.098),.01,-.24,.21,half=.013)
            d=D(a);t=T(a)
            R=L[0]
            # elongated root set a little on the diagonal
            for j,(x,z,r,v) in enumerate([(-.184,.059,0,.012),(-.129,.069,.038,.157),(-.073,.081,.074,.292),(-.028,.085,.083,.414),(.038,.083,.083,.56),(.118,.062,.058,.786),(.181,.082,0,1)]):
                p=o+t*x+d*(.209+.047*x+.006*cos(x*20))+Z*z
                n=[1,5,8,8,8,8,1][j]
                A=[self.pt(p+r*(Z*cos(i*tau/n)+d*sin(i*tau/n))) for i in range(n)]
                if j>0:self.loft(B,A,'yam',last,v,[5] if j==4 else ())
                if j==4:
                    # face 5,6 rises into the shoulder of the plant
                    self.loft(R,[A[5],A[6],B[6],B[5]],'heart',.025,.206)
                last=v;B=A
    def squash(self,k):
        o=V((.013,-.066,0));melon=k=='melon'
        A=[self.pt(o+Z*.136)];last=0
        for j,(n,z,r,v) in enumerate([(14,.099,.161,.121),(28,.137,.313,.255),(28,.29,.424,.412),(28,.458,.424,.542),(28,.59,.343,.664),(28,.65,.209,.787),(14,.591,.107,.946)]):
            B=[]
            for i in range(n):
                a=tau*i/n+pi/2+pi/7
                l=(1-cos(tau*7*i/n))*.5
                l=(.09 if melon else .98)*l*l
                R=r*(1-.16*l+.017*sin(3*a)+.016*sin(5*a))
                h=z+.009*sin(a*3+.4)+l*(.037 if j<=1 else -.046 if j>=4 else 0)
                if melon:h=z+.008*sin(a*2)+.026*sin(pi*v)*sin((v-.5)*pi)
                B.append(self.pt(o+Z*h+D(a)*R))
            self.loft(A,B,k,last,v,[0,4] if j==2 else ())
            if j==2:
                for i,ang in [(0,2.124),(4,3.029)]:
                    # inset a small petiole socket low on the rind
                    d=D(ang);t=T(ang)
                    p=o+Z*.195+d*.362
                    patch=[A[i],A[i+1],B[i+1],B[i]]
                    R=[self.pt(p+offset) for offset in [-Z*.027-d*.018,t*.024,Z*.027+d*.018,-t*.024]]
                    for m in range(4):
                        m2=(m+1)%4
                        indices=[patch[m],patch[m2],R[m2],R[m]]
                        tc=[((i+.5+t.dot(self.xyz[pt]-p)/.088)/28,.315+(self.xyz[pt].z-.195)) for pt in indices]
                        self.quad(indices,k,tc,True)
                    R=R[1:]+R[:1]
                    if i==4:
                        self.blade(R,p,ang+.046,'ivy',[(.075,.014,.052),(.149,.093,.146),(.219,.125,.186),(.266,.067,.145)],(.302,-.043),-.023,-.13,.18,half=.022)
                    else:
                        self.blade(R,p,ang+.348,'jade',[(.094,.024,.052),(.152,.122,.127),(.224,.18,.18),(.299,.142,.159)],(.381,.023),.083,-.15,-.23,half=.021)
            last=v;A=B
        for j,(x,z,r,tilt,v) in enumerate([(.001,.614,.092,0,.14),(.006,.675,.064,.18,.37),(.044,.749,.057,.61,.64),(.106,.783,.062,.861,.846)]):
            B=[]
            for i in range(7):
                a=tau*i/7+pi/2+pi/7
                B.append(self.pt(o+V((x+r*cos(a)*cos(tilt),r*sin(a),z-r*cos(a)*sin(tilt)))))
            self.loft(A,B,'stalk',0 if j==0 else last,v,[1] if j==1 else ())
            if j==1:
                R=[A[2],B[2],B[1],A[1]]
                ctr=o+V((-.211,-.041,.736))
                prev=0
                for t in range(10):
                    q=t/9
                    r=.123-.103*q;ang=-.49+q*6.98
                    if t==0:p=o+V((-.093,-.033,.693))
                    else:p=ctr+V((r*cos(ang),.021*q,r*sin(ang)))
                    normal=V((-sin(ang)-.17*cos(ang),0,cos(ang)-.17*sin(ang)))
                    S=self.ring(p,.015-.006*q,3,-pi/2,normal)
                    self.loft(R,S,'trim',prev,q*.85+.07)
                    prev=q*.85+.07;R=S
                self.loft(R,[self.pt(p+normal*.013)],'trim',prev,1)
            last=v;A=B
        self.loft(A,[self.pt(o+V((.11,0,.788)))],'stalk',last,1)
    def cabbage(self):
        # Two ranks of cupped and crimped outer leaves growing around the tight heart
        o=V((0,-.032,0));n=12
        A=[self.pt(o+Z*.063)];last=.022
        for j,(r,z,v) in enumerate([(.239,.097,.119),(.355,.225,.274),(.394,.38,.472),(.338,.527,.659),(.206,.615,.83),(0,.64,1)]):
            B=[]
            for i in range(n if r else 1):
                a=tau*i/n+pi/2
                B.append(self.pt(o+Z*(z+.012*sin(5*a+j*1.5))+D(a)*r*(1+.039*cos(a*5+j))))
            self.loft(A,B,'head',last,v,[0,2,4,6,8,10] if j==1 else [])
            if j==1:
                for i in range(0,12,2):
                    a=(i+.5)*tau/n+pi/2;d=D(a)
                    p=o+d*.286+Z*.164
                    R=[A[i+1],B[i+1],B[i],A[i]]
                    # outline turns back in towards the heart
                    high=i%4==0
                    steps=[(.122,.021,.142),(.158,.105,.218),(.165,.19,.238),(.157,.261,.231),(.129,.324,.215),(.084,.39,.153)] if high else [(.131,.008,.151),(.187,.044,.223),(.208,.117,.246),(.209,.179,.247),(.188,.231,.222),(.174,.285,.168)]
                    self.blade(R,p,a,'ice' if high else 'ivy',steps,(.05,.417) if high else (.182,.355),.04,.194,.09 if high else -.077,half=.017)
            A=B;last=v
    def climber(self,c,a,kind):
        red=kind=='c-tomato';pea=kind=='c-pea'
        n=6 if red else 4
        levels=[0,.293,.444,.627,.802,.877,.947] if red else [0,.306,.505,.69,.853,.947]
        order=[(1,None),(2,5),(4,1),(0,3),(2,None)] if red else [(0,None),(1,3),(2,0),(3,1)]
        R=[];holes={}
        def stalk(z):
            return c+Z*z+D(a)*(.012*sin(z*6))+.013*T(a)*z*z
        for j,z in enumerate(levels):
            A=self.ring(stalk(z),.026 if j>0 else .03,n,a-pi/n);R.append(A)
            if j and j<len(levels)-1:
                for i in order[j-1]:
                    if i is None:continue
                    d=D(a+i*tau/n)
                    holes[j,i]=[cycle(A,i+1),self.pt(stalk(z+.021)+d*.025),A[i],self.pt(stalk(z-.021)+d*.025)]
        self.disk(R[0],'cane',.044,True);self.disk(R[-1],'cane',.978)
        for j in range(len(R)-1):
            for i in range(n):
                h=holes.get((j,i));g=holes.get((j+1,i))
                u0=i/n;u1=(i+1)/n
                z0=levels[j];z1=levels[j+1]
                x,y=R[j][i],cycle(R[j],i+1);w,v=R[j+1][i],cycle(R[j+1],i+1)
                l=[x,y,v,w];p=[(u0,z0),(u1,z0),(u1,z1),(u0,z1)]
                if h:
                    l.insert(1,h[1]);p.insert(1,((i+.5)/n,z0+.021))
                if g:
                    l.insert(-1,g[3]);p.insert(-1,((i+.5)/n,z1-.021))
                if h and g:seq=[[0,1,5],[5,1,4],[4,1,3],[1,2,3]]
                elif h:seq=[[0,1,4],[4,1,3],[3,1,2]]
                elif g:seq=[[0,1,3],[1,2,3],[3,4,0]]
                else:seq=[[0,1,2],[0,2,3]]
                for ids in seq:self.face([l[q] for q in ids],'cane',[p[q] for q in ids])
        for j,(leaf,fruit) in enumerate(order,1):
            org=stalk(levels[j])
            b=a+tau*leaf/n
            tip=j==len(order)
            K=(['vine','honey','jade','vine','lime'] if red else ['jade','pea','vine','lime'] if pea else ['ivy','vine','jade','honey'])[j-1]
            length=.224 if red else .208
            steps=[(.108,.051,.092),(.174,.035,.089)] if not tip else [(.104,.092,.087),(.163,.088,.082)]
            self.blade(holes[j,leaf],org,b,K,steps,(length,.034 if tip else -.024),(-1)**j*.033,-.22,(-1)**j*.24,half=.011)
            if fruit is None:continue
            b=a+tau*fruit/n;d=D(b);t=T(b)
            A=holes[j,fruit];last=.997
            if red:profile=[(4,.099,.034,.017,.983),(7,.145,.005,.079,.746),(8,.151,-.049,.101,.52),(6,.154,-.118,.079,.237),(1,.15,-.142,0,0)]
            elif pea:profile=[(3,.081,.029,.017,.945),(4,.13,-.02,.054,.795),(4,.163,-.1,.066,.5),(3,.141,-.185,.05,.19),(1,.083,-.232,0,0)]
            else:profile=[(3,.086,.024,.017,.95),(4,.124,-.022,.051,.756),(4,.141,-.118,.061,.454),(3,.133,-.181,.051,.21),(1,.128,-.225,0,0)]
            K='tomato' if red else 'pod' if pea else 'pickle'
            for m,(cnt,r,z,radius,v) in enumerate(profile):
                A2=[]
                for i in range(cnt):
                    phi=i*tau/cnt
                    ang=[.09,.97,1.54,1.77,1.78][m]
                    p=org+d*r+Z*z+t*(.024*sin(m*.64))
                    p+=radius*(t*cos(phi)*(.68 if pea else 1)+(d*sin(ang)+Z*cos(ang))*sin(phi))
                    A2.append(self.pt(p))
                self.loft(A,A2,K,last,v)
                last=v;A=A2
    def build(self,name,ref):
        if name in ['c-melon','c-pumpkin']:self.squash(name[2:])
        elif name=='c-snowcabbage':self.cabbage()
        else:
            for i,(x,y) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
                c=V((x*.32,y*.32,0));a=[.09,-.19,.25,-.11][i]
                if name in ['c-pea','c-tomato','c-cucumber']:
                    self.climber(c,[-.14,1.22,2.68,4.21][i],name)
                elif name=='c-mushroom':self.mushrooms(c,[-.47,-.78,-.64,-.34][i])
                elif name in ['c-sweetpotato','c-strawberry']:self.ground(c,a+(.28 if name=='c-strawberry' else 0),name)
                else:self.rooted(c,a+(.43 if name in ['c-radish','c-leek'] else 0),name)
        # Conform to the planted bounds, including the game's buried offsets.
        p=np.array(self.xyz)
        self.xyz=(p-p.min(axis=0))/np.ptp(p,axis=0)*np.ptp(ref,axis=0)+ref.min(axis=0)
        return self
