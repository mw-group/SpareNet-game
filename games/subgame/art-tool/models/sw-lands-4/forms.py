"""Pattern cutting in metres, in Blender coordinates. UV swatches in source pixels, top down."""
import numpy as np
from itertools import combinations
from math import sin,cos,radians,tan,sqrt
V=lambda *v: np.array(v,dtype=float)
L=np.linalg.norm
def unit(v): return v/L(v)
X,Y,Z=np.eye(3)
def plane(deg):
    a=radians(deg)
    return X*cos(a)+Y*sin(a),Y*cos(a)-X*sin(a)
def rect(p,a,b):
    return [p-a-b,p+a-b,p+a+b,p-a+b]
def uvbox(tex):
    x,y,u,v=tex
    return np.array([(x,v),(u,v),(u,y),(x,y)],float)
def rotate(uv,n=1):return np.roll(np.array(uv),n,0)
def vecuv(p,q,r,uv):
    # singular values of metres to texels in the local tangent plane
    e=q-p; f=r-p; le=L(e); ft=np.dot(e,f)/le
    ij=np.array([(le,0),(ft,sqrt(max(1.e-18,f@f-ft*ft)))])
    a,b,c=uv
    mat=np.linalg.solve(ij,np.array([b-a,c-a]))
    d=np.linalg.svd(mat,compute_uv=False)
    return d[0]/max(d[-1],1.e-10)
class Form:
    def __init__(self,name):
        self.name=name; self.pts=[];self.ids={};self.tris=[]; self.uvs=[];self.tags=[];self.tag=''
    def index(self,p):
        k=tuple(np.round(p,6))
        if k not in self.ids:
            self.ids[k]=len(self.pts)
            self.pts.append(np.array(p))
        return self.ids[k]
    def tri(self,ps,uv):
        if vecuv(*ps,uv)>1.492:
            a,b=uv.min(0);c,d=uv.max(0)
            uv=fituv(ps,(a,b,c,d),int((L(ps[1]-ps[0])>L(ps[2]-ps[0]))!=(c-a>d-b)))
        face=[self.index(p) for p in ps]
        assert len(set(face))==3,(self.name,self.tag,ps)
        self.tris.append(face); self.uvs.append(np.array(uv)); self.tags.append(self.tag)
    def face(self,ps,tex,turn=0,fit=False,split=0):
        if fit or len(ps)!=4 and np.ndim(tex)==1:
            uv=fituv(ps,tex,turn)
        elif np.ndim(tex)==1:uv=rotate(uvbox(tex),turn)
        else:uv=np.array(tex)
        ids=np.roll(np.arange(len(ps)),-split)
        if len(ids)==4 and not fit:
            if max(vecuv(*[ps[k] for k in f],uv[f]) for f in [[0,1,2],[0,2,3]])>1.49:
                lo,hi=uv.min(0),uv.max(0)
                r=uv[1]-uv[0]
                uv=fituv(ps,(*lo,*hi),int(abs(r[1])>abs(r[0])))
        for i in range(1,len(ids)-1):
            t=ids[[0,i,i+1]]
            self.tri([ps[k] for k in t],uv[t])
    def connect(self,r,s,tex,turn=0,fit=False):
        for i in range(len(r)):
            j=(i+1)%len(r)
            self.face([r[i],r[j],s[j],s[i]],tex[i] if np.ndim(tex)==2 else tex,turn,fit)
    def check(self):
        from collections import defaultdict,Counter
        edges=defaultdict(list)
        for i,t in enumerate(self.tris):
            for a,b in zip(t,t[1:]+t[:1]):edges[tuple(sorted((a,b)))].append(i)
        counts=Counter(self.tags)
        print(self.name,len(self.tris),dict(counts),'bounds',np.min(self.pts,0).round(3),np.max(self.pts,0).round(3))
        bad=[(i,j) for (i,j),t in edges.items() if len(t)!=2]
        if bad:
            for a,b in bad[:10]: print('EDGE',a,b,self.pts[a],self.pts[b],edges[a,b])
            raise ValueError('non-manifold')
def fituv(ps,t,turn=0):
    # Lay a face flat in its swatch, preferentially along the first edge.
    a,b,c,d=t; p=np.array(ps); u=unit(p[1]-p[0])
    v=unit(np.cross(np.cross(u,p[-1]-p[0]),u))
    if turn%2: u,v=v,-u
    pp=np.array([p@u,-p@v]).T
    delta=np.ptp(pp,0)
    s=min(abs(c-a)/max(delta[0],1.e-8),abs(d-b)/max(delta[1],1.e-8))
    return ((pp-np.min(pp,0)-delta*.5)*s*V(np.sign(c-a),np.sign(d-b))+V(a+c,b+d)*.5)
# Separate paintings, with the dark edging left intact.
PLANK=(547,691,602,1013)
EDGE=(616,692,671,1012)
GRAIN=(683,691,738,1013)
DARK=(759,691,830,1012)
SILVER=(854,691,912,1013)
BAR=(936,691,1012,1013)
BOARDS=(544,690,740,1013)
WIDE=(396,690,526,870)
END=(238,841,375,913)
KNOB=(984,9,1015,192)
POST=(928,9,967,192)
SPINDLE=(55,890,88,1014)
TRIM=(237,981,376,1014)
TRIM2=(927,334,1014,351)
def post(m,center,rings,tex,far,axis=X,depth=Y,cap=END,scale=1):
    # A continuous square turning with a waist and two swells. c(h) may lean.
    m.tag='turning'
    axis=axis*scale;depth=depth*scale
    if far:
        def tri(z,r):
            p=center(z)
            return [p-axis*r-depth*r*.78,p+axis*r*1.07-depth*r*.75,p+depth*r*1.28]
        r=tri(rings[0][0],.089);s=tri(rings[-1][0],.081)
        if tex==KNOB:
            end=center(rings[-1][0])+Y*.021
            t,u=end-axis*.084+depth*.084,end+axis*.084-depth*.084
            m.face(r,cap)
            m.face([r[0],r[1],u,t],tex,fit=True)
            m.face([r[0],r[2],t],tex,1)
            m.face([r[1],r[2],t,u],tex,fit=True)
            return
        m.face(r,cap);m.connect(r,s,tex,fit=True);m.face(s,cap)
        return
    for i,(z,r,f) in enumerate(rings):
        row=rect(center(z),axis*r,depth*r)
        if not i:m.face(row,cap,fit=True)
        else:
            a,b,c,d=tex
            m.connect(old,row,(a,d-(d-b)*f,c,d-(d-b)*rings[i-1][2]))
        old=row
    m.face(old,cap,fit=True)

def cabinet(m,far):
    m.tag='armoire'
    A,B=plane(1.2)
    s=sin(radians(25));c=cos(radians(25))
    ax=c*A+s*Z; up=-s*A+c*Z
    top=V(-1.321,.188,2.30-.616*s)
    def ring(h,w,d):
        return rect(top+up*h,ax*w,B*d)
    def cut(h,w,d):
        return [p+up*((h-p[2])/c) for p in ring(0,w,d)]
    door=(650,10,805,312)
    base=cut(-.298,.545,.258)
    crown=ring(0,.616,.298)
    m.face(base,DARK,fit=True)
    waist=ring(-.19,.545,.258) if not far else ring(0,.564,.269)
    def front(q,t):
        # The painted stiles are plumb in cabinet space, clipped by the heap.
        a,b,c,d=t
        m.face(q,[(x,b+((q[3]-v)@up)*(121 if not far else 113)) for x,v in zip([a,c,c,a],q)])
    for j,t in enumerate([door,EDGE,(548,691,729 if not far else 715,1014),GRAIN]):
        q=[base[j],base[(j+1)%4],waist[(j+1)%4],waist[j]]
        if j%2==0:front(q,t)
        else:m.face(q,t,fit=True)
    if far:m.face(waist,WIDE,fit=True);return
    for row,t in [(ring(-.079,.597,.284),TRIM2),(crown,TRIM)]:
        m.connect(waist,row,t,0,fit=True)
        waist=row
    m.face(crown,WIDE,fit=True)
def clock(m,far):
    m.tag='clock'
    a,b=plane(-9)
    s=sin(radians(12));c=cos(radians(12))
    u=c*a-s*Z; w=s*a+c*Z
    tip=V(1.248,.156,1.50)
    def ring(h,r,d):return rect(tip+w*h,r*u,d*b)
    bottom=[p+w*((-.265-p[2])/c) for p in ring(0,.239,.195)]
    m.face(bottom,DARK,fit=True)
    if far:
        base=ring(-.148,.264,.209)
        m.connect(bottom,base,[(820,30,910,304),EDGE,GRAIN,DARK])
    else:
        base=ring(-.74,.233,.19)
        m.connect(bottom,base,[(820,140,909,300),EDGE,GRAIN,DARK])
        for row,t in [(ring(-.68,.277,.22),TRIM),(ring(-.631,.277,.22),TRIM2),(ring(-.610,.252,.195),END)]:
            m.connect(base,row,t,fit=True);base=row
        row=ring(-.145,.25,.195)
        m.connect(base,row,[(820,31,910,120),DARK,GRAIN,EDGE])
        base=row
        for row,t in [(ring(-.115,.31,.242),TRIM2),(ring(-.068,.31,.242),TRIM)]:
            m.connect(base,row,t,fit=True);base=row
    l=tip-b*(.209 if far else .235); r=tip+b*(.209 if far else .235)
    m.face([base[0],base[1],l],END)
    m.face([base[3],base[2],r],END)
    m.face([base[1],base[2],r,l],WIDE,fit=True)
    m.face([base[3],base[0],l,r],WIDE,fit=True)

def fanback(m,far):
    m.tag='windsor'
    a,b=plane(-3)
    def pos(x,h,d):
        return V(.332,-.235,0)+a*(x+.043*h)+Z*h+b*(d-.191*h)
    xs=[-.259,0,.259]
    def arch(x):return .814-.71*x*x
    def t(x): return arch(x)+.152
    if far:
        front=[];rear=[]
        for i,x in enumerate(xs):
            w=.048 if i!=1 else .04
            lo=pos(x-w,-.185,w if i==0 else -w);hi=pos(x+w,-.185,-w if i==0 else w)
            l=pos(x-w,arch(x),-w);h=pos(x+w,arch(x),-w)
            p=pos(x-w if i==0 else x+w,arch(x),w)
            front.extend((l,h));rear.append(p)
            m.face([lo,hi,h,l],SPINDLE,fit=True,split=1 if i==0 else 0)
            m.face([hi,p,h],SPINDLE,1)
            m.face([lo,p,l],SPINDLE,1)
            m.face([lo,hi,p],SPINDLE)
            if i:
                m.face([front[-3],l,p,rear[-2]],END,fit=True)
        tl,tr=pos(-.307,.911,-.05),pos(.307,.911,-.05)
        bl,br=pos(-.307,.911,.05),pos(.307,.911,.05)
        for row,f,g in [(front,tl,tr),(rear,bl,br)]:
            for i in range(len(row)-1):
                ar=[row[i],row[i+1],f if i<len(row)//2 else g]
                m.face(ar,TRIM)
            m.face([row[len(row)//2],f,g],TRIM)
        for j,lf,lb in [(0,tl,bl),(-1,tr,br)]:m.face([front[j],rear[j],lb,lf],EDGE,fit=True)
        m.face([tl,tr,br,bl],WIDE,fit=True)
        return
    # Common mortise plane along the underside of a drawn bow.
    rails=[]
    for i,x in enumerate(xs):
        w=.048 if i!=1 else .039
        rows=[(-.185,w*1.10),(.275,w*1.13),(.45,w*.80),(arch(x),w)]
        for j,(h,rad) in enumerate(rows):
            rr=[pos(x+dx,h,dy) for dx,dy in [(-rad,-rad),(rad,-rad),(rad,rad),(-rad,rad)]]
            if j==0:m.face(rr,END,fit=True)
            else:
                a1,b1,a2,b2=SPINDLE
                m.connect(last,rr,(a1,b2-(h+.185)/(arch(x)+.185)*(b2-b1),a2,b2-(rows[j-1][0]+.185)/(arch(x)+.185)*(b2-b1)))
            last=rr
        rails+= [(x-w,rr[0],rr[3]),(x+w,rr[1],rr[2])]
    for i,(x,p,q) in enumerate(rails):
        top=pos(x,t(x),-.061);back=pos(x,t(x),.061)
        def tex(x):return 468+164*x
        def strip(x):return 464+60*x*x
        if i:
            if i%2==0:m.face([a0,p,q,b0],DARK,fit=True)
            for qd in [[a0,p,top,c0],[b0,q,back,d0]]:
                m.face(qd,[(tex(x0),strip(x0)+17),(tex(x),strip(x)+17),(tex(x),strip(x)),(tex(x0),strip(x0))])
            m.face([c0,top,back,d0],WIDE,fit=True)
        if i in (0,len(rails)-1):m.face([p,q,back,top],EDGE,fit=True)
        x0,a0,b0,c0,d0=x,p,q,top,back

def crest_b(far):
    m=Form('sw-crest-b'+('-far' if far else ''))
    cabinet(m,far)
    clock(m,far)
    fanback(m,far)
    post(m,lambda z:V(1.773,-.054,z),[(-.238,.105,0),(.124,.057,.32),(.375,.104,.50),(.647,.057,.729),(.846,.101,.885),(.912,.061,.948),(.969,.092,1)],POST,far)
    return m

def upside(m,far):
    m.tag='inverted chair'
    a,b=plane(24)
    v=unit(Z+a*.082+b*.05)
    a=unit(np.cross(b,v)); b=np.cross(v,a)
    C=V(-1.457,-.006,.335)
    def p(x,y,h=0):return C+a*x+b*y+v*h
    Xs=.298;Ys=.262
    def corners(xx,yy,z=0):
        return [p(x*xx,y*yy,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    def polygon(poly,tex=EDGE):
        m.face(poly,tex,fit=True)
    outside=corners(Xs,Ys)
    base=corners(Xs,Ys,-.112)
    rb=corners(Xs,Ys+.019,-.59)
    tr=[]
    for i,(x,y) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        w=.099 if far else .084
        o=outside[i]
        u=p(x*(Xs-w),y*Ys)
        k=p(x*Xs,y*(Ys-w),-.076 if far and y>0 else 0)
        r=p(x*(Xs-w),y*(Ys-w))
        h=.623+.018*x*y
        tr.append((o,u,k,r))
        tip=p(x*(Xs+.018),y*(Ys+.012),h)
        if far:
            axis=x*V(.045,-.056 if i in (0,2) else .053,0)
            verts=[o,u,k,tip-axis,tip+axis]
            # Convex chisel. There is no cap over the shared seat socket.
            for tri in combinations(range(5),3):
                if tri==(0,1,2):continue
                f=[verts[j] for j in tri]
                d=(np.array(verts)-f[0])@np.cross(f[1]-f[0],f[2]-f[0])
                if d.min() < -1e-8 and d.max()>1e-8:continue
                m.face(f,KNOB,int(L(f[1]-f[0])>.24))
        else:
            root=[o,u,r,k]
            def shape(t,w):
                cen=(o+r)*.5*(1-t)+tip*t
                return [cen+(q-(r+o)*.5)*(w/.084) for q in root]
            if i in (0,2):
                neck=shape(.77,.066)
                m.connect(root,neck,(985,53,1014,192))
                m.connect(neck,shape(1,.086),(985,10,1014,53))
            else:m.connect(root,shape(1,.076),KNOB)
            polygon(shape(1,.086 if i in (0,2) else .076),END)
    # edges on the outside, ordered on each face
    for i,j in [(0,1),(1,2),(2,3),(3,0)]:
        oi,ui,ki,ri=tr[i];oj,uj,kj,rj=tr[j]
        l=ki if i%2 else ui
        r=kj if i%2 else uj
        if not far:
            if not i%2:
                for ids in [[oi,l,base[i]],[l,r,base[j],base[i]],[r,oj,base[j]]]:polygon(ids,TRIM)
            else:
                inner=corners(Xs,Ys-.081,-.112)
                fi,bi=(i,j) if i==1 else (j,i)
                for ids in [[outside[fi],tr[fi][2],base[fi]],[tr[fi][2],tr[bi][2],inner[bi],base[fi]],[tr[bi][2],outside[bi],base[bi],inner[bi]]]:polygon(ids,TRIM)
        elif i%2==0:
            bottom=base if i==0 else rb
            for ids in [[oi,l,bottom[i]],[l,r,bottom[j],bottom[i]],[r,oj,bottom[j]]]:polygon(ids,TRIM if not i else WIDE)
        else:
            front,rear=(i,j) if i==1 else (j,i)
            oi,ui,ki,ri=tr[front];oj,uj,kj,rj=tr[rear]
            polygon([oi,ki,base[front]])
            polygon([ki,kj,base[front]])
            polygon([kj,oj,rb[rear]])
    for i,j in [(0,1),(2,3)]:
        oo,u,k,r=tr[i];pp,t,h,s=tr[j]
        if far:
            if i==0: polygon([u,t,h,k],GRAIN)
            else:
                polygon([tr[1][2],k,u],GRAIN)
                polygon([tr[0][2],h,t],GRAIN)
                polygon([tr[0][2],tr[1][2],u,t],BOARDS)
        else:polygon([u,t,s,r],GRAIN)
    if far:
        polygon([base[0],base[1],tr[2][2],tr[3][2]],WIDE)
        m.face([tr[3][2],tr[2][2],rb[2],rb[3]],(411,465,525,544))
    else:
        for i,j in [(0,3),(1,2)]:
            polygon([tr[i][2],tr[i][3],tr[j][3],tr[j][2]],GRAIN)
        polygon([tr[i][3] for i in range(4)],BOARDS)
        # Behind the seat the wooden back descends into the heap.
        inner=corners(Xs,Ys-.081,-.112)
        feet=corners(Xs,Ys-.062,-.59)
        polygon([base[0],base[1],inner[2],inner[3]],WIDE)
        polygon([base[2],base[3],rb[3],rb[2]],WIDE)
        m.face([inner[2],inner[3],feet[3],feet[2]],(411,465,525,544))
        polygon([rb[3],rb[2],feet[2],feet[3]])
        for i,j in [(1,2),(0,3)]:
            # split the side edge to let the back die directly into the seat
            polygon([inner[j],base[j],rb[j],feet[j]])
def bedhead(m,far):
    m.tag='bedhead'
    a,b=plane(-9)
    s=sin(radians(20));c=cos(radians(20))
    u=c*a-s*Z;v=s*a+c*Z
    def p(x,z,d):
        return V(-.195,.064,0)+u*x+v*z+b*d
    def bottom(x):return (-.282+x*s)/c
    def column(x,h,d=.079):return [p(x,h,-d),p(x,h,d)]
    if far:
        lf=column(-.636,bottom(-.636));rt=column(.636,bottom(.636))
        l=column(-.494,1.456);r=column(.494,1.456)
        m.face([*lf,*rt[::-1]],EDGE,fit=True)
        m.face([lf[1],rt[1],r[1],l[1]],[(546,1010),(738,946),(716,691),(568,691)])
        mid=p(0,1.032,-.082)
        m.face([l[0],mid,r[0]],[(242,565),(380,670),(519,565)])
        def plank(x,h):return (642+151*x,692+158*(1.456-h))
        m.face([lf[0],rt[0],mid],[plank(-.636,bottom(-.636)),plank(.636,bottom(.636)),plank(0,1.032)])
        for x,row,base in [(-1,l,lf),(1,r,rt)]:
            m.face([base[0],row[0],mid],[plank(.636*x,bottom(.636*x)),plank(.494*x,1.456),plank(0,1.032)])
        m.face([l[0],r[0],r[1],l[1]],(238,562,525,641),fit=True)
        for sign,row,base in [(-1,l,lf),(1,r,rt)]:
            high=p(sign*.626,1.789,-.041)
            low=p(sign*.511,1.82,.048)
            m.face([*base,high],POST)
            m.face([*row,low],POST)
            m.face([base[0],row[0],high],POST,1)
            m.face([row[0],high,low],POST,1)
            m.face([base[1],row[1],high],POST,1)
            m.face([row[1],high,low],POST,1)
        return
    xs=[-.642,-.491,-.18,.18,.491,.642]
    cols=[]
    for i,x in enumerate(xs):
        h=1.36 if abs(x)>.48 else 1.494
        cols.append([column(x,bottom(x)),column(x,1.065),column(x,h)])
    for i,(j,k) in enumerate(zip(cols,cols[1:])):
        m.face([*j[0],*k[0][::-1]],EDGE,fit=True)
        if i==0 or i==4:
            for h in [0,1]:
                for d in [0,1]:
                    m.face([j[h][d],k[h][d],k[h+1][d],j[h+1][d]],(929,62,965,190) if not h else (929,9,965,62))
                row=j if i==0 else k
                m.face([*row[h],*row[h+1][::-1]],POST,fit=True)
            old=j[-1]+k[-1][::-1]
            for z,rad,t in [(1.531,.052,(929,112,965,160)),(1.661,.101,(930,39,964,72)),(1.828,.049,(929,9,965,39))]:
                new=rect(p((xs[i]+xs[i+1])*.5,z,0),b*rad,u*rad)
                m.connect(old,new,t)
                old=new
            m.face(old,END,fit=True)
        else:
            m.face([*j[-1],*k[-1][::-1]],SILVER,fit=True)
            for d in (0,1):
                def tx(x):return 380+x*285
                def ty(x):return 560+41*(x/.491)**2
                m.face([j[0][d],k[0][d],k[1][d],j[1][d]],[(642+x*188,692+(1.065-h)*184) for x,h in [(xs[i],bottom(xs[i])),(xs[i+1],bottom(xs[i+1])),(xs[i+1],1.065),(xs[i],1.065)]])
                m.face([j[1][d],k[1][d],k[2][d],j[2][d]],[(tx(xs[i]),672),(tx(xs[i+1]),672),(tx(xs[i+1]),ty(xs[i+1])),(tx(xs[i]),ty(xs[i]))])
def corner(m,far):
    m.tag='table leaf'
    a,b=plane(21)
    center=V(1.321,.211,-.29)
    front=[center+x*a+Z*z-b*.081 for x,z in [(-.585,0),(.54,0),(-.136,1.007)]]
    back=[p+b*.162 for p in front]
    if far:
        for face in [front,back]:m.face([face[0],face[1],face[2]],BOARDS,turn=1)
        for j,t in enumerate([DARK,TRIM,TRIM]):
            k=(j+1)%3
            m.face([front[j],front[k],back[k],back[j]],t,fit=True,turn=1 if not j else 0)
    else:
        m.face([back[2],back[1],back[0]],BOARDS)
        # The rim follows the upturned right edge, leaving a sliver of dark undercut.
        r=front[1]*.86+front[0]*.14
        s=front[2]*.87+front[0]*.13
        r-=b*.029;s-=b*.029
        m.face([front[0],r,s],BOARDS,turn=1)
        m.face([s,r,front[1],front[2]],TRIM,fit=True)
        m.face([back[0],back[1],r,front[0]],DARK,fit=True,turn=1)
        m.face([back[1],front[1],r],DARK)
        m.face([back[0],back[2],s,front[0]],TRIM,fit=True)
        m.face([back[2],front[2],s],EDGE,1)
        m.face([back[1],back[2],front[2],front[1]],TRIM,fit=True)
    post(m,lambda z:V(1.586+z*.187,(-.402 if far else -.376)+.065*z,z),[(-.291,.103,0),(.112,.078,.255),(.385,.108,.433),(.754,.056,.682),(1.174,.084,1)],KNOB,far)
def crest_a(far):
    m=Form('sw-crest-a'+('-far' if far else ''))
    upside(m,far);bedhead(m,far);corner(m,far)
    return m
# foot x,y / intended crown / surviving height / heft / cross-section twist
STOCK=[
 (-8.49,-2.70,10.42,None,.402,4),
 (-7.46,1.26,13.85,None,.427,-7),
 (-6.10,-1.12,8.54,None,.394,-9),
 (-4.65,2.70,12.20,None,.449,8),
 (-3.60,-.56,6.47,None,.369,6),
 (-8.14,2.68,8.75,5.52,.45,-5),
 (-7.04,.035,7.0,5.26,.396,11),
 (-4.63,-2.75,14.0,7.63,.429,-7),
 (-3.74,1.22,9.3,6.05,.372,12)]
def ends(spec):
    x,y,h,br,w,phi=spec
    start=V(x,y,.435)
    end=V(-1.01,0,h)
    for j in range(4):
        n=unit(end-start)
        a=unit(np.cross(Y,n))
        b=np.cross(n,a)
        r=radians(phi); a,b=a*cos(r)+b*sin(r),b*cos(r)-a*sin(r)
        end[0]=-.818-(abs(a[0])+abs(b[0]))*w*.5
    if br:end=start+n*((br-start[2])/n[2])
    return start,end,a,b,n
CROSSES=[
 (V(-7.46,-1.702,2.81),V(-1.58,-.574,6.18)),
 (V(-5.92,1.707,6.15),V(-1.10,.010,9.22))]
STONE=(361,472,645,519)
LIP=(358,527,649,554)
CHIP=(273,88,339,380)
ASH=(938,310,1016,382)
PALE=(868,256,1017,296)
SAWN=(365,141,874,178)
MID=(420,77,876,117)
SOOT=(364,195,877,242)
INK=(359,79,858,118)
def wood(m,a,b,i):
    # Longitudinal ink washes. Long side first, so the grain runs up the timber.
    for j in range(len(a)):
        k=(j+1)%len(a)
        spec=[(396,75,868,118),(367,196,874,241),(409,80,873,118),(383,195,862,233)]
        if i%3==0:spec[0]=(865,77,411,118)
        if i%3==2:spec[2]=(860,192,369,242)
        if i==7:spec[0]=(10,950,811,989)
        if i in (0,4,6):spec[2]=(10,894,811,920)
        if i%2:spec[1]=(812,914,9,952)
        tex=spec[j]
        if j==0 and i in [4,6,9]:tex=(391,79,877,122)
        if j==0 and i==1:tex=(10,894,811,926)
        if j==0 and i==3:tex=(867,198,385,238)
        if j==0 and i in [5,6,7,8] and '-far' in m.name:tex=(414,76,859,119)
        if j==2 and i in [5,6,7,8] and '-far' in m.name:tex=(402,77,858,118)
        if j==3 and i in (1,3):tex=(874,80,405,117)
        if np.array_equal(a[j],a[k]):
            m.face([a[j],b[j],b[k]],tex)
        else:
            if len(a)==4 and np.array_equal(a[1],a[2]) and j==0:
                m.face([a[k],b[k],b[j],a[j]],tex,fit=True)
            else:
                m.face([a[j],b[j],b[k],a[k]],tex,fit=True)
def stone(m,i,p,root):
    # A fractured six-sided lower block and a bruised, smaller rim.
    d,e=plane([4,-8,6,-3,9,-4,10,-2,11][i])
    def s(a,b,z=0):return V(p[0],p[1],z)+d*a+e*b
    lower=[s(-.45,-.269),s(-.35,-.396),s(.449,-.397),s(.443,.246),s(.32,.384),s(-.452,.39)]
    top=[s(-.408,-.351,.435),s(.412,-.349,.435),s(.405,.347,.435),s(-.40,.339,.435)]
    m.face(lower,STONE,fit=True)
    # A shallow split on the lip where the stone scales off in flakes.
    x=.013*(i%3)
    c0=s(-.372+x,-.389,.36+.013*(i%3))
    c1=s(.428,-.369,.381-.014*(i%4))
    strata=[(374,479,634,516),(368,392,639,428),(370,314,642,342)]
    t=strata[i%3]
    if i%2:t=(t[2],t[1],t[0],t[3])
    m.face([lower[1],lower[2],c1,c0],t,fit=True)
    m.face([c0,c1,top[1],top[0]],LIP,fit=True)
    m.face([c0,lower[1],top[0]],STONE)
    m.face([c1,lower[2],top[1]],STONE)
    for j,(l,h) in enumerate([(1,2),(2,3),(4,5),(5,0)]):
        if not j:continue
        t=STONE if j%2==0 else (697,613,800,731)
        m.face([lower[l],lower[h],top[(j+1)%4],top[j]],t,fit=True)
    for j,li in [(0,0),(2,3)]:m.face([lower[li],lower[li+1],top[j]],LIP)
    for j in range(4):
        k=(j+1)%4
        m.face([top[j],top[k],root[k],root[j]],(271,8,346,66),fit=True)
def shatter(m,q,a,b,n,r,root,i):
    # Split grain. Individual teeth are the silhouette of a single torn crown.
    # Longer than the square section, with the dark cut kicked up beside the sapwood.
    corners=[-a-b,a-b,a+b,-a+b]
    off=[.04,-.44,.27,-.36]
    off=np.roll(off,i%4)
    low=[q+r*t-n*(1.15+[.24,.07,.31,.10][(j+i)%4]) for j,t in enumerate(corners)]
    wood(m,root,low,i)
    tips=[q+t*r+n*z for t,z in zip(corners,off)]
    torn=[]
    for j,t in enumerate(corners):
        k=(j+1)%4
        h=.34 if (i+j)%2==0 else -.51
        f=.34 if (i+j)%3==0 else .63
        spike=q+r*((1-f)*t+f*corners[k])+n*h
        torn.extend([tips[j],spike])
        # Keep every fracture in the bare, splintered part of the same plank.
        ux=547
        def point(z,d):
            return (min(690,ux+95*(1.32+(z-q)@n)),255+40*d)
        for tri,across in ([([low[j],low[k],spike],[0,1,f]),([low[j],tips[j],spike],[0,0,f]),([spike,tips[k],low[k]],[f,1,1])]):
            m.face(tri,[point(x,z) for x,z in zip(tri,across)])
    heart=q-n*.45
    for j,v in enumerate(torn):m.face([v,torn[(j+1)%8],heart],ASH if j%2 else CHIP)
def bracing(far):
    m=Form('sw-bracing'+('-far' if far else ''))
    for i,s in enumerate(STOCK):
        p,q,a,b,n=ends(s);r=s[4]*.5
        m.tag='strut %d'%(i+1)
        ring=rect(p,a*r,b*r)
        root=[v+n*((p[2]-v[2])/n[2]) for v in ring]
        end=rect(q,a*r,b*r)
        if not far:
            stone(m,i,p,root)
            if s[3]:
                shatter(m,q,a,b,n,r,root,i)
                continue
            wood(m,root,end,i)
        else:
            if s[3]:
                cut=[-.48,-.16,.288,-.09] if i%2 else [-.16,-.48,-.083,.27]
                end=[v+n*cut[k] for k,v in enumerate(end)]
            if i==1:
                low=[v-v[2]*n/n[2] for v in root]
                low[1][0]+=.028;low[2][0]+=.028
                m.face(low,STONE,fit=True)
                wood(m,low,end,i)
            else:
                ax=unit(root[2]-root[1])
                ay=unit(root[3]-root[2])
                dx=.093 if i==8 else .115
                dy=[.061,0,.11,.11,.11,.037,.11,.093,.11][i]
                lo,r1,r2=[z+n*(((.43 if k==0 else 0)-z[2])/n[2]) for k,z in enumerate([(root[1]+root[2])*.5-ay*dx,root[3]+ax*dy,root[0]-ax*dy])]
                # Flare the projected heel where an uphill sight line sees the
                # foot end-on. The near profile spends its extra vertices here.
                lo[0]+=.03
                offset,flare,rise=[(0,.026,.101), (0,0,0), (.018,-.05,0), (.009,-.034,0),
                    (.018,.041,0), (.018,0,.026), (.009,.034,.026), (.009,.015,0), (-.011,-.065,.026)][i]
                for pt,side in [(r1,1),(r2,-1)]:
                    pt+=V(offset,side*flare,rise)
                    pt[0]=max(pt[0],-9.0)
                    pt[1]=np.clip(pt[1],-3.2,3.2)
                width=[.39,.39,.39,.362,.362,.362,.418,.39,.418][i]
                f,g=[p+V(.45,sign*width,-p[2]) for sign in (1,-1)]
                for pts in [[lo,r1,f],[lo,f,g],[lo,g,r2],[r1,r2,g],[r1,g,f]]:
                    m.face(pts,STONE,1 if L(pts[0]-pts[1])<L(pts[0]-pts[2]) else 0)
                wood(m,[r2,lo,lo,r1],end,i)
        m.face(end,ASH if s[3] else MID,fit=True)
    for j,(p,q) in enumerate(CROSSES):
        m.tag='scissor %d'%(j+1)
        n=unit(q-p); a=.12*unit(np.cross(Y,n));b=np.cross(n,a)
        if far:
            base=[p-1.24*a-b*(.76 if j else 1),p+1.24*a-b*(.72 if j else .96),p+b*(.77 if j else 1.19)+a*(.5 if j else -.5)]
            end=[v+q-p for v in base]
        else:
            base=rect(p,a,b);end=rect(q,a,b)
        wood(m,base,end,9+j)
        m.face(base,SAWN,fit=True);m.face(end,SAWN,fit=True)
    return m
