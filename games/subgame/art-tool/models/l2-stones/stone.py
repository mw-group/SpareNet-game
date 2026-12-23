"""Slatemoor. Geometry in Blender coordinates. Trim coordinates start in the upper left."""
from math import sin,cos,pi,sqrt,hypot,atan2
from collections import defaultdict
import numpy as np
import random
limits={'slab-a':170,'slab-a-far':24,'slab-b':120,'slab-c':260,'slab-c-far':24,'heap':260,'heap-far':40,'peat':160,'arch':1100,'arch-far':100,'wall-long':520,'wall-long-far':50,'wall-low':320,'wall-end':460,'wall-end-far':40,'pier':260}
slots=dict(slate=(0,0,360,592),flute=(360,0,512,592),wall=(512,0,1024,352),lip=(512,352,1024,448),paving=(512,448,1024,536),honey=(512,536,1024,600),chips=(0,592,328,864),cobbles=(328,600,544,864),rib=(544,600,800,696),soffit=(544,696,800,864),sods=(800,600,1024,750),heath=(800,750,900,864),foot=(0,864,224,1024),lid=(224,864,352,1024))
def uv(k,u,v):
    x,y,r,b=slots[k]
    return (x+5.5+(r-x-11)*u,y+5.5+(b-y-11)*v)
def mix(a,b,f):return a+(b-a)*f
def lerp(p,q,t):return tuple(mix(a,b,t) for a,b in zip(p,q))
def rect(u=0,v=0,w=1,h=1):return [(u,v),(w,v),(w,h),(u,h)]
class Skin:
    def __init__(self,name):
        self.name=name;self.v=[];self.f=[];self.t=[];self.keys=[]
    def pt(self,*p):
        self.v.append(p);return len(self.v)-1
    def face(self,ids,k='far',st=None):
        if st is None:st=rect()
        if len(ids)==4:
            # choose shorter diagonal, except on concave corners
            a,b,c,d=[self.v[i] for i in ids]
            if sum((x-y)**2 for x,y in zip(a,c))>sum((x-y)**2 for x,y in zip(b,d)):
                ids=ids[1:]+ids[:1];st=st[1:]+st[:1]
        for j in range(1,len(ids)-1):
            self.f.append((ids[0],ids[j],ids[j+1]))
            self.t.append([st[0],st[j],st[j+1]])
            self.keys.append(k)
    def strip(self,lo,hi,k,u=0,v=1,w=1,h=0):
        self.face([*lo,*hi[::-1]],k,rect(u,v,w,h))
    def collapse(self,changes):
        faces=[];tex=[];keys=[]
        for ids,t,k in zip(self.f,self.t,self.keys):
            ids=tuple(changes.get(i,i) for i in ids)
            if len(set(ids))<3:continue
            faces.append(ids);tex.append(t);keys.append(k)
        unique,self.f=np.unique(np.array(faces).ravel(),return_inverse=True)
        self.f=[tuple(f) for f in self.f.reshape(-1,3).tolist()]
        self.v=np.array(self.v)[unique]
        self.t=tex;self.keys=keys
    def finish(self):
        self.v=np.array(self.v,dtype=float);self.t=np.array(self.t,dtype=float)
        # Walk the surface from a known upward triangle and orient each shared edge.
        E=defaultdict(list)
        for i,f in enumerate(self.f):
            for a,b in zip(f,f[1:]+f[:1]):E[min(a,b),max(a,b)].append((i,a<b))
        assert max(map(len,E.values()))==2
        B=sum(len(e)==1 for e in E.values())
        V=self.v[np.array(self.f)]
        N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])
        assert np.linalg.norm(N,axis=1).min()>1.e-7
        first=np.argmax(np.where(abs(N[:,2])>.001,V[:,:,2].mean(1),-99))
        adj=defaultdict(list)
        for e in E.values():
            if len(e)==2:
                (a,i),(b,j)=e;adj[a].append((b,i==j));adj[b].append((a,i==j))
        flip={first:N[first,2]<0};q=[first]
        while q:
            i=q.pop()
            for j,s in adj[i]:
                if j not in flip: flip[j]=flip[i]^s;q.append(j)
                else: assert flip[j]==flip[i]^s
        assert len(flip)==len(self.f)
        for i,b in flip.items():
            if b:self.f[i]=self.f[i][::-1];self.t[i]=self.t[i,::-1]
        self.f=np.array(self.f)
        print(self.name,len(self.f),'tri',B,'boundary',self.v.min(0).round(3),self.v.max(0).round(3))
        assert len(self.f)<=limits[self.name]
        if self.name.endswith('-far'):assert B==0
        else:
            assert self.t.min()>-.001 and self.t.max()<1.001,(self.name,self.t.min(),self.t.max())
            self.t=np.array([[uv(k,*s) for s in t] for t,k in zip(self.t,self.keys)])
            self.density()
        return self
    def density(self):
        # Allow the return of a stone to use more of its trim when it turns
        # further in 3D than it does in the elevation.
        p=self.v[self.f]
        area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        pixels=np.abs(np.linalg.det(self.t[:,1:]-self.t[:,:1]))
        for i in np.flatnonzero(pixels<70.25**2*area):
            k=self.keys[i]
            x,y,r,d=slots[k];lo=np.array([x,y])+5.5;hi=np.array([r,d])-5.5
            uv=self.t[i];q=70.56**2*area[i]/pixels[i]
            factor=np.minimum(q,(hi-lo)/np.maximum(np.ptp(uv,axis=0),1e-6))
            if factor[0]>=q:factor[1]=1
            else:factor[1]=q/factor[0]
            c=uv.mean(0);uv[:]=c+(uv-c)*factor
            uv[:]+=np.maximum(lo-uv.min(0),0)+np.minimum(hi-uv.max(0),0)
            assert np.all(uv<=hi+.001) and np.all(uv>=lo-.001),(self.name,k,i)

# (left foot, right foot, left crown, right crown, left and right heights)
books={
'a':([(-.82,1.02,-.39,1.09,3.33,3.05),(-.91,1.48,-.68,1.26,4.04,4.265),(-1.52,.97,-1.48,.45,2.99,2.72),(-.71,1.19,-.86,.66,3.70,4.0)],-1.49,-1.09,.32,1.48,-1.157),
'b':([(-.89,.42,-.64,.43,1.82,1.60),(-.55,1.187,-.47,.92,2.27,2.06),(-.7,.66,-.79,.36,1.87,2.22)],-1.044,-.89,.19,1.09,-1.131),
'c':([(-1.1,1.36,-1.08,.78,5.52,6.14),(-.64,2.6,-.89,1.66,5.97,6.27),(-2.39,1.74,-2.37,.96,6.29,6.62),(-2.42,1.78,-1.87,1.40,6.67,6.27),(-1.02,2.16,-.33,2.29,5.1,4.74),(-1.83,.57,-.99,.78,6.04,5.63)],-2.325,-1.68,.43,2.12,-1.14)}
def slabs(kind):
    S=Skin('slab-'+kind);P,F=S.pt,S.face
    sheets,y0,y1,y2,y3,base=books[kind];n=len(sheets)
    rng=random.Random(n+35);R=rng.uniform
    # One corrugated perimeter. The two side walls fold into the same V at each cleft.
    layers=[]
    for l in range(3):
        sides=[]
        for s in (0,1):
            sign=2*s-1;side=[]
            for i in range(n*4+1):
                j,k=divmod(i,4)
                end=i in (0,4*n)
                if l==0 and k==2:side.append(None);continue
                def sheet(j):
                    a=sheets[min(n-1,max(0,j))]
                    return a[s],a[2+s],a[4+s]
                xa,xb,h=sheet(j)
                if k==0 and not end:
                    pa,pb,ph=sheet(j-1)
                    xa=sign*min(pa*sign,xa*sign)-sign*.16
                    xb=sign*min(pb*sign,xb*sign)-sign*.17
                    h=min(h,ph)-R(.30,.57)
                if end:
                    xa-=sign*.18;xb-=sign*.18;h-=.24
                if k==1:h-=R(.075,.157)
                if k==3:h-=R(.075,.164)
                z=[base,h-R(.43,.88)*( .60 if n==3 else 1),h][l]
                frac=(z-base)/(h-base)
                x=mix(xa,xb,frac)+sign*([0,.01,-.105][l]+R(-.032,.02))
                if k==2:x+=sign*.068
                u=(j+[0,.215,.5,.78][k])/n
                y=mix(y0,y2,u)+(z-base)*(.102 if n==4 else .076 if n==6 else .082)
                if not end:y+=R(-.017,.017)+.016*sin(1.3*j+s)
                elif l==2:y-=(-1 if not i else 1)*.046
                side.append(P(x,y,z))
            sides.append(side)
        layers.append(sides)
    for s in (0,1):
        A,B,C=[L[s] for L in layers]
        for j in range(n):
            i=4*j
            xvals=[.01,.26,.52,.79,.99] if s==0 else [.99,.81,.62,.23,.01]
            scale=R(.66,.955) if n<6 else R(.879,.997)
            offset=R(.0,1-scale)*.7
            def paint(t,a):
                return xvals[t-i],offset+scale*(1-(S.v[a][2]-base)/(sheets[j][4+s]-base))
            for t in range(i,i+4):
                if A[t]!=None and A[t+1]!=None:
                    F([A[t],A[t+1],B[t+1],B[t]],'flute',[paint(m,r[m]) for m,r in [(t,A),(t+1,A),(t+1,B),(t,B)]])
                elif A[t]==None:
                    F([A[t-1],A[t+1],B[t]],'flute',[paint(t-1,A[t-1]),paint(t+1,A[t+1]),paint(t,B[t])])
                    F([A[t+1],B[t+1],B[t]],'flute',[paint(t+1,A[t+1]),paint(t+1,B[t+1]),paint(t,B[t])])
                    F([A[t-1],B[t],B[t-1]],'flute',[paint(t-1,A[t-1]),paint(t,B[t]),paint(t-1,B[t-1])])
                F([B[t],B[t+1],C[t+1],C[t]],'flute',[paint(m,r[m]) for m,r in [(t,B),(t+1,B),(t+1,C),(t,C)]])
            # Reveal the faces hidden inside the longest steps. Paint to actual width
            # across the offset, rather than squashing the side strip.
            for idx in range(len(S.f)-1,-1,-1):
                ids=S.f[idx]
                if not all(p in [row[q] for q in range(i,i+5) for row in (A,B,C)] for p in ids):break
                us=[next(q for q in range(5) if a in (A[i+q],B[i+q],C[i+q])) for a in ids]
                if min(us)>0 and max(us)<4:continue
                f=0 if min(us)==0 else 4;g=1 if f==0 else 3
                dx=max(abs(S.v[row[i+f]][0]-S.v[row[i+g]][0]) for row in (A,B,C))
                span=.21+dx*.621
                if dx>.53:
                    u0=.01+(.93-min(.94,dx*.441))*.58
                    for m,q in enumerate(us):
                        z=(S.v[ids[m]][2]-base)/(sheets[j][4+s]-base)
                        u=u0+min(.94,dx*.441)*(q==g)
                        S.t[idx][m]=(u, min(.995, .983-z*.85+(.078 if q==f else .0)))
                else:
                    for m,q in enumerate(us):
                        S.t[idx][m]=((.007 if q==f else span) if xvals[f]<.5 else (.993 if q==f else 1-span),S.t[idx][m][1])
    # Ends are broad cleavage faces, with a worn shoulder.
    for back in (0,1):
        t=4*n*back;ends=[]
        for l,L in enumerate(layers):
            a,b=[side[t] for side in L]
            row=[a]
            for u in ([.44] if n==3 else [.22,.73]):
                x,y,z=lerp(S.v[a],S.v[b],u+R(-.055,.055))
                row.append(P(x,y+(2*back-1)*[.02,.044,-.01][l],z+[0,R(-.17,.12),R(.05,.17)][l]))
            ends.append(row+[b])
        for l in (0,1):
            for i in range(len(ends[l])-1):
                ids=ends[l][i:i+2]+ends[l+1][i:i+2][::-1]
                def tc(a,ll,ii):
                    x,y,z=S.v[a]
                    u=(x-S.v[ends[ll][0]][0])/(S.v[ends[ll][-1]][0]-S.v[ends[ll][0]][0])
                    lo,hi={3:(.62,.025),4:(.035,.976),6:(.34,.988)}[n]
                    return (mix(lo,hi,u) if not back else mix(.985,.115,u)),(.98-(z-base)/([5.28,3.53,7.23][[4,3,6].index(n)])*(.87 if back else 1))
                F(ids,'slate',[tc(ends[m][j],m,j) for m,j in [(l,i),(l,i+1),(l+1,i+1),(l+1,i)]])
        if not back:front=ends[2]
        else:rear=ends[2]
    collapse={}
    a,b=layers[2]
    for j in range(n):
        i=j*4
        middle=lerp(S.v[a[i+2]],S.v[b[i+2]],R(.4,.6))
        c=P(*middle[:2],middle[2]+.055)
        if n==3 or (n==4 and j==2):
            collapse[c]=b[i+2]
        for side in layers[1]:
            if n!=6 or j in (2,3):
                collapse[side[i+2]]=side[i+1]
        for k in range(4):
            r=[a[i+k],b[i+k]];q=[a[i+k+1],b[i+k+1]]
            if i+k==0:r=front
            if i+k+1==4*n:q=rear
            # the exposed steps of a high blade have their own deep blue painted shadow
            edge=k in (0,3)
            h=max(abs(S.v[r[m]][2]-S.v[q[m]][2]) for m in (0,-1))
            ox=.044;w=.83 if n==6 else .65
            yy=[.22,.095,.014,.079,.24]
            def crown(p,v):
                u=(S.v[p][0]-min(S.v[r[0]][0],S.v[q[0]][0]))/(max(S.v[r[-1]][0],S.v[q[-1]][0])-min(S.v[r[0]][0],S.v[q[0]][0]))
                return ox+w*u,v
            v1,v2=yy[k:k+2]
            if edge and not ((j==0 and k==0) or (j==n-1 and k==3)):
                v1,v2=(min(.99,.42+h*.34),.24) if k==0 else (.24,min(.99,.42+h*.34))
            if len(r)>2 or len(q)>2:
                if len(q)>2:r,q=q,r;v1,v2=v2,v1
                for m in range(len(r)-1):
                    d=q[int(m>=(len(r)-1)//2)]
                    F([r[m],r[m+1],d],'slate',[crown(r[m],v1),crown(r[m+1],v1),crown(d,v2)])
                d=r[(len(r)-1)//2]
                F([q[0],q[1],d],'slate',[crown(q[0],v2),crown(q[1],v2),crown(d,v1)])
            elif k in (1,2):
                if k==2:r,q=q,r;v1,v2=v2,v1
                for f in [[r[0],r[1],c],[r[0],c,q[0]],[r[1],q[1],c]]:
                    F(f,'slate',[crown(p,v1 if p in r else v2) for p in f])
            else:F(r+q[::-1],'slate',[crown(p,v1 if p in r else v2) for p in r+q[::-1]])
    # Register exact measured extents, keeping the roots on their original datum.
    S.collapse(collapse)
    V=np.array(S.v)
    for axis,(lo,hi) in enumerate([(min(a[0] for a in sheets),max(a[1] for a in sheets)),(y0,y3),(base,{'a':4.266,'b':2.274,'c':6.689}[kind])]):
        v=V[:,axis];v[:]=lo+(hi-lo)*(v-v.min())/np.ptp(v)
    S.v=V
    return S.finish()

def block(r,i,n=5):
    return i/n,(i+1)/n

def wall(name):
    S=Skin('wall-'+name)
    isend=name=='end';low=name=='low'
    R=random.Random(156+len(name)).uniform
    # Stations in each cap stone. Neither the corners nor the dips are evenly spaced.
    if isend:
        w=1.65;lengths=[1.63,.82,.85];heights=[4.60,4.35,4.39]
    elif low:
        w=2.55;lengths=[1.31,1.17,1.22,1.4];heights=[1.454,1.24,1.52,1.29]
    else:
        w=3.05;lengths=[1.26,1.08,1.35,1.17,1.24];heights=[3.411,3.157,3.395,3.176,3.391]
    n=len(lengths);X=[];Z=[];H=[]
    for j,(le,z) in enumerate(zip(lengths,heights)):
        x=-w+sum(lengths[:j])
        X.extend([x,x+R(.109,.2),x+le-R(.09,.189)])
        Z.extend([min(z,heights[j-1] if j else z)-R(.085,.18),z+R(-.028,.02),z+R(-.046,.02)])
        H.extend([z-.63 if not j else min(z,heights[j-1])-.558,z-.535+R(-.045,.05),z-.54+R(-.04,.04)])
    X.append(w);Z.append(heights[-1]-.134);H.append(heights[-1]-.59)
    m=len(X)
    # pointed arch in the wall end. Extrados, ring, recessed blocking and a stepped springer.
    arc=[(.0,-.27),(.0,.44),(.0,1.25),(.0,1.92),(.06,2.4),(.25,2.96),(.55,3.375),(.93,3.74),(1.41,4.)]
    inn=[(.54,-.27),(.54,.44),(.54,1.25),(.54,1.92),(.59,2.29),(.718,2.672),(.936,2.99),(1.244,3.282),(1.61,3.51)]
    A=[]
    for side in (0,1):
        sign=side*2-1;rows=[]
        for j in range(5 if low else 7):
            row=[]
            for i,(x,z,h) in enumerate(zip(X,Z,H)):
                E=i in (0,m-1);D=i%3==0
                if low:zz=[-1.005,-.036,h,h+.14,z-.115,z]
                else:zz=[-1.005,-.075,1.21 if not isend else 1.41,h-.165,h,h+.11,z-.115,z]
                # Stonework opens slightly at the bed of each cap.
                if low: zz.pop(3)
                elif not isend:zz.pop(3)
                else:zz.pop(3)
                c=j-(len(zz)-3)
                if j==0:depth=.49
                elif j==1:depth=.548
                elif c==-1:depth=.487
                elif c==0:depth=.55
                elif c==1:depth=.543
                elif c==2:depth=.422
                else:depth=.52
                if D:depth-=.042
                if E:depth-=.076
                depth+=R(-.018,.018)
                dx=R(-.03,.03)
                if E:dx=(1 if i==0 else -1)*(.09 if j==len(zz)-1 else R(-.008,.043))
                elif j==len(zz)-1:dx+=(-.032 if i%3==2 else .035 if i%3==1 else 0)
                dz=0 if j==0 else R(-.011,.011) if c==2 else R(-.024,.024)
                row.append(S.pt(x+dx,sign*depth,zz[j]+dz))
            rows.append(row)
        A.append(rows)
    nr=len(rows)
    # Anchor points shared across the outside and return of each quoin
    def coords(ids,side,tag='wall'):
        def point(p):
            x,y,z=S.v[p]
            u=(x+w)/(2*w);u=.017+.966*u
            if side:u=1-u
            if tag=='wall':
                if low:return u,.997-(z+.12)*.351
                return u,.974-(z+.04)/ (4.31 if isend else 3.07)
            return .025+.95*u,.94-(z+.1)/4.3
        return [point(p) for p in ids]
    def body(ids,side):
        S.face(ids,'wall',coords(ids,side))
    def endpanel(ids,level,side):
        a,b,c,d=ids
        if level==0:k='lid';u=.09;v=1;u2=.91;v2=.32
        elif level>=(nr-3 if low else nr-4):
            k='lip';u,u2=block(R,1 if side else 3)
            v,v2=[(.97,.69),(.69,.265),(.265,0)][level-(nr-4)]
            if low:v,v2=[(.98,.14),(.14,.01)][level-(nr-3)]
        else:
            k='lid';u=.134;u2=.86
            v=1.;v2=.003
        S.face(ids,k,rect(u,v,u2,v2))
    for side,L in enumerate(A):
        for j in range(nr-1):
            for i in range(m-1):
                ids=L[j][i:i+2]+L[j+1][i:i+2][::-1]
                if j==0:
                    S.face(ids,'soffit',rect(.02+.94*((i//3)%2)*.46,.96,.02+.94*((i//3)%2+1)*.46,.14))
                elif j<(nr-(3 if low else 4)):
                    if not isend:
                        if i==0 or i==m-2:
                            u,eu=(.005,.134) if (i==0) == (side==1) else (.86,.994)
                            if (i==0)==(side==0):u,eu=eu,u
                            S.face(ids,'lid',rect(u,1,eu,0))
                        else:body(ids,side)
                else:
                    idx=(i//3+(2 if side else 0)+(1 if low else 0))%5
                    u,u2=block(R,idx)
                    f=[0,.125,.889,1];l=i%3
                    span=[.997,.756,.246,.002] if not low else [.997,.24,.001]
                    v=j-(nr-len(span))
                    S.face(ids,'lip',rect(mix(u,u2,f[l]),span[v],mix(u,u2,f[l+1]),span[v+1]))
        if isend:
            # Bands run up the jamb, then around to the surviving tip.
            # Quads between the last impost and the wall ends are filled by triangulation.
            import mathutils
            def stonepoint(p,dep):
                x,z=p
                return S.pt(x,(-1 if not side else 1)*(dep+R(-.008,.008)),z)
            out=[stonepoint(p,.556) for p in arc[1:-1]]
            inside=[stonepoint(p,.439) for p in inn[1:-1]]
            # the final pair is the edge of the broken wall
            out=[L[1][3]]+out+[L[3][-2]]
            inside=[L[1][5]]+inside+[S.pt(1.634,(side*2-1)*.422,3.496)]
            # junction between lower and upper inner masonry patches
            x,y,z=S.v[L[2][-1]]; S.v[L[2][-1]]=(x,y,1.92)
            L[2].append(inside[-1])
            for i in range(len(out)-1):
                ids=out[i:i+2]+inside[i:i+2][::-1]
                if i==0:
                    S.face([ids[0],ids[1],L[1][4]],'rib',[(.523,.99),(.523,0),(.59,.99)])
                    S.face([ids[1],ids[2],L[1][4]],'rib',[(.523,0),(.646,0),(.59,.99)])
                    S.face([ids[2],ids[3],L[1][4]],'rib',[(.646,0),(.646,.99),(.59,.99)])
                elif i<3:S.face(ids,'rib',rect(.525,.99,.645,0))
                else:S.face(ids,'rib',rect(.129*(i-3),.012,.129*(i-2),.98))
            def fill(ids,shadow=False):
                v=[mathutils.Vector((S.v[p][0],S.v[p][2],0)) for p in ids]
                tris=mathutils.geometry.tessellate_polygon([v])
                for tri in tris:
                    a=[ids[i] for i in tri]
                    if shadow:
                        S.face(a,'soffit',[(.241+(S.v[p][0]-.535)*.48, (.978-(S.v[p][2]-1.92)*.60) if shadow==2 else (.992-(S.v[p][2]+.12)*.478)) for p in a])
                    else:body(a,side)
            fill(L[1][:4]+out[1:]+L[3][-3::-1]+[L[2][0]])
            fill(inside[:4]+[L[2][-2]]+L[1][:5:-1],1)
            fill(inside[3:]+[L[2][-2]],2)
            fill([out[-1],L[3][-1],inside[-1]])
    for j in range(nr-1):
        for side in (0,1):
            i=-1 if side else 0
            k=-2 if side and isend and j==2 else i
            l=-2 if side and isend and j+1==2 else i
            ids=[A[0][j][k],A[1][j][k],A[1][j+1][l],A[0][j+1][l]]
            if isend and side and j==2:
                mid=[A[s][2][-1] for s in [0,1]]
                endpanel(ids[:2]+mid[::-1],1,side);ids=mid+ids[2:]
            endpanel(ids,j,side)
    for i in range(m-1):
        idx=(i//3+(1 if low else 0))%5;l=i%3
        u,u2=block(R,idx);f=[0,.14,.86,1]
        S.face(A[0][-1][i:i+2]+A[1][-1][i:i+2][::-1],'paving',rect(mix(u,u2,f[l]),.05,mix(u,u2,f[l+1]),.95))
    S.collapse({})
    return S.finish()

def polygon(S,ids,axes,k,tex):
    from mathutils import Vector,geometry
    pts=[Vector((S.v[p][axes[0]],S.v[p][axes[1]],0)) for p in ids]
    for tri in geometry.tessellate_polygon([pts]):
        a=[ids[i] for i in tri]
        S.face(a,k,[tex(*S.v[p]) for p in a])
def deck(y):return 1.974-(y/6)**2
def bridge():
    S=Skin('arch');P,F=S.pt,S.face
    R=random.Random(2410).uniform
    path=np.array([-6.073,-5.48,-4.94,-4.40,-3.81,-3.19,-2.59,-1.94,-1.28,-.63,0,.63,1.28,1.94,2.59,3.19,3.81,4.4,4.94,5.48,6.073])
    # Eleven unequal stones on each rampart. The reveals eat into the high edge.
    rails=[];arches=[];ends=[[],[]]
    for s in (-1,1):
        L=[]
        for i,y in enumerate(path):
            groove=(i%2==0);last=abs(y)>6
            e=(-1 if y<0 else 1) if last else 0
            j=R(-.011,.017);r=R(.027,.046) if groove else -.016
            h=deck(y);z=h+.539-r+j
            line=[]
            for x,d,zz in [(1.538,-.04*e,h+.208),(1.62,.012*e,h+.275),(1.623-r*.6,.027*e,z-.079),
                           (1.551,-.04*e,z),(1.293,-.039*e,z+.005),(1.207+r*.72,.019*e,z-.078),
                           (1.22,.0,h+.281),(1.254,-.03*e,h+.208),(1.227,-.03*e,h-.0384)]:
                a=R(-.013,.013) if zz>h else 0
                line.append(P(s*(x+a),y+d+a,zz))
            L.append(line)
        rails.append(L)
        for i in range(20):
            ix=(i//2+int(s==1)*2)%5
            u0=ix*.2+.1*(i%2);u1=u0+.1
            # The same coping strip turns over both rounded edges.
            bands=[('honey',u0,u1,.997,.807),('honey',u0,u1,.807,.252),('honey',u0,u1,.252,.062),
                   ('honey',u0,u1,.068,.54),('honey',u0,u1,.068,.264),('honey',u0,u1,.264,.83),('honey',u0,u1,.83,.989),
                   ('wall',.02+(i%10)*.096,.02+(i%10+1)*.096,.0,.084)]
            for j,(key,u,w,v,d) in enumerate(bands):
                F([L[i][j],L[i+1][j],L[i+1][j+1],L[i][j+1]],key,rect(u,v,w,d))
        # Intrados cut as an elliptical barrel, with an inset soffit, rolled arris and dressed voussoirs.
        A=[]
        aa=np.linspace(.112,pi/2,11)
        for i,t in enumerate(list(-aa[::-1])+list(aa)):
            b=sin(t);c=cos(t);h=-1.3+2.60*c
            y=3.6*b
            outer_y=4.285*b
            outer_z=-1.30+3.26*c
            if i in (10,11):outer_z=2.125;outer_y=.52*(-1 if i==10 else 1)
            if i in (0,21):h=outer_z=-1.30
            A.append([P(s*1.292,y,h),P(s*(1.512+R(-.015,.013)),y*1.013,h+.058*c),
                      P(s*(1.571+R(-.024,.02)),outer_y,outer_z)])
        arches.append(A)
        # Stone springing and two spandrels. Continuous wall all the way round to the backs of the parapets.
        for e,d in enumerate((-1,1)):
            sy=d*6.035
            rim=L[e*20]
            # Three turning courses, each dressed around a rounded corner.
            border=[]
            for h,delta in [(-1.30,-.023),(-.52,.025),(.266,-.018)]:
                offset=.09*h+delta
                border.append([P(s*(.945+offset),sy,h),
                    P(s*(1.336+offset),sy,h),P(s*(1.478+offset),d*5.901,h),
                    P(s*(1.484+offset),d*(5.46+delta),h)])
            border.append([rim[-1],rim[-2],rim[0],L[19 if e else 1][0]])
            for j in range(3):
                u=[.01,.405,.59,.99]
                for i in range(3):
                    if i==0 and j==2:
                        aa=border[j][0:2];bb=border[j+1][0:2]
                        F(aa+[bb[0]],'lid',[(u[0],.997),(u[1],.997),(.369,.493)])
                        F([aa[1],bb[1],bb[0]],'lid',[(u[1],.997),(u[1],.497),(.23,.497)])
                    else:
                        F(border[j][i:i+2]+border[j+1][i:i+2][::-1],'lid',rect(u[i],.997,u[i+1],.497 if j!=1 else .003))
            ends[e].append([row[0] for row in border[:3]]+rim)
            I=range(11) if e==0 else range(21,10,-1)
            ids=[row[-1] for row in border[:3]]+[L[i if not e else 20-i][0] for i in range(1,10)]
            ids+=[A[j][2] for j in reversed(list(I))]
            def wt(x,y,z):
                u=(abs(y)-.46)/5.69
                if s*d>0:u=1-u
                return .01+.978*u,.987-(z+1.30)*.273
            polygon(S,ids,(1,2),'wall',wt)
        F([L[9][0],L[10][0],A[10][2]],'wall',[(.48,.076),(.586,.06),(.49,.012)])
        F([L[10][0],A[11][2],A[10][2]],'wall',[(.57,.008),(.661,.076),(.48,.076)])
        F([L[11][0],L[10][0],A[11][2]],'wall',[(.674,.076),(.57,.014),(.66,.012)])
        for i in range(21):
            # Post horn sandstone seal on the keystone.
            j=i%5
            u,w=(.649,.997) if i==10 else (.129*j+.002,.129*(j+1))
            F(A[i][1:]+A[i+1][1:][::-1],'rib',[(u,.895),(u,.004),(w,.004),(w,.895)])
            F(A[i][:2]+A[i+1][:2][::-1],'rib',[(u,.996),(u,.717),(w,.717),(w,.996)])
    for i in range(21):
        d=(i%4)*.25;d1=d+.25
        if i==10:d1+=.05
        if i==11:d+=.05
        if i//4%2:d,d1=1-d,1-d1
        F([arches[0][i][0],arches[1][i][0],arches[1][i+1][0],arches[0][i+1][0]],'soffit',rect(.0,d,1,d1))
    for i in range(20):
        v=(i%5)*.20;h=v+.2
        if i//5%2:v,h=1-v,1-h
        F([rails[0][i][-1],rails[1][i][-1],rails[1][i+1][-1],rails[0][i+1][-1]],'cobbles',rect(0,v,1,h))
    for e in (0,1):
        a,b=ends[e]
        # End walls wrap under the cobbles. Shape the ends of the inner coping separately.
        def face(x,y,z):return (.5+x*.263,.994-(z+1.30)*.332)
        polygon(S,a[:3]+[a[-1],b[-1]]+b[:3][::-1],(0,2),'wall',face)
        for row in (a,b):
            F([row[3],row[4],row[-3],row[-2]],'honey',[(.205,.99),(.21,.794),(.386,.794),(.397,.99)])
            F([row[4],row[5],row[-4],row[-3]],'honey',[(.21,.794),(.213,.21),(.388,.21),(.386,.794)])
            F([row[5],row[6],row[7],row[-4]],'honey',[(.213,.21),(.239,.035),(.366,.035),(.388,.21)])
    return S.finish()

def pier():
    S=Skin('pier')
    R=random.Random(192).uniform
    # Ringed shaft with a flared plinth, upper neck and flat overhanging cap.
    rows=[(-.985,.495),(-.17,.565),(.07,.59),(.46,.574),(.6,.529),(1.21,.542),(1.93,.51),(2.69,.555),(3.39,.52),(3.65,.498),(3.751,.591),(3.899,.621),(3.99,.675),(4.325,.669),(4.445,.56)]
    rings=[]
    for j,(h,d) in enumerate(rows):
        r=[]
        for a in range(4):
            for i in (-1,1):
                l=(d-R(.095,.18))*i;b=-d+R(-.015,.014)
                x,y=[(l,b),(-b,l),(-l,-b),(b,-l)][a]
                r.append(S.pt(x,y,h+(R(-.031,.031) if j not in (0,len(rows)-1) else 0)))
        rings.append(r)
    for j in range(len(rings)-1):
        for i in range(8):
            ids=[row[k%8] for row,k in [(rings[j],i),(rings[j],i+1),(rings[j+1],i+1),(rings[j+1],i)]]
            a=i//2;corner=i%2
            if j==0:
                k='soffit';lo,hi=(.0,.31) if not corner else (.31,.408)
                v,h=1,.18
            elif j<9:
                k='wall'
                # return the texture round the chamfered corners
                u=[.035,.247,.479,.728,.95]
                lo,hi=u[a],u[a+1]
                lo,hi=(lo,hi-.041) if not corner else (hi-.041,hi)
                def tc(p):return .99-(S.v[p][2]+.18)*.253
                S.face(ids,k,[(x,tc(p)) for x,p in zip([lo,hi,hi,lo],ids)])
                continue
            elif j<11:
                k='rib';lo,hi=(.0,.252) if not corner else (.252,.38)
                v,h=[(.994,.7),(.7,.05)][j-9]
            else:
                k='lip';lo,hi=block(R,[3,2,1,4][a])
                lo,hi=(lo+.02,hi-.024) if not corner else (hi-.024,hi+.019 if a!=3 else hi-.085)
                v,h=[(.99,.8),(.8,.192),(.192,.01)][j-11]
            S.face(ids,k,rect(lo,v,hi,h))
    ids=rings[-1]
    S.face(ids,'slate',[(.28+S.v[p][0]*.44,.162+S.v[p][1]*.248) for p in ids])
    return S.finish()

def peat():
    S=Skin('peat');rng=random.Random(27);R=rng.uniform
    n=12
    rings=[]
    for j,(z,r,v) in enumerate([(.006,.733,.994),(.121,.8,.897),(.369,.769,.738),(.48,.723,.624),(.74,.609,.355),(.965,.505,.089),(1.093,.466,.0)]):
        row=[]
        for i in range(n):
            a=2*pi*i/n+.24+j*.043+R(-.043,.041)
            d=r+(R(-.01,.048) if i%2==0 else R(-.048,.004))
            h=z+R(-.027,.027) if j!=0 else z
            row.append(S.pt(d*cos(a),d*sin(a),h))
        rings.append((row,v))
    for j,((a,v),(b,h)) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            l=(i+1)%n
            u,w=(i%6)/6,(i%6+1)/6
            S.face([a[i],a[l],b[l],b[i]],'sods',rect(u,v,w,h))
    top=S.pt(.068,-.044,1.193)
    for i in range(n):
        ids=[rings[-1][0][i],rings[-1][0][(i+1)%n],top]
        S.face(ids,'heath',[(.5+S.v[p][0]*.926,.50+S.v[p][1]*.923) for p in ids])
    S.v=np.array(S.v)
    for i,(l,r) in enumerate([(-.785,.81),(-.812,.815)]):
        v=S.v[:,i];v[:]=l+(r-l)*(v-v.min())/np.ptp(v)
    # The pile sits on the ground and has no underside.
    return S.finish()

def heap():
    S=Skin('heap');R=random.Random(5274).uniform
    n=16
    ring=[]
    angles=[i*2*pi/n+R(-.042,.042) for i in range(n)]
    rough=[R(.917,1.063) for i in range(n)]
    # Three talus lips stepping up to the flat crown
    for j,(r,z) in enumerate([(4.61,-.6),(4.07,.318),(3.68,.55),(3.37,.66),(2.94,1.188),(2.27,1.235),(1.46,2.35),(1.016,2.71)]):
        row=[]
        for i,theta in enumerate(angles):
            a=theta+R(-.038,.034)
            d=r*rough[i]+R(-.125,.125)
            h=z+(0 if j==0 else R(-.043,.043) if j in (4,5,7) else R(-.105,.116))
            if j==6:h+=.185*sin(2*a-.4);d+=.17*sin(3*a+.7)
            if j==7:d+=.13*sin(3*a)
            if i in (1,7,11,12) and j in [1,2]:h+=.108;d+=.109
            row.append(S.pt(d*cos(a),.795*d*sin(a),h))
        ring.append(row)
    for j in range(7):
        for i in range(n):
            q=(i+1)%n;a,b=ring[j:j+2]
            ids=[a[i],a[q],b[q],b[i]]
            if i in (1,6,11,14) and j<3:
                u,w=(.007,.994) if i%2==1 else (.996,.004)
                v,h=[(.995,.444),(.444,.274),(.274,.004)][j]
                S.face(ids,'foot',rect(u,v,w,h));continue
            if j==0:
                k='chips';u=R(.01,.41);w=u+.585;v=1;h=.621
            elif j<3:
                k='chips';u=(i%2)*.5;w=u+.5
                v,h=[(.96,.78),(.78,.61)][j-1]
            elif j==3:
                k='chips';u=(i%2)*.5;w=u+.5;v=.61;h=.28
            elif j==4:
                k='chips';u=(i%3)/3;w=u+.333;v=.42;h=.002
            else:
                k='chips';u=(i%4)*.25;w=u+.25
                if i//4%2:u,w=1-u,1-w
                if i>=8:u,w=.2+.77*u,.2+.77*w
                v,h=[(.979,.392),(.392,.009)][j-5]
            if i//2%2 and j<=3:u,w=1-u,1-w
            if j in (1,2,3):
                shift=.245*(.5+.5*sin(i*.967));u,w=shift+.748*u,shift+.748*w
            S.face(ids,k,rect(u,v,w,h))
    c=S.pt(.066,0,2.796)
    for i in range(n):
        ids=[ring[7][i],ring[7][(i+1)%n],c]
        S.face(ids,'chips',[(.44+S.v[p][0]*.333,.34+S.v[p][1]*.318) for p in ids])
    S.v=np.array(S.v)
    for i,(l,r) in enumerate([(-4.53,4.62),(-3.68,3.458)]):
        v=S.v[:,i];v[:]=l+(r-l)*(v-v.min())/np.ptp(v)
    return S.finish()
