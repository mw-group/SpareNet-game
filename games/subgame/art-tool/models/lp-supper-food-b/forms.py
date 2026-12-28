import numpy as np
from math import *
A=np.array
def ns(n):return np.arange(n)*2*pi/n
def ellipse(x,y,z,a):return np.c_[np.cos(a)*x,np.sin(a)*y,z+0*a]
def power(x,b):return abs(x)**b*np.sign(x)
def rz(angle):
    a=radians(angle)
    return A([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
def ry(a):return A([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
def rx(a):return A([[1,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]])
def polar(S,rows,z0,z1,i,lo,hi,**kw):
    S.ring([(0,0,z0),(0,0,z1)],rows,lo,hi,mid=i,**kw)
def potato(S):
    a=ns(18);rows=[]
    for i in range(11):
        b=(i-5)*pi/12; t=a+.075*sin(2*b+.5)
        x,y,h=np.cos(t)*cos(b),np.sin(t)*cos(b),sin(b)
        bulge=1+.04*np.sin(5*x+3*y+h)+.035*np.sin(5*y-2*h+2*x)+.014*np.cos(7*x-6*h)*np.sin(4*y+2)
        r=bulge-.115*x-.108*np.exp(-((x-.27)*3.3)**2)
        v=.134*power(h,.88)*(.5+.5*r)
        rows.append(np.c_[.224*x*bulge,.161*y*r-.017*x*x+.013*x,v+.003*x+.115])
    polar(S,rows,-.012,.236,5,198,270)
    S.part('spud')
def tomato(S):
    n=17;a=ns(n);rows=[]
    for k,(r,z) in enumerate([(.057,.008),(.114,.022),(.158,.054),(.185,.102),(.195,.16),(.189,.211),(.164,.254),(.119,.282),(.073,.289),(.035,.271)]):
        t=a+.052*sin(k*.46)
        folds=np.cos(6*t+.24*np.sin(t*3)+.46)
        amp=[.042,.051,.041,.027,.02,.023,.056,.091,.11,.058][k]
        b=1+.012*np.cos(3*t+.2)+amp*folds+.013*np.sin(t*2+.2*k)
        rows.append(ellipse(r*b,r*b,z+.0019*np.cos(t*3)+folds*(.0055 if k>=7 else -.004 if k<=1 else .002),t))
    polar(S,rows,.013,.266,4,178,263)
    S.part('tom')
    # A single six-way calyx. Each leaf grows from a side of the stem hub.
    a=ns(6)+.13
    rows=[ellipse(.024,.024,.276,a),ellipse(.023,.023,.302,a),ellipse(.017,.017,.318,a)+[.002,0,0],ellipse(.014,.014,.356,a)+[.025,.012,0]]
    rr=[S.loop(row,k) for k,row in enumerate(rows)]
    S.chart(34,34).disc([rr[0]],S.vtx((0,0,.274),-1),False)
    S.chart(62,36).strip(rr[1:])
    S.chart(30,30).disc([rr[-1]],S.vtx((.026,.012,.359),4),True)
    for i,t in enumerate(a+pi/6):
        j=(i+1)%6;row=[rr[0][i],rr[0][j],rr[1][j],rr[1][i]]
        rings=[row]
        length=[1,.87,1.09,.98,1.08,.93][i]
        for k,(r,w,h,z,shift) in enumerate([(.053,.024,.011,.315,0),(.091,.021,.009,.329,.011),(.12,.012,.008,.312,.029)]):
            f=(.007*sin(2.51*i)+.003)*k
            local=A([[r*length+x,y+shift,z+zz+f+.15*y] for x,y,zz in [(0,-w,-h),(0,w,-h),(.005,w,h),(.005,-w,h)]])
            rings.append(S.loop(local@rz(degrees(t)),k+4))
        tip=S.vtx(A([.144*length,.041,.287+1.58*f])@rz(degrees(t)),7)
        S.chart(58,63).strip(rings)
        S.chart(22,22).disc([rings[-1]],tip,True)
    S.part('calyx')
def slice_food(S,veg):
    leek=veg=='leek';n=10 if leek else 15
    a=ns(n)
    if leek:
        configs=[(-.136,.032,0,.0,.03,1),(-.097,-.096,0,.03,-.01,.91),(-.025,.117,0,-.03,.04,.97),(.018,-.056,0,.02,-.03,.91),(.112,.071,0,-.04,-.01,1.04),(.143,-.079,0,.045,.03,.94),(-.051,.022,0,-.25,.33,1.03)]
    else:
        configs=[((i-1.5)*.105,[-.018,.023,-.023,.018][i],0,[.073,.195,.27,.35][i],[.013,-.08,.061,.012][i],[.97,1.02,1.01,.98][i]) for i in range(4)]
    for i,(x,y,z,ax,ay,size) in enumerate(configs):
        r=(.061 if leek else .107 if veg=='tomato' else .099)*size
        b=(.026 if leek else .019)*(.98+.05*cos(4*i))
        w=.0085 if leek else .008
        ang=a+i*.62
        if veg=='potato':d=1+.035*np.cos(3*ang+.66*i)+.018*np.cos(5*ang+1)
        elif leek:d=1+.04*np.cos(2*ang+i)+.016*np.cos(3*ang+1)
        else:d=1+.028*np.cos(6*ang+i*.45)+.024*np.sin(3*ang+1)
        rot=ry(ax)@rx(ay)
        rows=A([ellipse((r+u)*d,(r+u)*d,h+.0013*np.sin(3*ang+i),ang) for u,h in [(-w,-b),(0,-b+.009),(0,b-.009),(-w,b)]])
        poles=A([[0,0,-b],[0,0,b]])
        S.ring(poles@rot+[x,y,z],rows@rot+[x,y,z],49 if leek else 68,95 if leek else 150 if veg=='tomato' else 121,mid=1,rads=([1,.81],[1,.88,.75]),local=rows/r,localp=poles/r)
        S.part(veg+'cut',i)
def boiled(S):
    a=ns(12)+pi/12
    for i,(x,y,z,angle) in enumerate([(-.09,-.062,.06,-14),(.094,-.068,.06,26),(.01,.113,.06,43),(-.015,.015,.181,58)]):
        # hand-pared rounded potato chunks
        d=1+.107*np.cos(a*3+i*2.1)+.049*np.sin(5*a+i)
        rows=[]
        for k,(r,h) in enumerate([(.68,-.058),(1,-.029),(.97,.032),(.72,.058)]):
            widen=1+.14*np.cos(a+2*i)*h/.058
            px=(.084+.003*sin(i*3))*power(np.cos(a),.56)*d*widen*r
            py=.079*power(np.sin(a),.6)*d*r
            rows.append(np.c_[px-.11*h,py+.06*h,h+.006*np.cos(4*a+i)+.007*np.cos(a+i)])
        rows=A(rows)
        poles=A([[0,0,-.058],[0,0,.058]])
        rot=rz(angle)@ry([-.04,.08,.11,-.268][i])@rx([-.04,.06,.14,.23][i])
        S.ring(poles@rot+[x,y,z],rows@rot+[x,y,z],77,122,mid=1,rads=([1,.66],[1,.74,.51]),local=rows,localp=poles)
        S.part('soft',i)
def fries(S):
    # Three separate courses, with small bends, faceted peel corners and blunt ends.
    cfg=[(.048,-.055,34,0,.308),(-.019,-.015,28,0,.327),(-.036,.072,15,0,.277),
         (-.084,-.01,-61,1,.279),(.028,-.012,-46,1,.297),(.117,.04,-51,1,.239),
         (-.012,-.026,55,2,.313)]
    # Cut octagons, two end bevels each and turned corners. Seven batons.
    for i,(x,y,ang,level,L) in enumerate(cfg):
        w=.0245+.001*sin(5*i)
        t=.021;v=.0097
        cross=A([(w,t-v),(w-v,t),(-w+v,t),(-w,t-v),(-w,-t+v),(-w+v,-t),(w-v,-t),(w,-t+v)])
        rows=[]
        for k,(xx,r) in enumerate([(-L/2,.82),(-L/2+.013,1),(L/2-.013,.98),(L/2,.81)]):
            c=cross*r
            rows.append(np.c_[xx+.003*np.sin(ns(8)*2+i),c[:,0]*(1+.04*cos(k*3+i)),c[:,1]]@rx(.043*sin(k+i)))
        p=A([[-L/2,0,0],[L/2,0,0]]);rows=A(rows)
        offset=[x,y,level*.0445]
        rot=ry([.0,.0,.0,.031,.025,-.026,-.074][i])@rz(ang)
        S.ring(p@rot+offset,rows@rot+offset,27,27,strip=(73,156),ys=[0,.052,.948,1],local=rows,localp=p)
        S.part('fry',i)
def sack(S):
    a=ns(14)-pi/2;rows=[]
    # Puckered cotton, broad rolled cuff, rice crown.
    for k,(r,z,b,amp) in enumerate([(.122,-.026,.8,.018),(.173,-.008,.85,.029),(.19,.036,.93,.075),(.184,.093,.95,.103),(.146,.157,.83,.117),(.144,.177,.72,.055),(.162,.182,.65,.031),(.168,.21,.62,.035),(.16,.236,.68,.028),(.138,.245,.72,.026),(.124,.226,.84,.025),(.109,.252,.93,.036),(.072,.266,.96,.036),(.034,.273,1,.08)]):
        t=a+.03*cos(k*.6)
        d=1+amp*(np.cos(a*6+.85+.19*k)-.45*np.sin(3*a+.3*k))
        x=r*power(np.cos(t),b)*d
        y=r*power(np.sin(t),b)*d
        h=z+.012*np.sin(2*a+.1*k)*min(1,k/4,(14-k)/3)+.006*np.sin(5*a+.25*k)
        rows.append(np.c_[x,y,h])
    S.ring([(0,0,-.03),(0,0,.278)],rows,99,184,mid=(1,10),strip=(503,150),ys=[0,.15,.33,.54,.6,.66,.755,.86,.93,1])
    S.part('sack')
def steamed(S):
    a=ns(17)
    rows=[]
    for k,(r,h) in enumerate([(.105,-.054),(.158,-.034),(.183,-.002),(.184,.034),(.167,.068),(.14,.095),(.11,.117),(.08,.131),(.058,.135),(.039,.132),(.044,.148),(.042,.167),(.034,.181)]):
        t=a+.13*(k%2)
        d=1+(.026*np.sin(4*t+1)+.044*np.cos(8*t+1.81*k)+.024*np.sin(7*t-1.3*k))
        rows.append(ellipse(r*d,r*d,h+(.004 if k<9 else .0018)*np.cos(6*t+k)+.0021*np.cos(4*t+.3*k),t)+[.014*k/13,.006*k/13,0])
    polar(S,rows,-.06,.177,2,122,276,rads=([1,.77,.48],[1,.89,.773,.66,.55,.44,.337,.276,.227,.17,.1]))
    S.part('rice')
def pasta(S):
    # continuous fluted sheaf with an integral raised paper band
    a=ns(20)
    rows=[]
    for k,(x,r) in enumerate([(-.284,.93),(-.264,1),(-.074,.914),(-.061,1.042),(-.049,1.07),(.051,1.07),(.065,1.04),(.078,.913),(.266,1),(.283,.94)]):
        bend=np.cos(a*10)*(.048 if k in [0,1,8,9] else .008)
        u=power(np.cos(a),.84)*.138*(r+bend)
        v=power(np.sin(a),.91)*.073*(r+bend)
        xx=x+(.006*np.sin(a*4+.2*k)+.004*np.sin(7*a))*(abs(x)/.284)**1.3
        rows.append(np.c_[xx,u,v+.004*sin(k)])
    S.ring([(-.29,0,0),(.292,0,0)],rows,137,137,strip=(318,310),ys=[0,.044,.35,.369,.387,.612,.632,.651,.956,1])
    S.part('pasta')
def nest(S):
    # One cyclic strand turning five times round the pot, three times through the ring.
    def center(t):
        b=t*.6+.23
        r=.113+.054*cos(b)+.006*cos(3*t-.7)
        return A([cos(t)*r,sin(t)*r,.079+.055*sin(b)+.008*sin(2*t+.77)])
    rings=[];n=90
    for i,t in enumerate(ns(n)*5):
        c=center(t);d=center(t+.0001)-c;d/=np.linalg.norm(d)
        u=np.cross(d,[0,0,1]);u/=np.linalg.norm(u);v=np.cross(d,u)
        a=ns(5)+.13+.29*sin(1.2*t)
        r=.027+.002*cos(t*.6+.23)
        row=c+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)
        rings.append(S.loop(row,i))
    # Three strips hold the entire curve at consistent texel density.
    for j in range(3):
        S.chart(87,465).strip([rings[k%n] for k in range(j*30,j*30+31)])
    S.part('nest')
def leeks(S):
    # A pair of individually forked leeks. The cut across each collar is the common leaf hinge.
    a=ns(10);joint=[]
    for m,sg in enumerate((-1,1)):
        rings=[]
        for k,(x,w,h,y,z) in enumerate([(-.331,.033,.044,.068,.0),(-.314,.055,.066,.067,.001),(-.262,.061,.078,.065,0),(-.162,.055,.067,.062,-.002),(-.054,.049,.065,.057,0),(.021,.047,.067,.051,.006),(.092,.048,.066,.053,.013)]):
            p=np.c_[x+.005*np.cos(a+sg)+.016*m*max(0,1-k/3),w*np.cos(a)+sg*y,h*np.sin(a)+z]
            rings.append(S.loop(p,k))
        S.chart(69,69).disc(rings[1::-1],S.vtx((-.335+.016*m,sg*.068,0),-1),False,[1,.58])
        S.chart(166,88).strip(rings[1:4],ys=[0,.36,1])
        S.chart(145,77).strip(rings[4:],ys=[0,.51,1])
        joint.append(rings[3:5])
        for upper in (0,1):
            sign=1-2*upper;row=rings[-1]
            branch=[(row+row)[upper*5:upper*5+6]]
            for k,(x,w,z,th) in enumerate([(.15,.044,.039,.026),(.253,.053,.059,.025),(.35,.059,.079,.022)]):
                if upper==1 and m==1:z*=.81
                if not upper and m==0:z*=.8
                u=np.arange(6)
                yc=sg*(.05+.008*k+.004*k*int(upper))
                p=np.c_[x+.011*np.sin(u*1.21+.4*k)+k*.015*sg*sign,w*sign*A([1,.81,.23,-.28,-.83,-1])+yc,sign*(z+th*A([-.85,.66,.98,.92,.44,-1]))]
                p[:,2]+=.013*np.cos(u*.7+sg*2)*(k+1)*.5
                branch.append([S.vtx(v,7+k,cos(t),sin(t)) for t,v in zip(np.linspace(0,pi,6)+upper*pi,p)])
            S.chart(121,119).strip(branch,ys=[0,.24,.64,1])
            S.chart(40,40).disc([branch[-1]],S.vtx((.36+.03*sg*sign,yc,sign*z),10),True)
        S.part('leek',m)
    collars=[]
    for i in range(2):
        f,b=[j[i] for j in joint]
        r=b[:5]+f[1:]+b[6:]
        collars.append(r)
        panel=S.chart(28,49)
        g=[b[4],b[5],b[6],f[9],f[0],f[1]]
        uv=A([(0,1),(0,.5),(0,0),(1,0),(1,.5),(1,1)])
        if i:g=g[::-1]
        for q in [[0,1,4,5],[1,2,3,4]]:panel.face(A(g)[q],uv[q])
    rows=[collars[0]]
    a=ns(18)
    for x,r in [(-.145,1.035),(-.122,1.085),(-.073,1)]:
        y=power(np.cos(a),.79)*.12
        z=power(np.sin(a),.78)*.086
        rows.append(S.loop(np.c_[x+.004*np.sin(a),y*r,z*r],len(rows)))
    rows.append(collars[1])
    S.chart(282,69).strip(rows,ys=[0,.16,.37,.8,1])
    S.part('tie')
def construct(S):
    key=S.key
    if key.endswith('-cut'):return slice_food(S,key.split('-')[0])
    {'leek-raw':leeks,'potato-raw':potato,'potato-boiled':boiled,'potato-fried':fries,'tomato-raw':tomato,'rice-raw':sack,'rice-boiled':steamed,'noodle-raw':pasta,'noodle-boiled':nest}[key](S)

def clearance(a,b):
    """Vertical separation of an upper and lower mesh over the complete XY overlap.
    The extrema are projected vertices or intersections of projected edges."""
    def corners(x,y):
        p=x.reshape(-1,3)
        t=y[:,0]
        r,s=(y[:,1:]-t[:,None]).transpose(1,0,2)
        q=p[:,None]-t
        def det(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
        with np.errstate(divide='ignore',invalid='ignore'):
            u=det(q,s)/det(r,s);v=det(r,q)/det(r,s)
            ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<1.000001)
            return (q[:,:,2]-u*r[:,2]-v*s[:,2])[ok]
    def lines(f):
        return f.reshape(-1,3),(np.roll(f,-1,axis=1)-f).reshape(-1,3)
    p,r=lines(a);q,s=lines(b)
    p=p[:,None];r=r[:,None];d=q-p
    def cr(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        u=cr(d,s)/cr(r,s);v=cr(d,r)/cr(r,s)
        ok=(u>=0)&(u<=1)&(v>=0)&(v<=1)
        vals=(u*r[...,2]-v*s[...,2]-d[...,2])[ok]
    return min(vals.min(initial=100.),corners(a,b).min(initial=100.),-corners(b,a).max(initial=-100.))
def sculpt(S):
    construct(S)
    if S.key not in ['leek-cut','tomato-cut','potato-cut','potato-boiled','potato-fried','tomato-raw']:return
    f=A(S.f);v=A(S.v)
    for i,(l,h,tag,idx) in enumerate(S.parts):
        if tag=='tom':continue
        ids=np.unique(f[l:h]);delta=-v[ids,2].min()
        if i:
            delta=max(delta,.00045-clearance(v[f[l:h]],v[f[:l]]))
        v[ids,2]+=delta
    S.v=v
