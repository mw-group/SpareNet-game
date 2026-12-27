"""Hand lofts, carved sections and their coordinates in the supplied trim sheet.
All coordinates here are in metres in Blender space. UV swatches use pixel
coordinates measured down from the top of the original 1024 square."""
from math import sin,cos,pi,sqrt
import numpy as np
from itertools import pairwise
W=(10,433,65,1009)
G=(85,435,143,1008)
D=(163,437,217,1009)
O=(235,431,293,1005)
T=(315,437,403,999)
B=(774,892,1010,955)
L=(534,825,753,1014)
I=(771,797,1010,862)
A=(771,978,1008,1015)
K=(327,92,431,377)
R=(419,434,463,1006)
Q=(788,404,1010,430)
E=(804,457,874,482)
N=(545,511,624,572)
F=(56,57,174,382)
H=(538,715,750,753)
def proj(box,p):
    x,y,s,t=box;a,b=p
    return x+a*(s-x),y+b*(t-y)
def rect(box):
    return [proj(box,p) for p in [(0,1),(1,1),(1,0),(0,0)]]
def fit(f,box,up=None):
    v=np.array(f,float)
    n=np.abs(np.cross(v[1]-v[0],v[2]-v[0]))
    d=[i for i in range(3) if i!=n.argmax()]
    size=np.ptp(v,axis=0)
    if up is None or up not in d: up=max(d,key=lambda a:size[a]) if abs(box[3]-box[1])>abs(box[2]-box[0]) else min(d,key=lambda a:size[a])
    if d[0]==up:d.reverse()
    u=(v[:,d]-v[:,d].min(0))/np.maximum(1.e-8,size[d])
    return [proj(box,(x,1-y)) for x,y in u]
def ring(x,y,z,rx,ry,n=8,off=0):
    return [(x+rx*cos(off+2*pi*i/n),y+ry*sin(off+2*pi*i/n),z) for i in range(n)]
def xy(x,y,z,a,b):
    return [(x+i*a*.5,y+j*b*.5,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def across(points,axis,v):
    return [tuple(p[:axis])+(v,)+tuple(p[axis:]) for p in points]
def edge(r,i):return [r[i],r[(i+1)%len(r)]]
class Model:
    def __init__(self):self.faces=[]
    def face(self,f,paint=W,up=None):
        f=[tuple(round(float(x),7) for x in p) for p in f]
        uv=fit(f,paint,up) if isinstance(paint,tuple) else paint
        assert len(uv)==len(f) and len(set(f))==len(f),(f,uv)
        self.faces.append((f,uv))
    def bridge(self,a,b,sw=W,skip=()):
        assert len(a)==len(b)
        for i in range(len(a)):
            if i in skip:continue
            uv=sw(i) if callable(sw) else sw
            self.face(edge(a,i)+edge(b,i)[::-1],rect(uv) if isinstance(uv,tuple) else uv)
    def loft(self,rings,paint,ends=(D,O)):
        for j,(a,b) in enumerate(pairwise(rings)):
            self.bridge(a,b,lambda i:paint(j,i))
        for a,uv in zip((rings[0],rings[-1]),ends):
            if uv:self.face(a,uv)
    def prism(self,p,axis,low,high,paint=W,ends=(D,O),skip=()):
        a,b=[across(p,axis,h) for h in (low,high)]
        self.bridge(a,b,paint,skip)
        for q,t in zip((a,b),ends):
            if t:self.face(q,t)
        return a,b
    def join(self,a,b,paint):
        # Bridge arbitrary loops with a minimum of diagonals.
        i=j=0;n=len(a);m=len(b)
        while i<n or j<m:
            f=[a[i%n]]
            k=(i+1)*m-(j+1)*n
            if k<=0:i+=1; f.append(a[i%n])
            if k>=0:f.extend([b[(j+1)%m],b[j%m]]);j+=1
            else:f.append(b[j%m])
            self.face(f,paint(i%n) if callable(paint) else paint)
def wood(i):
    return (W,G,D,G)[i%4]
def rope(i):
    return [(417,436,458,1009),(452,436,425,1009),(474,436,514,1009),(517,436,484,1009)][i%4]
def metal(i):
    start=[782,832,903,949,969,911,855,792,776,850,919,970][i%12]
    return (start,893,min(1010,start+69),954)
def darkmetal(i):
    return [(779,924,808,952),(961,905,1007,951),(784,914,814,951),(972,911,1008,954)][i%4]
def garment(far,z=8.8):
    m=Model()
    if far:
        a=[(0,-.05,.055),(2.2,-.032,0),(.644,.05,.04)]
        b=[(.043,-.022,z),(2.086,-.036,z),(1.545,.05,z-.158)]
        for i in range(3):
            f=edge(a,i)+edge(b,i)[::-1]
            m.face(f,[(535+98*x,1015-h/z*190) for x,y,h in f])
        m.face(a,(327,766,390,838));m.face(b,L);return m
    long=z>3
    # Three ridges in the suspended linen. The low row picks up a damp edge.
    rows=[]
    for j,h in enumerate([0,.31,z-.094] if long else [0,z-.094]):
        top=h>z/2
        xs=[0,.414,1.045,1.60,2.2,1.39,.68] if not long else [0,.55,1.39,2.2,1.54,.79]
        ys=[-.014,-.05,.005,-.05,.004,.048,.047] if not long else [0,-.05,.002,.007,.05,.043]
        if top:
            xs=[.06,.51,1.055,1.73,2.13,1.47,.55] if not long else [.065,.60,1.46,2.14,1.615,.64]
            ys=[0,-.049,-.005,-.04,.009,.05,.05] if not long else [0,-.05,-.014,.007,.05,.05]
        elif j:xs=[.018,.57,1.36,2.186,1.53,.79]
        rows.append([(x,y,h-(.205 if long else .128)*sin(pi*(x-xs[0])/(xs[len(xs)//2]-xs[0])) if top else h+([.08,.008,.097,0,.102,.021,.046][i] if j==0 else .04*cos(x*8))) for i,(x,y) in enumerate(zip(xs,ys))])
    n=len(rows[0])
    for j,(a,b) in enumerate(pairwise(rows)):
        for i in range(n):
            f=edge(a,i)+edge(b,i)[::-1]
            if long and j==0:
                uv=[(536 if k<2 else 565,843+x*74) for k,(x,y,h) in enumerate(f)]
            else:
                uv=[(535+x*98,1015-min(1,h/(z-.094))*190) for x,y,h in f]
            m.face(f,uv)
    for a,tex in [(rows[0],(319,826,386,961)),(rows[-1],L)]:
        m.face([a[-1],a[0],a[1]],tex)
        m.face([a[n//2-1],a[n//2],a[n//2+1]],tex)
        m.face(a[1:n//2]+a[n//2+1:],tex)
    # Each timber peg tapers to the pinch on the linen.
    for s in (0,n//2):
        x,y,h=rows[-1][s]
        q=[(x-.039,-.041,z-.014),(x+.044,-.041,z),(x,.048,z-.03)]
        m.face(q,T)
        for i in range(3):m.face(edge(q,i)+[(x,y,h)],(86,504,145,673) if i else (234,543,292,672))
    return m
def clothes(far):
    m=Model()
    if far:
        # The two exposed line sockets have identical triangular sections.
        a=[(-2,-.036,1.47),(-2,.036,1.47),(-2,0,1.53)]
        b=[(2,y,z) for x,y,z in a]
        d=(-1.67,-.05,.251);e=(1.641,-.05,.136);g=(-.15,.033,0)
        m.face([a[0],b[0],b[2],a[2]],R)
        m.face([a[1],b[1],b[2],a[2]],R)
        m.face([a[0],b[0],e,d],L)
        m.face([a[1],b[1],e,g,d],L)
        m.face([a[0],a[1],d],L);m.face([b[0],b[1],e],L)
        m.face([d,e,g],T)
        return m
    m.prism([(-.036,1.47),(.036,1.47),(0,1.53)],0,-2,2,(423,468,459,997),(None,None))
    for j,(x,w,h) in enumerate([(-1.255,1.072,.21),(1.253,1.074,.14)]):
        left=x-w*.49;right=x+w*.49
        f=[(x-w/2,-.014,h),(x+w/2,-.038,h+.056),(right,-.05,1.47),(left,-.05,1.47)]
        if j:f=[f[1],f[0],f[3],f[2]]
        uv=rect(L if j else (688,834,534,999))
        shift=1 if j else -1
        t=(x,.05,h+.33)
        a=(x+shift*w*.425,-.05,1.47)
        b=(x+shift*w*.462,-.05,1.6)
        m.face(f[:3]+[a,f[3]],uv[:3]+[(uv[2][0]*.07+uv[3][0]*.93,uv[3][1]),uv[3]])
        for loop in [edge(f,0)+[t],edge(f,1)+[t],[f[2],a,t],[f[0],t,f[3]],[a,b,t],[f[3],t,b]]:
            uv=[(640+(xx-x)*192,827+min(1,(1.47-zz)/(1.47-h))*177) for xx,yy,zz in loop]
            m.face(loop,[(u,max(825,v)) for u,v in uv])
        m.face([f[3],a,b],G)
    # Sleeve-to-sleeve shirt outline, cut a little unevenly at the hem.
    p=[(-.608,.04),(.607,0),(.503,.93),(.652,.73),(.682,1.08),(.365,1.47),(-.35,1.47),(-.684,1.09),(-.645,.79),(-.504,.938)]
    a=across(p,1,-.05);b=across(p,1,.033)
    b[5]=b[6]=(0,.033,1.47)
    for r in (a,b[:5]+b[6:]):
        m.face(r,[proj((742,847,537,1002),((x+.75)/1.5,1-z/1.48)) for x,y,z in r])
    m.bridge(a,b,lambda i:T if i in (0,2,3,7,8) else L,(5,))
    m.face([a[5],a[6],b[5]],T)

    return m

def frame(m,scale,far=False):
    d,t,s,h,u=(4.4,.6,.8,7,7.7) if scale else (2.8,.6,1.16,5,5.5)
    if far and not scale:
        p=[(-d,0),(-d+t,0),(-d+t,h),(d-t,h),(d-t,0),(d,0),(d,u),(-d,u)]
        # Use independent projected grain on the two legs.
        a,b=m.prism(p,0,-.516,.516,lambda i:[D,G,G,G,D,W,G,W][i],(None,None))
        for r in (a,b):
            m.face([r[0],r[1],r[2],r[-1]],W)
            m.face([r[2],r[3],r[6],r[7]],G,1)
            m.face([r[3],r[4],r[5],r[6]],W)
        return
    if far:
        # A folded triangular section on three continuous sides.
        l,r=d-t,d
        a=[(-.325,-r,0),(.325,-r,0),(0,-l-.0,0)]
        b=[(-.375,-r,u),(.375,-r,u),(0,-l,h)]
        c=[(x,-y,z) for x,y,z in b];e=[(x,-y,z) for x,y,z in a]
        m.loft([a,b,c,e],lambda j,i:wood(i if j!=1 else i+1),(D,D))
        return
    # Through joints. Lower faces of the lintel stop at the shoulders.
    w=.6 if scale else 1.03
    for side in (-1,1):
        y=side*(d-t/2)
        post=[xy(0,y,0,w,t),xy(0,y,.39,w-.015,t),xy(0,y,h-.53,w-.035,t-.042),xy(0,y,h,w,t)]
        if not scale:post.pop(1)
        m.loft(post,lambda j,i: [(wood(i)[0],935,wood(i)[2],1014), (wood(i)[0],452,wood(i)[2],947 if scale else 1014), (785,402,848,429)][j if scale else j+1],(D,None))
    # Join the two timbers without burying the endcaps.
    ends=[-d,-d+t,d-t,d]
    for y in [-d,d]:
        m.face([(x,y,z) for x,z in [(-w/2,h),(w/2,h),(s/2,u),(-s/2,u)]],G)
    for j,(l,r) in enumerate(pairwise(ends)):
        for side in (-1,1):
            f=[(side*w/2,l,h),(side*w/2,r,h),(side*s/2,r,u),(side*s/2,l,u)]
            m.face(f,fit(f,W if j==1 else (85,537,144,650),1))
        m.face([(x,y,u) for x,y in [(-s/2,l),(s/2,l),(s/2,r),(-s/2,r)]],O)
    # Hole in the underside for the suspension.
    outside=xy(0,0,h,w,2*(d-t))
    socket=xy(0,0,h,.26 if scale else .38,.26 if scale else .38)
    m.bridge(outside,socket,D)
    return socket

def bell(far):
    m=Model()
    top=frame(m,False,far)
    if far:
        a=[(-.61,-.611,2.38),(.597,-.567,2.38),(.011,.81,2.38)]
        b=[(x*.61,y*.596,5) for x,y,z in a]
        m.loft([a,b],lambda j,i: (787,951,926,884),(D,O))
        return m
    # Lathed outside flows around the rolled edge, inside and into the striker.
    def hoop(z,r,n=10):
        return ring(0,0,z,r*.75,r,n,-pi*.75 if n!=10 else -pi*.8)
    neck=xy(0,0,4.72,.32,.37)
    m.bridge(top,neck,(905,893,1004,954))
    cap=hoop(4.61,.422,7)
    m.join(neck,cap,(782,888,981,921))
    rings=[cap,hoop(4.36,.545,7),hoop(3.04,.65,10),hoop(2.56,.805),hoop(2.4,.805),hoop(2.421,.704),hoop(3.20,.476,6)]
    for j,(a,b) in enumerate(pairwise(rings)):
        def paint(i):
            if j==0:return (784+i%3*59,886,873+i%3*59,931)
            if j==1:return metal(i)
            if j==2:return (metal(i)[0],951,metal(i)[2],897)
            if j==3:return (metal(i)[0],885,metal(i)[2],908)
            if j==4:return (970,909,1008,949)
            return D
        if len(a)!=len(b):m.join(a,b,paint)
        else:m.bridge(a,b,lambda i:rect(paint(i))[::-1])
    striker=ring(0,0,2.49,.139,.139,4)
    m.join(rings[-1],striker,K)
    small=ring(0,0,2.305,.076,.076,4)
    m.bridge(striker,small,Q)
    end=ring(.02,.02,1.9,.083,.083,4)
    m.bridge(small,end,lambda i:(421,462,461,604))
    m.face(end,T)
    return m

def horn(far):
    m=Model()
    # Local tangent rotates from a vertical pipe to the upturned mouth.
    def lip(y,z,r,t,n,dent=0):
        a=t*pi/180
        result=[]
        for i in range(n):
            v=2*pi*i/n
            k=r*(1+dent*sin(3*v+.12))
            result.append((k*cos(v),y+k*sin(v)*sin(a),z+k*sin(v)*cos(a)))
        return result
    if far:
        a=lip(-1.258,2,.996,14,8)
        b=[(.395,.793,1.242),(.04,1.266,1.43),(-.371,.827,1.147),(-.185,.673,1.063)]
        c=xy(0,.988,0,1.204,1.024)
        c=c[2:]+c[:2]
        m.face(a,(87,577,141,999))
        m.join(a,b,lambda i:metal(i))
        m.bridge(b,c,lambda i:darkmetal(i));m.face(c,D)
        return m
    outer=lip(-1.25,2,.998,14,12,.011)
    inner=lip(-1.236,2,.903,14,12,.011)
    throat=lip(-.077,1.68,.352,15,8,.024)
    m.face(throat,K)
    # Inner wall goes from a sooty occlusion to burnished gray.
    start=len(m.faces)
    m.join(throat,inner,G)
    for k in range(start,len(m.faces)):
        f,uv=m.faces[k]
        coords=[]
        for x,y,z in f:
            # A dark core, with worn catching light inside the lip
            wide=y<-.7
            coords.append((116+25*x/(.91 if wide else .37),592+80*(z-2) if wide else 1003-28*(z-1.68)))
        m.faces[k]=(f,coords)
    m.bridge(inner,outer,lambda i:(782+(i%3)*60,885,888+(i%3)*60,899))
    rings=[outer,lip(-.54,1.831,.62,12,10,.031),lip(.443,1.522,.409,26,8,.021),lip(1.014,1.04,.337,56,8),lip(1.165,.535,.327,90,6)]
    for j,(a,b) in enumerate(pairwise(rings)):
        def brass(i):
            if i>len(b)/2:return darkmetal(i)
            return metal([1,2,1,4,2,3,4,5][(i+j)%8])
        if len(a)!=len(b):m.join(a,b,brass)
        else:m.bridge(a,b,brass)
    # The pipe neck flares into the shouldered timber shoe.
    boot=xy(0,.962,.35,1.087,1.074)
    boot=boot[2:]+boot[:2]
    m.join(rings[-1],boot,(785,404,851,429))
    base=xy(0,.963,0,1.26,1.074)
    base=base[2:]+base[:2]
    m.bridge(boot,base,lambda i:H if i%2 else (88,508,143,703))
    m.face(base,D)
    return m
models={'sheet':(garment,40,8),'sheet-short':(lambda far:garment(far,2.1),32,8),'sheet-small':(clothes,60,12),'bell':(bell,220,36),'horn':(horn,150,28)}
def board(far):
    m=Model()
    if far:
        a=[(-.076,-.053,0),(.076,-.053,0),(0,.075,0)]

        # Very slight pitch to the cap and board
        v=[(-.475,-.068,1.1),(.475,-.065,1.1),(0,.08,1.1)]

        m.face(a,D)
        c=[(-.075,-.048,1.1),(.075,.047,1.1)]
        m.face(a[:2]+c[::-1],W);m.face([a[1],a[2],c[1]],G);m.face([a[2],a[0],c[0]],G);m.face([a[2]]+c,G)
        u=[(0,-.08,1.75),(.5,.063,1.75),(-.5,.063,1.75)]
        m.face(v,G);m.face(u,H)
        for j in range(3):
            for f in [edge(v,j)+[u[j]],edge(u,j)+[v[(j+1)%3]]]:
                m.face(f,[(349-46*x,635-252*(z-1.1)) for x,y,z in f])
        return m
    # A tied strip just below the notice and a slightly wider weather cap.
    post=[xy(0,.014,z,w,d) for z,w,d in [(0,.15,.132),(.81,.129,.113),(.915,.175,.132),(1.1,.13,.114)]]
    m.loft(post,lambda j,i:([W,G,D,W][i] if j==0 else L if j==1 else G),(D,None))
    a=xy(0,0,1.1,.9,.16)
    m.bridge(post[-1],a,D)
    b=xy(0,0,1.65,.9,.16)
    m.bridge(a,b,lambda i:[(373,456,325,635),O,(318,467,399,739),O][i])
    c=xy(0,0,1.69,1,.16)
    d=xy(0,.009,1.75,.976,.137)
    m.bridge(b,c,D);m.bridge(c,d,H);m.face(d,O)
    return m
def gate(far):
    m=Model()
    def box(w,y,z,t):return across([(-w,z),(w,z),(w,t),(-w,t)],1,y)
    back=box(3,0,0,4);face=box(3,-.247,0,4) if far else box(3,-.247,0,4)
    if far:
        mid=(0,-.3,0);cap=(0,-.25,4)
        m.bridge(back,face,lambda i:wood(i),(0,2))
        for j,v in [(0,mid),(2,cap)]:m.face(edge(back,j)+edge(face,j)[::-1][:1]+[v]+edge(face,j)[:1],D)
        m.face([face[0],mid,cap,face[3]],rect((10,8,176,392)))
        m.face([face[1],mid,cap,face[2]],rect((10,8,176,392)))
        return m
    # Worn stone sill dipped in the middle, recessed leaves, bent iron keepers.
    def step(w,y,h,drop):
        return across([(-w,h),(-.51,h-.116*drop),(0,h-.131*drop),(.55,h-.117*drop),(w,h)],1,y)
    sill=step(2.55,-.247,.222,1)
    bottom=step(2.55,-.247,0,0)
    rear=step(2.55,-.066,.226,1)
    for i in range(4):
        m.face(edge(sill,i)+edge(bottom,i)[::-1],rect(I))
        m.face(edge(sill,i)+edge(rear,i)[::-1],rect(A))
    # Back opening is a clean rectangular perimeter.
    m.face(back[:2]+[face[1]]+bottom[::-1]+[face[0]],D)
    m.face([face[2],face[3],back[3],back[2]],W)
    for k,x in enumerate([-3,3]):
        j=(0,1)[k];i=(3,2)[k]
        l=(0,-1)[k]
        a=(x,-.247,3.52);b=(sill[l][0],-.247,3.52);c=(b[0],-.066,3.52)
        m.face([back[j],back[i],face[i],a,face[j]],G)
        m.face([a,b,sill[l],bottom[l],face[j]],W,2)
        m.face([b,c,(b[0],-.066,1.659),(b[0],-.066,1.341),rear[l],sill[l]],D)
    m.face([face[3],face[2],(3,-.247,3.52),(2.55,-.247,3.52),(-2.55,-.247,3.52),(-3,-.247,3.52)],G,0)
    m.face([(-2.55,-.247,3.52),(2.55,-.247,3.52),(2.55,-.066,3.52),(0,-.066,3.52),(-2.55,-.066,3.52)],D,0)
    # Leave a channel for the continuous bar rather than covering the leaves.
    lo,hi=1.341,1.659
    cuts=[-2.55,-2.268,-1.64,-1.325,0,1.325,1.64,2.268,2.55]
    lines=[[(x,-.066,z) for x in cuts] for z in (lo,hi)]
    for row1,row2 in [(rear,lines[0]),(lines[1],[(-2.55,-.066,3.52),(0,-.066,3.52),(2.55,-.066,3.52)])]:
        for side in (-1,1):
            f=[p for p in row1+row2[::-1] if p[0]*side>=0]
            m.face(f,[(52+abs(x)/2.55*124,391-(z-.109)*101) for x,y,z in f])
    for i in [0,7]:
        f=edge(lines[0],i)+edge(lines[1],i)[::-1]
        m.face(f,[(52+abs(x)/2.55*124,391-(z-.109)*101) for x,y,z in f])
    for h in (0,1):
        f=lines[h][1:-1]
        fw=[(x,-.3,z) for x,y,z in f]
        for j in range(6):
            m.face(edge(f,j)+edge(fw,j)[::-1],O if h else D)
    for x in [-2.268,2.268]:
        m.face([(x,y,z) for z,y in [(lo,-.066),(hi,-.066),(hi,-.3),(lo,-.3)]],G)
    for i,(l,r) in enumerate(pairwise(cuts[1:-1])):
        a=[(x,-.3,z) for x,z in [(l,lo),(r,lo),(r,hi),(l,hi)]]
        if i in (1,4):
            m.face(a,(901,720,1012,775))
        else:m.face(a,fit(a,W if i in (2,3) else G,0))
    return m
def chute(far):
    m=Model()
    if far:
        p=[(-2,.5),(-1.84,0),(1.84,0),(2,.5)]
        m.prism(p,1,-2,2,lambda i:[D,(777,804,1007,852),D][i],(None,None),[3])
        return m
    half=[(0,.107),(.644,.112),(.755,.107),(1.071,.107),(1.231,.114),(1.8,.12),(1.8,.465),(1.87,.5),(2,.5),(2,0)]
    p=[(-x,z) for x,z in half[:0:-1]]+half
    paint=[(901,856,972,795),(997,847,786,809),(776,978,1007,1014),(999,996,774,1014),(1000,857,790,810),D,O,G,D]
    # Stretch grain lengthwise. Reverse the worn streaks across the track.
    def track(i):
        if i==18:return rect(G)
        k=i-9 if i>=9 else 8-i
        if k>=5:return rect(paint[k])
        x,y,r,t=paint[k]
        return [(x,y),(x,t),(r,t),(r,y)]
    m.prism(p,1,-2,2,track,(None,None))
    return m
models.update({'board':(board,60,14),'landgate':(gate,120,16),'chute':(chute,40,6)})

def hand(far):
    m=Model()
    # Rings run from radial to ulnar along the palm, back under the metacarpals.
    def oval(y,z,rx,rz,n,roll=0):
        return [(rx*cos(pi-2*pi*i/n+roll),y,z+rz*sin(pi-2*pi*i/n+roll)) for i in range(n)]
    root=oval(.1,.057,.065,.057,6,-pi/6)
    if far:
        cuff=oval(-.203,.052,.049,.048,5,-.26)
        m.join(root,cuff,lambda i:wood(i+1))
        end=[(-.043,-.406,.083),(.018,-.42,.073),(.045,-.359,.05),(-.022,-.391,.042)]
        m.join(cuff,end,lambda i:L if i<=2 else T)
        for k,(f,uv) in enumerate(m.faces):
            if any(abs(v[0]+.043)<.0001 for v in f) and all(v[0]<-.015 for v in f):
                m.faces.pop(k)
                for j in range(len(f)):m.face(edge(f,j)+[(-.084,-.293,.08)],L if j<2 else T)
                break
        m.face(end,L)
        return m
    # A shallow crease returning to a turned-back cuff, no internal caps.
    pleat=oval(-.101,.056,.055,.054,8,-.37)
    coat=oval(-.171,.053,.056,.052,10,-.26)
    cuff=oval(-.19,.051,.052,.051,10,-.26)
    wrist=oval(-.189,.050,.036,.0285,10,-.26)
    m.join(root,pleat,lambda i:[D,(165,566,213,837),(93,723,133,946),(89,631,130,909),D,K,D,D][i%8])
    m.join(pleat,coat,lambda i: [(92,564,129,685),(91,497,126,625),(92,730,122,831),(95,736,126,877),(93,693,129,849)][i%5])
    m.bridge(coat,cuff,lambda i:(168,473+i*36,212,510+i*36))
    m.bridge(cuff,wrist,(170,811,207,969))
    def palm(y,xs,high,low):
        return [(x*.001,y,h*.001) for x,h in zip(xs,high)]+[(x*.001,y,h*.001) for x,h in zip(xs[::-1],low[::-1])]
    carpal=palm(-.228,[-39,-24,-3,20,38],[61,75,65,67,59],[34,26,20,22,32])
    thenar=palm(-.284,[-50,-26,0,26,47],[65,65,54,61,62],[34,23,20,23,30])
    def skin(p):return (639+1820*p[0],833+(-.19-p[1])*1090)
    def palmbridge(a,b,skip=()):
        for i in range(10):
            if i in skip:continue
            f=edge(a,i)+edge(b,i)[::-1]
            m.face(f,[skin(v) for v in f] if i<4 else (333,479,360,545) if i in (4,9) else (318,478,373,696))
    palmbridge(wrist,carpal);palmbridge(carpal,thenar,(9,0))
    webx=[-.049,-.023,.0025,.0275,.048]
    ys=[-.312,-.318,-.32,-.31,-.3]
    highs=[.062,.056,.052,.056,.061]
    lows=[.037,.033,.03,.033,.038]
    top=[];under=[]
    for i,(x,y,h,l) in enumerate(zip(webx,ys,highs,lows)):
        top.append((x,y,h));under.append((x,y,l))
        if i<4:
            xc=(x+webx[i+1])*.5;yc=(y+ys[i+1])*.5-.003
            top.append((xc,yc,(h+highs[i+1])*.5+.0075))
            under.append((xc,yc,(l+lows[i+1])*.5-.0065))
    for i in range(4):
        f=edge(thenar,i)+top[2*i:2*i+3][::-1]
        m.face(f,[skin(v) for v in f])
        m.face([thenar[9-i],thenar[8-i]]+under[2*i:2*i+3][::-1],(323,503,374,664))
    for i,j,k in [(0,9,0),(4,5,8)]:m.face([thenar[i],thenar[j],under[k],top[k]],rect((329,479,351,537)))
    def digit(a,rows,tip,idx):
        for j,b in enumerate(rows):
            for i in range(6):
                f=edge(a,i)+edge(b,i)[::-1]
                # A continuous streak over the pad and more subdued sides.
                if i in [0,1]:
                    u=578+idx*22+i*11
                    v=882+19*j
                    uv=[(u,v),(u+11,v),(u+11,v+19),(u,v+19)]
                elif i in [2,5]:
                    uv=(337+j*2,541+idx*5,358+j*2,561+idx*5)
                else:uv=(332,679,351,707)
                m.face(f,rect(uv) if isinstance(uv,tuple) else uv)
            a=b
        for i in range(6):
            m.face(edge(a,i)+[tip],(579,903,633,945) if i<2 else (338,568,367,590))
    for i in range(4):
        x=(webx[i]+webx[i+1])/2
        a=top[2*i:2*i+3]+under[2*i:2*i+3][::-1]
        y=a[1][1]
        end=[-.408,-.42,-.407,-.38][i]
        z=[.047,.043,.044,.048][i]
        bend=[.037,.035,.039,.039][i]
        dx=[.003,.002,-.002,-.007][i]
        rows=[]
        for j,(s,k,dz,slope) in enumerate([(.23,.94,.079,.18),(.51,.88,.28,.414),(.766,.793,.618,.486),(.932,.63,.906,.49)]):
            r=(webx[i+1]-webx[i])*.5*k
            q=(.0118-.00062*i)*k
            rows.append([(x+dx*s*s+r*cx,y+(end-y)*s+q*cz*slope,z+bend*dz+q*cz) for cx,cz in
                         [(-1,.36),(0,1),(1,.36),(.9,-.55),(0,-1),(-.9,-.55)]])
        digit(a,rows,(x+dx,end,z+bend),i)
    # Thumb exit is an actual opening in the thenar web. Rotate its cross
    # section from the oblique saddle to face along the thumb.
    a=[carpal[0],carpal[1],thenar[1],thenar[0],thenar[9],carpal[9]]
    rows=[]
    for x,y,z,r,q,ax,ay in [(-.056,-.262,.067,.016,.016,.5,-.866),(-.067,-.281,.076,.015,.014,.87,-.49),(-.073,-.305,.084,.0137,.013,.96,-.28),(-.0735,-.321,.085,.0106,.011,1,0)]:
        rows.append([(x+ax*cx*r,y+ay*cx*r,z+cz*q) for cx,cz in [(-.88,.53),(0,1),(.88,.53),(.88,-.53),(0,-1),(-.88,-.53)]])
    digit(a,rows,(-.071,-.329,.084),4)
    return m
models['hand']=(hand,420,24)

def scale(far):
    m=Model()
    top=frame(m,True,far)
    if far:
        # Keep the pan and both yokes closed in silhouette.
        # A shallow wedge under the pan. Tapered closed stays carry the yoke.
        m.prism([(-3,.147),(3,.147),(0,0)],1,-3,3,lambda i:I if i==0 else (784,806,1005,863),(Q,Q))
        def tapered(p,q,u,v,sw):
            a=np.array(p);b=np.array(q)
            f=[tuple(a-u),tuple(a+u),tuple(b-v),tuple(b+v)]
            for i in range(4):m.face(f[:i]+f[i+1:],sw)
        tapered((-3,0,5.244),(3,0,5.244),(0,.064,.126),(0,-.064,.126),W)
        tapered((0,-3,5.474),(0,3,5.474),(.16,0,.104),(-.16,0,.104),G)
        tapered((0,0,5.578),(0,0,7.0),(.16,.052,0),(0,.16,0),R)
        for k in (-1,1):
            tapered((2.812*k,.064*k,5.118),(2.467*k,2.697*k,.147),(.074,.059,0),(.064,-.075,0),R)
        return m
    shackle=xy(0,0,5.5,.26,.26)
    m.bridge(top,shackle,rope)
    center=xy(0,0,5.5,.4,.4)
    foot=xy(0,0,5.2,.4,.4)
    m.bridge(shackle,center,Q)
    m.face(foot,D)
    anchors=[]
    for i,(x,y) in enumerate([(0,-1),(1,0),(0,1),(-1,0)]):
        def beam(d):
            return [(u+x*d,v+y*d,z) for u,v,z in edge(foot,i)+edge(center,i)[::-1]]
        a,b,c=beam(0),beam(2.34),beam(2.80)
        m.bridge(a,b,lambda k:[D,W,O,G][k])
        m.bridge(b,c,lambda k:[D,Q,Q,Q][k],(0,))
        m.face(c,G)
        q=xy(2.81*x,2.81*y,5.2,.108,.108)
        q=q[i:]+q[:i]
        m.bridge(c[:2]+b[:2][::-1],q,Q)
        anchors.append(q)
    # socket rings for the four stays. A quarter turn between each pair.
    base=xy(0,0,0,6,6);flange=xy(0,0,.16,6,6)
    lip=xy(0,0,.16,5.72,5.72);deck=xy(0,0,.12,5.62,5.62)
    polish=xy(0,0,.12,2.87,2.87)
    m.face(base,I);m.bridge(base,flange,Q)
    m.bridge(flange,lip,lambda i:(771,799,1008,849))
    m.bridge(lip,deck,D)
    m.face(polish,(789,795,878,849))
    # Corner fields seat the stays in the pan.
    for i,(x,y) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        a=anchors[(i-1)%4]
        k=(i+1)%4
        p=[deck[i],deck[k],polish[k],polish[i]]
        # Socket inside the trapezoid, close to its leading corner.
        end=xy(x*2.582-y*.115,y*2.582+x*.115,.12,.108,.108)
        end=end[i:]+end[:i]
        for j in range(4):
            f=edge(p,j)+edge(end,j)[::-1]
            m.face(f,[(895+xx*40,831+yy*11) for xx,yy,zz in f])
        m.bridge(a,end[3:]+end[:3],rope)
    return m

def lasts(far):
    m=Model()
    if far:
        profile=[(-.5,0),(.5,0),(.387,1.4),(-.39,.84),(-.5,.715),(.392,.715),(.392,.478),(-.5,.143)]
        a=across(profile,0,-3);b=across(profile,0,3)
        b[2]=(3,.5,.85);b[6]=(3,.392,.139);b[3]=(3,-.5,.85)
        m.bridge(a,b,lambda i:[D,D,T,G,D,G,T,G][i])
        m.face(a,W);m.face(b,W)
        return m
    # Wall cleats and both swept boards are a single continuous section.
    profile=[(-.5,0),(.5,0),(.5,.85),(-.5,.85),(-.5,.715),(.392,.715),(.392,.139),(-.5,.139)]
    m.prism(profile,0,-3,3,lambda i:[D,D,T,G,D,G,T,G][i],(W,W))
    # Mirrored pairs with a high instep and spreading toe.
    for j,z in enumerate([.139,.85]):
        for k,(x,size) in enumerate([(-1.86,1-j*.0),(.247,.72)]):
            size-=.062*(1-j)
            for s in [-1,1]:
                cx=x+.16+s*.454
                def last(points):
                    return [(cx+size*(s*.79*u+.747*v),(.72*v-s*.63*u)*size-.018,z+size*w) for u,v,w in points]
                profile=[(.35,0,.101),(.291,.55,.092),(.08,.541,.096),(-.051,.218,.121),(-.403,.144,.143),(-.468,.033,.109)]
                l,r=[last([(j*width,v,h) for v,h,width in profile]) for j in [-1,1]]
                for loop in [l,r]:
                    m.face(loop,[(323+(v+.468)*87,731-h*409) for v,h,width in profile])
                m.bridge(l,r,lambda i:[O,(570,907,652,969),(332,479,388,631),(331,461,392,605),O,G][i],(4,))
                if k==0 or j:
                    v=last([(0,-.52,.085)])[0]
                    loop=l[4:]+r[4:][::-1]
                    for i in range(4):m.face(edge(loop,i)+[v],(340,520,398,654))
                else:m.face(l[4:]+r[4:][::-1],O)
    return m

def grind(far):
    m=Model()
    if far:
        bottom=xy(0,0,0,3.2,1)
        ledge=[(-1.60,-.453,.461),(1.6,-.453,.337),(1.6,.453,.337),(-1.60,.453,.461)]
        m.bridge(bottom,ledge,lambda i:(87,474,148,699) if i%2 else H)
        m.face(bottom,D);m.face(ledge,O)
        m.prism([(-1.518,.458),(-.622,.425),(-.754,.9),(-1.345,.9)],1,-.158,.158,I,(N,N))
        return m
    # Trough cut into the left end of a single bench, water surface below the rim.
    a=xy(0,0,0,3.077,.873);b=xy(0,0,.288,3.2,1)
    m.bridge(a,b,lambda i:[G,W,D,W][i],(0,2));m.face(a,D)
    l=[(-.506,-.5,.288),(-.506,.5,.288)]
    m.face([a[0],a[1],b[1],l[0],b[0]],G,0);m.face([a[2],a[3],b[3],l[1],b[2]],D,0)
    r=[b[0],l[0],l[1],b[3]]
    m.face([l[0],b[1],b[2],l[1]],O)
    pool=xy(-1.064,0,.24,.925,.771)
    m.bridge(r,pool,H)
    cut=[(-1.474,-.155,.24),(-.663,-.155,.24),(-.663,.155,.24),(-1.474,.155,.24)]
    m.bridge(pool,cut,(321,216,454,308))
    # Half submerged wheel, joined to the dark plane at its waterline.
    arc=[(-1.474,.24),(-1.532,.438),(-1.47,.67),(-1.21,.9),(-.918,.9),(-.666,.67),(-.604,.438),(-.663,.24)]
    m.prism(arc,1,-.155,.155,I,(N,(737,511,818,573)),(7,))
    # Dressed rings with drilled eyes, bevelled out underneath.
    for i,x in enumerate([-.112,.568,1.26]):
        z=[.517,.447,.38][i]
        top=ring(x,0,z,.324,.324,6,.32)
        low=ring(x,0,.288,.311,.311,3,.32)
        eye=ring(x,0,.305,.143,.143,3,.32)
        m.join(top,low,I)
        pos=[(641,513),(838,516),(544,591)][i]
        start=len(m.faces)
        m.join(top,eye,I)
        for n in range(start,len(m.faces)):
            f,uv=m.faces[n]
            m.faces[n]=(f,[(pos[0]+41+(xx-x)*106,pos[1]+31+yy*79 if zz>.315 else pos[1]+66) for xx,yy,zz in f])
        m.join(low,eye,G)
    return m
models.update({'lasts':(lasts,200,28),'grindstone':(grind,130,24),'housescale':(scale,300,48)})
