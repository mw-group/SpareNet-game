"""Hand lofts for the three toys. Positions in metres, +Z up, -Y front."""
from layout import uv
from math import sin,cos,pi,sqrt,hypot
import numpy as np
class Skin:
    def __init__(self,k):
        self.v=[]; self.f=[]; self.k=k
    def p(self,x,y,z):
        i=len(self.v); self.v.append((x,y,z));return i
    def face(self,ids,tile,st,lit=False):
        if tile[-1]=='#':tile=tile[:-1]+str(self.k)
        self.f.append((list(ids),[uv(tile,x,y) for x,y in st],int(lit)))
    def flat(self,ids,tile='underside',w=.317,lit=False):
        self.face(ids,tile,[(.5+self.v[i][0]/(2*w), .5-self.v[i][1]/(2*w)) for i in ids],lit)
    def ring(self,n,r,z,x=0,y=0):
        return [self.p(x+sin(2*pi*i/n)*r,y-cos(2*pi*i/n)*r,z) for i in range(n)]
    def tube(self,A,B,name,v0,v1,rep=1,lit=False):
        for i in range(len(A)):
            u0=(i*rep%len(A))/len(A);u1=u0+rep/len(A)
            j=(i+1)%len(A)
            self.face([A[i],A[j],B[j],B[i]],name,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],lit)
    def link(self,A,B,tile,w):
        for i in range(len(A)):self.flat([A[i-1],A[i],B[i],B[i-1]],tile,w)
    def orient(self):
        # Orient all quads before separating the day/night surfaces.
        edge={}
        for i,(verts,_,_) in enumerate(self.f):
            for a,b in zip(verts,verts[1:]+verts[:1]):
                edge.setdefault(tuple(sorted((a,b))),[]).append((i,a<b))
        defects={e:f for e,f in edge.items() if len(f)!=2}
        if defects:print('edge defects',list(defects.items())[:10]);raise ValueError('unsealed skin')
        graph=[[] for q in self.f]
        for (i,d),(j,e) in edge.values():
            graph[i].append((j,d==e));graph[j].append((i,d==e))
        V=np.array(self.v)
        remaining=set(range(len(self.f)))
        while remaining:
            start=remaining.pop()
            seen={start:False}; todo=[start]
            while todo:
                i=todo.pop()
                for j,flip in graph[i]:
                    if j not in seen:
                        todo.append(j);seen[j]=seen[i]^flip; remaining.remove(j)
                    else:assert seen[j]==seen[i]^flip
            vol=0
            for i,rev in seen.items():
                p=V[self.f[i][0]]
                vol+=np.cross(p[1:-1],p[2:]).sum(0).dot(p[0])*(-1 if rev else 1)
            for i,rev in seen.items():
                if rev^(vol<0):
                    vs,st,l=self.f[i];self.f[i]=(vs[::-1],st[::-1],l)
    def tris(self):return sum(len(f)-2 for f,_,_ in self.f)

def quarter(x,y,s):
    return [(x,y),(-y,x),(-x,-y),(y,-x)][s%4]

def crest(k):
    if k==0:
        return [(.154412*sin(a*pi/12),-.156*cos(a*pi/12)) for a in range(-2,22)]
    if k==1:
        shape=[(-.110,-.1365),(-.065,-.1365),(0,-.1365),(.065,-.1365),(.110,-.1365),(.12874,-.12874)]
        return [quarter(x,y,s) for s in range(4) for x,y in shape]
    corners=[(0,-.1872),(.1794,.1248),(-.1794,.1248)]
    pts=[]
    for i in range(-2,22):
        p,q=corners[(i//8)%3],corners[(i//8+1)%3];t=(i%8)/8
        pts.append((p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t))
    return pts

def gift(k,home=False):
    m=Skin(k)
    L='lid'+str(int(home))
    # Six horizontal cuffs follow the wrapped corner radius. Every fourth line runs down the centre of a ribbon.
    layers=[(.249,.041,.003,0,.99),(.292,.058,.016,.004,.946),(.31,.067,.059,.007,.87),(.309,.068,.462,.008,.167),(.299,.066,.507,.006,.081),(.267,.056,.538,0,0)]
    rings=[]
    for j,(w,r,z,p,t) in enumerate(layers):
        ring=[]
        for s in range(4):
            for l,(x,y) in enumerate([(-w+r,-w),(-.06,-w-p*.31),(0,-w-p),(.06,-w-p*.31),(w-r,-w),(w-.293*r,-w+.293*r)]):
                if j==0 and l in (2,5):continue
                h=z+(.004 if j==5 and l==2 else 0)
                a,b=quarter(x,y,s)
                if home and j in (3,4,5) and b<-.20:
                    b+=(.01 if j==5 else .028)*min(1,(-b-.20)/.065)
                ring.append(m.p(a,b,h))
        rings.append(ring)
    q=[m.p(*quarter(-.06,-.06,s),.003) for s in range(4)]
    m.face(q,'strap#',[(0,.58),(1,.58),(1,.76),(0,.76)])
    for s in range(4):
        a=rings[0];b=rings[1]
        i=s*6;j=s*4; nextbase=(j+4)%16;u=(s+1)%4
        m.flat([a[j],b[i],b[i+1],a[j+1]])
        m.flat([a[j+2],b[i+3],b[i+4],a[j+3]])
        m.flat([a[j+3],b[i+4],b[i+5]])
        m.flat([a[j+3],b[i+5],a[nextbase]])
        m.flat([a[nextbase],b[i+5],b[(i+6)%24]])
        m.face([a[j+1],a[j+2],b[i+2]],'strap#',[(0,1),(1,1),(.5,.946)])
        m.face([b[i+1],a[j+1],b[i+2]],'strap#',[(0,.946),(0,1),(.5,.946)])
        m.face([b[i+3],a[j+2],b[i+2]],'strap#',[(1,.946),(1,1),(.5,.946)])
        m.face([q[s],q[u],a[j+2],a[j+1]],'strap#',[(0,.58),(1,.58),(1,.928),(0,.928)])
        bottom=[a[j+2],a[j+3],a[nextbase],a[nextbase+1],q[u]]
        m.flat(bottom)
    for j in range(1,len(layers)-1):
        A,B=rings[j],rings[j+1]
        t0,t1=layers[j][-1],layers[j+1][-1]
        for i in range(24):
            s,l=divmod(i,6); h=(i+1)%24
            ids=[A[i],A[h],B[h],B[i]]
            if l in (1,2):
                u0=(l-1)*.5;u1=l*.5; T='strap#'
            else:
                us=[-.277,-.06,0,.06,.277,.35]
                u0=us[l];u1=us[(l+1)%6]
                if l==5: u0=-.35;s=(s+1)%4
                u0=.5+u0/.70;u1=.5+u1/.70
                T='paper'+str((int(s!=0) if home else s%2)+home*2)
            p=t1 if T!='strap#' or j!=4 else .038
            m.face(ids,T,[(u0,t0),(u1,t0),(u1,p),(u0,p)])
    seal=[m.p(.245*sin(i*pi/12),-.245*cos(i*pi/12),.552) for i in range(-2,22)]
    A=rings[-1];B=seal
    for i in range(24):
        j=(i+1)%24; l=i%6
        ids=[A[i],A[j],B[j],B[i]]
        if l in (1,2):
            a=(l-1)*.5; b=a+.5
            m.face(ids,'strap#',[(a,.038),(b,.038),(b,0),(a,0)])
        else:m.flat(ids,L,.267)
    C=[m.p(x,y,.56 if k==0 else .558) for x,y in crest(k)]
    m.link(B,C,L,.267)
    mid=m.p(0,0,.578)
    for i in range(24):
        q=[C[i-1],C[i],mid]
        m.face(q,'mark#',[(.5+m.v[h][0]/.37,.5-m.v[h][1]/.39) for h in q],True)
    if home:add_bow(m)
    return m
def add_bow(m):
    # Each loop is a pierced ribbon. Both loops grow from the same eight-sided knot.
    # x, z (top outline going out and returning along the bottom), inner x and z, half breadth
    pattern=[
      (40,643,56,628,35),(81,665,88,638,46),(133,676.4,131,650,56),
      (178,669,164,646,56),(207,645,181,635,54),(211,611,183,617,51),
      (190,586,173,604,47),(148,578,145,599,44),(91,581,95,603,40),(40,599,57,611,35)]
    knots=[]
    for side in (-1,1):
        rings=[]
        for j,(x,z,ix,iz,w) in enumerate(pattern):
            def p(a,b,d):
                bias=sin(pi*j/9)
                y=-223+d+side*4*bias+(.075*(b-628))
                h=b-d*.292-(2.0 if side==1 else 0)*bias
                return m.p(side*a*.001,y*.001,h*.001)
            sx,sz=x*.82+ix*.18,z*.82+iz*.18
            rings.append(([p(sx,sz,-w),p(x,z,-w*.69),p(x,z,w*.72),p(sx,sz,w)],
                          [p(ix,iz,-w),p(ix+(ix-x)*.08,iz+(iz-z)*.09,0),p(ix,iz,w)]))
        for j in range(9):
            A,B=rings[j];C,D=rings[j+1];u,v=j/9,(j+1)/9
            for n,(a,b) in enumerate(zip([0,.12,.88],[.12,.88,1])):
                m.face([A[n],C[n],C[n+1],A[n+1]],'bow#',[(u,a),(v,a),(v,b),(u,b)])
            for n in (0,1):
                m.face([B[n],D[n],D[n+1],B[n+1]],'tail#',[(.43*n/2,u),(.43*n/2,v),(.43*(n+1)/2,v),(.43*(n+1)/2,u)])
            for f in (0,-1):
                m.face([A[f],C[f],D[f],B[f]],'lip#',[(0,u),(0,v),(1,v),(1,u)])
        A,B=rings[0];C,D=rings[-1]
        for n in (0,1):
            m.face([B[n],D[n],D[n+1],B[n+1]],'tail#',[(0,.82),(0,1),(.43,1),(.43,.82)])
        for f in (0,-1):
            m.face([A[f],C[f],D[f],B[f]],'lip#',[(0,0),(0,.12),(1,.12),(1,0)])
        knots.append(A+C[::-1])
    section=[knots[0]]
    for x in [-34,0,34]:
        section.append([m.p(x*.001,(-223+d)*.001,(z-.2*d+((2 if i<4 else -2) if x==0 else 0))*.001)
                        for i,(d,z) in enumerate([(-50,651),(-33,662),(32,662),(48,651),(48,584),(32,574),(-30,561),(-50,586)])])
    section.append(knots[1])
    for j in range(4):
        u,v=[0,.11,.5,.89,1][j:j+2]
        for i,(s,t) in enumerate(zip([.24,.073,.073,.24,.78,.94,1,.78],[.073,0,.24,.78,.94,1,.78,.24])):
            if j in (1,2) and i==6:continue
            n=(i+1)%8
            m.face([section[j][i],section[j+1][i],section[j+1][n],section[j][n]],'knot#',[(u,s),(v,s),(v,t),(u,t)])
    # Two shallow, V-cut ribbon ends, rolling over the front edge.
    for side in (-1,1):
        # The fly ends share both lower edges of the central knot.
        a=section[2];b=section[2+side]
        prev=[a[7],b[7],b[7],a[6],b[6],b[6]]
        t0=0
        for i,(x,w,y,z,dy,dz,t) in enumerate([
           (66,39,-278,544,-9,12,.28),
           (105,50,-298,500,-12,4,.56),(141,56,-305,411,-12,0,1)],1):
            ids=[]
            for back in (0,1):
                for s in range(3):
                    notch=40 if i==3 and s==1 else 0
                    bias=(s-1)*(8 if i>=2 else 0)
                    ids.append(m.p(side*(x+w*(s-1)-notch*.24)*.001,(y+dy*(1-back)+(4 if s==1 and i==3 else 0))*.001,(z+notch+bias+dz*(1-back)+side*2*i)*.001))
            if prev:
                for a,b in [(0,1),(1,2),(2,5),(5,4),(4,3),(3,0)]:
                    u=.57+.214*(a%3);v=.57+.214*(b%3)
                    if u==v:u+=.04 if a==3 else -.04
                    if prev[a]==prev[b]:
                        m.face([prev[a],ids[b],ids[a]],'tail#',[(u,t0),(v,t),(u,t)])
                    else:m.face([prev[a],prev[b],ids[b],ids[a]],'tail#',[(u,t0),(v,t0),(v,t),(u,t)])
            if i==3:
                for a in [0,1]:
                    u=.57+.214*a; v=u+.214
                    m.face([ids[a],ids[a+1],ids[a+4],ids[a+3]],'tail#',[(u,t),(v,t),(v,abs(t-.05)),(u,abs(t-.05))])
            prev=ids;t0=t

def mat(m):
    # A continuous mat, hem and fringe. The long edges are split to weave in the tufts.
    def border(w,r,z):
        q=[]
        for i in range(4):
            for x,y in [(-w+r,-w),(w-r,-w),(w-r*.293,-w+r*.293)]:
                q.append(m.p(*quarter(x,y,i),z))
        return q
    C=border(.356,.034,.026)
    peak=m.p(0,0,.0412)
    for i in range(12):m.flat([C[i-1],C[i],peak],'mat#',.356,True)
    A=border(.387,.055,.029)
    B=border(.404,.072,.010)
    D=border(.398,.066,-.01)
    def band(R,S,t0,t1):
        for i in range(12):
            j=(i+1)%12
            m.face([R[i],R[j],S[j],S[i]],'welt',[(0,t0),(1 if i%3==0 else .11,t0),(1 if i%3==0 else .11,t1),(0,t1)])
    band(C,A,0,.48)
    N=10
    for i in range(12):
        j=(i+1)%12
        if i in (0,6):
            s=i//3
            def row(R,h,z):
                return [R[i]]+[m.p(*quarter(.664*(t/N-.5),-h,s),z) for t in range(1,N)]+[R[j]]
            U=row(B,.404,.01); V=row(D,.398,-.01)
            for l in range(N):
                f0=l/N; f1=(l+1)/N
                d=m.p(*quarter(.664*(f0-.5)+.007,-.444,s),-.004)
                e=m.p(*quarter(.664*(f1-.5)-.007,-.444,s),-.004)
                w=.441+.003*sin(l*4.1)
                H=.018+.004*sin(l*3.1+1)
                a=m.p(*quarter(.664*(f0-.5)+.008,-w,s),H)
                b=m.p(*quarter(.664*(f1-.5)-.008,-w,s),H)
                for ids in [[U[l],U[l+1],b,a],[a,b,e,d],[d,e,V[l+1],V[l]],[V[l],U[l],a,d],[U[l+1],V[l+1],e,b]]:
                    m.face(ids,'fringe',[(0,0),(1,0),(1,1),(0,1)] if ids[0]==U[l] else [(0,.74),(1,.74),(1,1),(0,1)])
                t=0 if l<N//2 else 1
                m.face([A[i+t],U[l],U[l+1]],'welt',[(t,.48),(f0,.66),(f1,.66)])
            m.face([A[i],A[j],U[N//2]],'welt',[(0,.48),(1,.48),(.5,.66)])
        else:
            v=1 if i%3==0 else .115
            m.face([A[i],A[j],B[j],B[i]],'welt',[(0,.48),(v,.48),(v,.66),(0,.66)])
            m.face([B[i],B[j],D[j],D[i]],'welt',[(0,.66),(v,.66),(v,1),(0,1)])
    c=m.p(0,0,-.01)
    for i in range(12):
        j=(i+1)%12
        if i in (0,6):
            row_ids=[n for n,p in enumerate(m.v) if abs(p[1]-m.v[D[i]][1])<1e-5 and p[2]==-.01]
            row_ids.sort(key=lambda a:m.v[a][0],reverse=i==6)
            for u,v in zip(row_ids,row_ids[1:]):m.flat([u,v,c],'bottom',.405)
        else:m.flat([D[i],D[j],c],'bottom',.405)

def door(k):
    m=Skin(k)
    mat(m)
    # Dress brass weight, braided tether and latex neck share cross sections at the joints.
    x=.429;y=-.429
    n=8
    F=m.ring(n,.047,0,x,y)
    m.face(F,'gold',[(.5+.44*sin(i*pi/4),.91+.07*cos(i*pi/4)) for i in range(n)])
    for z,r,a,b in [(.019,.057,1,.78),(.045,.055,.78,.6),(.063,.033,.6,.454),(.08,.014,.454,.04)]:
        G=m.ring(n,r,z,x,y)
        m.tube(F,G,'gold',a,b,2)
        F=G
    for j,(a,b,z) in enumerate([(.436,-.413,.304),(.4332,-.395,.513),(.409,-.402,.757),(.420,-.420,1.04)]):
        G=m.ring(n,.0132,z,a,b)
        m.tube(F,G,'cord',1,0,2,True)
        F=G
    for z,r,a,b in [(1.042,.033,.94,.67),(1.054,.034,.67,.36),(1.074,.014,.36,.11)]:
        G=m.ring(n,r,z,.42,-.42)
        m.tube(F,G,'lip#',a,b,2)
        F=G
    levels=[(1.101,.054,.908),(1.167,.136,.763),(1.254,.184,.621),(1.337,.2,.492),(1.418,.189,.362),(1.484,.152,.226),(1.529,.081,.107)]
    n=16
    globe=[]
    for i,(z,r,t) in enumerate(levels):
        G=m.ring(n,r,z,.42,-.42)
        globe.append(G)
        for j in range(n):
            u=((j+8)%16)/16;v=u+1/16
            if i==0:
                h=j//2
                if j%2==0:
                    m.face([F[h],G[j],G[j+1]],'silk#',[(u,1),(u,t),(v,t)])
                else:m.face([F[h],F[(h+1)%8],G[(j+1)%16],G[j]],'silk#',[(u-1/16,1),(v,1),(v,t),(u,t)])
                continue
            if i in [4,5] and j in [9,10]:continue
            l=(j+1)%n
            m.face([F[j],F[l],G[l],G[j]],'silk#',[(u,T),(v,T),(v,t),(u,t)])
        F=G;T=t
    # Inlay the luminous reflection into the globe, at the rear-left shoulder.
    cu=(-2.485/(2*pi)+.5);cv=.378
    patch=[];edge=[]; coords={}
    centre=globe[4][10]
    m.v[centre]=(.310,-.278,1.408);coords[centre]=(cu,cv)
    for i,(r,c) in enumerate([(4,9),(5,9),(5,10),(5,11),(4,11),(3,11),(3,10),(3,9)]):
        id=globe[r][c]
        edge.append(id);coords[id]=((c-8)/16,levels[r][2])
        a=pi-i*pi/4
        u,v=cos(a),sin(a)
        rad=.178-.010*v
        th=-2.485+u*.180
        q=m.p(.42+rad*sin(th),-.42-rad*cos(th),1.408+.022*v)
        patch.append(q);coords[q]=(cu+.0286*u,cv-.036*v)
    for i in range(8):
        ids=[edge[i-1],edge[i],patch[i],patch[i-1]]
        m.face(ids,'silk#',[coords[id] for id in ids])
        ids=[patch[i-1],patch[i],centre]
        m.face(ids,'silk#',[coords[id] for id in ids],True)
    c=m.p(.42,-.42,1.544)
    for j in range(n):
        u=((j+8)%16)/16;v=u+1/16
        m.face([F[j],F[(j+1)%16],c],'silk#',[(u,T),(v,T),((u+v)/2,0)])
    return m
