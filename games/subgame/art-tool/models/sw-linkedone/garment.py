"""Continuous tapered loop construction. Atlas coordinates are in pixels from top left."""
from controls import *
def wt(n,m,f):return {n:1-f,m:f}
class Skin:
    def __init__(self):
        self.V=[];self.faces=[];self.weights=[];self.uv=[];self.tags=[]
        self.tag=''
    def point(self,p,w):
        self.V.append(p);self.weights.append([w.get(n,0) for n in bones]);self.tags.append(self.tag)
        return len(self.V)-1
    def tri(self,a,uv):
        self.faces.append(a);self.uv.append(uv)
    def quad(self,a,uv):
        p=[self.V[j] for j in a]
        if np.linalg.norm(p[0]-p[2])>np.linalg.norm(p[1]-p[3]):
            a=a[1:]+a[:1];uv=uv[1:]+uv[:1]
        for k in [1,2]:self.tri([a[0],a[k],a[k+1]],[uv[0],uv[k],uv[k+1]])
    def band(self,a,b,ua,ub,skip=()):
        i=j=0
        while i<len(a) or j<len(b):
            q=(i+1)/len(a);r=(j+1)/len(b)
            A=a[i%len(a)];B=b[j%len(b)]
            if abs(q-r)<.5/min(len(a),len(b)):
                if i not in skip:self.quad([A,a[(i+1)%len(a)],b[(j+1)%len(b)],B],[ua[i],ua[i+1],ub[j+1],ub[j]])
                i+=1;j+=1
            elif q<r:
                self.tri([A,a[(i+1)%len(a)],B],[ua[i],ua[i+1],ub[j]]);i+=1
            else:
                self.tri([A,b[(j+1)%len(b)],B],[ua[i],ub[j+1],ub[j]]);j+=1
    def strip(self,a,b,rect,y0,y1,skip=()):
        x,y,w=rect
        uv=lambda r,t:[(x+w*i/len(r),y+t) for i in range(len(r)+1)]
        self.band(a,b,uv(a,y0),uv(b,y1),skip)
    def cap(self,a,rect,t,h,end):
        x,y,w=rect
        for i,A in enumerate(a):
            self.tri([A,a[(i+1)%len(a)],end],[(x+w*i/len(a),y+t),(x+w*(i+1)/len(a),y+t),(x+w*(i+.5)/len(a),y+t+h)])
    def finish(self):
        self.V=np.array(self.V);self.uv=np.array(self.uv);self.W=np.array(self.weights);self.tags=np.array(self.tags)
        assert np.allclose(self.W.sum(axis=1),1)
        edges={}
        for i,(a,b,c) in enumerate(self.faces):
            for m,n in [(a,b),(b,c),(c,a)]:edges.setdefault(tuple(sorted([m,n])),[]).append((i,m<n))
        for e,l in edges.items():assert len(l)==2,(e,l)
        flip={0:False};Q=[0]
        for i in Q:
            a,b,c=self.faces[i]
            for m,n in [(a,b),(b,c),(c,a)]:
                for j,d in edges[tuple(sorted([m,n]))]:
                    if j==i:continue
                    rev=flip[i]^(d==(m<n))
                    if j in flip:assert rev==flip[j]
                    else:flip[j]=rev;Q.append(j)
        assert len(Q)==len(self.faces)
        self.F=np.array(self.faces);ids=np.array([flip[i] for i in range(len(Q))])
        self.F[ids]=self.F[ids,::-1];self.uv[ids]=self.uv[ids,::-1]
        if np.linalg.det(self.V[self.F]).sum()<0:self.F=self.F[:,::-1];self.uv=self.uv[:,::-1]
        print('mesh',len(self.V),'vertices,',len(self.F),'triangles',self.V.min(0),self.V.max(0))
        return self
    def deform(self,rig):
        return np.einsum('ijk,ik->ij',np.einsum('ij,jkl->ikl',self.W,rig.palette()),np.c_[self.V,np.ones(len(self.V))])
def create():
    m=Skin()
    trunk=[];m.tag='coat'
    # The centre spine sinks below the two turned up edges of the split.
    for i,(y,x,z,w,depth,low,t) in enumerate([
        (-523,-3,303,76,77,78,0),(-467,-3,301,171,111,125,20),
        (-381,-4,281,209,157,154,45),(-278,-10,238,188,157,152,71),
        (-194,-18,204,155,132,155,94),(-124,-12,165,143,116,145,116),
        (-48,-9,135,168,113,135,138),(38,0,126,192,128,124,161),(99,4,116,179,103,111,180)]):
        a=[]
        for j in range(12):
            if i==2 and j in (3,9):
                a.append(None);continue
            q=j*pi/6;u,g=sin(q),-cos(q)
            p=v(x+w*u,y,z+g*(depth if g>0 else low))
            if i in (1,2,3,4,5,6,7,8):
                p+=v(3*sin(i*7+j),u*([0,11,18,5,-12,-17,14,14,7][i]),-14*u*cos(i*.68)+5*sin(j*7+i))
                if j==6:p+=v(13*sin(1.5*i),0,-[0,1,31,37,27,16,10,5,0][i])
                if j in (5,7):p+=v(-14*u,0,[0,11,19,28,9,13,8,19,6][i]+8*sin(i+j))
                if j in (3,9) and i in (4,6,7):p+=v(u*(15+19*sin(i*4+j)),(i-4)*6,10)
                if i==7 and j in (4,7,9):p+=v(17*u,20,19)
                if i==8 and j in (4,7,9):p+=v(-10*u,14,-11)
            p[2]=max(0,p[2])
            if i<=1:r=wt('chest','neck',.83 if i==0 else .12)
            elif i<=5:r=wt('chest','spine',[0,0,0,.34,.83,.9][i])
            else:r=wt('spine','hips',.84 if i==6 else 1)
            if i in [1,2,3] and 2<=j%6<=4:
                k='L' if j<6 else 'R'
                f=[0,.43,.78,.31][i]*(1 if j%6==3 else .79)
                r={n:b*(1-f) for n,b in r.items()};r['shoulder'+k]=f
            a.append(m.point(p,r))
        if i:m.strip(trunk[-1],a,(5,5,244),last,t,[2,3,8,9] if i in [2,3] else [])
        trunk.append(a);last=t
    bridge=m.point(v(4,119,109),{'hips':1})
    # The veil spreads at the chin and collapses in narrow, unequal points.
    m.tag='veil';rows=[trunk[0]]
    for i,(y,x,z,w,up,down) in enumerate([(-548,-8,247,86,154,157),(-617,-19,228,105,190,201),(-692,-24,234,92,171,161),(-747,-16,243,69,137,116)]):
        a=[]
        for j in range(12):
            q=j*pi/6;u,g=sin(q),-cos(q)
            p=v(x+w*u,y,z+(up if g>0 else down)*g)
            p+=v(-7*g+6*sin(i+j),8*u,8*u-5*cos(3*q))
            if j in (0,1,2,10,11):
                p+=v((-1 if j<6 else 1)*(2*i),[0,8,-12,3,-5][j if j<3 else j-7],0)
                p[2]=[[170,97,168,135,142],[95,49,151,98,39],[150,13,156,185,81],[181,124,190,172,152]][i][j if j<3 else j-7]
            if j in [1,11] and i>0:p+=v(8 if j==1 else -11,-6*i,0)
            if i==3 and j==2:p+=v(13,-7,0)
            if i==3 and j==10:p+=v(-12,-6,0)
            a.append(m.point(p,wt('neck','head',[.77,1,1,1][i])))
        rows.append(a)
    tip=m.point(v(-23,-770,256),{'head':1})
    # two halves flattened over the brow and the nape
    def disk(r,back=False):
        return [(319+129*back+sin(j*pi/6)*r*.96,66+cos(j*pi/6)*r) for j in range(13)]
    m.band(rows[0],rows[1],disk(20,1),disk(41,1))
    m.band(rows[1],rows[2],disk(41,1),disk(60,1))
    m.band(rows[2],rows[3],disk(60),disk(46))
    m.band(rows[3],rows[4],disk(46),disk(28))
    for i,j in enumerate(rows[4]):m.tri([j,rows[4][(i+1)%12],tip],[disk(28)[i],disk(28)[i+1],(319,66)])
    # Pinch three tips out of the bottom return of the veil.
    for ring,j,down,pull in [(3,11,86,-20),(4,0,101,-19),(2,1,49,2)]:
        b,c=rows[ring][j],rows[ring][(j+1)%12]
        p=.48*m.V[b]+.52*m.V[c]+v(0,pull,-down)
        new=m.point(p,{'head':1})
        for z,tri in enumerate(m.faces[:]):
            if b not in tri or c not in tri:continue
            i,j=tri.index(b),tri.index(c)
            uv=m.uv[z]
            mid=(np.array(uv[i])+uv[j])*.5
            t=tri.copy();u=uv.copy()
            t[i]=new;u[i]=mid
            m.tri(t,u)
            tri[j]=new;uv[j]=mid
    for k,s in sides.items():
        idx=lambda j:(s*j)%12
        t=trunk
        leg(m,k,s,[t[-1][idx(j)] for j in range(7)]+[bridge])
        arm(m,k,s,[t[i][idx(j)] for i,j in [(2,2),(1,2),(1,3),(1,4),(2,4),(3,4),(3,3),(3,2)]])
    return m.finish()
def leg(m,k,s,prev):
    l,n,f=['%s%s'%(a,k) for a in ['leg','shin','foot']]
    H,K=bones[l][1:];D=bones[n][2]
    rect=(5 if s>0 else 150,196,134)
    last=0;m.tag=l
    # outside two vertices of each knee are thrown away from its axis
    for i,(distance,w,b,z,c,t) in enumerate([
        (144,86,95,104,8,20),(224,73,91,99,8,45),(318,69,73,81,8,74),
        (371,74,73,75,8,93),(429,61,74,73,8,109),(469,67,67,68,8,124),
        (491,43,48,53,6,134),(552,48,54,54,6,158),(656,33,39,56,6,190),
        (674,52,58,61,6,200),(745,54,56,64,6,226),(759,36,44,65,6,234),
        (802,40,69,70,6,251),(864,44,42,42,6,275),(920,53,31,31,6,296)]):
        if i<6:
            u=(distance-33)/360;P=H+(K-H)*u
            if i>=4:P=K+(D-K)*(distance-393)/369
            r=wt(l,n,[0,0,.035,.38,.84,1][i])
            if i==0:r=wt('hips',l,.47)
            direction=unit(K-H)
        elif i<=11:
            P=K+(D-K)*(distance-393)/369
            r=wt(n,f,[0,0,0,0,.08,.36][i-6])
            direction=unit(D-K);m.tag=n
        else:
            P=D+(bones[f][2]-D)*[.15,.53,.93][i-12]
            r=wt(n,f,.88 if i==12 else 1)
            direction=unit(bones[f][2]-D);m.tag=f
        out=s*unit(np.cross(direction,Z))
        if i in (11,12):out=unit(out+v(s,-.13,0))
        P[2]=z
        a=[]
        for j in range(c):
            q=j*pi*2/c;u,g=sin(q),-cos(q)
            if c==6:u*=1.12
            p=P+w*u*out+(b*g)*Z
            if i==12:p[2]-=11*max(0,g)
            if i in (13,14):
                p+=Z*max(g,0)*(-7 if i==13 else -10)
                p+=out*(6*u if i==13 else -5*u)
                p+=direction*(8*u if i==14 else 0)
            if i==10:p+=v(2*u,6*cos(q*3+s),-4)
            if i==14:
                p+=direction*(9*abs(u)+13*max(0,g))
                p[2]-=13*max(g,0)
            if i==10:p+=direction*(5*cos(3*q+1))
            if i<6:
                p+=v(u*s*(5+8*cos(i*3+j+s)),12*sin(i+j*4+s),9*sin(i*6+j*3+s))
                if i==5:
                    p+=v(s*u*6,17*(j%2),7*g*(j%2))
                if i==1 and j==2:p+=v(s*19,17,6)
                if i==2 and j==4:p+=v(s*-5,11,10)
                if i==1 and j==4:p[2]-=16
                if i==0 and j==6:p[0]=s*16;p[1]=169
                if i==0 and j==7:p[0]=s*39;p[1]=164
            if i in (9,10,11):
                p+=v(2*u,(8 if i==9 else 4)*sin(q+s*.37),4*g*cos(q*2+s))
            if i>=12:
                p+=v(-s*7*g,-s*9*u if i==14 else 0,-9*abs(u) if i==14 else 0)
            p[2]=max(0,p[2])
            a.append(m.point(p,r))
        m.strip(prev,a,rect,last,t);prev=a;last=t
    toe=bones[f][2]+unit(direction)*26+v(-8*s,0,2)
    tip=m.point(toe,{f:1})
    x,y,w=rect
    for j in range(6):
        m.tri([a[j],a[(j+1)%6],tip],[(x+j*w/6,y+last),(x+(j+1)*w/6,y+last),(x+(67 if 1<=j<=4 else (j+.5)*w/6),y+311)])
def arm(m,k,s,prev):
    n,l,h=['%s%s'%(a,k) for a in ['arm','fore','hand']]
    A,E=bones[n][1:];W=bones[l][2]
    U=unit(E-A);F=unit(W-E)
    rect=(295 if s>0 else 406,196,100)
    last=0;m.tag=n
    for i,(d,w,b,c,t) in enumerate([(61,95,110,8,26),(135,86,95,8,52),(167,44,48,6,65),
        (249,42,45,6,93),(307,36,40,6,128),(361,30,32,6,144),(455,34,39,6,159),
        (548,30,32,6,173),(623,40,43,6,196),(699,35,35,6,230),(845,23,27,6,261),(918,26,24,6,277)]):
        P=A+U*d if d<453 else E+F*(d-453)
        if i==0:P+=v(0,0,-10)
        if i==1:P+=v(0,0,-15)
        if i==3:P-=Z*11
        if i==8:P+=Z*6
        if i==9:P+=X*s*8-Z*10
        direction=unit(U*(1-[0,0,0,0,0,.00,.5,1.,1,1,1,1][i])+F*[0,0,0,0,0,.00,.5,1.,1,1,1,1][i])
        if i==11:direction=unit(direction+v(-s*.35,-1,0))
        cross=s*unit(np.cross(direction,Z));up=unit(np.cross(cross,direction))*s
        a=[]
        if i<3:r=wt('shoulder'+k,n,[.48,.92,.97][i])
        elif i<=9:r=wt(n,l,[0,0,.005,.5,.995,1,1][i-3])
        else:r=wt(l,h,.58 if i==11 else 0)
        if d>453:m.tag=l
        for j in range(c):
            q=j*2*pi/c;u,g=sin(q),-cos(q)
            if c==6:u*=1.13
            p=P+cross*w*u+up*b*g
            if i==0:p+=v(0,0,-24*(1-g)/2)+direction*(11*sin(2*q+s))
            if i==1:p+=direction*(21*sin(3*q+s)+14*-g-(13 if j==3 else 0)+(17 if j==4 else 0))+v(0,0,-54*(1-g)/2 + 23*sin(2*q+s*.8))
            if i==1 and j in (0,2,6):
                p+=v(s*10,(-1 if j==2 else 1)*7,-34 if not j else -19)
            if i==2:p+=direction*(9*sin(2*q+s)+14*-g)
            if i in (5,6,7):
                # Tighten the inside crook at the elbow
                inward=unit(F-U)
                x=(p-P)@inward
                if i==6:p+=inward*(.16*x if x>0 else .32*x)+unit(U-F)*(-10)
                elif x<0:p+=inward*x*.23+unit(F-U)*(-15)

                elif x>0:p-=inward*x*.22
            a.append(m.point(p,r))
        m.strip(prev,a,rect,last,t);prev=a;last=t
    hand(m,k,s,prev,W,rect)
def hand(m,k,s,prev,W,armrect):
    m.tag=h='hand'+k
    def pt(p):return m.point(p,{h:1})
    U=unit(v(-s*(.48 if s>0 else .32),-1,0))
    # thumb points toward midline
    V=unit(v(-s,abs(U[0]/U[1]),0))
    rect=(260 if s>0 else 388,138,118)
    last=0
    def pp(x,y,z):return W+U*y+V*x+(z-W[2])*Z
    if s==1:
        for i,(d,w,z,b,t) in enumerate([(34,41,43,35,14),(76,54,45,46,29)]):
            a=[]
            for j in range(8):
                q=j*pi/4;u,g=sin(q),-cos(q)
                x=w*abs(u)**.72*np.sign(u);z1=z+b*abs(g)**.71*np.sign(g)
                if j in (1,2) and i==1:x+=11
                a.append(pt(pp(x,d+u*6+3*sin(3*q),max(0,z1+5*u))))
            m.strip(prev,a,rect,last,t);prev=a;last=t
        # the little finger folds furthest under the palm
        knuckles=[(-5,101,1),(33,108,4),(58,108,21),(57,115,52),(43,126,77),(26,123,73),
                   (14,134,85),(-1,126,74),(-13,129,76),(-37,116,62),(-48,102,45),(-41,96,12)]
        a=[pt(pp(x,y,z)) for x,y,z in knuckles]
        m.strip(prev,a,rect,last,47)
        def faceuv(x,y,z):return (349-.83*x,506.5-z*.285)
        mid=pt(pp(7,134,40))
        for j in range(12):
            jj=(j+1)%12
            m.tri([a[j],a[jj],mid],[faceuv(*knuckles[j]),faceuv(*knuckles[jj]),faceuv(7,134,40)])
    else:
        a=[pt(pp(x,y,z)) for x,y,z in [(0,50,2),(47,49,4),(48,51,36),(4,58,53),(-44,46,36),(-45,44,7)]]
        m.strip(prev,a,rect,0,19)
        # continuous palm with four webs
        lo=[];hi=[]
        for j in range(5):
            x=(j-2)*26;d=[79,95,104,102,94][j]
            lo.append(pt(pp(x,d,1)))
            hi.append(pt(pp(x,d,[27,37,40,39,32][j])))
        row=lo[2:]+hi[::-1]+lo[:2]
        # connect bottom and top by fans, leave thumb side open
        for side,j,k0 in [(lo,0,1),(hi,3,-1)]:
            for sign in (-1,1):
                b=a[(j+sign*k0)%6]
                T=[side[2],side[2+sign],side[2+2*sign]]
                u=j*118/6
                def xy(dx,y):return (388+u+dx*sign*k0+(118 if j==0 and sign<0 else 0),138+y)
                m.tri([a[j],b,T[1]],[xy(0,19),xy(118/6,19),xy(11,45)])
                m.tri([a[j],T[1],T[0]],[xy(0,19),xy(11,45),xy(0,45)])
                m.tri([b,T[2],T[1]],[xy(118/6,19),xy(23,45),xy(11,45)])
        m.quad([a[4],a[5],lo[0],hi[0]],[(388+4*118/6,157),(388+5*118/6,157),(483,183),(470,183)])
        # outside, ring, middle, index, thumb
        for j,(x,y,z) in enumerate([(-88,150,8),(-39,189,8),(10,204,9),(58,184,8),(110,105,10)]):
            root=[lo[j],lo[j+1],hi[j+1],hi[j]] if j<4 else [lo[4],a[1],a[2],hi[4]]
            ctr=np.mean([m.V[i] for i in root],axis=0)
            tip=pp(x,y,z);Q=tip-ctr
            V1=unit(np.cross(Z,Q))
            if j==4:V1=unit(np.cross(Z,Q))
            R=[]
            box=(406+j*21,196,12)
            for t,f,b in [(296,.51,10.5),(306,.94,7)]:
                p=ctr+Q*f+v(0,0,-.8 if f>.6 else 4)
                r=[pt(p+V1*b*u+Z*g*b+unit(Q)*u*2) for u,g in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                m.strip(root,r,box,286 if f<.6 else 296,t);root=r
            m.quad(root,[(box[0],502),(box[0]+3,502),(box[0]+3,507),(box[0],507)])
if __name__=='__main__':create()
