"""A single forked surface. Rings start at the breastbone and travel toward
the character's left. All joins share their border vertices, including digits.
Auxiliary paint coordinates travel with the topology for the ink pass.
"""
from rig import *
from math import exp,atan2

def weights(a,b,t):
    return {a:1-t,b:t}
def blend(*pairs):
    w={}
    for source,factor in pairs:
        for n,t in source.items():w[n]=w.get(n,0)+factor*t
    return w

class Surface:
    def __init__(self,light):
        self.light=light
        self.pos=[];self.skin=[];self.faces=[]
        self.cuts=set();self.labels=[];self.param={}
        self.tag='head'
    def point(self,p,w):
        i=len(self.pos)
        self.pos.append(np.array(p,dtype=float))
        self.skin.append(w)
        return i
    def paint(self,i,*params):
        self.param[self.tag,i]=params
    def face(self,*vs):
        self.faces.append(vs);self.labels.append(self.tag)
    def cut(self,*vs):
        for i,j in zip(vs,vs[1:]):self.cuts.add(tuple(sorted((i,j))))
    def separate(self,ring):
        self.cut(*ring,ring[0])
    def strip(self,a,b,cut=(),skip=()):
        assert len(a)==len(b)
        for i in range(len(a)):
            j=(i+1)%len(a)
            if i not in skip:self.face(a[i],a[j],b[j],b[i])
            if i in cut:self.cut(a[i],b[i])
    def cap(self,a,split=True):
        if split:self.separate(a)
        self.face(*a)
    def finish(self):
        # Smooth the skin weights in surface space. Keep four influences.
        adj=[set() for p in self.pos]
        for f in self.faces:
            for a,b in zip(f,f[1:]+f[:1]):
                adj[a].add(b);adj[b].add(a)
        # Relax joins while retaining the block planes, hooked fingertips and hem.
        labels={i:t for f,t in zip(self.faces,self.labels) for i in f}
        for _ in range(3):
            ps=list(self.pos)
            for i,(p,ns) in enumerate(zip(ps,adj)):
                if not ns:continue
                x,y,z=p
                tag=labels[i]
                f=0
                if tag.startswith("arm"):f=.48
                if tag=="trunk":f=.38
                if tag.startswith("leg") and z>.41:f=.34
                if tag.startswith("palm") and z>.983:f=.28
                if tag=="gut" and not self.light:f=.21 if y<-.58 else .39
                if tag=="gut" and self.light and z>1.24:f=.235
                if f:self.pos[i]=lerp(p,sum(ps[j] for j in ns)/len(ns),f)
        for _ in range(2):
            self.skin=[blend((w,.60),*((self.skin[j],.40/max(1,len(ns))) for j in ns)) for ns,w in zip(adj,self.skin)]
        for i,w in enumerate(self.skin):
            pairs=sorted(((n,f) for n,f in w.items() if f>1.e-4),key=lambda p:-p[1])[:4]
            self.skin[i]={n:f/sum(g for _,g in pairs) for n,f in pairs}
        print('raw',len(self.pos),sum(len(f)-2 for f in self.faces))

def crown(m):
    # Cheeks, orbicularis oris, nose, eye bags and brow sculpted into the rings.
    # Elevation, half-width, tip depth without nose, nape, nose relief, cheek relief
    loops=[
    (3.445,.308,.692,.080,0,.005),
    (3.478,.340,.828,.042,0,.022),
    (3.529,.361,.88,.03,0,.023),
    (3.578,.367,.86,.022,0,.014),
    (3.617,.374,.868,.015,0,.012),
    (3.649,.382,.89,.009,0,.023),
    (3.704,.378,.884,.005,.042,.048),
    (3.737,.36,.855,.004,.132,.070),
    (3.795,.344,.846,.004,.166,.055),
    (3.848,.33,.844,.003,.113,.012),
    (3.893,.322,.825,.002,.074,-.014),
    (3.94,.32,.866,-.009,.036,.019),
    (3.999,.318,.848,-.03,.011,.024),
    (4.063,.295,.798,-.086,0,.004),
    (4.133,.235,.718,-.161,0,0),
    (4.18,.138,.597,-.265,0,0)]
    for h,(z,w,d,b,nose,cheek) in enumerate(loops):
        ring=[]
        for j in range(-16,16):
            t=j*pi/16;x=w*sin(t);c=cos(t);a=abs(j)
            y=(b-d)/2-(b+d)/2*c
            zz=z+.102*ramp(7,0,h)*ramp(0,14,a)
            if a<=8:
                y-=nose*exp(-(a/1.68)**2)+cheek*exp(-((a-3.6)/1.9)**2)
                if h in [7,8] and a==2:y-=.034
                if h==4:zz+=.016*ramp(2,5,a)
                if h in (10,11,12):zz-=.027*ramp(1,6,a)
                if h in (1,2,3,4,5,6):x*=1+.047*c
            if 6<=a<=10:
                # soft cupped ears and a swept tuft of hair
                ear=exp(-((h-8)/2.55)**4)
                x+=np.sign(j)*ear*[0,.047,.071,.041,0][a-6]
                y+=ear*[0,.019,-.02,.008,0][a-6]
                if h in (11,12,13) and a>=7:
                    f=[.45,1,.24][h-11]*[.19,.82,1,.43][a-7]
                    x+=np.sign(j)*.119*f;y+=.064*f;zz+=(.021+.018*(a-8)+.011*sin(t*19))*f
            wt=weights('head','jaw',.74*ramp(6,3,h)*ramp(6,1,a))
            if h==0:wt=weights('neck','head',.46)
            # A slight bow towards the human player. Preserve portrait coordinates.
            yy=y-.195*(zz-3.511)*ramp(3.446,3.614,zz)
            z2=zz+.175*(y+.468)*ramp(3.471,3.708,zz)*ramp(4.197,4.046,zz)
            idx=m.point((x,yy,z2),wt)
            m.paint(idx,x,y,zz)
            ring.append(idx)
        ring=ring[16:]+ring[:16]
        if h:m.strip(last,ring,[8,24])
        else:base=ring;m.separate(base)
        last=ring
    pole=m.point((0,-.573,4.20),{'head':1})
    m.paint(pole,0,-.439,4.20)
    for i in range(32):m.face(last[i],last[(i+1)%32],pole)
    m.cut(last[8],pole,last[24])
    return base

def torso(m,head):
    L=m.light
    m.tag='trunk'
    top=[
    (2.78,.943,.941,.666),(2.92,.932,.894,.657),
    (3.045,.957,.832,.639),(3.24,.951,.719,.623),
    (3.429,.853,.615,.565),(3.582,.662,.527,.464),
    (3.687,.533,.452,.326),(3.72,.442,.412,.20)]
    if L:top=[
    (2.78,.55,.556,.412),(2.98,.606,.583,.446),
    (3.106,.668,.591,.43),(3.247,.732,.543,.379),
    (3.398,.761,.469,.315),(3.491,.681,.398,.27),
    (3.546,.513,.353,.217),(3.566,.374,.364,.14)]
    T=[]
    for i,(z,w,d,b) in enumerate(top):
        loop=[]
        for j in range(32):
            t=pi*j/16;x=w*sin(t);c=cos(t);a=min(j,32-j)
            y=(b-d)/2-(b+d)/2*c
            zz=z
            if c<0:
                # Scapulae either side of the spine
                y-=.065*exp(-(x/.12)**2)*(-c)
                y+= (.13 if L else .062)*exp(-((abs(x)-.335)/.20)**2-((z-3.22)/.25)**2)
                zz+=.036*c
            else:
                y-=.031*sin(2*t)**2
            f=ramp(3.7,0,a)*ramp(1,6,i)
            zz-=f*(.27 if not L else .17)
            if i>=6:
                # slope the back of the neck up behind the little chin
                zz-=ramp(12,0,a)*(.065 if i==6 else .139)
                y-=ramp(12,0,a)*(.126 if i==6 else .224)
            if i==7:
                y=lerp(y,m.pos[head[j]][1],.42)
                zz=lerp(zz,m.pos[head[j]][2],.36)
            wt=weights('spine','chest',ramp(2.45,3.01,zz))
            if i>5:wt=weights('chest','neck',.56 if i==7 else .26)
            s='L' if x>0 else 'R'
            fac=ramp(.28,.82,abs(x))*ramp(0,3,i)*.82
            wt=blend((wt,1-fac),({'shoulder'+s:1},fac))
            if i>=5:
                p=m.pos[head[j]]
                a4=m.pos[T[4][j]]
                f=(i-4)*.25
                x,y,zz=lerp(a4,p,f)+sin(pi*f)*v(.083*sin(t),.119*max(0,-c)-.06*max(0,c),(.14 if not L else .087)*ramp(1,10,a)-.036*ramp(6,1,a))
            loop.append(m.point((x,y,zz),wt))
        if i:
            omit=[n+k for n in (8,24) for k in range(-2,2)] if 2<=i<=5 else []
            m.strip(T[-1],loop,[8,24] if not omit else [],omit)
        T.append(loop)
    m.strip(T[-1],head,[8,24])
    m.separate(T[0])
    for k,s in sides.items():
        # Inferior, anterior, superior and posterior edges of glenoid
        idx=lambda i,j:T[i][(s*(8+j))%32]
        socket=[idx(1,j) for j in (0,-1,-2)]+[idx(i,-2) for i in (2,3,4)]+[idx(5,j) for j in range(-2,3)]+[idx(i,2) for i in (4,3,2)]+[idx(1,2),idx(1,1)]
        arm(m,k,s,socket)
    return T[0]

def burden(u,vv):
    # Relief map laid out in coordinates of the original weight study.
    r=0
    for x,y,w,h,f,slant in [(.143,.477,.167,.168,.265,.14),(.657,.755,.127,.113,.181,.32),(.47,.53,.047,.056,.075,.06),(.5,.36,.043,.049,.068,.16),(.661,.13,.043,.045,.055,.15),(.827,.643,.045,.041,.075,.14),(.11,.75,.052,.051,.09,.27)]:
        a=(u-x)+slant*(vv-y);b=(vv-y)-slant*(u-x)
        d=((a/w)**6+(b/h)**6)**(1/6)
        r+=f*(1-ramp(.80,1.33,d))-.043*exp(-((d-1.28)/.18)**2)
    for x,y,w,h,f in [(.47,.20,.145,.14,.145),(.744,.412,.18,.15,.224),(.39,.746,.141,.13,.155),(.87,.159,.088,.089,.131),(.912,.605,.094,.075,.111),(.19,.852,.043,.04,.073),(.837,.849,.067,.053,.063),(.16,.121,.12,.108,.131)]:
        d=sqrt(((u-x)/w)**2+((vv-y)/h)**2)
        r+=f*exp(-d*d*1.3)-.059*exp(-((d-1.09)/.17)**2)
    for x,y,w in [(.138,.522,.067),(.677,.75,.051),(.751,.266,.046),(.471,.08,.05),(.385,.615,.045)]:
        r+=.064*exp(-((sqrt((u-x)**2+(vv-y)**2)-w)/.022)**2)
    return r*ramp(0,.11,vv)*ramp(.97,.81,vv)

def abdomen(m,start):
    # Trousers construction. The long front arc becomes the hanging sack,
    # the shorter back arc divides again at the perineum.
    L=m.light
    M=10 if L else 15
    N=16
    B=8 if L else 10
    m.tag='gut'
    # z, width, side depth, front projection, rear
    sections=[
    (2.71,.992,-.176,1.02,.689),(2.601,1.04,-.19,1.117,.715),
    (2.5,1.107,-.208,1.211,.77),(2.402,1.17,-.225,1.321,.843),
    (2.286,1.242,-.239,1.43,.87),(2.177,1.288,-.26,1.56,.904),
    (2.067,1.337,-.268,1.682,.91),(1.962,1.381,-.297,1.757,.893),
    (1.85,1.404,-.338,1.818,.845),(1.745,1.433,-.392,1.876,.773),
    (1.638,1.447,-.465,1.925,.698),(1.526,1.449,-.539,1.957,.63),
    (1.412,1.431,-.631,1.986,.548)]
    if L:sections=[
    (2.687,.527,-.07,.558,.378),(2.591,.497,-.072,.55,.346),
    (2.471,.473,-.074,.521,.302),(2.365,.46,-.082,.49,.287),
    (2.225,.454,-.098,.461,.276),(2.088,.465,-.121,.448,.278),
    (1.98,.499,-.138,.442,.308),(1.842,.557,-.172,.454,.337),
    (1.717,.624,-.219,.476,.343),(1.582,.674,-.266,.493,.326)]
    low=[
    (1.306,1.399,-.758,1.985,-.689),(1.194,1.363,-.874,1.989,-.701),
    (1.08,1.31,-.974,1.989,-.733),(.979,1.24,-1.042,1.986,-.744),
    (.874,1.169,-1.108,1.973,-.765),(.776,1.088,-1.141,1.948,-.79),
    (.674,.978,-1.179,1.91,-.82),(.568,.877,-1.214,1.86,-.884),
    (.461,.75,-1.246,1.774,-.945),(.359,.619,-1.282,1.696,-1.016),
    (.263,.472,-1.308,1.605,-1.108),(.206,.332,-1.326,1.52,-1.166),
    (.169,.22,-1.354,1.484,-1.233)]
    if L:low=[
    (1.481,.526,-.35,.51,-.29),(1.344,.471,-.375,.531,-.304),
    (1.135,.452,-.392,.565,-.332),(.871,.437,-.422,.615,-.339),
    (.63,.443,-.473,.648,-.367),(.493,.439,-.504,.676,-.42),
    (.378,.42,-.526,.712,-.473),(.286,.392,-.571,.704,-.51)]
    # Additional two knots at each side of the lower arc keep the bridge rounded.
    for i,(z,w,y,d,b) in enumerate(sections+low):
        up=i<len(sections)
        n=N if up else B
        loop=[]
        for j in range(-M,M+n):
            front=j<=M
            t=j/M if front else (j-M)/n
            xx=sin(t*pi/2) if front else cos(t*pi)
            c=cos(t*pi/2) if front else -sin(t*pi)
            x=w*xx;yy=y-(y+d if front else b-y)*c;zz=z
            u=.5+.69*t if front else 1.1+1.2*t
            q=(2.78-z)/2.631
            if L:
                if front:
                    # slack, convoluted flutes. The hem darts up between folds.
                    f=ramp(.055,.336,q)
                    fold=cos(5*pi*t+.46*sin(5*q+t*2))
                    yy+=f*(.067*fold+.027*sin(t*9-q*6))*c
                    x+=f*.017*sin(t*11+4*q)*c
                    zz+=ramp(.625,.951,q)*(.145*fold*c+.116*abs(t)+.034*sin(t*6+1))
                    yy+=.045*cos(q*129+abs(t)*3.6)*ramp(.23,.1,q)*ramp(0,.05,q)
                elif not up:
                    f=ramp(1.6,.4,z)
                    yy+=f*.021*sin(t*17+q*4)*(-c)
                    zz+=ramp(.625,.951,q)*(.095+.031*sin(17*t-1))
                else:
                    x+=np.sign(x)*ramp(1.97,1.58,z)*.052*sin(t*pi)**1.2
                    yy-=.044*exp(-(x/.10)**2)
            else:
                if front:
                    a=burden(u,q) if -.02<=u<=1.02 else .028*sin(27*q)
                    x+=a*xx*.74;yy-=a*c
                    zz+=(.043*sin(t*8+q*9)+.019*sin(t*11-q*6))*sin(pi*q)
                    # pinched secondary folds beside the broad front
                    x+=.049*sin(q*33+abs(t)*10)*xx**7*sin(q*pi)
                    zz+=.059*xx**4*sin(q*5.4)*sin(q*pi)
                else:
                    yy-=.104*exp(-((x-.045*sin(zz*4))/.16)**2)*ramp(1.45,1.68,z)
                    yy+=.065*sin(12*z+abs(x)*5)*sin(pi*t)**.7*ramp(1.45,1.93,z)
                    x+=np.sign(x)*.23*sin(t*pi)**1.22*ramp(1.98,1.4,z)*ramp(.39,1.28,z)
            # Eased distribution of motion through hips, paunch and thorax
            wall=weights('hips','spine',ramp(1.75,2.47,z)) if z<2.45 else weights('spine','chest',ramp(2.45,3,z))
            if L:
                wt=blend((wall,1-ramp(2.10,1.42,z)),(weights('tail1','tail2',ramp(1.34,.59,z)),ramp(2.10,1.42,z)))
                if not front and up:wt=wall
                if front:wt=blend((wt,1-.85*(1-c)**2*ramp(1.16,1.54,z)),(wall,.85*(1-c)**2*ramp(1.16,1.54,z)))
            else:
                a=ramp(2.82,1.86,z)*(.87 if front else .91 if not up else .82*(1-ramp(0,.69,-c)))
                if front:a*=1-.102*(1-c)*ramp(.99,1.46,z)
                if not up:a=.694*(.31+.69*ramp(.14,1.241,z))
                if not up:a*=1-.131*ramp(.841,1.346,z)*ramp(-1.29,-.771,yy)
                if up and front:a*=1-.236*(1-c)**3*ramp(2.23,1.361,z)
                if up and not front:a=.612*ramp(2.858,1.96,z)*(.72+.28*abs(xx))
                if not up and not front:
                    yy-=.154*sin(t*pi)*ramp(.41,.95,z)*ramp(1.43,1.11,z)
                bw=weights('belly1','belly2',ramp(2.12,1.19,z)) if z>1.25 else weights('belly2','belly3',ramp(1.25,.29,z))
                if up:bw=blend((bw,ramp(.33,1.,c)),({'belly1':1},1-ramp(.33,1.,c)))
                wt=blend((wall,1-a),(bw,a))
            if not L:
                pinch=ramp(1.13,1.714,z)*ramp(2.81,2.158,z)*ramp(-.85,-.357,yy)
                x*=1.-.055*pinch
            p=m.point((x,yy,zz),wt);loop.append(p)
            m.paint(p,u,q,1 if front else 0)
        if i==0:
            old=start[-8:]+start[:24]
            for j,p in enumerate(old):
                m.paint(p,.5+.69*(j-8)/8,0,1 if j<=16 else 0)
            ia=0
            for j in range(M*2):
                ib=round(16*(j+1)/(2*M))
                if ia==ib:m.face(old[ia],loop[j],loop[j+1])
                else:m.face(old[ia],loop[j],loop[j+1],old[ib])
                ia=ib
            for j in range(16):
                m.face(old[16+j],loop[2*M+j],loop[(2*M+j+1)%len(loop)],old[(17+j)%32])
            m.cut(old[0],loop[0]);m.cut(old[16],loop[2*M])
        else:m.strip(prev,loop,[0,M*2])
        if i==len(sections)-1:
            bridge=[]
            for j in range(1,B):
                t=j/B
                x=w*cos(t*pi)
                yy=y-(.012 if L else .048)*sin(t*pi)
                zz=z+(.009 if L else .059)*sin(t*pi)
                wt={'hips':1} if L else weights('hips','belly1',.54+.106*sin(pi*t))
                p=m.point((x,yy,zz),wt);bridge.append(p);m.paint(p,1.1+1.2*t,q,0)
            hips=loop[2*M:]+[loop[0]]+bridge[::-1]
            prev=loop[:2*M+1]+bridge
            m.separate(hips)
        else:prev=loop
    if L:
        # bring together the two sides of the rumpled hem
        a=loop[:2*M+1];b=[a[0]]+loop[2*M+1:][::-1]+[a[-1]]
        for j in range(2*M):
            h=round(j*B/(2*M));k=round((j+1)*B/(2*M))
            f=tuple(dict.fromkeys([a[j],a[j+1],b[k],b[h]]))
            if len(f)>2:m.face(*f)
        m.cut(*b)
    else:
        p=m.point((0,-1.36,.153),{'belly3':.21,'hips':.79})
        m.paint(p,.5,1,1)
        for j in range(len(loop)):m.face(loop[j],loop[(j+1)%len(loop)],p)
        m.cut(loop[0],p,loop[M*2])
    legs(m,hips,N,B)

def legs(m,hips,N,B):
    L=m.light
    # A curved crotch border from the spine to the front.
    count=16-(N+B)//2
    bridge=[]
    for j in range(1,count):
        t=j/count
        p=lerp(m.pos[hips[8]],m.pos[hips[8+B//2+8]],t)
        p[2]-=(.135 if L else .173)*sin(pi*t)
        bridge.append(m.point(p,{'hips':1}))
    m.cut(hips[8],*bridge,hips[16+B//2])
    for k,s in sides.items():
        m.tag='leg'+k
        prev=[hips[(16+B//2+s*j)%len(hips)] for j in range(17-count)]+bridge
        shin='shin'+k;foot='foot'+k;leg='leg'+k
        rows=[(1.316,.686,.532,-.043,.557),(1.211,.748,.517,-.031,.539),(1.07,.806,.479,-.042,.492),(.951,.855,.446,-.049,.451),(.847,.883,.402,-.027,.401),(.707,.912,.408,.023,.405),(.566,.917,.371,.04,.364),(.414,.918,.322,.015,.322),(.352,.92,.335,.001,.34)]
        if L:rows=[(1.483,.553,.242,-.005,.292),(1.332,.609,.203,-.018,.241),(1.15,.681,.167,-.054,.195),(1.018,.755,.145,-.103,.159),(.939,.773,.159,-.118,.18),(.835,.791,.118,-.075,.142),(.69,.821,.13,-.014,.146),(.537,.829,.104,.025,.135),(.397,.835,.078,.014,.102)]
        rows+= [( .299,.92,.321,-.063,.387),(.235,.935,.347,-.158,.47),(.162,.967,.406,-.243,.553),(.083,.98,.435,-.243,.57),(0,.972,.396,-.229,.551)] if not L else [(.301,.839,.081,-.012,.114),(.207,.861,.129,-.089,.248),(.142,.91,.219,-.208,.414),(.081,.936,.291,-.254,.498),(0,.951,.267,-.255,.487)]
        for i,(z,x,w,y,d) in enumerate(rows):
            ring=[]
            for j in range(16):
                t=(j-2)*pi/8
                a=sin(t);c=cos(t)
                xx=x+a*w;yy=y-c*d;zz=z
                if i<3:
                    p=m.pos[prev[j]]
                    factor=[.56,.22,.06][i]
                    xx=lerp(xx,abs(p[0]),factor)
                    yy=lerp(yy,p[1],factor)
                    zz-=max(-a,0)**2*.118*(3-i)/3
                if i<9:
                    # Patella, calf and crease
                    yy-=max(c,0)**5*(.046 if L else .078)*exp(-((z-.929)/.122)**2)
                    yy-=.049*max(-c,0)**4*exp(-((z-.91)/.067)**2)
                    if not L:
                        yy=max(yy,-.565)+.11*max(0,c)**2
                        yy-=.121*max(-c,0)**2*exp(-((z-.928)/.323)**2)
                    else:yy+=.052*max(c,0)**2*ramp(1.07,1.55,z)
                if i>=9:
                    xx+=.122*c*(i-9)/4+.22*a*w*c
                    yy+=.09*a*(i-9)/4
                    if i<13:zz-=max(c,0)**2*[.041,.049,.033,.018][i-9]
                    if i>=11:yy-=.045*max(c,0)**3*cos(14*t)
                if i<3:wt=weights('hips',leg,[.26,.51,.76][i])
                elif not L and i<8:
                    w1=ramp(1.436,.93,z)
                    w2=ramp(1.22,.584,z)
                    wt=blend(({'hips':1},1-w1),(weights(leg,shin,w2),w1))
                elif i<8:wt=weights(leg,shin,ramp(1.09,.772,z))
                else:wt=weights(shin,foot,ramp(.422,.211,z))
                if not L:
                    squash=.44*ramp(.683,1.37,z)
                    wt=blend((wt,1-squash),({'belly1':1},squash))
                ring.append(m.point((xx*s,yy,zz),wt))
            m.strip(prev,ring,[6,14]);prev=ring
        m.cap(prev)

def arm(m,k,s,socket):
    L=m.light
    m.tag='arm'+k
    m.separate(socket)
    upper,lower,hand='arm'+k,'fore'+k,'hand'+k
    prev=socket
    # Shoulder, biceps peak, elbow, brachioradialis, narrow wrist
    radii=[(.365,.393),(.384,.418),(.361,.39),(.33,.346),(.341,.336),(.307,.301),(.281,.282),(.284,.285),(.32,.318),(.319,.329),(.261,.283),(.207,.222),(.196,.209)]
    if L:radii=[(.2,.22),(.187,.19),(.145,.153),(.119,.133),(.115,.12),(.111,.106),(.123,.115),(.116,.11),(.132,.145),(.132,.138),(.119,.12),(.117,.141),(.132,.159)]
    rings=[]
    for i,((r,d),f) in enumerate(zip(radii,[.152,.283,.421,.554,.717,.887,1,1.085,1.226,1.428,1.68,1.90,2.0])):
        loop=[]
        center=pivot(upper)+min(f,1)*axis(upper)+max(0,f-1)*axis(lower)
        center[0]-=s*(.15335*max(1-f,0)+.027*min(f,2-f))
        center+=v(s*.058,0,.024)*sin(pi*f/2)
        for j in range(16):
            t=pi*j/8;u=cos(t);l=sin(t)
            p=center+v(-.886*s*r*u,-d*l,-.464*r*u)
            if i<=3:
                h=[.67,.39,.17,.05][i]
                p=lerp(p,m.pos[socket[j]],h)
                p+=v(.019*s,.006,-.02)*u
                p+=v(s*.03,0,.089)*max(-u,0)**2*(4-i)/4
                p[0]+=s*(.107 if not L else .042)*max(u,0)**1.2
            p[1]+=.071*exp(-((f-1)/.15)**2)*max(-l,0)**4
            if not L:
                p[0]+=s*max(0,u)**1.2*[.015,.08,.119,.134,.176,.176,.167,.141,.136,.073,.012,0,0][i]
                p[0]+=s*(.070*sin(pi*f/2)+.094*exp(-((f-1.28)/.476)**4))
            if i==12:p[2]+=.065*u+.047
            if i<4:wt=weights('shoulder'+k,upper,[.39,.75,.93,1][i])
            elif i<11:wt=weights(upper,lower,ramp(.813,1.185,f))
            else:wt=weights(lower,hand,ramp(1.835,2.164,f))
            loop.append(m.point(p,wt))
        omit=[15,0] if L and 1<=i<=6 else []
        if not L:
            for j,a in enumerate(loop):
                t=j*pi/8
                m.pos[a]+=v(s*.063,0,-.024)*max(0,-cos(t))**2*exp(-((f-.32)/.23)**2)
        m.strip(prev,loop,[0,8] if not omit else [8],omit)
        prev=loop;rings.append(loop)
    if L:
        # Extrude the axillary skin from an open slit in the arm itself
        m.tag='sail'+k
        prev=[r[1] for r in rings[:7]]+[rings[6][0]]+[r[15] for r in rings[:7][::-1]]+[rings[0][0]]
        m.separate(prev)
        for h,f in enumerate([.22,.58,.84,1]):
            row=[]
            for j,i in enumerate([0,1,2,3,4,5,6,7,6,5,4,3,2,1,0,-1]):
                a=m.pos[([r[1] for r in rings[:7]]+[rings[6][0]]+[r[15] for r in rings[:7][::-1]]+[rings[0][0]])[j]]
                target=v(s*(1.133+.080*(i-3)),.155+.023*cos(i*2.3),[2.05,1.76,1.817,1.427,1.59,1.237,1.597,1.52,2.283][i])
                target[1]+=-.024 if j<7 else .024 if 7<j<15 else 0
                p=lerp(a,target,f)
                p[0]-=s*.011*sin(f*pi)
                wt=weights(upper,'flap'+k,ramp(0,.89,f))
                row.append(m.point(p,wt))
            m.strip(prev,row,[7,15]);prev=row
        m.face(row[15],row[0],row[14])
        for j in range(6):m.face(row[j],row[j+1],row[13-j],row[14-j])
        m.face(row[6],row[7],row[8]);m.cut(row[7],*row[8:],row[0])
    palm(m,k,s,rings[-1])

def palm(m,k,s,wrist):
    m.tag='palm'+k
    m.separate(wrist)
    H='hand'+k
    o=pivot(H)
    rings=[]
    prev=wrist
    for i,(z,x,w,d) in enumerate([(.077,.021,.202,.236),(.193,.079,.225,.313),(.32,.102,.21,.351),(.437,.103,.164,.359)]):
        row=[]
        for j in range(16):
            t=j*pi/8
            a,b=-cos(t),-sin(t)
            # The palm flattens into a rectangular web at the knuckles.
            qa=max(-1,min(1,j-4)) if j<=8 else max(-1,min(1,12-j))
            qb= -j/3 if j<=3 else -1 if j<5 else (j-8)/3 if j<=11 else 1 if j<13 else (16-j)/3
            a=lerp(a,qa,[.04,.12,.55,.9][i]);b=lerp(b,qb,[.02,.07,.44,1][i])
            p=o+v(s*(x+a*w-.054*b*b),b*d-.052,-z+a*(.082-i*.024)+.032*b*b+.023*b)
            wt=weights(H,'fingers1'+k,[0,0,.071,.354][i])
            row.append(m.point(p,wt))
        m.strip(prev,row,[0,8],[1,2,3] if i in (1,2) else [])
        prev=row;rings.append(row)
    hole=rings[0][1:5]+[rings[1][4]]+rings[2][1:5][::-1]+[rings[1][1]]
    m.separate(hole)
    # Thumb base grows out of the thenar eminence
    center=np.mean([m.pos[i] for i in hole],axis=0)
    side=v(.86*s,-.51,0)
    prev=hole
    for i,(x,y,z,r) in enumerate([(-.176,-.314,-.219,.114),(-.26,-.391,-.345,.107),(-.252,-.396,-.497,.103),(-.236,-.382,-.61,.088),(-.21,-.37,-.653,.062)]):
        row=[]
        for j,a in enumerate(hole):
            t=(j-1.45)*pi/5
            p=o+v(x*s,y,z)+r*(side*sin(t)+unit(v(-.355*s,-.64,.83) if i<2 else v(-.5*s,-.86,.025))*cos(t))
            p=lerp(p,m.pos[a]+o+v(x*s,y,z)-center,[.57,.19,0,0,0][i])
            row.append(m.point(p,weights(H,'thumb'+k,[.67,.97,1,1,1][i])))
        m.strip(prev,row,[4,9]);prev=row
    m.cap(prev,False)
    # Three short bridges link individual fingers without hidden end caps.
    seams=[4]
    for j in (2,0,-2):
        a,b=rings[-1][j],rings[-1][8-j]
        p=(m.pos[a]+m.pos[b])*.5+.037*Z
        seams.append(m.point(p,weights(H,'fingers1'+k,.36)))
    seams+=[rings[-1][12]]
    seams[0]=rings[-1][4]
    for f,(a,b) in enumerate([(3,2),(2,0),(0,-2),(-2,-3)]):
        hole=[seams[f]]+[rings[-1][8-j] for j in range(a,b-1,-1)]+[seams[f+1]]+[rings[-1][j] for j in range(b,a+1)]
        m.separate(hole)
        n=len(hole)
        center=np.mean([m.pos[i] for i in hole],axis=0)
        prev=hole
        for i,(x,z,r,ang) in enumerate([(.012,-.098,.095,0),(-.014,-.26,.096,.38),(-.114,-.416,.078,.77),(-.207,-.481,.063,1.18),(-.251,-.485,.043,1.48)]):
            row=[]
            for j in range(n):
                t=j*2*pi/n
                hw=[.83,1,.98,.77][f]
                q=[.968,1.06,.967,.791][f]
                p=center+v(x*s*q,(f-1.6)*.01+.021*z,z*q)+r*hw*v(1.15*s*sin(t)*cos(ang),-cos(t),-sin(t)*sin(ang))
                wt=weights('fingers1'+k,'fingers2'+k,[0,.44,1,1,1][i])
                row.append(m.point(p,wt))
            m.strip(prev,row,[0,n//2]);prev=row
        m.cap(prev,False)

def sculpt(light):
    m=Surface(light)
    head=crown(m)
    start=torso(m,head)
    abdomen(m,start)
    from relics import relics
    relics(m)
    m.finish()
    return m
