"""Section lofts for the Rummager. Control cage dimensions in millimetres.
The cut lists also give the painter surface coordinates (column, station)."""
import numpy as np
from math import sin,cos,pi,radians
from collections import Counter
def v(*q):return np.array(q,float)
X,Y,Z=np.eye(3)
def norm(a):return np.linalg.norm(a)
def unit(a):return a/max(norm(a),1e-10)
def side(s):return 'L' if s>0 else 'R'
def wt(a,b,t):return {a:1-t,b:t}
def mix(a,b,t):return a*(1-t)+b*t
def circ(j,n):return sin(j*2*pi/n),-cos(j*2*pi/n)
class Skin:
    def __init__(self,name):
        self.name=name
        self.p=[];self.w=[];self.f=[];self.uv=[];self.tag=[];self.st=[]
    def add(self,p,w):
        self.p.append(np.asarray(p,dtype=float)*.001)
        self.w.append({w:1.} if isinstance(w,str) else {k:t for k,t in w.items() if t>0})
        return len(self.p)-1
    def face(self,t,a,uv,st=None):
        if st is None:st=uv
        if len(a)==3:order=[(0,1,2)]
        else:
            l=[norm(self.p[a[j]]-self.p[a[j+2]]) for j in range(2)]
            order=[(0,1,2),(0,2,3)] if l[0]<=l[1] else [(0,1,3),(1,2,3)]
        for ix in order:
            self.f.append([a[i] for i in ix]);self.uv.append([uv[i] for i in ix])
            self.st.append([st[i] for i in ix]);self.tag.append(t)
    def strip(self,t,r,rect,rows=None,offset=0,skip=(),cols=None):
        x,y,x1,y1=rect;n=len(r[0])
        if rows is None:rows=np.linspace(0,1,len(r))
        if cols is None:cols=np.linspace(0,1,n+1)
        for h in range(len(r)-1):
            for j in range(n):
                k=(j+offset)%n
                if (h,k) in skip:continue
                ix=[(h,j),(h,j+1),(h+1,j+1),(h+1,j)]
                a=[r[b][(i+offset)%n] for b,i in ix]
                uv=[(x+cols[i]*(x1-x),y+rows[b]*(y1-y)) for b,i in ix]
                self.face(t,a,uv,[(i+offset,b) for b,i in ix])
    def cap(self,t,r,c,rx,ry,center=None):
        n=len(r);uv=[v(*c)+v(*circ(i,n))*v(rx,ry) for i in range(n)]
        if center is None:
            for i in range(1,n-1):
                self.face(t,[r[0],r[i],r[i+1]],[uv[0],uv[i],uv[i+1]])
        else:
            for i in range(n):self.face(t,[r[i-1],r[i],center],[uv[i-1],uv[i],c])
    def finish(self):
        used=sorted(set(q for a in self.f for q in a))
        k={j:i for i,j in enumerate(used)}
        self.f=np.array([[k[j] for j in a] for a in self.f]);self.p=np.array(self.p)[used]
        self.w=[self.w[i] for i in used];self.uv=np.array(self.uv,float);self.st=np.array(self.st,float)
        self.tag=np.array(self.tag)
        edges=Counter(tuple(sorted((a[i-1],a[i]))) for a in self.f for i in range(3))
        print(self.name,len(used),'verts',len(self.f),'tris',Counter(edges.values()),'bounds',np.round([self.p.min(0),self.p.max(0)],3))
        return self

# Lower edge of the coat divides into the two legs at a gusset, with no interior caps.
def person():
    m=Skin('body');T=[]
    for i,(z,y,w,front,rear,ang) in enumerate([
        (251,0,203,228,222,0),(337,22,205,211,207,1),(411,39,196,197,179,7),
        (506,7,168,167,193,19),(583,-74,186,152,175,35),
        (644,-158,178,122,133,52),(642,-238,102,92,96,72)]):
        r=[]
        for j in range(12):
            u,d=circ(j,12);a=radians(ang)
            zz=z;yy=y;xx=w*u
            if i==0:
                zz+=[47,-15,36,-20,56,14,57,10,64,-14,22,-8][j]
                xx*=1+.06*sin(j*4);yy+=9*sin(j*5)
            if i in (1,2):xx*=1+.039*cos(j*5+i)
            if i in (3,4,5):
                sidefix=max(0,abs(u)-.5)*2
                yy+=sidefix*[-96,-63,0][i-3];zz+=sidefix*[3,18,4][i-3]
                if i==3:xx*=1-.13*sidefix
                if i==5:zz+=sidefix*44
            p=v(xx,yy+cos(a)*d*(rear if d>0 else front),zz+sin(a)*d*(rear if d>0 else front))
            s=side(xx)
            wgt=[wt('hips','leg'+s,.87*abs(u)**.16),wt('hips','leg'+s,.52*abs(u)**.32),
                  wt('hips','leg'+s,.15*abs(u)),wt('hips','spine',.38),
                  wt('spine','chest',.69), 'chest', wt('chest','neck',.68)][i]
            if j in (0,6) and i<=1:
                co=(.24 if i==0 else .09)
                wgt={'legL':co,'legR':co,'hips':1.-2*co}
            if i in (3,4,5) and abs(u)>.8:
                b=[.09,.23,.15][i-3]
                wgt={'chest':.70-b,'spine':.3,'arm'+s:b} if i==3 else wt('chest','arm'+s,b)
            r.append(m.add(p,wgt))
        T.append(r)
    m.strip('coat',T,(5,177,257,296),[0,.162,.32,.506,.68,.84,1],6,[(i,j) for i in (3,4) for j in (2,3,8,9)])
    gusset=m.add((0,2,279),{'hips':.5,'legL':.25,'legR':.25})
    for s in (1,-1):
        legs(m,[T[0][s*j] for j in range(7)]+[gusset],s)
        opening=[T[3][s*j] for j in (2,3,4)]+[T[4][s*4]]+[T[5][s*j] for j in (4,3,2)]+[T[4][s*2]]
        arms(m,opening,s)
    head(m,T[-1])
    for i,(p,g) in enumerate(zip(m.p,m.w)):
        if 'head' in g or 'neck' in g:
            co=g.get('head',0)+.20*g.get('neck',0)
            p+=co*v(0,.043,-.034)
            p[2]+=.10*(p[1]+.31)*co
        if any(k.startswith('hand') for k in g) and p[2]<.22:
            p[0]-=.016*np.sign(p[0])*(.24-p[2])/.195
    return m.finish()

def legs(m,up,s):
    k=side(s);L='leg'+k;S='shin'+k;F='foot'+k
    R=[up[1:]+up[:1]]
    for i,(cx,cy,cz,w,f,b) in enumerate([
        (105,-62,257,77,123,123),(111,-112,243,56,69,75),
        (111,-81,197,48,51,57),(104,-37,138,36,34,44),
        (102,-4,78,29,33,36),(103,0,57,37,60,46),
        (104,-50,33,52,117,102),(105,-54,0,51,116,100)]):
        r=[]
        for j in range(8):
            u,d=circ(j,8)
            x=cx+w*u;y=cy+d*(f if d<0 else b);z=cz
            if i==0:z-=27-13*d;y+=1-23*max(d,0);z-=3*abs(u)
            if i==1:z-=51+3*d;y+=20
            if i==2:z-=33+13*d;y+=14
            if i==3:z-=20+8*d
            if i>=5:
                x+=max(-y,0)*.235
                if i>5:
                    x+=u*w*(-d*.29)
                    if d<-.5:y-=24*abs(u)+4*max(-u,0)
                    if i==6:z+=9*d
            p=v(s*x,y,z)
            a=[.23+.14*d,.59+.17*d,.90+.05*d,1,1,1,1,1][i]
            wgt=wt(L,S,a) if i<4 else wt(S,F,[.16,.78,1,1][i-4])
            r.append(m.add(p,wgt))
        R.append(r)
    x=175 if s>0 else 247
    m.strip('leg'+k,R,(x,306,x+62,448),[0,.11,.202,.30,.45,.61,.72,.88,1],6)
    m.cap('sole',R[-1],(333 if s>0 else 369,431),13,24)

def arms(m,up,s):
    k=side(s);A='arm'+k;F='fore'+k;H='hand'+k
    R=[up[1:]+up[:1]]
    # inner, inner-back, back, outer-back, outer, outer-front, front, inner-front.
    for i,(x,y,z,w,d,elev,tilt) in enumerate([
        (202,-149,621,85,96,62,18),(225,-118,548,77,90,22,25),
        (234,-89,494,62,66,8,16),(249,-82,441,75,75,5,-12),
        (253,-107,388,69,73,3,-26),(255,-119,376,38,42,3,-29),
        (267,-170,292,25,28,3,-30),(270,-195,254,24,25,0,-25),
        (269,-210,209,36,33,-6,-13),(266,-224,165,43,34,-7,-8)]):
        r=[]
        for j in range(8):
            u=-cos(j*pi/4);b=sin(j*pi/4)
            xx=x+w*u;yy=y+d*b;zz=z+elev*u+b*tilt
            if i==0:
                xx,yy,zz=[(165,-98,510),(174,-8,542),(212,-26,628),(250,-75,672),
                          (237,-154,704),(225,-207,676),(201,-240,605),(175,-196,546)][j]
            if i==1:
                zz+=[0,-11,10,-4,9,-19,8,-10][j]
                if j==0:xx,yy,zz=175,-95,493
                if j==1:xx,yy,zz=186,-36,514
                if j==7:xx,yy,zz=182,-158,501
            if i==2 and j==0:xx,zz=182,471
            if i==3:zz+=10*sin(j*2)
            if i==4:zz+=5*sin(j*3)
            if i>=8: yy+=u*12;xx-=b*9
            if i==9:
                xx,yy,zz=[(227,-252,165),(226,-213,164),(251,-205,159),(275,-196,156),
                          (301,-193,168),(310,-232,168),(283,-245,160),(255,-251,158)][j]
            wgt=wt('chest',A,[.48+.23*max(u,0),.94][i]) if i<2 else wt(A,F,[.065,.44,.85,.98,1][i-2]) if i<=6 else wt(F,H,[.48,.95,1][i-7])
            r.append(m.add((s*xx,yy,zz),wgt))
        R.append(r)
    x=5 if s>0 else 90
    m.strip('sleeve'+k,R,(x,306,x+75,448),[0,.15,.276,.376,.474,.57,.631,.758,.83,.912,1],0,[(8,0)])
    # Separate the index and middle finger, pair only the two smallest fingers.
    for n in range(4):
        if n==0:
            root=[R[8][0],R[8][1],R[9][1],R[9][0]]
            arr=[(207,-191,195,14,13),(202,-216,144,10,10)]
        else:
            root=[R[10][j] for j in [(0,1,2,7),(7,2,3,6),(6,3,4,5)][n-1]]
            arr=[[(239,-248,110,10,14),(221,-231,61,8,8)],
                 [(272,-237,100,10,15),(250,-218,49,8,9)],
                 [(307,-216,114,12,17),(285,-202,71,10,12)]][n-1]
        rings=[root]
        for i,(cx,cy,cz,w,d) in enumerate(arr):
            a=[]
            for j in range(len(root)):
                th=j*2*pi/len(root)
                if n==0:
                    aa,b=[(1,-1),(1,1),(-1,1),(-1,-1)][j]
                    p=v(s*(cx-10*aa),cy+10*b,cz+(10 if i==0 else 4)*aa-3*b)
                else:
                    u,b=[(-1,-1),(-1,1),(1,1),(1,-1)][j]
                    p=v(s*(cx+w*u-2*b),cy+d*b+2*u,cz-4*u+3*b)
                a.append(m.add(p,H))
            rings.append(a)
        col=n+(0 if s>0 else 4)
        m.strip('finger'+str(n)+k,rings,(5+39*col,458,34+39*col,507))
        m.cap('tip',rings[-1],(326+col*22,496),6,8)

def head(m,up):
    R=[up]
    for i,(y,z,w,h) in enumerate([(-291,657,66,76),(-343,674,100,111),(-392,676,100,107),(-428,665,81,99)]):
        r=[]
        for j in range(12):
            a,b=circ(j,12)
            x=w*a;zz=z+h*b;yy=y
            if i:
                yy+=16*a*a-14*b
                if b<-.35:x*=.9
                if i==3:
                    x*=.94;yy-=8
                    zz+=[-13,-11,-10,0,4,-1,0,4,0,0,-8,-8][j]
            r.append(m.add((x,yy,zz),wt('neck','head',[.27,.77,1,1][i])))
        R.append(r)
    m.strip('scarf',R,(267,177,507,236),[0,.17,.48,.75,1])
    # forehead, cheek ledge and mouth. UV in frontal projection on face.
    def face(ids):
        uv=[v(429,84)+(m.p[j][[0,2]]-v(0,.655))*v(820,701) for j in ids]
        m.face('face',ids,uv)
    a=R[-1]
    b=[m.add((x,y,z),'head') for x,y,z in [(0,-458,564),(32,-451,576),(53,-441,612),(62,-443,653),(55,-446,689),(31,-453,714),(0,-461,731),(-33,-453,716),(-56,-448,688),(-62,-442,653),(-53,-441,613),(-33,-450,578)]]
    for j in range(12):face([a[j-1],a[j],b[j],b[j-1]])
    chin=m.add((0,-476,588),'head');lip=m.add((0,-465,602),'head')
    brow=m.add((0,-479,681),'head');nose=m.add((0,-515,614),'head')
    for s in (1,-1):
        na=m.add((s*18,-479,620),'head');eye=m.add((s*22,-453,655),'head')
        cheek=m.add((s*33,-469,633),'head')
        d=[b[s*j] for j in range(7)]
        for poly in [(d[0],d[1],chin),(chin,d[1],lip),(lip,d[1],d[2],na),(d[2],cheek,na),
            (na,nose,lip),(na,eye,brow,nose),(na,cheek,eye),(eye,cheek,d[3]),(cheek,d[2],d[3]),(eye,d[3],d[4],brow),(brow,d[4],d[5]),(brow,d[5],d[6])]:face(poly)

# Travelling furniture. A broad asymmetric pear, flattened on the bearer's back.
def load():
    m=Skin('bundle')
    def add(p):return m.add(p,'bundle2')
    R=[]
    for i,(z,y,rx,ry) in enumerate([(495,322,191,99),(557,300,322,120),(671,249,390,166),(806,190,425,342),(925,179,377,317),(1011,183,288,243),(1060,208,162,133)]):
        r=[]
        for j in range(14):
            u,d=circ(j,14)
            x=u*rx;y0=y+ry*d;zz=z
            a=sin(j*4.2+i*.97)
            x+=(-14+i*3)+a*13;y0+=sin(j*2.2+i*.5)*14;zz+=cos(j*3+i)*16
            if i==3:
                if j==3:x=425;zz-=23
                if j==11:x=-425;zz+=20
                if j==6:y0+=31
            if i==4 and j in (4,5):zz+=29;x+=18
            if i==5:
                if j==3:x+=49;zz+=14;y0-=44
                if j==9:x-=44;zz+=21
                if j==12:zz-=35
            if i==6:
                if j==1:x+=31;zz+=45
                if j==3:zz+=24
                if j==8:zz+=29;y0+=24
                if j==10:x-=22
            if i<4:
                y0=max(y0,np.interp(zz,[480,566,684,742,780,810],[232,218,92,-62,-175,-220])-.17*abs(x))
            if j in (0,1,13):
                if i==2:
                    zz=765 if j==0 else 748;y0=-155 if j==0 else -112
                if i==3:
                    zz+=12;y0-=116
                if i==4:y0-=106
                if i==5:y0-=40
            r.append(add((x,y0,zz)))
        R.append(r)
    m.strip('sheet',R,(5,5,341,167),[0,.125,.292,.536,.736,.89,1])
    m.cap('underside',R[0],(401,423),10,17,add((0,335,461)))
    m.cap('crown',R[-1],(442,423),19,18,add((-23,160,1098)))
    # back tie, gathered linen flaring from a tight knot
    a=[]
    for i,(z,x,y,w,d) in enumerate([(751,17,530,40,29),(694,11,504,69,53),(638,0,473,43,33),(544,7,462,87,26),(418,31,444,108,22)]):
        r=[]
        for j in range(6):
            u,b=circ(j,6)
            dz=[13,73,48,-9,18,32][j] if i==4 else 7*sin(j*2+i)
            r.append(add((x+w*u,y+d*b,z+dz)))
        a.append(r)
    m.strip('tie',a,(319,306,372,395),[0,.19,.34,.67,1])
    m.cap('hemp',a[0],(484,424),12,14)
    m.cap('hemp',a[-1],(333,471),12,6)
    # Find the exact bearing height of the foot and of the pewter spoon.
    def top(x,y):
        zz=[]
        for tri,tag in zip(m.f,m.tag):
            if tag not in ('sheet','crown'):continue
            p=np.array([m.p[j] for j in tri])*1000
            abc=np.linalg.solve(np.vstack([p[:,:2].T,np.ones(3)]),v(x,y,1))
            if min(abc)>-1e-4:zz.append(abc@p[:,2])
        return max(zz)
    a=[]
    for i,(z,w) in enumerate([(955,24),(1021,23),(1048,35),(1097,21),(1120,35),(1140,33)]):
        r=[]
        for j in range(6):
            u,d=circ(j,6)
            x=-236-.40*(z-955)+w*u;y=67-.19*(z-955)+d*w
            zz=z+10*u
            if not i:zz=top(x,y)-3
            r.append(add((x,y,zz)))
        a.append(r)
    m.strip('wood',a,(382,306,423,395),[0,.27,.433,.74,.88,1])
    m.cap('woodtop',a[-1],(369,471),11,6)
    m.cap('wooddark',a[0],(402,461),9,9)
    # turned bowl (hollow) and its hooked handle
    c=v(301,-4,947);D=unit(v(.61,-.63,.48));B=unit(np.cross(Z,D));C=np.cross(D,B)
    a=[]
    for i,(l,w) in enumerate([(-44,40),(12,75),(5,56)]):
        r=[add(c+D*l+w*(B*u+C*d)) for u,d in (circ(j,7) for j in range(7))]
        a.append(r)
    m.strip('pewter',a,(433,306,474,395),[0,.79,1],skip=[(0,3)])
    m.cap('bowl',a[-1],(442,461),14,10,add(c-24*D))
    m.cap('bowlbase',a[0],(482,461),12,10)
    a=[[a[1][4],a[1][3],a[0][3],a[0][4]]]
    for i,(x,y,z,t) in enumerate([(285,15,1029,0),(332,35,1124,18),(361,42,1134,76),(381,43,1103,154)]):
        co=cos(radians(t));si=sin(radians(t))
        a.append([add((x+14*co*u,y+16*d,z-14*si*u)) for u,d in (circ(j,4) for j in range(4))])
    m.strip('handle',a,(484,306,507,395),[0,.14,.65,.82,1])
    # small end caps, separate from each other
    m.cap('iron',a[-1],(501,496),6,7)
    return m.finish()
def weight():
    m=Skin('lead')
    r=[]
    for i,(z,w,d) in enumerate([(1101,130,97),(1196,181,133),(1286,123,102)]):
        a=[]
        for j in range(7):
            x,y=circ(j+.23*i,7)
            a.append(m.add((x*w+20+14*cos(j*2+i),185+y*d+10*sin(j+i),z+13*cos(j*3.5+i)),'bundle2'))
        r.append(a)
    m.strip('lead',r,(392,246,507,296))
    m.cap('leadcap',r[0],(356,32),5,10)
    m.cap('leadhigh',r[2],(497,144),9,16)
    return m.finish()

def remnant():
    m=Skin('rags');a=[]
    # A torn shawl from shoulder to shoulder. Cross sections follow the yoke.
    for j,(x,y,z,dy,dz) in enumerate([(-227,-152,741,118,-28),(-171,-162,761,220,-57),(-116,-133,779,344,-189),(-50,-111,782,235,-83),(7,-98,783,343,-208),(62,-124,780,262,-86),(138,-157,762,347,-164),(222,-155,744,133,-28)]):
        a.append([m.add((x,y+u,z+t),'chest') for u,t in [(0,0),(dy,dz),(dy+12,dz+17),(1,23)]])
    m.strip('remnant',a,(267,246,382,296))
    m.cap('hemp',a[0],(356,143),5,11)
    m.cap('hemp',a[-1],(500,26),6,10)
    return m.finish()

def build():return [person(),load(),remnant(),weight()]

def settle(m,fixed,n,moving=None,clear=.0006,quiet=False):
    """Seat a separate piece exactly on its support. Clip the relative
    translation interval of each triangle pair by its separating planes."""
    if moving is None:moving=np.ones(len(m.f),bool)
    a,b=fixed.p[fixed.f],m.p[m.f[moving]]
    n=unit(n)
    x=unit(np.cross(n,X));y=np.cross(n,x)
    R=np.stack([x,y],axis=1)
    ai=a@R;bi=b@R
    i,j=np.where(((ai.max(1)[:,None]>=bi.min(1))&(ai.min(1)[:,None]<=bi.max(1))).all(2))
    if not len(i):return
    p=a[i];q=b[j];u=p-np.roll(p,1,1);w=q-np.roll(q,1,1)
    axes=np.concatenate([np.cross(u[:,0],u[:,1])[:,None],np.cross(w[:,0],w[:,1])[:,None],np.cross(u[:,:,None],w[:,None]).reshape(-1,9,3)],axis=1)
    axes/=np.linalg.norm(axes,axis=2,keepdims=True)+1e-18
    d=axes@n
    axes*=np.where(d<0,-1,1)[:,:,None]
    d=np.abs(d);D=np.maximum(d,1e-12)
    A=p@axes.transpose(0,2,1);B=q@axes.transpose(0,2,1)
    high=A.max(1)-B.min(1);low=A.min(1)-B.max(1)
    hi=np.where(d>1e-10,high/D,np.where(high> -1e-10,1e6,-1e6)).min(1)
    lo=np.where(d>1e-10,low/D,np.where(low<1e-10,-1e6,1e6)).max(1)
    if not np.any(hi>=lo-1e-9):return
    delta=(hi[hi>=lo-1e-9].max()+clear)*n
    m.p[np.unique(m.f[moving])]+=delta
    if not quiet:print('seat',m.name,m.tag[moving][0],(delta*1000).round(2))
def supported():
    from copy import copy
    a,b,c,d=build()
    bed=copy(b)
    bed.f=b.f[np.isin(b.tag,['sheet','crown','underside'])]
    settle(b,bed,Y,np.isin(b.tag,['tie','hemp']))
    settle(b,bed,Z,np.isin(b.tag,['wood','wooddark','woodtop']))
    spoon=np.isin(b.tag,['pewter','bowl','bowlbase'])
    settle(b,bed,v(.61,-.63,.48),spoon | np.isin(b.tag,['handle','iron']))
    settle(b,a,v(0,.64,.77))
    for parts in [np.isin(b.tag,['pewter','bowl','bowlbase','handle','iron']),np.isin(b.tag,['wood','woodtop','wooddark'])]:
        ids=np.unique(b.f[parts]);z=b.p[ids,2];b.p[ids,2]+=np.clip((z-1.04)/(z.max()-1.04),0,1)*(1.15-z.max())
    settle(c,a,Z)
    settle(d,bed,Z)
    return [a,b,c,d]
