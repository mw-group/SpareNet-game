"""Loft the actual game cages directly, from roots to crowns."""
import math, random
import numpy as np
from math import pi, sin, cos
tau=2*pi
# The atlas is addressed in pixels from the top left. v within each panel goes up.
panels={
    'spruce': (0,0,800,190), 'snow':(0,190,800,190),
    'spire':(0,380,400,140),'cap':(400,380,400,140),
    'bark':(800,0,224,380),'cane':(800,380,224,92),
    'sole':(800,472,224,48),
    'red':(0,520,610,252),'green':(0,772,610,252),
    'leaves':(610,520,414,190), 'rock':(610,710,414,188), 'foot':(610,898,414,41), 'chip':(610,939,174,85), 'spur':(784,939,240,85)}
pad=5
def uv(tex,u,v):
    x,y,w,h=panels[tex]
    if tex=='cane':u,v=v,1-u
    return ((x+pad+(w-2*pad)*u)/1024,1-(y+h-pad-(h-2*pad)*v)/1024)

class Shape:
    def __init__(self):
        self.p=[];self.f=[];self.uv=[]
    def points(self,p):
        start=len(self.p)
        self.p.extend(p)
        return list(range(start,len(self.p)))
    def tri(self,a,b,c,tex):
        self.f.append(tuple(t[0] for t in [a,b,c]))
        self.uv.append([uv(tex,*t[1:]) for t in [a,b,c]])
    def bridge(self,a,b,tex,v1,v2,s1=0,s2=0,flip=False,reverse=False,us=None,vs=None):
        # Zipper two loops, using equal angular advances for the default chart.
        na,nb=len(a),len(b)
        if us is None:us=[i/na for i in range(na+1)]
        if vs is None:vs=[i/nb for i in range(nb+1)]
        def get(r,i,s,u,v):
            return r[(s+i)%len(r)],(1-u[i] if flip else u[i]),v if np.isscalar(v) else v[(s+i)%len(r)]
        def tri(x,y,z):
            if reverse: x,y=y,x
            self.tri(x,y,z,tex)
        i=j=0
        while i<na or j<nb:
            a0=get(a,i,s1,us,v1);b0=get(b,j,s2,vs,v2)
            if j>=nb or (i<na and us[i]+us[i+1]<vs[j]+vs[j+1]+1e-8):
                i+=1;tri(a0,get(a,i,s1,us,v1),b0)
            else:
                j+=1;tri(a0,get(b,j,s2,vs,v2),b0)
    def disk(self,r,top=False,kind=0):
        st=.11+.2*kind
        def q(i):
            t=tau*i/len(r)
            return r[i],st+.074*cos(t),.5+.4*sin(t)
        for i in range(2,len(r)):
            self.tri(q(0),q(i-1 if top else i),q(i if top else i-1),'sole')
    def peak(self,r,top,tex,v,flip=False,start=0):
        for i in range(len(r)):
            def u(j):return 1-j/len(r) if flip else j/len(r)
            self.tri((r[(i+start)%len(r)],u(i),v),(r[(i+1+start)%len(r)],u(i+1),v),(top,u(i+.5),1),tex)
    def ring(self,n,cx,cy,z,rad,ang=0,aspect=1,scales=None):
        return self.points([(cx+rad*(scales[i] if scales else 1)*cos(ang+tau*i/n),
                              cy+rad*(scales[i] if scales else 1)*sin(ang+tau*i/n)*aspect,z) for i in range(n)])
    def fit(self,lo,hi):
        p=np.array(self.p)
        self.p=(p-p.min(0))/np.ptp(p,axis=0)*(hi-lo)+lo
        if hasattr(self,'pin'):
            for col in range(2):
                a=p[:,col]
                self.p[:,col]=np.where(a<0,a*lo[col]/a.min(),a*hi[col]/a.max())
        return self
def trunk(m,bottom,end,width,ex,ey,short=False):
    h=end-bottom
    # Narrow at the ankle, then lean into the crown. Lobed foot.
    levels=[(0,0,0,2.24,7,.05),(.19,-.12,-.14,1.12,5,.18),
            (.58,-.39,.18,.9,5,-.025),(1,0,0,.77,5,.10)]
    if short:levels=[(0,0,0,1.65,6,.07),(.42,-.21,-.14,1.00,5,.17),(1,0,0,.78,5,.09)]
    for j,(f,dx,dy,r,n,t) in enumerate(levels):
        sc=[1.1,.78,.92,.76,1.21,.78,.86] if j==0 else [1,.89,1.05,.97,1.1]
        a=m.ring(n,ex*f+width*dx,ey*f+width*dy,bottom+f*h,r*width,1.67+t,1,sc)
        v=[0,.22,.62,1][j] if not short else [0,.4,1][j]
        if j:m.bridge(last,a,'bark',prev,v)
        else:m.disk(a)
        last,prev=a,v
    return last
def conifer(name):
    m=Shape()
    m.pin=True
    snow='fir' in name
    spec={
        'cedar':(15,[4.5,6.60,8.7,10.8,12.9],[2.7,2.16,1.74,1.38,.94],[12,10,10,9,8]),
        'cedar2':(11.5,[2.53,4.77,7.02,9.26],[2.4,1.92,1.48,1.02],[12,11,9,8]),
        'fir':(9.5,[1.14,3.23,5.32,7.41],[2.5,1.90,1.48,1.02],[14,12,10,8]),
        'fir2':(6.5,[.78,2.69,4.59],[2.,1.54,1.04],[14,12,9])}
    top,z,rad,ns=spec[name]
    h=(top-z[0])/len(ns)
    ax=[(-.035,.04),(-.165,-.01),(-.116,-.075),(-.036,-.058),(.096,.02)]
    shift=5-len(ns)
    def center(i):
        return np.array(ax[i+shift])*rad[0]*.53
    x,y=center(0)
    a=trunk(m,-.4,z[0]+h*.35,.234 if not snow else .211,x,y,short=snow)
    rng=random.Random(990+len(ns))
    for k,(base,r,n) in enumerate(zip(z,rad,ns)):
        last=k==len(ns)-1
        tex=('cap' if snow else 'spire') if last else ('snow' if snow else 'spruce')
        x,y=center(k)
        p=[]
        # Each skirt runs back under itself, from long drooping tips to an inset throat.
        start=[1.60,1.247,1.58,1.838,1.25][k+shift]
        for j in range(n):
            angle=start+j*tau/n+rng.uniform(-.084,.084)
            tip=(j+k)%2==0
            length=(rng.uniform(.915,1.08) if tip else rng.uniform(.672,.84))
            lift= (.115 if snow else .165)*sin(angle*2+k*1.9)+.065*cos(angle+k*1.6)+rng.uniform(-.05,.05)
            drop= (.198 if not snow else .172)
            ht=base+h*(lift+(-.09 if tip else drop))
            s=length*r
            p.append((x+s*cos(angle),y+s*sin(angle),ht))
        edge=m.points(p)
        flip=k%2==1
        if k:
            # Turn the previous throat until the new pleats line up.
            phase=min(range(len(a)),key=lambda i:math.dist(m.p[a[i]][:2],m.p[edge[0]][:2]))
            a=a[phase:]+a[:phase]
        m.bridge(a,edge,tex,0,.18,flip=flip)
        if last:
            cx=x+.27*r
            cy=y-.035*r
            a=m.ring(4,cx,cy,top-.37*h,r*.314,1.69,1.01,[1.,1.04,.89,1.08])
            m.bridge(edge,a,tex,.18,.76,flip=flip)
            m.peak(a,m.points([(x+1.08*r,y-.25*r,top)])[0],tex,.76,flip)
        else:
            x,y=center(k+1)
            num=[6,6,5,4][k+shift]
            throat=rad[k+1]*(.40 if snow else .365)
            a=m.ring(num,x,y,z[k+1]+h*.31,throat,1.58+.10*sin(k*3.8),1,[1,.89,1.06,.99,1.09,.93])
            m.bridge(edge,a,tex,.18,1,flip=flip)
    return m
def maple():return canopy(False)
def pine():return canopy(True)
def canopy(ever):
    # Two leaders fork at a cross edge, leaving daylight beneath a single crown.
    m=Shape()
    m.pin=True
    tex='green' if ever else 'red'
    z=.325 if ever else 0
    ankle=m.ring(5,0,0,-.3,.51,1.83,.88,[.96,1.07,.99,.85,1.10])
    m.disk(ankle)
    r=m.ring(5,.08,.025,.44,.194,1.69)
    m.bridge(ankle,r,'bark',0,.27)
    f=m.ring(6,-.172 if ever else -.06,-.032,1.70+z,.207,1.375,.82,[1.08,1.31,1.22,1,1.19,1.07])
    m.bridge(r,f,'bark',.27,.61)
    # Carve a crotch by pulling the outer spurs down.
    for i in [1,2,4,5]:
        x,y,h=m.p[f[i]]
        m.p[f[i]]=x,y,h-(.36 if i<3 else .305)
    L,R=f[:4],f[3:]+f[:1]
    s2=m.ring(4,-.74,.085,2.35+z,.142,1.08)
    if ever:
        joint=m.ring(5,-.475,.076,2.06+z,.187,1.21)
        m.bridge(L,joint,'bark',.60,.804)
        L=joint
    m.bridge(L,s2,'bark',.804 if ever else .60,1)
    s3=m.ring(4,.54,-.109,1.97+z,.163,4.30)
    s4=m.ring(4,.842,-.273,2.64+z,.115,4.01)
    m.bridge(R,s3,'bark',.57,.762,flip=True)
    m.bridge(s3,s4,'bark',.762,1,flip=True)
    def layer(points):
        return m.points([(x,y,k+z) for x,y,k in points])
    bell=layer([(0,.78,2.63),(-.82,1.04,2.56),(-1.42,.53,3.23),(-1.48,.17,3.29),
                (-1.43,-.67,2.84),(-.69,-1.14,2.39),(0,-.87,2.56),(.68,-1.05,2.43),
                (1.25,-.96,2.81),(1.47,-.26,3.17),(1.14,.34,2.89),(.82,.91,2.49)])
    m.bridge(s2,bell[:7],tex,0,.15)
    m.bridge(s4,bell[6:]+bell[:1],tex,0,.15)
    mid=layer([(-.01,1.16,3.48),(-.95,1.31,3.02),(-1.93,.72,3.62),(-1.71,.24,3.44),
               (-2.02,-.64,3.64),(-1.03,-.86,3.23),(-.68,-1.49,3.02),(.11,-1.05,3.16),
               (1,-1.42,3.14),(1.39,-1.19,3.17),(1.55,-.54,3.23),(2.06,.16,3.37),
               (1.28,1.07,3.28),(.31,1.36,3.09)])
    shoulder=layer([(.01,1.01,4.44),(-1.03,1.28,4.56),(-1.76,.95,4.36),(-2.19,.13,4.59),
                    (-1.74,-.76,4.64),(-.98,-.69,4.12),(-.34,-1.36,4.14),(.33,-1.17,3.90),
                    (1.02,-1.46,3.87),(1.76,-.87,3.66),(2.18,-.45,4.03),(1.69,.27,4.24),
                    (1.36,.86,4.34),(.63,1.29,4.23)])
    if not ever:
        for i,x,y,h in [(2,-1.59,.67,3.75),(3,-1.45,.24,3.42),(4,-1.72,-.64,3.68),(10,1.4,-.54,3.34),(11,1.97,.32,3.51)]:
            m.p[mid[i]]=x,y,h
        for i,x,y,h in [(2,-1.97,.82,4.17),(3,-2.19,.12,4.49),(4,-1.91,-.76,4.12),(5,-1.03,-.70,4.07),(6,-.41,-1.37,4.01),(10,2.18,-.45,4.24),(11,2.035,.32,4.38)]:
            m.p[shoulder[i]]=x,y,h
        for i,x,y,h in [(1,-1.10,1.02,2.49),(3,-1.25,.11,3.29),(4,-1.39,-.53,2.55),(5,-.65,-1.07,2.42),(7,.54,-1.12,2.66)]:
            m.p[bell[i]]=x,y,h
    if ever:
        # Several longer tufts grow out of the lower crown of the pine.
        for i,x,y,h in [(2,-1.3,.68,3.69),(3,-1.29,.11,3.72),(4,-1.32,-.54,3.28),(11,1.55,.16,3.48),(12,1.24,1.14,3.56)]:
            m.p[mid[i]]=(x,y,h)
        for i,x,y,h in [(2,-1.975,.7,4.87),(3,-2.19,.13,4.83),(4,-1.84,-.67,4.46),(9,1.77,-.8,4.01),(10,2.19,-.325,4.21),(11,1.94,.46,4.34)]:
            m.p[shoulder[i]]=(x,y,h)
        for i in [2,3,4,8,9]:
            x,y,h=m.p[bell[i]]
            m.p[bell[i]]=(x*.94,y*.94,h-.145)
        for i,x,y,h in [(2,-1.544,.78,3.72),(4,-1.51,-.64,3.53),(9,1.53,-.94,3.41),(10,1.47,-.54,3.7)]:
            m.p[mid[i]]=x,y,h
    m.bridge(bell,mid,tex,.15,.33)
    m.bridge(mid,shoulder,tex,.33,.624 if not ever else .56)
    if not ever:
        high=layer([(-.07,.59,4.82),(-1.27,.8,5.39),(-1.71,.18,5.25),(-1.22,-.56,5.53),
                    (-.71,-.57,5.18),(.112,-.94,4.86),(.96,-.91,4.75),(1.85,-.44,4.92),
                    (1.41,.36,4.97),(.71,.77,4.74)])
        m.bridge(shoulder,high,tex,.624,.855)
        # Carry the colour of the last ring straight across both lobes.
        lp,rp=layer([(-.76,.076,5.68),(1.21,-.225,5.245)])
        for i in range(10):
            m.tri((high[i],i*.1,.855),(high[(i+1)%10],(i+1)*.1,.855),
                  (lp if i<5 else rp,(i+.5)*.1,1),tex)
        m.tri((high[0],.6,.855),(high[5],.5,.855),(rp,.55,1),tex)
        m.tri((high[5],.5,.855),(high[0],.4,.855),(lp,.45,1),tex)
    else:
        r1=layer([(-.15,1.21,5.31),(-.92,1.03,5.73),(-.687,.34,5.082),(-.59,-.54,5.062),
                  (-.19,-1.13,5.23),(.66,-1.14,5.62),(.958,-.57,5.134),(1.25,.42,5.24),(.59,1,5.74)])
        r2=layer([(-.14,.93,6.112),(-1.035,.49,5.951),(-1.065,-.47,5.869),(.22,-1.01,6.21),
                  (1.12,-.46,5.934),(1.003,.47,6.1)])
        r0=m.points([(-.31,.98,5.43),(-1.36,.74,5.7),(-1.616,.14,5.772),(-1.35,-.65,5.83),
                     (-.53,-.75,4.96),(.0,-1.24,4.71),(1.03,-1.19,4.84),
                     (1.53,-.75,5.54),(1.87,-.23,5.235),(1.21,.55,5.12),(.51,.93,4.87)])
        m.bridge(shoulder,r0,tex,.56,.70)
        m.bridge(r0,r1,tex,.70,.805)
        r3=layer([(-.24,.674,6.536),(-.726,.134,6.38),(-.36,-.628,6.49),
                  (.758,-.481,6.516),(.654,.48,6.533)])
        m.bridge(r1,r2,tex,.805,.894)
        m.bridge(r2,r3,tex,.894,.968)
        m.peak(r3,layer([(.264,-.105,6.83)])[0],tex,.968)
    return m
def bamboo():
    m=Shape()
    m.pin=True
    # Each reed is a closed, tapered skin, pulled out into two whorls.
    # End offsets are measured relative to the soil, not the bounding box.
    settings=[(0,0,9.005,.91,.04, .601,.899,.79,1.0),(.7,-.3,7.6,1.17,-.04,.561,.89,.87,.00),
              (-.6,-.4,8.2,-1.07,-.26,.557,.91,.84,1.97),(.205,.75,7.0,.77,.316,.53,.832,.735,.37),
              (-.32,.5,6.2,-.66,.20,.535,.851,.714,2.32)]
    for j,(x,y,h,dx,dy,f,g,size,twist) in enumerate(settings):
        def center(k):
            return x+dx*(.25*k+.75*k**2.5), y+dy*k
        def cane(t,r,rot=0):
            return m.ring(3,*center(t),-.205+t*(h+.205),r,1.45+rot)
        root=cane(0,.124)
        m.disk(root,kind=1)
        a=root
        for k in range(2):
            t=f if not k else g
            cx,cy=center(t)
            cz=-.205+t*(h+.205)
            base=cane(t-.023,.099-k*.027)
            m.bridge(a,base,'cane',0,1 if k==0 else .505,flip=(j+k)%2)
            spray=[]
            for i in range(7+k):
                ang=tau*i/(7+k)+1.414+.10*cos(j*15+i)+k*.23+.18*sin(j*5)
                tip=i in [0,2,4,6]
                rad=size*([.98,.31,1.34,.26,1.21,.302,1.18,.33][i])*(1+.27*cos(ang-twist*1.45))
                if j==0 and k==0 and i==2:rad*=.61
                alt=-.408 if tip else .071
                alt+= (.345*cos(ang*2.65+twist+k*2.5+j*.64) if tip else .027*sin(ang*1.92+twist+k*3.6+j*.54))
                if k==0 and i==6:
                    rad*=.90
                    alt=-.23+.103*cos(j)
                if k==0 and i==0:
                    rad*=.53
                    alt=-.08+.1*sin(j)
                spray.append((cx+rad*cos(ang),cy+rad*sin(ang)*.82,cz+alt))
            e=m.points(spray)
            a=cane(t+.026,.093-k*.03,.065)
            m.bridge(base,e,'leaves',0,.27,flip=(j+k)%2)
            m.bridge(e,a,'leaves',.27,1,flip=(j+k)%2)
        m.peak(a,m.points([(*center(1),h)])[0],'cane',.755)
    return m

def moss():
    # One cloven outcrop. The two fissures share edges at the foot of the
    # large rock, then each spur gets its own set of chipped planes.
    m=Shape()
    seam=[(.02,.88,.12),(-.412,.74,-.06),(-.63,.99,.05),(-1.02,.79,.06),(-1.12,.31,-.02),
          (-.92,-.03,-.09),(-.91,-.45,.07),(-.56,-.86,.18),(-.23,-.93,.085),
          (.34,-.93,.03),(.51,-.73,-.035),(.82,-.97,.112),(1.28,-.79,.155),(1.48,-.31,.13),
          (1.32,.027,.12),(.806,.219,.0),(.62,.68,.18),(.52,.83,.15)]
    soil=m.points([(x*.93,y*.98,-.712) for i,(x,y,z) in enumerate(seam)])
    center=m.points([(0,0,-.712)])[0]
    for j in range(len(soil)):
        m.tri((soil[j],(j+1)/len(soil),.15),(soil[j-1],j/len(soil),.15),(center,(j+.5)/len(soil),0),'foot')
    j=m.points(seam)
    m.bridge(soil,j,'foot',.15,1)
    a=j[:2]+j[5:11]+j[15:]
    b=m.points([(-.074,.94,.66),(-.61,.78,.51),(-.99,-.015,.37),(-1,-.33,.54),(-.61,-.77,.68),
                (-.117,-.958,.63),(.46,-.804,.53),(.607,-.46,.37),(.877,.269,.34),(.82,.54,.55),(.41,.87,.665)])
    d=m.points([(-.11,.84,.88),(-.43,.68,1.06),(-.81,.17,.985),(-.852,-.27,.83),(-.48,-.789,.92),
                (-.14,-.837,.913),(.19,-.69,.85),(.38,-.477,.824),(.675,.138,1.03),(.64,.425,1.07),(.33,.74,.925)])
    e=m.points([(-.18,.52,1.22),(-.382,.24,1.31),(-.621,-.081,1.152),(-.39,-.462,1.154),(-.212,-.508,1.227),
                (.06,-.479,1.157),(.237,-.26,1.13),(.444,.049,1.25),(.39,.24,1.28),(.197,.514,1.216)])
    m.bridge(a,b,'rock',0,.31)
    m.bridge(b,d,'rock',.31,.596)
    m.bridge(d,e,'rock',.596,.818)
    m.peak(e,m.points([(-.056,.032,1.354)])[0],'rock',.818)
    for side in (0,1):
        if not side:
            i=j[1:6]
            r=m.points([(-.552,.775,.154),(-.72,.95,.188),(-1.04,.675,.17),(-1.066,.412,.21),(-.904,.191,.137)])
            q=m.points([(-.704,.661,.31),(-.76,.737,.296),(-.957,.595,.267),(-.897,.395,.333)])
            u=(-.818,.61,.35)
        else:
            i=j[10:16]
            r=m.points([(.687,-.562,.30),(.84,-.84,.26),(1.26,-.763,.32),(1.395,-.375,.344),(1.165,.06,.269),(.944,.097,.19)])
            q=m.points([(.884,-.516,.481),(1.092,-.637,.443),(1.274,-.267,.47),(1.118,-.15,.503),(.977,-.189,.403)])
            u=(.986,-.417,.554)
        tex='chip' if not side else 'spur'
        m.bridge(i,r,tex,0,.41,flip=side)
        m.bridge(r,q,tex,.41,.784,flip=side)
        m.peak(q,m.points([u])[0],tex,.784,side)
    return m
