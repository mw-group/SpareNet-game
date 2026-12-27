"""The Copyist | pattern cutting. Positive y walks forward, x is anatomical right.
All cross section measurements below are in millimetres."""
from math import sin,cos,tan,pi,radians,sqrt
from collections import defaultdict
import numpy as np
def v(*a): return np.array(a,float)
def mm(*a): return v(*a)*.001
def unit(a):return a/max(1e-10,np.linalg.norm(a))
def mix(a,b,t):return a+(b-a)*t
def sat(x):return min(1,max(0,x))
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)
X,Y,Z=np.eye(3)
I=np.eye(3)
O=v(0,0,0)
def rot(a,i,j):
    c,s=cos(radians(a)),sin(radians(a));r=np.eye(3)
    r[i,i]=r[j,j]=c;r[i,j]=s;r[j,i]=-s
    return r
def pitch(a):return rot(a,1,2)
def yaw(a):return rot(a,0,1)
def roll(a):return rot(a,0,2)
def triad(a,b):
    x=unit(a);z=unit(np.cross(a,b))
    return np.stack((x,np.cross(z,x),z),axis=1)
sides={'R':1,'L':-1}
bones={}
def bone(n,p,a,b): bones[n]=(p,a,b)
H=mm(0,-17,868)
bone('root',None,O,.13*Y)
bone('hips','root',H,mm(0,-40,967))
bone('spine','hips',bones['hips'][2],mm(-5,-22,1116))
bone('chest','spine',bones['spine'][2],mm(-7,55,1336))
bone('neck','chest',bones['chest'][2],mm(5,275,1507))
D=yaw(8)@pitch(32)@roll(-5)
C=mm(25,458,1469)
def pad(x,y,z):return C+D@mm(x,y,z)
bone('stack','neck',pad(0,-125,40),C+Z*.13)
for n,h in [('leafA',143),('leafB',158)]:bone(n,'stack',pad(0,-114,h),pad(0,105,h))
for k,s in sides.items():
    a=mm(191*s-6,12-14*s,1256-9*s)
    e=mm(306*s,-19-18*s,948-10*s)
    w=mm(364*s,59-26*s,714-10*s)
    b=mm(422*s,97-43*s,425 if s>0 else 322)
    t=mm(454*s,-90-55*s,4)
    bone('shoulder'+k,'chest',mm(21*s,19,1257),a)
    bone('arm'+k,'shoulder'+k,a,e)
    bone('fore'+k,'arm'+k,e,w)
    bone('pen'+k,'fore'+k,w,b)
    bone('tip'+k,'pen'+k,b,t)
    h=H+s*.085*X
    j=mm(99*s,43+s*21,469)
    a=mm(s*93,-10+43*s,76)
    bone('leg'+k,'hips',h,j)
    bone('shin'+k,'leg'+k,j,a)
    bone('foot'+k,'shin'+k,a,a+mm(s*24,166,-53))
for n,s in [('hemF',1),('hemB',-1)]:bone(n,'hips',H+s*.13*Y-.084*Z,mm(0,s*133,302))
bone('sheet','chest',mm(-210,475,905),mm(-210,750,905))
def head(n):return bones[n][1]
def wt(a,b,t):return {a:1-t,b:t}
class Pattern:
    def __init__(self):
        self.verts=[];self.faces=[];self.weights=[];self.uv=[];self.reg=[];self.sizes={};self.sets={}
    def point(self,p,w):
        self.verts.append(p)
        if type(w)==str:w={w:1}
        w={k:t for k,t in w.items() if t>1e-7}
        assert abs(sum(w.values())-1)<.0001 and len(w)<=4,w
        self.weights.append(w)
        return len(self.verts)-1
    def panel(self,n,w,h):
        self.n=n;self.sizes[n]=(w,h)
    def poly(self,a,uv):
        if len(a)==4:
            p=[self.verts[i] for i in a]
            if np.linalg.norm(p[0]-p[2])>np.linalg.norm(p[1]-p[3])*1.045:
                a=a[1:]+a[:1];uv=uv[1:]+uv[:1]
        for j in range(1,len(a)-1):
            self.faces.append([a[0],a[j],a[j+1]])
            self.uv.append([uv[0],uv[j],uv[j+1]])
            self.reg.append(self.n)
    def bridge(self,a,b,f,g,skip=(),open=False):
        n=len(a)-int(open)
        for i in range(n):
            if i in skip: continue
            j=(i+1)%len(a);x=i/n;y=(i+1)/n
            self.poly([a[i],a[j],b[j],b[i]],[(x,f),(y,f),(y,g),(x,g)])
    def grid(self,rows,levels=None,open=False):
        if levels is None:levels=np.linspace(0,1,len(rows))
        for a,b,f,g in zip(rows,rows[1:],levels,levels[1:]):self.bridge(a,b,f,g,open=open)
    def cap(self,row,n,w,h,offset=0,sign=1):
        self.panel(n,w,h)
        self.poly(row,[(.5+.49*cos(offset+i*2*pi/len(row)),.5+sign*.49*sin(offset+i*2*pi/len(row))) for i in range(len(row))])
    def finish(self):
        # propagate orientation independently across each manifold
        edges=defaultdict(list); adj=defaultdict(list)
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):
                e=min(a,b),max(a,b)
                for j,sign in edges[e]:
                    adj[i].append((j,sign==(a<b)));adj[j].append((i,sign==(a<b)))
                edges[e].append((i,a<b))
        self.shells=[]; used={}
        for i in range(len(self.faces)):
            if i in used:continue
            ids=[i];used[i]=False
            for j in ids:
                for m,b in adj[j]:
                    if m not in used:
                        ids.append(m);used[m]=used[j]^b
                    else: assert used[m]==used[j]^b
            self.shells.append((self.reg[i],len(ids)))
            p=np.array([[self.verts[m] for m in self.faces[j]] for j in ids])
            normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*np.array([(-1 if used[j] else 1) for j in ids])[:,None]
            inside=(np.sum(p[:,0]*normal)<0) if self.reg[i] not in ('leafA','leafB','sheet') else normal[:,2].sum()<0
            for j in ids:
                if used[j]^inside:self.faces[j].reverse();self.uv[j].reverse()
        assert max(map(len,edges.values()))<=2
        keep,f=np.unique(self.faces,return_inverse=True)
        self.verts=np.array(self.verts)[keep];self.faces=f.reshape(-1,3);self.uv=np.array(self.uv)
        self.weights=[self.weights[i] for i in keep]
        self.W=np.array([[w.get(b,0) for b in bones] for w in self.weights])
        print('cut',len(self.verts),len(self.faces),self.shells,'border edges',sum(len(es)==1 for es in edges.values()))
        return self
def trunk(m):
    # first column of UV lies at the back. y centre follows a reverse curve.
    levels=[0,.115,.218,.32,.415,.52,.59,.70,.79,.845,.94,1]
    m.panel('mantle',1040,650);T=[]
    for i,(z,w,d,h,x) in enumerate([
        (774,184,136,-12,0),(843,178,137,-25,0),(903,165,127,-38,0),(963,146,109,-40,2),
        (1023,155,122,-42,0),(1088,175,138,-33,-4),(1133,182,151,-24,-6),
        (1193,190,158,-2,-7),(1245,192,157,13,-8),(1282,183,149,24,-6),
        (1326,144,119,39,-5),(1353,100,94,58,-3)]):
        row=[]
        for j in range(24):
            a=pi*(j-6)/12;u,l=cos(a),sin(a)
            w0=wt('hips','spine',smooth((z-883)/138)) if i<5 else wt('spine','chest',smooth((z-1010)/134))
            if i>6:
                s='R' if u>0 else 'L'
                w0=wt('chest','shoulder'+s,smooth((abs(u)*w-70)/110)*.76)
            if i==11:w0=wt('chest','neck',.38)
            f=(sin(7*a+.39*i)+.6*sin(10*a-.18*i))*(6 if i<6 else 3.8)
            cut=abs(u)**4
            zz=z+(13*u+13*sin(a*3+.3) if i<5 else 0)
            if i in (6,7,8,9):zz+=[-8,0,0,14][i-6]*cut
            if i>=9:zz+=-l*(i-8)*12
            if i>=4:zz-=u*8
            if i<3:zz+=(u*14+13*l)*(1-i*.38)
            p=mm(x+(w+f)*u,h+(d+f)*l,zz)
            row.append(m.point(p,w0))
        if i:m.bridge(T[-1],row,levels[i-1],levels[i],[4,5,6,7,16,17,18,19] if 7<=i<=9 else ())
        T.append(row)
    # soften round to twelve points by gathering two folds at a time
    def gather(row,r):
        for j in range(len(r)):
            i=2*j;q=(j+1)%len(r)
            a=j/len(r);b=(j+1)/len(r);mid=.5*(a+b)
            m.poly([row[i],row[i+1],r[j]],[(a,0),(mid,0),(a,1)])
            m.poly([row[i+1],r[q],r[j]],[(mid,0),(b,1),(a,1)])
            m.poly([row[i+1],row[(i+2)%len(row)],r[q]],[(mid,0),(b,0),(b,1)])
    rows=[]
    m.panel('cowl',548,55)
    for i,(y,z,w,d,a) in enumerate([(79,1379,83,75,35),(104,1411,76,71,45),(139,1439,65,65,52),(177,1461,69,66,67),(215,1475,57,58,88),(252,1480,56,53,111),(289,1486,52,50,95)]):
        r=[]
        for j in range(12):
            b=pi*(j-3)/6
            p=mm(i*2-3,y,z)+pitch(a)@mm(w*cos(b),d*sin(b),3*sin(3*b+i))
            r.append(m.point(p,wt('chest','neck',.7) if i==0 else wt('neck','stack',smooth((i-2.4)/2.8))))
        if not i:gather(T[-1],r)
        rows.append(r)
    m.panel('neck',440,257);m.grid(rows);return T,r
def legs(m,T,k,s,bridge):
    # an inverted box pleat on each leg gives the long split hem room to open
    idx=lambda j:(j*s)%24
    top=[T[0][idx(i)] for i in range(13)]+bridge
    A,B,F='leg'+k,'shin'+k,'foot'+k
    folds=[-5,14,-20,18,-24,9,-2,21,-18,7,-22,5,-15,8,-10,4]
    rip=[-53,17,-19,31,-46,45,-33,21,-67,35,-14,52,-35,43,10,37]
    rows=[top]
    for i,(z,x,y,w,d) in enumerate([(699,95,-5,97,140),(571,101,17,89,132),(478,107,33,89,133),(389,109,26,94,144),(338,110,21,88,137),(366,108,27,56,77)]):
        r=[]
        for j in range(16):
            a=pi*((j-6)/8)
            u,l=cos(a),sin(a)
            x0=x+u*(w+folds[j]*.65)
            y0=y+(d+folds[j])*l
            if j<=12:
                # broaden front/back and tuck material inside
                b=pi*(j-6)/10
                x0=mix(x0,x+cos(b)*(w+.67*folds[j]),.42)
                y0=mix(y0,y+(d+folds[j])*sin(b),.55)
            if i==0:
                ax,ay,az=m.verts[top[j]]*1000
                x0=mix(x0,ax*s,.4);y0=mix(y0,ay,.34)
            zz=z-26*s*u+12*sin(a*2.0+s)+(27 if s<0 else -12)
            zz+=rip[(j if s>0 else 16-j)%16]*[0,.18,.22,.3,1,.19][i]
            if i<2:zz=mix(z,zz,.19)
            if i in (3,4):zz+=26*l
            if i==5:zz+=37
            p=mm(s*max(x0-(12 if j in (12,13,14,15,0) else 0),6 if i<3 else 10),y0+s*(12+i*2),zz)
            q=[0,.125,.42,.73,.913,.92][i]
            h=([.08,.10,.105,.105,.089,.05][i])*abs(l)**2
            w0={A:(1-q)*(1-h),B:q*(1-h),'hemF' if l>0 else 'hemB':h}
            if not i:w0=wt('hips',A,.73)
            r.append(m.point(p,w0))
        rows.append(r)
    m.panel('robe'+k,796,520)
    m.grid(rows,[0,.138,.393,.578,.752,.875,1])
    # narrow shin, condense folds with paired darts
    p=head(F)
    rows=[]
    for i,(z,x,y,w,d,b) in enumerate([(321,11,31,44,48,50),(263,7,18,39,41,47),(156,3,9,29,33,32),(105,1,3,32,34,40),(78,0,0,36,58,47),(55,2,8,41,99,56),(39,5,25,50,151,75),(19,7,29,52,160,81),(0,7,29,49,153,76)]):
        row=[]
        for j in range(8):
            a=pi*(j-3)/4;u,l=cos(a),sin(a)
            xx=x+(1+(.23 if i>=5 else .03)*l)*w*u
            yy=y+l*(d if l>0 else b)
            if i>=6 and l>.5:yy+=23*(1-l)*2
            zz=z-(10*max(l,0)**2 if i in (5,6) else 0)
            point=p+mm(s*(xx+yy*.12),yy,zz-76)
            w0=wt(B,F,smooth((149-z)/68))
            row.append(m.point(point,w0))
        if not i:
            m.panel('lining'+k,365,67)
            for j in range(8):
                a=j/8;b=(j+1)/8;c=(a+b)/2
                m.poly([r[2*j],r[2*j+1],row[j]],[(a,0),(c,0),(a,1)])
                m.poly([r[2*j+1],r[(2*j+2)%16],row[(j+1)%8],row[j]],[(c,0),(b,0),(b,1),(a,1)])
        rows.append(row)
    m.panel('wrap'+k,355,433);m.grid(rows,[0,.139,.386,.505,.58,.68,.866,.94,1])
    m.cap(row,'sole'+k,96,184)
def next_face(m,outer):
    return next(j for j,f in enumerate(m.faces) if set(f)==set(outer))
def arm(m,T,k,s):
    A,E,W,P='arm'+k,'fore'+k,'pen'+k,'tip'+k
    shoulder='shoulder'+k
    a,e,w,b=[head(n) for n in (A,E,W,P)]
    # shoulder saddle, inner edge is j=2, outer edge j=9
    idx=lambda j:(j*s)%24
    opening=[T[6][idx(j)] for j in range(4,9)]+[T[i][idx(8)] for i in (7,8)]+[T[9][idx(j)] for j in range(8,3,-1)]+[T[i][idx(4)] for i in (8,7)]
    rows=[opening]
    for i,(q,r,d) in enumerate([(.13,93,104),(.35,80,87),(.73,81,86),(.952,94,101),(1.105,96,99),(1.046,44,43)]):
        row=[]
        for j in range(14):
            t=pi*(j-2)/7
            u,l=cos(t),sin(t)
            g=sin(5*t+i*.35)*.07+.06*cos(7*t)
            pos=mix(a,e,q)+mm(-s*u*r*(1+g),l*d*(1+g),-u*[91,47,21,29,33,12][i])
            if i==0:
                peak=m.verts[opening[j]]
                pos=mm(s*(219-32*u)-5,4-10*s+l*(99+8*l),1192-85*u-7*s)
                pos=mix(pos,peak,.13)
            if i==1:pos=mm(s*(247-54*u)-3,-6-14*s+l*93,1141-85*u-10*s)
            if i==2:pos=mm(s*(282-76*u),-9-17*s+l*81,1037-37*u-10*s)
            if i>=2 and i<5:
                pos[0]=s*max(.206,s*pos[0])
            if i==4:
                pos+=mm(-s*u*6,l*8,[39,-36,2,37,-47,24,-22,59,-24,43,-45,26,-61,2][j])
                pos[2]-=.026*(1-u)
            if i==5:pos+=.037*Z
            w0=wt(shoulder,A,[.33,.91][i]) if i<2 else wt(A,E,[0,0,.17,.58,.895,.60][i])
            row.append(m.point(pos,w0))
        rows.append(row)
    m.panel('sleeve'+k,598,496);m.grid(rows,[0,.163,.33,.55,.704,.84,1])
    last=row
    # reduce to heptagonal shafts
    rows=[]
    for i,(p,r) in enumerate([(mix(e,w,.27),32),(mix(e,w,.72),24),(mix(e,w,.81),32),(w,34),(mix(w,b,.15),30),(mix(w,b,.166)+mm(0,0,-6),23),(mix(w,b,.64),25),(mix(w,b,.70),39),(mix(w,b,.91),44),(b,43)]):
        row=[]
        for j in range(7):
            t=pi*(j-1)*2/7
            pt=p+mm(-s*r*cos(t),r*sin(t),-r*.225*cos(t)+r*.14*sin(t))
            row.append(m.point(pt,wt(E,W,[0,.02,.16,.52,.91,1,1,1,1,1][i])))
        if i==0:
            m.panel('cuff'+k,220,60)
            for j in range(7):
                h=(j+1)%7;u=j/7;u1=(j+1)/7
                m.poly([last[2*j],last[2*j+1],row[j]],[(u,0),((u+u1)/2,0),(u,1)])
                m.poly([last[2*j+1],last[2*h],row[h],row[j]],[((u+u1)/2,0),(u1,0),(u1,1),(u,1)])
        rows.append(row)
    m.panel('shaft'+k,222,552 if s==1 else 645)
    m.grid(rows,[0,.216,.27,.366,.456,.482,.78,.813,.946,1])
    # broad, inky brush. From ferrule to tip. Bend is built into the bristles.
    rows=[row]
    info=[(9,7,389,48,48),(29,13,324,64,62),(49,17,228,70,68),(69,-4,144,57,65),(69,-41,76,44,57),(46,-96,33,32,48),(-9,-150,14,20,29),(-98,-178,8,8,13)] if s>0 else [(3,3,288,44,46),(12,15,238,54,62),(28,11,192,60,66),(37,3,102,66,66),(39,-10,68,71,71),(41,-25,44,81,76)]
    for i,(x,y,z,r,d) in enumerate(info):
        next=[]
        for j in range(7):
            u=cos(pi*(j-1)*2/7);l=sin(pi*(j-1)*2/7)
            g=1+.07*sin(i*.3+j*4) if s>0 else 1+(.065+i*.006)*cos(j*3)
            bend=radians([0,0,5,14,34,54,75,83][i]) if s>0 else radians(5*i)
            pt=v(b[0],b[1],0)+mm(s*(x-u*r*g),y+d*l*g*cos(bend),max(0,z-d*l*g*sin(bend)))
            if s<0 and i==5:pt[2]=[.012,.027,.004,.002,.0,.026,.007][j]
            if s>0 and i>=5 and pt[2]<.004:pt[2]=0
            next.append(m.point(pt,wt(W,P,[.28,.79,1,1,1,1,1,1][i])))
        rows.append(next)
    if s<0:
        # terminate each tuft in its own split, wick-like toe
        for i in range(7):
            h=(i+1)%7
            u=(i-1)*2*pi/7
            pt=m.verts[rows[-1][i]]
            pt[2]=[.074,.108,.075,.11,.082,.095,.062][i]
            m.verts[rows[-2][i]][2]=pt[2]+.021
            m.verts[rows[-3][i]][2]=.156+.016*cos(2*u)
    m.panel('brush'+k,387,521 if s>0 else 347)
    m.grid(rows,[0,.08,.21,.395,.57,.72,.834,.932,1] if s>0 else [0,.11,.32,.55,.74,.88,1])
    if s>0:
        # Pull a bead of ink out of the lower edge of the tuft itself.
        outer=[rows[4][3],rows[4][4],rows[5][4]]
        j=next_face(m,outer)
        coords=[m.uv[j][m.faces[j].index(k)] for k in outer]
        for ls in (m.uv,m.faces,m.reg):ls.pop(j)
        drip=[m.point(mm(*pt),P) for pt in [(533,93,91),(549,76,94),(532,74,91),(547,89,37),(535,77,22)]]
        uv=np.array(coords)
        for i in range(3):
            h=(i+1)%3
            m.poly([outer[i],outer[h],drip[h],drip[i]],[uv[i],uv[h],mix(uv.mean(0),uv[h],.6),mix(uv.mean(0),uv[i],.6)])
        a,h,q,t,r=drip
        uu,vv,ww=[mix(uv.mean(0),f,.6) for f in uv]
        l=.42*uu+.42*vv+.16*ww;b=.38*uu+.22*vv+.4*ww
        m.poly([a,h,t],[uu,vv,l])
        m.poly([h,q,t],[vv,ww,l])
        m.poly([q,a,r],[ww,uu,b])
        m.poly([a,t,r],[uu,l,b])
        m.poly([q,t,r],[ww,l,b])
    if s>0:m.cap(next,'end'+k,34,40)
    else:
        m.panel('endL',175,168)
        c=m.point(b-mm(47,39,289),P)
        for i in range(7):
            h=(i+1)%7
            mid=(m.verts[next[i]]+m.verts[next[h]])*.5
            off=mid-m.verts[c]; off[2]=0
            p=m.point(mid+off*[.43,.57,.32,.55,.51,.3,.33][i]+Z*([.022,.0,.0,.033,.0,.041,.0][i]-mid[2]),P)
            uv1,uv2=[(.5+.47*cos(j*2*pi/7),.5+.47*sin(j*2*pi/7)) for j in [i,i+1]]
            uv3=tuple(.35*np.array(uv1)+.35*np.array(uv2)+.15)
            m.poly([next[i],next[h],p],[uv1,uv2,uv3])
            m.poly([next[h],c,p],[uv2,(.5,.5),uv3])
            m.poly([c,next[i],p],[(.5,.5),uv1,uv3])

def stack(m,neck):
    rows=[]
    m.panel('pages',1110,373)
    zs=[-146,-114,-68,-50,-8,29,62,78,111,128,134]
    for i,z in enumerate(zs):
        row=[]
        # irregular signatures fan away from the bound edge
        for j,(x,y) in enumerate([(-160,-126),(-80,-126),(80,-126),(160,-126),(162,-8),(161,120),(55,124),(-55,124),(-159,120),(-161,-8)]):
            t=(y+130)/254
            dx=[-14,5,-4,23,-17,11,-4,-22,-1,24,0][i]
            dy=[-17,9,-17,14,-11,8,-19,17,-14,14,7][i]
            dep=y+t*(dy-dx*x/210+sin(4*j+i)*9)
            xx=x+(t+.18)*dx+sin(7*j+4*i)*4
            zz=z+t*(cos(j*4+i*.4)*12+sin(j*7+i)*4)-5*t*(x/161)**2
            if i in (9,10):zz=z+4*sin(j*2)*t-6*t
            if i==9:zz-=8*t+8
            if i==10:xx=x+(t+.18)*14
            row.append(m.point(pad(xx,dep,zz),'stack'))
        if i:m.bridge(rows[-1],row,i*.1-.1,i*.1,[1] if 2<=i<=6 else ())
        rows.append(row)
    # rear binding into neck
    frame=[rows[i][2] for i in range(6,0,-1)]+[rows[i][1] for i in range(1,7)]
    for j,idx in enumerate(neck):
        a=(j-.5)*pi/6
        m.verts[idx]=pad(53*sin(a),-163,-30+54*cos(a))
        m.weights[idx]=wt('neck','stack',1.0)
    m.panel('join',451,64);m.bridge(neck,frame,0,1)
    for i,n in [(0,'low'),(-1,'top')]:
        m.panel(n,344,278)
        # split at side midpoints
        uv=[(0,0),(.25,0),(.75,0),(1,0),(1,.5),(1,1),(.65,1),(.34,1),(0,1),(0,.5)]
        ctr=m.point(pad(5,-2,-145 if i==0 else 131),'stack')
        for a in range(10):
            b=(a+1)%10
            m.poly([rows[i][a],rows[i][b],ctr],[uv[a],uv[b],(.5,.5)])
    for q,n in enumerate(['leafA','leafB']):
        rows=[]
        for i,(y,z) in enumerate(([(-114,145),(-59,145),(13,151),(76,159),(125,175),(157,203)] if q==0 else [(-114,158),(-54,160),(8,171),(66,190),(97,235),(108,287)])):
            row=[]
            for j in range(5):
                a=j*.5-1;t=i/5
                xx=a*167+(21 if q==0 else -26)*t
                yy=y+(a*12*sin(q*3.7+.74)+3*sin(j))*t
                zz=z+(a*a*13+7*sin(j*3+i)*t+a*(29 if q else 14))*t*t
                row.append(m.point(pad(xx,yy,zz),n))
            rows.append(row)
        m.panel(n,350,275);m.grid(rows,open=True)
def scrolls(m):
    for i in (0,1):
        n='roll'+str(i);rows=[]
        cen=mm(17 if i else -18,-183 if i else -225,1321 if i else 1206)
        rot=roll(-7)@yaw(-3 if i else -7)
        for j,(x,r) in enumerate([(-227,56),(-205,59),(-38,54),(23,53),(189,60),(215,54)]):
            row=[]
            for a in range(8):
                s=a*pi/4;dx=x+sin(3*s+i*2)*6
                if i:dx*=.888
                row.append(m.point(cen+rot@mm(dx,-r*cos(s),r*sin(s)),'chest'))
            rows.append(row)
        m.panel(n,355,461);m.grid(rows,[0,.05,.425,.575,.94,1])
        for u,j in enumerate((0,-1)):m.cap(rows[j],n+str(u),116,116)
def panels(m,T):
    # The two outside pleats open into tails. Under each one a second lip
    # runs to the inseam. No need for an inner torso or complete inner skirt.
    for n,j,d in [('hemF',12,1),('hemB',0,-1)]:
        outer=[T[0][i%24] for i in range(j-2,j+3)]
        for k in (-1,0,1):
            a=(j+k)%24
            x,y,z=m.verts[T[0][a]]
            T[0][a]=m.point(v(x,y-d*.033,z-.012),'hips')
        rows=[outer]
        for i,(z,width,deep) in enumerate([(677,87,162),(515,97,188),(346,92,193)]):
            r=[]
            for k in range(5):
                q=k*.5-1
                pp=mm(-d*(q*width+[3,16,29][i]),deep*d-7+([0,14,25][i] if d==-1 else 19)+d*[13,-9,12,2,18][k],z+d*[-1,12,-7,4,10][k]+[.2,.4,1][i]*[113,11,66,-56,59][k])
                r.append(m.point(pp,wt('hips',n,[.93,1,1][i])))
            rows.append(r)
        m.panel(n,199,480)
        m.grid(rows,[0,.24,.59,1],open=True)
def build():
    m=Pattern();t,n=trunk(m)
    panels(m,t)
    bridge=[m.point(mm(0,y,716+abs(y)*.18),'hips') for y in (56,-8,-78)]
    for k,s in sides.items():
        arm(m,t,k,s);legs(m,t,k,s,bridge)
    stack(m,n);scrolls(m)
    sh=Pattern();sh.panel('sheet',400,550)
    r=[[sh.point(head('sheet')+mm(100*i-200,(j-2)*137.5,6*(i-2)**2+4*sin(j+i)),'sheet') for i in range(5)] for j in range(5)]
    sh.grid(r,open=True)
    return m.finish(),sh.finish()
if __name__=='__main__':
    m,s=build()
    print(m.verts.min(0),m.verts.max(0),sum(w*h for w,h in (m.sizes|s.sizes).values()))
