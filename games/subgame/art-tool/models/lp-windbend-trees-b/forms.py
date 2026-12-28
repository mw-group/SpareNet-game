"""Control cages and charting for the Windbend roadside props. All coordinates Z up."""
import numpy as np
from math import *

def vec(*args):return np.array(args,float)
def unit(a):return a/max(1e-10,np.linalg.norm(a))
def pol(t):return vec(cos(t),sin(t),0)
def normal(a,b,c):return unit(np.cross(b-a,c-a))
def ringuv(n,h):return [(i/n,h) for i in range(n+1)]
class Model:
    def __init__(self):
        self.p=[];self.t=[];self.ch=[];self.uv=[]
    def vert(self,p):
        self.p.append(np.array(p,float))
        return len(self.p)-1
    def loop(self,ps):return [self.vert(p) for p in ps]
    def tube(self,c,r,n,a=0,y=1,tilt=(0,0)):
        return self.loop([vec(*c)+r*vec(cos(t),y*sin(t),tilt[0]*cos(t)+tilt[1]*sin(t)) for t in np.arange(n)*tau/n+a])
    def face(self,chart,ii,uv):
        assert len(ii)==len(uv)==3
        self.t.append(tuple(ii));self.uv.append(np.array(uv));self.ch.append(chart)
    def band(self,chart,lo,hi,u,v,omit=(),flip=(),ua=None,ub=None):
        n=len(lo);assert n==len(hi)
        l=lo+lo[:1];h=hi+hi[:1]
        a=ringuv(n,u) if ua is None else ua
        b=ringuv(n,v) if ub is None else ub
        for i in range(n):
            if i in omit:continue
            q=[l[i],l[i+1],h[i+1],h[i]]
            w=[a[i],a[i+1],b[i+1],b[i]]
            for tri in ([(0,1,3),(1,2,3)] if i in flip else [(0,1,2),(0,2,3)]):
                self.face(chart,[q[x] for x in tri],[w[x] for x in tri])
    def point(self,chart,base,end,h,v):
        n=len(base)
        for i in range(n):self.face(chart,[base[i],base[(i+1)%n],end],[(i/n,h),((i+1)/n,h),((i+.5)/n,v)])
    def cap(self,chart,loop,root=0,rev=False):
        if rev:loop=loop[::-1]
        ids=loop[root:]+loop[:root]
        xy=np.array([self.p[i][:2] for i in ids])
        xy=(xy-xy.min(0))/np.ptp(xy,0)
        for i in range(1,len(ids)-1):self.face(chart,[ids[0],ids[i],ids[i+1]],xy[[0,i,i+1]])
    def fit(self,ref):
        p=np.array(self.p)
        self.p=list((p-p.min(0))/np.ptp(p,0)*np.ptp(ref,0)+ref.min(0))
    def planar(self,chart,f,axes=[0,1],override=None):
        ids=[i for i,c in enumerate(self.ch) if c==chart]
        v=np.array(self.p)
        uv=f(v) if f else v[:,axes]
        if override:
            for j,u in override.items():uv[j]=u
        take=uv[np.array(self.t)[ids]]
        take=(take-take.min((0,1)))/np.ptp(take,axis=(0,1))
        for i,b in zip(ids,take):self.uv[i]=b

# The trenches in the summit split two buttresses from a single footprint.
def stone(kind):
    m=Model()
    low=[(-1.20,-.99),(-.46,-1.47),(.61,-1.34),(1.39,-1.32),(2.08,-.58),(1.91,.23),(1.50,.50),(1.06,1.09),(.09,1.41),(-.53,1.20),(-1.17,1.47),(-1.73,.86),(-1.68,.21),(-1.42,-.05)]
    seam=[(-1.34,-.91),(-.64,-1.42),(.53,-1.21),(1.46,-1.38),(2.04,-.53),(1.89,.11),(1.34,.35),(.87,1.23),(.20,1.47),(-.51,1.17),(-1.14,1.34),(-1.69,.87),(-1.60,.19),(-1.32,.02)]
    zs=[.06,.20,-.01,.04,.02,-.05,.03,.20,.13,.04,.12,.08,-.03,.01]
    main1=[(-1.27,-.76,1.04),(-.79,-1.17,1.19),(.52,-1.18,.87),(.94,-.42,.72),(1.31,.22,.94),(.88,1.08,1.28),(.37,1.30,1.13),(-.43,1.04,.87),(-1.22,.12,.82)]
    main2=[(-.97,-.52,1.36),(-.70,-.97,1.44),(.73,-.92,1.91),(1.15,-.32,1.79),(1.16,.12,1.70),(.80,.79,1.94),(.27,.99,1.92),(-.48,.81,1.69),(-.97,.15,1.45)]
    main3=[(-.83,-.43,1.53),(-.54,-.78,1.71),(.54,-.74,2.09),(.96,-.29,2.2),(.96,.04,2.14),(.61,.69,2.12),(.24,.84,2.13),(-.39,.64,1.85),(-.84,.16,1.67)]
    def shape(x,y,z):
        toe=max(-.2,min(1,z))
        slant=1.-.145*toe
        if kind=='crag':
            slant=1.-.088*toe
            z+=.126*cos(2.4*x-1.1*y)*max(z,0)
        if kind=='rock':
            slant=1.-.194*toe
            z+=.074*cos(3.5*x-1.3*y)*max(z,0)
        x*=slant
        y*=slant
        if z<-.8:z+=.052+.05*sin(2.81*x-y)
        if kind=='rock':
            return (x+.13*z*sin(1.4+2*y)-.07*z, y-.085*z*sin(3*x+1),z-(.31*x+.11*y)*max(0,z)**.65)
        if kind=='crag':
            return (x*(1-.085*max(0,z))-.11*max(0,z), y*(1-.085*max(0,z))+.11*x,z+.16*cos(y*3)*max(z,0)*.44)
        return (x,y,z)
    def ring(ps):return m.loop([shape(*p) for p in ps])
    base=ring([(x,y,-.93) for x,y in low])
    s=ring([(x,y,z) for (x,y),z in zip(seam,zs)])
    m.band('foot',base,s,0,1,flip=[0,2,3,6,10])
    mid=m.vert(shape(.88,-.39,.29))
    main=s[:3]+[mid]+s[6:10]+[s[13]]
    east=s[2:7]+[mid]
    west=s[9:14]
    def loft(island,start,ps,vs):
        l=start
        for i,p in enumerate(ps):
            h=ring(p)
            m.band(island,l,h,vs[i],vs[i+1],flip=[x for x in range(len(h)) if (x+i)%3])
            l=h
        m.cap(island+'cap',l,1)
    if kind=='crag':
        snow=[(x*1.03,y*1.02,z+.09) for x,y,z in main2]
        loft('sun',main,[main1,main2,snow,main3],[0,.42,.76,.83,1])
    else:loft('sun',main,[main1,main2,main3],[0,.48,.84,1])
    loft('east',east,[
        [(.748,-1.27,.38),(1.46,-1.32,.76),(2.01,-.57,.55),(1.73,.24,.45),(1.523,.37,.52),(1.14,-.44,.58)],
        [(1.16,-1.07,.87),(1.64,-1.00,1.10),(1.86,-.51,1.02),(1.73,-.13,.824),(1.56,.10,.78),(1.36,-.22,.80)]
    ],[0,.57,1])
    loft('west',west,[
        [(-.67,1.15,.57),(-1.16,1.38,.53),(-1.765,.82,.49),(-1.68,.33,.361),(-1.38,.13,.31)],
        [(-.87,1.05,.68),(-1.12,1.21,.806),(-1.48,.82,.71),(-1.51,.56,.61),(-1.25,.41,.54)]
    ],[0,.61,1])
    return m

def tower():
    m=Model()
    # sinuous fluting at the base. shared saddle behind the eastern spur
    skirt=[(-5.92,-4.17),(-3.17,-6.65),(.6,-7.21),(2.46,-5.50),(6.40,-6.06),(8.95,-4.29),(9.22,-1.09),(8.59,1.55),(6.22,2.42),(5.69,4.89),(2.96,6.69),(-1.42,7.21),(-6.65,3.38),(-7.21,-.61)]
    saddle=[(-4.56,-2.89),(-2.65,-5.27),(-.82,-5.40),(2.09,-3.51),(5.37,-4.74),(8.34,-3.53),(8.79,-1.30),(7.26,.86),(4.62,1.60),(4.11,3.44),(1.78,5.43),(-2.65,5.59),(-5.12,3.27),(-5.77,.47)]
    a=m.loop([(x,y,-3+.17*(1+sin(2*x-.3*y))) for x,y in skirt])
    b=m.loop([(x*.96+.25*cos(i*3),y*.95+.41*sin(i*4),1.6+sin(i*1.6)*1.13-.13*x) for i,(x,y) in enumerate(skirt)])
    c=m.loop([(x,y,z) for (x,y),z in zip(saddle,[6,7.2,6.8,5.6,6,6.2,5.5,4.8,4.3,4.7,5.8,6.5,5.8,5.4])])
    m.band('foot',a,b,0,.46,flip=[1,6,9,11]);m.band('foot',b,c,.46,1,flip=[1,2,4,8,11])
    mid=m.vert([3.12,-.98,6.54])
    # 11 and 7 sides. break up the repetition around the two rims
    main=c[:4]+[mid]+c[8:]
    spur=c[3:9]+[mid]
    def stack(name,loop,specs,ang,radius):
        a=loop;v=0
        for k,(cx,cy,z,r,sway,rot,h) in enumerate(specs):
            b=[]
            for i,az in enumerate(ang):
                t=radians(az+rot+sin(i*2+k*.7)*3)
                depth=radius[i]*(1+.045*sin(4*i+1.4*k))
                sz=sway*(.65*cos(t+.83*k)+.37*sin(t*3.25-.8*k))
                b.append(m.vert((cx+r*depth*cos(t),cy+r*depth*sin(t),z+sz)))
            m.band(name,a,b,v,h,flip=[j for j in range(len(b)) if (j-k)%4>0])
            a=b;v=h
        m.cap(name+'cap',a,2)
    stack('sun',main,[
        (-1.285,.53,10.5,4.65,2.29,6,.22),
        (-1.56,.62,13.3,3.61,1.57,11,.37),
        (-.46,.91,19.0,3.07,1.06,18,.62),
        (.10,.32,22.82,3.87,1.51,20,.79),
        (-.07,.18,24.64,6.02,1.37,23,.90),
        (-.19,.08,26.2,4.73,.88,24,1)
    ],[213,244,266,300,338,377,398,427,474,508,538],[1,.96,1.02,.95,.96,1.05,1,.96,1.06,1,.91])
    stack('east',spur,[
        (5.66,-1.64,9.52,2.80,1.06,8,.33),
        (5.79,-1.73,11.89,1.98,.76,14,.58),
        (5.85,-1.77,14.18,2.17,.58,12,.74),
        (5.86,-1.58,15.76,3.06,.53,8,.89),
        (5.86,-1.58,16.83,2.36,.42,12,1)
    ],[215,263,315,360,410,460,515],[1,.94,1.02,1.03,.95,1.01,.89])
    return m

def connect(m,chart,lo,hi):
    """Bridge rings of different densities. Charts are assigned after sculpting."""
    a,b=len(lo),len(hi);i=j=0
    while i<a or j<b:
        if (i+1)/a<(j+1)/b or (i+1)/a==(j+1)/b and i%2:
            f=lo[i%a],lo[(i+1)%a],hi[j%b];i+=1
        else:
            f=lo[i%a],hi[(j+1)%b],hi[j%b];j+=1
        m.face(chart,f,np.zeros((3,2)))

def bloom(m,p,n,r,a=0):
    n=unit(n)
    u=unit(np.cross(n,vec(0,1,.011)));v=np.cross(n,u)
    def ray(t):return u*cos(t)+v*sin(t)
    z=m.vert(p)
    # A deep calyx, five lifted outer petals and an inset face. The visible
    # petals turn away from the foliage into which the calyx is set.
    count=5
    top=m.vert(p+r*.43*n)
    rim=m.loop([p+r*((.96+.071*cos(i*3.1))*ray(a+i*tau/count)+(.717+.096*sin(i*3.74+.52))*n) for i in range(count)])
    def xy(i):return (.5+.5*cos(tau*i/count),.5+.5*sin(tau*i/count))
    for i,j in zip(range(count),list(range(1,count))+[0]):
        m.face('bloom',[top,rim[i],rim[j]],[(.5,.5),xy(i),xy(j)])
        m.face('sepals',[z,rim[j],rim[i]],[(.5,.5),xy(j),xy(i)])

def shrub(flowers):
    m=Model()
    # outer tips, scalloped second tier, windblown crown
    edge=[(-1.115,.01),(-.93,-.37),(-.61,-.39),(-.48,-.81),(-.17,-.92),(.27,-.68),(.53,-.91),(.92,-.75),(1.17,-.44),(1.09,-.02),(.81,.28),(.59,.69),(.18,.93),(-.18,.86),(-.45,.94),(-.90,.72),(-1.08,.40)]
    n=len(edge)
    floor=m.loop([(x*.79,y*.80,-.10) for x,y in edge])
    tip=m.loop([(x,y,z) for (x,y),z in zip(edge,[.14,.36,.17,.36,.19,.19,.35,.22,.135,.32,.17,.39,.14,.24,.15,.34,.09])])
    shoulder=m.loop([(x*f+.025*sin(i*12.1),y*f+.047*cos(i*2),z) for i,((x,y),f,z) in enumerate(zip(edge,[.96,.79,.76,.97,.80,.76,.93,.78,.93,.88,.72,.84,.94,.82,.90,.96,.85],[.412,.55,.34,.56,.64,.36,.56,.64,.441,.50,.39,.66,.53,.52,.6,.5,.57]))])
    crown=m.loop([(-.793,.14,.693),(-.4,-.065,.51),(-.36,-.48,.78),(.085,-.448,.758),(.33,-.384,.501),(.765,-.29,.663),(.47,.04,.505),(.30,.33,.73),(.00,.573,.669),(-.294,.435,.561),(-.666,.426,.687)])
    top=m.loop([(-.422,.07,.756),(-.24,-.243,.85),(.19,-.16,.781),(.24,.16,.831),(-.19,.31,.82)])
    peak=m.vert((-.099,.04,.943))
    for i,(a,b) in enumerate([(floor,tip),(tip,shoulder)]):
        m.band('leaf',a,b,0,1,flip=[k for k in range(n) if k%2==i])
    connect(m,'leaf',shoulder,crown);connect(m,'leaf',crown,top)
    m.point('leaf',top,peak,0,1)
    def polar(p):
        uv=p[:,:2].copy()
        for i,(l,r) in enumerate([(floor,1),(tip,.797),(shoulder,.562),(crown,.395),(top,.176)]):
            uv[l]=[r*pol(pi+j*tau/len(l))[:2] for j in range(len(l))]
        uv[-1]=0
        return uv
    m.planar('leaf',polar)
    if flowers:
        for k,(x,y,r) in enumerate([(-.75,-.25,.16),(-.046,-.60,.159),(.762,-.44,.157),(.46,.364,.164),(.071,.64,.17),(-.65,.47,.168),(-.26,-.135,.173)]):
            p=vec(x,y,-1);nn=None
            for ids,chart in zip(m.t,m.ch):
                if chart!='leaf':continue
                a,b,c=[m.p[i] for i in ids];n=normal(a,b,c)
                if n[2]<.1:continue
                u,v=np.linalg.solve(np.stack([(b-a)[:2],(c-a)[:2]],axis=-1),[x-a[0],y-a[1]])
                if min(u,v,1-u-v)<0:continue
                q=a+u*(b-a)+v*(c-a)
                if q[2]>p[2]:p=q;nn=n
            if nn is None:raise ValueError((x,y))
            bloom(m,p,unit(nn+.27*vec(x,y,1)),r,k*1.415)
    return m
def tea():
    m=Model()
    # clipped cushion, irregular tips along the cut
    edge=[(-2.09,-.49),(-1.66,-.78),(-.85,-.77),(.09,-.80),(.78,-.72),(1.82,-.79),(2.09,-.39),(2.10,.44),(1.67,.74),(.78,.79),(-.07,.74),(-1.10,.80),(-1.77,.66),(-2.10,.41)]
    base=m.loop([(x*.965,y*.91,-.8) for x,y in edge])
    side=m.loop([(x,y,z) for (x,y),z in zip(edge,[.11,.37,.19,.34,.20,.33,.05,.29,.15,.35,.27,.15,.31,.29])])
    high=m.loop([(x*.927,y*.72,z) for (x,y),z in zip(edge,[.54,.69,.65,.74,.60,.72,.56,.56,.64,.73,.59,.71,.65,.47])])
    m.band('hedge',base,side,0,.61,flip=[0,3,5,7,9,12])
    m.band('hedge',side,high,.61,1,flip=[1,2,6,7,10,11])
    ridge=m.loop([(-1.58,.025,.78),(-.83,.04,.74),(.035,.06,.82),(.88,-.04,.77),(1.52,.01,.78)])
    def face(i,j,k):m.face('roof',[i,j,k],[(0,0)]*3)
    for i in range(4):
        face(high[i+1],high[i+2],ridge[i]);face(ridge[i],high[i+2],ridge[i+1])
        face(high[12-i],ridge[i],ridge[i+1]);face(high[12-i],ridge[i+1],high[11-i])
    for start,mid in [(12,ridge[0]),(5,ridge[-1])]:
        for i in range(start,start+3):face(high[i%14],high[(i+1)%14],mid)
    # One continuous rolling panel: front cheek, top and far cheek.
    # Only seams are at the natural corner on the two ends of the hedge.
    for key,idx in [('cushion',[[1,2,3,4,5],[12,11,10,9,8]]),('end1',[[5,6,7,8]]),('end2',[[12,13,0,1]])]:
        mapping={}
        for j,stack in enumerate(idx):
            for layer,values in enumerate((base,side,high)):
                for x,i in enumerate(stack):
                    q=values[i]
                    if key=='cushion':
                        height=[0,.231,.357][layer]
                        height=height+(.127*(m.p[q][2]-.23) if layer==1 else 0)
                        mapping[q]=(x/4,height if j==0 else 1-height)
                    else:
                        mapping[q]=([0,.302,.698,1][x],[0,.516,.782][layer])
        if key=='cushion':
            for i,q in enumerate(ridge):mapping[q]=(i/4,.5)
        else:
            mapping[ridge[-1 if key=='end1' else 0]]=(.5,1)
        for t,tri in enumerate(m.t):
            if all(i in mapping for i in tri):
                m.ch[t]=key;m.uv[t]=np.array([mapping[k] for k in tri])
    return m

def cactus():
    m=Model()
    stages=[
        (-.077,.01,-.30,.250,0),(-.043,-.014,1.115,.294,.36),(-.023,.0,1.578,.315,.50),(.026,.003,2.053,.33,.63),(.072,-.02,2.901,.295,.87),(.034,-.029,3.124,.199,.95)
    ]
    rings=[m.tube((x,y,z),r,8,0,1,(.024,-.045)) for x,y,z,r,t in stages]
    for i in range(5):
        m.band('stem',rings[i],rings[i+1],stages[i][-1],stages[i+1][-1],omit={1:(7,0),2:(3,4)}.get(i,()))
    m.point('stem',rings[5],m.vert((.003,-.03,3.20)),.95,1.)
    for side,i,j,label in [(1,1,7,'right'),(-1,2,3,'left')]:
        lo=rings[i];hi=rings[i+1];indices=[j,(j+1)%8,(j+2)%8]
        l=[lo[k] for k in indices]+[hi[k] for k in indices[::-1]]
        if side==1:specs=[(.665,-.03,1.504,.223,35,.32),(.91,-.072,1.896,.215,72,.655),(.953,-.08,2.489,.136,96,1.)]
        else:specs=[(.626,.017,1.934,.205,35,.356),(.811,.04,2.243,.187,75,.65),(.80,.065,2.595,.110,99,1.)]
        u=0
        for x,y,z,r,tilt,v in specs:
            t=radians(tilt);a=vec(0,side,0);b=vec(-side*sin(t),0,cos(t))
            h=m.loop([vec(side*x,y,z)+r*(cos(w)*a+sin(w)*b) for w in np.arange(6)*pi/3+radians(210)])
            m.band(label,l,h,u,v,flip=[0,1,5])
            l=h;u=v
        m.cap(label+'cap',l)
        if side==1:bloom(m,np.mean([m.p[ii] for ii in l],axis=0)+vec(0,-.032,0),vec(-.137,-.202,1),.214,.21)
    return m
def snag():
    m=Model()
    rings=[]
    for x,y,z,r,a in [(-.07,.02,-.21,.296,4),(.136,.07,.994,.147,26),(-.007,.04,1.355,.174,16),(-.072,-.044,1.74,.163,18),(-.185,.06,2.069,.128,7),(-.106,-.047,2.318,.08,25)]:
        rings.append(m.tube((x,y,z),r,5,radians(a),1,(.29,-.08) if z>2.3 else (0,0)))
    for k in (1,3): # spreading root feet
        m.p[rings[0][k]][:2]*=1.23
    uv=[0,.44,.58,.75,.88,1]
    # Stagger the takeoffs at the front, rear right and rear left.
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        m.band('bark',a,b,uv[i],uv[i+1],omit=[{1:3,2:0,3:2}.get(i)],flip=[i%5,(i+3)%5])
    m.p[rings[-1][2]][2]+=.106
    m.cap('cut',rings[-1],1)
    for k,(i,j,path) in enumerate([
        (2,3,[(.112,-.623,1.584,.107),(.282,-.79,1.943,.058),(.245,-.92,2.163,.0)]),
        (3,0,[(.281,.306,1.697,.108),(.538,.386,1.995,.116),(.512,.50,2.29,.06),(.704,.594,2.573,.0)]),
        (4,2,[(-.566,.20,2.147,.116),(-.756,.231,2.37,.085),(-.696,.287,2.644,.051),(-.867,.324,2.916,0)])
    ]):
        name='twig'+str(k)
        a,b=rings[i-1],rings[i];j2=(j+1)%5
        l=[a[j],a[j2],b[j2],b[j]]
        center=np.mean([m.p[ii] for ii in l],0)
        q=unit(m.p[l[1]]-m.p[l[0]])
        # narrow to triangular cross sections, hand roll the limbs
        for j,(x,y,z,r) in enumerate(path):
            p=vec(x,y,z)
            if r==0:
                m.point(name,l,m.vert(p),(.58 if k==0 else .796),1)
                break
            axis=unit(unit(p-center)+unit(vec(*path[j+1][:3])-p))
            u=unit(np.cross(axis,q));q=unit(np.cross(u,axis))
            h=m.loop([p+r*(q*cos(t)+u*sin(t)) for t in np.arange(3)*tau/3+radians(219+12*j)])
            if j==0:
                # four to three
                for tri in [(0,1,5),(0,5,4),(1,2,5),(2,6,5),(2,3,6),(3,7,6),(3,0,7)]:
                    ids=l+h+h[:1]
                    w=[(0,0),(.25,0),(.5,0),(.75,0),(0,.36),(1/3,.36),(2/3,.36),(1,.36)]
                    if tri[0]==3:w[0]=(1,0)
                    m.face(name,[ids[z] for z in tri],[w[z] for z in tri])
            else:m.band(name,l,h,[0,.36,.58][j],[0,.58,.796][j])
            l=h;center=p
    return m

def fern():
    m=Model()
    # One continuous six-leaved rosette. Edges folded over a pronounced midrib.
    start=radians(-79)
    roots=m.tube((0,0,.0747),.178,6,start-pi/6)
    heart=m.vert((0,0,.24))
    for i,(rot,rise,reach,w,sweep) in enumerate([(-9,.618,1.02,.229,-.014),(9,.836,.894,.267,.086),(-8,.586,.992,.201,.151),(-2,.918,.713,.241,.128),(-4,.821,.93,.253,-.113),(4,.587,1.081,.216,.021)]):
        d=pol(start+i*pi/3+radians(rot*.51));s=np.cross(vec(0,0,1),d);z=vec(0,0,1)
        R=[roots[i],roots[(i+1)%6],heart]
        def tier(x,y,h,width,a,twist,th):
            c=d*x+s*y+z*h
            t=cos(a)*z-sin(a)*d
            return m.loop([c-t*th*.85,c+s*width+z*(.042+twist),c+t*th*.47,c-s*width+z*(.042-twist)])
        A=tier(.334,sweep*.06,.36,w*.535,.89,.012,.082)
        B=tier(.596*reach,sweep*.32,rise*.846,w*1.06,.65,.068*(-1)**i,.084)
        T=m.vert(d*reach+s*sweep+z*rise)
        for surf,idx in [('spear',[2,3,1]),('back',[0,1,3])]:
            mid,left,right=idx
            a,b,c=A[mid],A[left],A[right];aa,bb,cc=B[mid],B[left],B[right]

            m.face(surf,[a,b,aa],[(.5,.32),(0,.32),(.5,.67)])
            m.face(surf,[b,bb,aa],[(0,.32),(0,.67),(.5,.67)])
            m.face(surf,[c,a,aa],[(1,.32),(.5,.32),(.5,.67)])
            m.face(surf,[cc,c,aa],[(1,.67),(1,.32),(.5,.67)])
            m.face(surf,[aa,bb,T],[(.5,.67),(0,.67),(.5,1)])
            m.face(surf,[cc,aa,T],[(1,.67),(.5,.67),(.5,1)])
        # heel of the leaf, two root vertices and one central, fans out to four
        for ids,uv in [
            ([R[0],R[1],A[0]],[(1,0),(0,0),(.5,.32)]),
            ([R[1],A[1],A[0]],[(0,0),(0,.32),(.5,.32)]),
            ([A[3],R[0],A[0]],[(1,.32),(1,0),(.5,.32)]),
            ([R[1],R[2],A[1]],[(1,0),(.5,0),(1,.32)]),
            ([R[2],A[2],A[1]],[(.5,0),(.5,.32),(1,.32)]),
            ([R[2],R[0],A[3]],[(.5,0),(0,0),(0,.32)]),
            ([R[2],A[3],A[2]],[(.5,0),(0,.32),(.5,.32)])]:
            m.face('back' if A[0] in ids else 'spear',ids,uv)
    return m
def build(name):
    if name.startswith('bush'):return shrub(name=='bush2')
    if name.startswith('pillar'):return tower()
    if name in ('boulder','boulder2','rock','crag'):
        m=stone(name.rstrip('2'))
        # Stretch the buried portion around the planting plane so the low
        # variant still shows the full saddle between the two outcrops.
        if name=='boulder2':
            for p in m.p:
                p[2]+=.422*max(0.,1.-abs(p[2])/(.93 if p[2]<0 else 2.2))
        return m
    return {'dry':snag,'cactus':cactus,'fern':fern,'tea':tea}[name]()

def family(name):return name.rstrip('2')
