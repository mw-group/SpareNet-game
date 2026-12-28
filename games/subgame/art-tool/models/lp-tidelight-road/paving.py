"""Shared causeway construction. Coordinates in this module are Blender Z-up."""
from math import sin,cos,pi,ceil
from random import Random
from shapes import Sculpture
from mathutils import Vector
from triangulate import good_tris
# Lower edge of the plan is the tile's -Y join. The split patterns match the three routes.
plans=[['HVQ','QVQ','QVV','QHV'],['VVH','QQV','QQQ','QHH'],['VQH','VHQ','HQQ','HVH']]
gardens=[
    {0:[3,6,7],2:[5],6:[1,2,4,5,6]},
    {0:[0,5,7],2:[1,5,7],6:[3,4,5,7]},
    {0:[0,1,4,6],2:[1,2],4:[1],6:[0,4,5]}]
X=[-3.27,-2.19,-1.105,.018,1.098,2.186,3.27]
def pair(a,b,t):return tuple(p+(q-p)*t for p,q in zip(a,b))
def stitch(b,a,c,u,v,k): # match two polylines with unequal numbers of vertices
    i=j=0
    while i+1<len(a) or j+1<len(c):
        if i+1==len(a):step=2
        elif j+1==len(c):step=1
        else:
            d1=(Vector(a[i+1])-Vector(c[j])).length
            d2=(Vector(a[i])-Vector(c[j+1])).length
            if abs(d1-d2)<.0001:step=3
            else:step=1 if d1<d2 else 2
        points=[a[i],c[j]]
        uv=[u[i],v[j]]
        if step&2:
            j+=1;points.append(c[j]);uv.append(v[j])
        if step&1:
            i+=1;points.append(a[i]);uv.append(u[i])
        b.face(points,k,uv)

class Causeway:
    def __init__(self,b,seed,start=-4,end=4,broken=0):
        self.b=b;self.seed=seed; self.rng=Random(336+seed+broken*42)
        self.lo=start;self.hi=end;self.cut=broken
        self.big=not broken
        self.n=8 if self.big else 2
        self.spots=gardens[seed] if self.big else {}
        self.knots={}
        for i,x in enumerate(X):
            for j in range(self.n+1):
                y=start+(end-start)*j/self.n
                px=x
                if i not in (0,6) and 0<j<self.n:
                    px+=self.rng.uniform(-.062,.062)
                if j not in (0,self.n):
                    y+=self.rng.uniform(-.059,.059)
                elif self.cut and abs(y)<3 and i not in (0,6):
                    y+=self.rng.uniform(-.046,.016)*self.cut
                self.knots[i,j]=(px,y,[-.035,-.038,-.031][self.seed])
        self.edges={}
        for i in range(7):
            for j in range(self.n):
                a,c=self.knots[i,j],self.knots[i,j+1]
                if j in self.spots.get(i,[]):
                    self.patch(i,j,a,c)
                else:
                    for d in (-1,1):self.edges[i,j,d]=[a,c]
    def patch(self,i,j,a,c):
        # Grow a bank of thrift out of an aperture between the stones.
        b=self.b
        b.mat='wax'
        outside=i in (0,6)
        aa,cc=a,c
        low,highlim=[(-2.886,3.888),(-3.405,3.686),(-3.681,2.643)][self.seed]
        if a[1]<low:a=pair(a,c,(low-a[1])/(c[1]-a[1]))
        if c[1]>highlim:c=pair(a,c,(highlim-a[1])/(c[1]-a[1]))
        high=self.rng.uniform(.101,.158) if outside else self.rng.uniform(.066,.121)
        xx=self.rng.uniform(.192,.274) if outside else self.rng.uniform(.100,.138)
        left,right=(0,xx) if i==0 else (-xx,0) if i==6 else (-xx,xx)
        t=[0,.253,.506,.747,1]
        tracks=[[],[],[],[],[]]
        for l,y in enumerate(t):
            x,Y,z=pair(a,c,y)
            w=[0,.66,1,.73,0][l]
            for k,u in enumerate([0,.19,.50,.84,1]):
                if not w:p=a if l==0 else c
                else:
                    h=[0,.78,1.,.74,0][k]*self.rng.uniform(.73,1.14)
                    p=(x+(left+(right-left)*u)*w,Y+self.rng.uniform(-.009,.009),min([.155,.159,.164][self.seed],z+(high-z)*w**.7*h))
                tracks[k].append(p)
        for d,k in [(-1,0),(1,4)]:
            self.edges[i,j,d]=([aa] if a!=aa else [])+tracks[k]+([cc] if c!=cc else [])
        m=self.rng.uniform(.0,.475)
        for s in range(4):
            for k in range(4):
                inds=[(k,s),(k,s+1),(k+1,s+1),(k+1,s)]
                if s==0:inds.pop(3)
                if s==3:inds.pop(2)
                b.face([tracks[q][l] for q,l in inds],'moss',[(m+t[l]*.51,.5 if l in (0,4) else q/4) for q,l in inds])
        b.mat='solid'
    def vertical(self,i,j,J,d):
        out=[]
        for n in range(j,J):out+=self.edges[i,n,d][:-1]
        return out+[self.knots[i,J]]
    def horizontal(self,i,I,j):
        return [self.knots[n,j] for n in range(i,I+1)]
    def flag(self,i,j,I,J,tex,flip=False):
        r=self.rng
        a=self.horizontal(i,I,j)
        c=self.vertical(I,j,J,-1)
        d=self.horizontal(i,I,J)[::-1]
        e=self.vertical(i,j,J,1)[::-1]
        center=pair(pair(a[0],a[-1],.5),pair(d[0],d[-1],.5),.5)
        w=X[I]-X[i];h=(self.hi-self.lo)*(J-j)/self.n
        def rot(u,v):
            if I-i<J-j:u,v=1-v,u
            if tex=="p5" and i>2:u=1-u
            if flip:u,v=1-u,1-v
            return u,1-v
        def con(x,y,z):return x,y,z
        height=r.uniform(.024,.043)
        inner=[]; coords=[]
        for m,edge in enumerate((a,c,d,e)):
            # Local bevel tangent on each side of each flagstone. The side with a plant
            # follows the footprint exactly, leaving both surfaces outside the joint.
            def loc(u,v):return rot(*[(u,v),(1-v,u),(1-u,1-v),(v,1-u)][m])
            tl,tr=edge[0],edge[-1]
            length,depth=(w,h) if m%2==0 else (h,w)
            def frac(p):return (p[m%2]-tl[m%2])/(tr[m%2]-tl[m%2])
            def mitre(p,q,v):
                u=frac(p)
                x,y,z=p
                dx,dy=[(q,v),(-v,q),(-q,-v),(v,-q)][m]
                return (x+dx,y+dy,z),u+q/length
            lower=[];upper=[];us=[];vs=[]
            for n,p in enumerate(edge):
                side=1 if n==0 else -1 if n==len(edge)-1 else 0
                disp=r.uniform(.090,.147)
                if side:
                    nbr=edge[n+side]
                    if m%2 and abs(p[1]-nbr[1])<.44:
                        A,u=mitre(pair(p,nbr,.28),0,.035)
                        D,s=mitre(pair(p,nbr,min(.81,.13/abs(p[1]-nbr[1]))),0,.085 if abs(p[1]-nbr[1])>.13 else .058)
                    else:
                        A,u=mitre(p,side*disp,.036)
                        D,s=mitre(p,side*(disp+.056),.094)
                else:
                    A,u=mitre(p,0,r.uniform(.028,.046))
                    D,s=mitre(p,0,r.uniform(.079,.12))
                lower.append((*A[:2],height-r.uniform(.042,.061)))
                upper.append((*D[:2],height-r.uniform(.000,.014)))
                us.append(loc(u,.023))
                bow=0 if m%2==0 else abs(D[0]-pair(tl,tr,s)[0])
                vs.append(loc(s,.046+.012*(1-2*s)**2+.52*max(0,bow-.095)/depth))
            outer=[loc(frac(p),0) for p in edge]
            for n in range(len(edge)-1):
                self.b.face([edge[n],edge[n+1],lower[n+1],lower[n]],tex,[outer[n],outer[n+1],us[n+1],us[n]])
            inner+=list(zip(lower,upper))
            coords+=list(zip(us,vs))
        for l,(A,D) in enumerate(inner):
            n=(l+1)%len(inner)
            C,E=inner[n]
            u,v=coords[l]
            s,t=coords[n]
            self.b.face([A,C,E,D],tex,[u,s,t,v])
        ring=[Vector((d[0],d[1],0)) for a,d in inner]
        for tri in good_tris(ring):
            self.b.face([inner[k][1] for k in tri],tex,[coords[k][1] for k in tri])
        for n,pt in enumerate([a[0],c[0],d[0],e[0]]):
            k=sum(len(edge) for edge in [a,c,d,e][:n])
            self.b.face([inner[k-1][0],pt,inner[k][0]],tex,[coords[k-1][0],rot(*[(0,0),(1,0),(1,1),(0,1)][n]),coords[k][0]])
    def deck(self):
        pat=plans[self.seed] if self.big else ['HVQ'] if self.cut<0 else ['HQH']
        marks=[{(0,2):'p5',(2,0):'p0'},{(1,1):'p0',(0,3):'p5'},{(2,1):'p5',(1,0):'p0'}][self.seed] if self.big else {}
        for y,row in enumerate(pat):
            for x,shape in enumerate(row):
                i,j=x*2,y*2
                if shape=='Q':
                    val=marks.get((x,y),'p'+str(self.rng.choice([2,4]) if x!=1 else self.rng.choice([1,3])))
                    self.flag(i,j,i+2,j+2,val,x==2 and val!='p5')
                elif shape=='H':
                    for v in range(2):
                        sel=[2,4] if x!=1 else [0,1]
                        self.flag(i,j+v,i+2,j+v+1,'s'+str(sel[(x+y+self.seed+v)%len(sel)]),x==2)
                else:
                    for u in range(2):
                        idx=([3,5] if i+u in (0,5) else [0,1])[(x+y+self.seed+u)%2]
                        self.flag(i+u,j,i+u+1,j+2,'s'+str(idx),bool(u))
    def rail(self,sign):
        b=self.b;r=self.rng
        edge=self.vertical(6 if sign>0 else 0,0,self.n,sign)
        breaks=[-4,-2.57,-1.72,0,1.72,2.57,4] if self.big else [self.lo,self.hi]
        sections=[]
        for seg,(l,h) in enumerate(zip(breaks,breaks[1:])):
            typ='star' if seg in (1,4) else 'c'+str((seg+self.seed+(sign==1))%2)
            D=h-l
            lev=.279 if typ=='star' else r.uniform(.243,.28)
            pp=[]
            for t in ([0,.076,D-.076,D] if typ=='star' else [0,.091,.50*D,D-.091,D]):
                y=l+t
                end=t==0 or t==D
                if end and t==0 and seg>0:
                    pp.append(sections[-1])
                    continue
                if end and (abs(y-self.lo)<.01 or abs(y-self.hi)<.01):
                    y+=.024 if t==0 else -.024
                z=.163 if end else lev
                ox=3.724 if end else r.uniform(3.76,3.785)
                ix=3.36 if end else r.uniform(3.303,3.326)
                x=3.687 if end else 3.705
                if (seg==0 and t==0) or (seg==len(breaks)-2 and t==D):x=3.685
                profile=[(3.311,-.023),(ix,z-.062),(ix+.063,z-.004),(ox-.063,z),(ox,z-.062),(ox-.023,-.057),(x,-.109)]
                if self.big and end and abs(y-(-1.72 if sign>0 else 1.72))<.01:
                    pen=[3.508,3.462,3.466][self.seed]
                    profile[1]=(pen,.136)
                    profile[2]=(pen+.038,.165)
                P=[(sign*X,y,Z) for X,Z in profile]
                pp.append(P)
                sections.append(P)
            for i in range(len(pp)-1):
                a,c=pp[i:i+2]
                def U(p):return max(0,min(1,(p[0][1]-l)/D))
                u,v=U(a),U(c)
                for k in range(6):
                    if k==0 and max(abs(a[1][0]),abs(c[1][0]))>3.415:
                        w,s=(a,c) if abs(a[1][0])>3.415 else (c,a)
                        m=pair(pair(s[0],s[1],.54),w[1],.12)
                        mid=pair(w[0],w[1],.52)
                        mid=mid[0],mid[1],[.155,.159,.164][self.seed]
                        b.mat='wax'
                        left=.25 if w==a else .75
                        b.face([w[0],mid,m,s[0]],'moss',[(.47,.50),(.57,.50),(.57,left),(.47,left)])
                        b.face([mid,w[1],m],'moss',[(.57,.50),(.665,.5),(.57,left)])
                        b.mat='solid'
                        b.face([m,w[1],s[1]],'wave',[(.34,.6),(.30,.10),(.35,.10)])
                        b.face([s[0],m,s[1]],'wave',[(.35,.96),(.34,.6),(.35,.10)])
                    elif k in [1,2,3]:
                        vv=[0,0,.082,.919,1]
                        b.face([a[k],a[k+1],c[k+1],c[k]],typ,[(u,vv[k]),(u,vv[k+1]),(v,vv[k+1]),(v,vv[k])])
                    else:
                        z,Z=[(.97,.06),(.07,.88),(.88,1)][[0,4,5].index(k)]
                        f=0 if typ=='star' else (.42 if seg%2 else .20)
                        m=(.29 if typ=='star' else .57)
                        b.face([a[k],a[k+1],c[k+1],c[k]],'wave',[(f+u*m,z),(f+u*m,Z),(f+v*m,Z),(f+v*m,z)])
        def along(p):return (p[1]-self.lo)/(self.hi-self.lo)
        strip=[s[0] for s in sections]
        stitch(b,edge,strip,[(along(p),1) for p in edge],[(along(p),.93) for p in strip],'wave')
        # Return across each end of the coping with a sunlit cut face.
        for i in [0,-1]:
            A=edge[i]
            P=sections[i]
            q=[A]+P+[(A[0],P[0][1],-.109)]
            b.poly(q,'c0',[(.04+.78*(abs(x)-3.26),.61-z*2.15) for x,y,z in q])
        return self.longwall([s[-1] for s in sections],sign)
    def longwall(self,upper,sign):
        b=self.b
        def frac(p):return (p[1]-self.lo)/(self.hi-self.lo)
        def lip(z,x,num):
            return [(sign*(x+(.0 if t==0 or t==num else .042*sin(t*1.94)+(.041 if t%2 else -.022))),self.lo+.024+(self.hi-self.lo-.048)*t/num,z) for t in range(num+1)]
        N=10 if self.big else 3
        lower=lip(-.664,3.67,N)
        m=.999 if self.big else .205
        def tex(pp,v):return [(frac(p)*m,v) for p in pp]
        stitch(b,upper,lower,tex(upper,0),tex(lower,.376),'wall')
        for z,x,v,V in [(-1.112,3.643,.376,.678),(-1.55,3.587,.678,1)]:
            final=lip(z,x,N)
            for n in range(N):
                b.band(lower,final,n,n+1,'wall',n/N*m,(n+1)/N*m,v,V)
            lower=final
        return lower
    def wall(self,j,sign):
        # Coursing under each end of the deck. Leave a full 8 m pitch along the path.
        b=self.b
        row=self.horizontal(0,6,j)
        y=row[0][1]-.024*sign
        broken=self.cut==sign
        lip=[(-3.685,y,-.109)]+[(x,Y-.024*sign,-.109) for x,Y,z in row]+[(3.685,y,-.109)]
        for i in range(6):
            b.face([row[i],row[i+1],lip[i+2],lip[i+1]],'rubble',[(i/6,.43),((i+1)/6,.43),((i+1)/6,.98),(i/6,.98)])
        lengths=[(x+3.685)/7.37 for x,Y,z in lip]
        if not broken:
            # End cap tapers inward just below the join plane.
            old=lip; v=0
            for z,x,V in [(-.664,3.67,.376),(-1.112,3.643,.678),(-1.55,3.587,1)]:
                new=[((2*t-1)*x,y,z) for t in lengths]
                for i in range(len(old)-1):b.band(old,new,i,i+1,'wall',lengths[i],lengths[i+1],v,V)
                old=new;v=V
            return old
        return self.rupture(lip,y,sign)
    def rupture(self,lip,y,sign):
        # Split the two exposed ends into seven irregular interlocking noses.
        b=self.b;r=self.rng
        rings=[]
        for i in range(7):
            box=[]
            depth=([.41,.655,.36,.599,.483,.681,.59] if sign>0 else [.612,.481,.54,.679,.44,.38,.66])[i]
            top=([-.49,-.25,-.484,-.392,-.57,-.31,-.25] if sign>0 else [-.527,-.303,-.4,-.255,-.539,-.353,-.45])[i]
            bottom=top-r.uniform(.355,.492)
            tilt=r.uniform(-.25,.29)
            yaw=r.uniform(-.37,.38)
            for t in [0,r.uniform(.075,.208),r.uniform(.61,.81),r.uniform(.868,.94),1]:
                u=(i+t+.139*sin((i+t)*3.19+sign*1.2)*sin((i+t)*pi/7))/7
                value=0 if t in (0,1) else sin(pi*t)**.45
                end=u==0 or u==1
                peak=max(.0,min(r.uniform(.925,1.04),value*1.29))
                a=0 if end else .048
                h=(r.uniform(-.044,.044)+tilt*(t-.45))*peak
                thrust=min(.665,depth+peak*(t-.5)*yaw)
                cross=[(-.109 if end else -.18,3.685,a+peak*.024),
                       (-.664+(.664+top)*peak+h,3.67,a+thrust*peak*.22),
                       (-.78+(.705+top)*peak+h,3.68,a+thrust*peak*.89),
                       (-.94+(.94+bottom)*peak+h,3.685,a+thrust*peak),
                       (-1.112+(1.00+bottom)*peak+h,3.643,a+thrust*peak*.56),
                       (-1.55,3.587,0)]
                q=[((u*2-1)*x,y+sign*o,z) for z,x,o in cross]
                if end:q.pop(3);q.pop(2)
                box.append(q)
                if t!=1 or i==6:rings.append(q)
            for j in range(4):
                left,right=box[j:j+2]
                ss=[0,.13,.73,.948,1]
                U=(i%4+ss[j])*.25
                V=(i%4+ss[j+1])*.25
                if len(left)<6 or len(right)<6:
                    def coord(p):return [((p[0]+3.685)/7.37,min(1,(-.109-p[2])/1.441))]
                    stitch(b,left,right,[coord(p)[0] for p in left],[coord(p)[0] for p in right],'wall')
                else:
                    f=(i%5)*.2
                    for k in range(5):
                        if k==0:
                            b.face([left[k],left[k+1],right[k+1],right[k]],'wall',[(f+ss[j]*.2,0),(f+ss[j]*.2,.37),(f+ss[j+1]*.2,.37),(f+ss[j+1]*.2,0)])
                        elif k==1:
                            b.face([left[k],left[k+1],right[k+1],right[k]],['s2','s4','s3','s5'][i%4],[(ss[j],.962),(ss[j],.04),(ss[j+1],.04),(ss[j+1],.962)])
                        elif k<4:
                            hh=[0,0,.104,.881,.996]
                            b.face([left[k],left[k+1],right[k+1],right[k]],'rubble',[(U,hh[k]),(U,hh[k+1]),(V,hh[k+1]),(V,hh[k])])
                        else:
                            b.face([left[k],left[k+1],right[k+1],right[k]],'wall',[(f+ss[j]*.2,.646),(f+ss[j]*.2,1),(f+ss[j+1]*.2,1),(f+ss[j+1]*.2,.646)])
        top=[q[0] for q in rings]
        # Shared corner at either end.
        def st(p,v):return ((p[0]+3.685)/7.37,v)
        b.face([lip[0],lip[1],top[1]],'rubble',[st(lip[0],0),st(lip[1],0),st(top[1],.19)])
        stitch(b,lip[1:-1],top[1:-1],[st(p,0) for p in lip[1:-1]],[st(p,.19) for p in top[1:-1]],'rubble')
        b.face([lip[-2],lip[-1],top[-2]],'rubble',[st(lip[-2],0),st(lip[-1],0),st(top[-2],.19)])
        return [q[-1] for q in rings]
    def build(self):
        self.deck()
        a,c=self.rail(-1),self.rail(1)
        south,north=self.wall(0,-1),self.wall(self.n,1)
        x=self.lo+.024;y=self.hi-.024
        z=-1.55
        B=self.b
        # Lowest visible tide course closes into a recessed dark soffit.
        perimeter=south[:-1]+c[:-1]+north[:0:-1]+a[:0:-1]
        mid=(0,(x+y)/2,z)
        def tex(p):return (.5+.132*p[0],.02+.96*(p[1]-x)/(y-x))
        for i,p in enumerate(perimeter):
            q=perimeter[i-1]
            B.face([q,p,mid],'deep',[tex(q),tex(p),tex(mid)])
def road(n):
    b=Sculpture()
    if n=='roadHole':
        Causeway(b,1,-4,-2.3,1).build()
        Causeway(b,1,2.3,4,-1).build()
    else:Causeway(b,int(n[-1])).build()
    return b
