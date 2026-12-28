"""Sculpt in the orthographic drawing's coordinates. Each row is an anatomical
cross-section. Branches replace patches of the surface, sharing their edges."""
import math
from math import sin, cos, pi, copysign
import numpy as np
H=839
S=(H-11)/2.0909454822540283
# Retain the reference's full span while lifting the sole to grade.
# Only the candle above the skull takes up the small height correction.
CANDLE_EXTENSION=S*.016689099371433258
def sat(u):return max(0.,min(float(u),1.))
def ramp(x,a,b):return sat((x-a)/(b-a))
def weights(*args):
    w={}
    for bone,value in args:
        if value>1e-5: w[bone]=w.get(bone,0)+value
    return {k:v/sum(w.values()) for k,v in w.items()}
def between(a,b,q):return weights((a,1-q),(b,q))
def bodyweight(z):
    if z<315:return {'chest':1}
    if z<378:return between('chest','spine',ramp(z,315,378))
    return between('spine','hips',ramp(z,378,455))
def spow(x,p):return copysign(abs(x)**p,x)
class Sculpt:
    def __init__(self):
        self.drops={};self.v=[]; self.w=[]; self.f=[]; self.part=[]; self.attrs=[]; self.seams=set()
    def point(self,x,y,z,w,attr=(0,0,0)):
        self.w.append(w); self.v.append((x,y,z)); self.attrs.append(attr)
        return len(self.v)-1
    def tri(self,tag,*ids):
        self.part.append(tag);self.f.append(ids)
    def quad(self,tag,a,b,c,d):
        def d2(i,j):return sum((x-y)**2 for x,y in zip(self.v[i],self.v[j]))
        if d2(a,c)>d2(b,d)*1.03:a,b,c,d=b,c,d,a
        self.tri(tag,a,b,c);self.tri(tag,c,d,a)
    def link(self,tag,A,B,skip=(),loop=True):
        # Bridge concentric contours, with evenly spaced poles at resolution changes.
        m=len(A)-(not loop);n=len(B)-(not loop)
        i=j=0
        while i<m or j<n:
            p=A[i%len(A)];q=B[j%len(B)]
            p1=A[(i+1)%len(A)];q1=B[(j+1)%len(B)]
            l=(2*i+1)*n-(2*j+1)*m
            if l==0:
                if i not in skip:self.quad(tag,p,p1,q1,q)
                i+=1;j+=1
            elif l<0:self.tri(tag,p,p1,q);i+=1
            else:self.tri(tag,p,q1,q);j+=1
    def cut(self,*seq):
        for i,j in zip(seq,seq[1:]):self.seams.add(tuple(sorted((i,j))))
    def border(self,A):self.cut(*A,A[0])
    def band(self,tag,A,B,seam=0):
        self.link(tag,A,B)
        if seam is not None:self.cut(A[seam],B[seam])
    def fan(self,tag,A,v):
        for i,p in enumerate(A):self.tri(tag,p,A[(i+1)%len(A)],v)
    def oval(self,n,z,rx,ry,cy,w,cx=0,power=1,dz=0):
        return [self.point(cx+rx*spow(sin(t),power),cy-ry*spow(cos(t),power),z+dz*sin(t),w) for t in np.arange(n)*2*pi/n]
    def drop(self,tag,ring,x,y,z,r,wfun,n=6,lean=0):
        # aperture goes from front, around to the right. Axial coordinate used in paint.
        z0=max(self.v[i][2] for i in ring)
        self.drops[len(self.f)]=(x,y,z,r,z0)
        self.border(ring)
        for i in ring:
            a,b,c=self.v[i];self.attrs[i]=((a-x)/r,(b-y)/r,c-z)
        A=ring
        for k,(zz,rr) in enumerate([(z0+min(24,(z-z0)*.32),.73),(z-r*1.22,1),(z-.36*r,.79)]):
            cx=x+lean*(z-zz)/(z-z0)
            B=[self.point(cx+rr*r*sin(t),y-rr*r*cos(t),zz,wfun(zz),(rr*sin(t),-rr*cos(t),zz-z)) for t in np.arange(n)*2*pi/n]
            self.band(tag,A,B); A=B
        self.fan(tag,A,self.point(x,y,z,wfun(z),(0,0,0)))
        self.drops[len(self.f)]=None
    def head(self):
        h={'head':1}
        # Black wick, depressed pool, fluted and sloping lip
        A=self.oval(5,12,3.35,3.35,-14,h,cx=-1,dz=1)
        self.fan('wick',A,self.point(-1,-14,11,h))
        B=self.oval(5,34,3.6,3.4,-13,h,cx=1)
        self.band('wick',A,B);self.border(B)
        A=B
        for z,rx,ry,y in [(28,18,18,-13),(24,23,22,-13),(34,25,25,-13),(79,28,28,-11),(100,47,45,-8),(115,53,55,-6)]:
            n=12 if z<100 else 16
            B=[]
            for t in np.arange(n)*2*pi/n:
                f=1+.046*cos(5*t+.06*z)
                d= (4*sin(t+.8)+2*cos(t*3)) if z<=34 else 4*sin(t*3+z*.07)
                B.append(self.point(f*rx*sin(t),y-ry*f*cos(t),z+d,h))
            self.link('head',A,B)
            self.cut(A[len(A)//2],B[n//2])
            if z in (24,115):self.border(B)
            A=B
        # Facial planes read from brow to throat, side locks and two curls on the back.
        rows=[
        (133,[(0,-70),(10,-70),(26,-66),(40,-52),(52,-43),(57,-21),(56,9),(49,38),(27,51),(0,56)]),
        (144,[(0,-66),(9,-63),(22,-59),(33,-54),(43,-48),(52,-34),(57,-6),(56,28),(35,47),(0,55)]),
        (158,[(0,-70),(7,-60),(18,-55),(31,-53),(41,-46),(53,-34),(63,-15),(65,22),(37,53),(0,62)]),
        (170,[(0,-78),(7,-66),(18,-59),(33,-57),(40,-43),(52,-40),(64,-19),(66,21),(45,61),(0,71)]),
        (177,[(0,-82),(8,-72),(14,-62),(29,-61),(37,-48),(45,-35),(64,-19),(60,20),(39,63),(0,74)]),
        (184,[(0,-68),(10,-65),(22,-59),(32,-50),(39,-34),(54,-27),(61,-9),(58,23),(32,61),(0,69)]),
        (193,[(0,-69),(13,-65),(21,-59),(30,-50),(36,-32),(45,-23),(59,2),(63,40),(36,56),(0,65)]),
        (201,[(0,-65),(15,-62),(28,-51),(35,-30),(49,-26),(66,-5),(68,32),(44,58),(0,64)]),
        (211,[(0,-68),(12,-66),(24,-56),(32,-34),(50,-29),(68,-8),(69,35),(43,54),(0,67)]),
        (220,[(0,-64),(11,-62),(22,-48),(35,-32),(56,-26),(62,0),(58,32),(33,51),(0,57)]),
        (225,[(0,-47),(17,-46),(31,-38),(45,-29),(50,-8),(47,17),(36,36),(21,43),(0,46)])]
        for z,pts in rows:
            B=[]
            for i,(x,y) in enumerate(pts+ [(-x,y) for x,y in pts[-2:0:-1]]):
                q=abs(x)
                zz=z
                if z==133:zz+=6*sin(x*.075)-4*cos(x*.14)
                if z==144:zz+=ramp(q,6,32)*4.2
                if z in (170,177):zz-=ramp(q,3,18)*3
                if z>=193 and y<-30:zz-=ramp(q,14,34)*min(9,(z-193)*.4)
                if y>-28:zz+=sin(x*.09+z*.11)*3
                jw=ramp(zz,190,207)*ramp(-y,32,59)*ramp(zz,226,213)*.66
                nw=ramp(z,165 if y>0 else 199,232)*(.94 if y>-36 else .71)
                w=weights(('jaw',jw),('head',(1-jw)*(1-nw)),('neck',(1-jw)*nw))
                # Offset the whorls so that the two sides do not have the same silhouette
                xx=x+sin(z*.13+1.7)*ramp(q,36,60)*2
                B.append(self.point(xx,y,zz,w))
            if z==144: upper=B
            if z==158:
                middle=B
                for s in (1,-1): self.v[B[2*s]]=None
            if z==170:
                for s in (-1,1):
                    rim=[middle[s*3],B[s*3],B[s*2],B[s],middle[s],upper[s],upper[s*2],upper[s*3]]
                    iris=self.socket(s)
                    self.link('head',rim,iris)
            self.link('head',A,B,skip=[1,2,15,16] if z in (158,170) else [])
            for s in [1,-1]:self.cut(A[s*(len(A)//4)],B[s*(len(B)//4)])
            A=B
        self.border(A)
        return A
    def torso(self,neck):
        # Front centre to nape. Sleeve roots share boundaries with the yoke.
        def section(pts):
            A=[]
            for x,y,z in pts+[(-x,y,z) for x,y,z in pts[-2:0:-1]]:
                nw=ramp(z,277,218)*.71*ramp(abs(x),94,27)
                w=bodyweight(z)
                if abs(x)>80 and z<310:
                    w=between('chest','armR' if x>0 else 'armL',ramp(abs(x),80,130)*.67)
                if nw:w=between('chest','neck',nw)
                A.append(self.point(x,y,z,w))
            return A
        A=section([(0,-59,247),(36,-55,237),(66,-44,230),(90,-30,240),(105,-23,234),(111,0,229),(107,28,228),(96,41,233),(74,63,248),(42,75,252),(0,81,247)])
        self.band('shirt',neck,A)
        B=section([(0,-75,289),(41,-68,286),(72,-59,282),(100,-38,268),(104,-21,266),(109,0,266),(108,26,266),(99,48,268),(88,92,265),(54,112,260),(0,120,257)])
        C=section([(0,-73,337),(36,-67,337),(70,-55,334),(91,-33,316),(95,-18,321),(96,0,326),(95,20,321),(91,36,316),(86,76,308),(61,108,300),(0,119,310)])
        # No buried caps in the armholes
        for i in [4,5,6,14,15,16]:self.v[i+B[0]]=None
        for p,q in [(A,B),(B,C)]:
            self.link('shirt',p,q,skip=[3,4,5,6,13,14,15,16])
            self.cut(p[0],q[0])
            for side in (1,-1):self.cut(p[side*3],q[side*3])
        for s in (-1,1):
            ring=[B[s*3],A[s*3],A[s*4],A[s*5],A[s*6],A[s*7],B[s*7],C[s*7],C[s*6],C[s*5],C[s*4],C[s*3]]
            self.border(ring)
            self.arm(s,ring)
        D=section([(0,-67,379),(31,-62,377),(57,-55,373),(77,-40,370),(86,-19,369),(88,0,369),(87,26,366),(81,41,349),(76,71,330),(57,96,321),(0,109,344)])
        E=section([(0,-69,401),(34,-65,401),(55,-54,401),(72,-38,401),(85,-20,401),(88,0,401),(85,23,399),(78,38,366),(67,55,346),(37,68,353),(0,76,368)])
        self.band('shirt',C,D)
        for side in (-1,1):self.cut(C[side*3],D[side*3],E[side*3])
        self.link('shirt',D,E,skip=range(7,13))
        self.cut(D[0],E[0])
        for i,x,y,z,r in [(8,66,91,424,16),(10,0,106,508,20),(12,-66,91,419,16)]:
            ring=[E[i],E[i-1],D[i-1],D[i],D[i+1],E[i+1]]
            self.drop('backdrop',ring,x,y,z,r,bodyweight,6)
        return E
    def skirt(self,A):
        self.border(A)
        # Load each panel toward the thigh beneath, graduating across the centreline
        def hemweight(x,y,z):
            if z<440:return bodyweight(z)
            a=.84*ramp(z,445,615)
            r=ramp(x,-43,43)
            h=ramp(z,560,625)
            a+=h*(.97-.84)
            knee=h*(.04+(.592-.04)*ramp(y,-60,55))
            return weights(('legL',a*(1-r)*(1-knee)),('legR',a*r*(1-knee)),('shinL' if x<0 else 'shinR',a*knee),('hips',1-a))
        n=32
        for z,rx,ry in [(414,81,68),(492,95,72),(605,106,82),(628,109,85),(623,103,79)]:
            B=[]
            for i,t in enumerate(np.arange(n)*2*pi/n):
                k=(sin(7*t+z*.004)*3+cos(12*t-.008*z)*2)*ramp(z,414,610)
                x=(rx+k)*spow(sin(t),.87)
                y=-(ry+k*1.4)*spow(cos(t),.88)
                dz=[-6,-13,1,20,-4,-15,1,10,-5,-18,5,-9,4,16,-4,-11,0,-11,1,7,12,-7,-1,11,8,-5,-1,-15,-4,16,-9,-2][i]
                zz=z+dz*(1 if z>610 else .6 if z>550 else .05)
                B.append(self.point(x,y,zz,hemweight(x,y,zz),(sin(t),-cos(t),dz)))
            self.link('skirt',A,B)
            self.cut(A[len(A)//4],B[len(B)//4])
            if z==628:self.border(B)
            A=B
        # A dark return under the hem forks into trouser openings.
        self.border(A)
        mid=self.point(0,0,596,{'legL':.46,'legR':.46,'hips':.08})
        for s in [-1,1]:
            loop=[A[s*i] for i in range(17)]+[mid]
            self.leg(s,loop)
    def leg(self,s,A):
        side='R' if s==1 else 'L'
        def lw(z):
            if z<730:return between('leg'+side,'shin'+side,ramp(z,577,678))
            return between('shin'+side,'foot'+side,ramp(z,762,813))
        for z,rx,ry,y,d in [(590,35,41,-5,0),(644,36,42,-8,0),(684,35,37,-2,-6),(705,40,40,0,4),(716,32,31,0,0),(722,37,36,0,0),(768,29,30,0,3),(781,33,32,-1,-3),(794,32,39,-6,-1),(805,38,74,-32,0),(820,41,78,-33,0),(836,40,77,-33,0)]:
            B=[];n=10 if z<805 else 12
            for i,t in enumerate(np.arange(n)*2*pi/n):
                foot=z>=805
                yy=y-ry*spow(cos(t),.66 if foot else .92)
                xx=rx*spow(sin(t),.73 if foot else .97)
                if foot:xx*=1-.13*ramp(yy,-60,20)
                x=58+xx+ramp(-yy,30,102)*6
                zz=z+d*sin(t+.7)
                if z==805:zz+=6*cos(t)
                if z==836:zz=839-3*ramp(-yy,85,105)
                B.append(self.point(s*x,yy,zz,lw(zz),(xx,yy,zz)))
            tag='inside' if z==590 else 'pant' if z<722 else 'boot'
            if z==590:
                self.link(tag,A,B[-2:]+B[:-2])
                self.cut(A[0],A[-1],A[16])
            else:
                self.link(tag,A,B)
                self.cut(A[len(A)//2],B[len(B)//2])
            if z in (590,716,836):self.border(B)
            A=B
        self.fan('sole',A,self.point(59*s,-32,839,lw(839)))
    def arm(self,s,A):
        side='R' if s==1 else 'L'
        def aw(t):
            if t<140:return between('chest','arm'+side,ramp(t,-8,73))
            if t<246:return between('arm'+side,'fore'+side,ramp(t,128,214))
            return between('fore'+side,'hand'+side,ramp(t,277,339))
        # local axes along arm, across palm and depth
        def pt(t,u,v,wt=None):
            t-=ramp(t,300,402)*15
            y=-ramp(t,164,330)*17+v
            x=116+.667*t+.745*u
            z=264+.745*t-.667*u
            return self.point(s*x,y,z,wt or aw(t),(t,u,v))
        for t,rx,ry,d in [(36,47,42,-2),(71,42,40,-5),(132,37,36,4),(163,40,39,-6),(188,34,34,4),(224,39,39,-6),(229,44,43,-6),(250,46,45,-3),(266,41,42,0),(268,27,28,0),(296,20,19,0)]:
            n=9 if 36<t<268 else 8
            B=[]
            for a in np.arange(n)*2*pi/n:
                u=rx*sin(a);v=-ry*cos(a)
                if t<110 and u<0:u*=.77 if t==36 else .90
                B.append(pt(t+d*sin(a),u,v,aw(t+d*sin(a)+.62*u) if t<110 else None))
            if t==36:
                for i,(xx,yy,zz) in enumerate([(121,-39,275),(121,-25,248),(127,1,236),(122,29,248),(122,41,273),(128,32,312),(128,0,331),(128,-28,316)]):
                    self.v[B[i]]=(s*xx,yy,zz)
            self.link('sleeve' if t<268 else 'hand',A,B)
            self.cut(A[-len(A)//4],B[-len(B)//4])
            if t==266:self.border(B)
            A=B
        # Thumb grows from side of palm. Split four finger roots across the metacarpals.
        B=[pt(318,u,v) for u,v in [(0,-17),(18,-13),(24,0),(20,11),(0,16),(-20,13),(-26,1),(-19,-13)]]
        C=[pt(343,u,v) for u,v in [(0,-14),(23,-11),(28,0),(23,10),(0,14),(-22,11),(-27,0),(-22,-11)]]
        self.band('hand',A,B)
        self.link('hand',B,C,skip=[5,6]); self.cut(B[0],C[0])
        thumb=[B[7],C[7],C[6],C[5],B[5],B[6]]
        self.border(thumb)
        A=thumb
        for t,u,v,r in [(342,-39,-5,9),(360,-44,-12,7)]:
            B=[pt(t+r*.58*sin(a),u+r*.82*sin(a),v-r*cos(a)) for a in np.arange(5)*2*pi/5]
            self.band('digit',A,B);A=B
        self.fan('digit',A,pt(365,-43,-15))
        # Four joined root faces each with a rounded tapered second and third phalanx
        F=[pt(359-abs(i-1.5)*2,u,-9) for i,u in enumerate([-28,-14,0,14,27])]
        G=[pt(359-abs(i-1.5)*2,u,9) for i,u in enumerate([-28,-14,0,14,27])]
        E=F[2:]+G[::-1]+F[:2]
        self.band('hand',C,E)
        for i,(u,l) in enumerate([(-31,398),(-9,407),(13,403),(33,391)]):
            A=[F[i],F[i+1],G[i+1],G[i]]
            self.border(A)
            for t,r,v in [(377 if i<3 else 371,5.8,-2),(l-5,4.3,-8 if i<3 else -5)]:
                w=(i-1.5)*14+(u-(i-1.5)*14)*ramp(t,356,l)
                B=[pt(t,w+dx*r,v+dy*r) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                self.band('digit',A,B);A=B
            self.fan('digit',A,pt(l,u,v-2))
    def body(self):
        neck=self.head();A=self.torso(neck);self.skirt(A)
    def socket(self,s):
        A=[]
        for t in np.arange(8)*pi/4:
            x=17+5.5*cos(t)
            A.append(self.point(s*x,-57.8+(x-17)*.17,158.8+5.1*sin(t),{'head':1},(cos(t),sin(t),0)))
        return A
    def eyes(self):
        for s in (-1,1):
            A=self.socket(s)
            self.fan('light',A,self.point(17*s,-62,158,{'head':1}))
    def carapace(self):
        # A saddle along each clavicle leading into the tall centre lobe.
        # Sections go from the top over the convex front, under the hem and up the inside.
        def sw(x,z):
            w=bodyweight(z)
            k=ramp(abs(x),96,124)*.55+ramp(abs(x),133,166)*.41
            if k:w=between('chest','armR' if x>0 else 'armL',k)
            if z>440 and abs(x)<90:
                q=ramp(z,440,600)*.72
                w=between('hips','legR' if x>0 else 'legL',q)
            return w
        def section(x,pts):
            return [self.point(x+off,y,z,sw(x,z)) for y,z,off in pts]
        cols={}
        # keys, upper crest, front depth, lower arch, inner depth
        for x,h,f,l,b in [(-104,226,-78,321,-58),(-93,231,-96,340,-57),(-71,235,-114,362,-69),(-49,232,-122,348,-77),(-39,235,-121,372,-80),(-17,243,-116,406,-85),(2,253,-110,386,-84),(15,245,-115,393,-86),(40,234,-125,415,-82),(61,232,-122,378,-74),(68,234,-117,357,-72),(84,240,-105,366,-66),(97,231,-89,339,-56),(105,226,-79,316,-58)]:
            k=abs(x)/105
            by=b-3
            fy=min(f+8,b-23)
            cols[x]=section(x,[(b-1,h,0),(f+8,h+10,0),(f,h+(l-h)*.37,0),(f+1,h+(l-h)*.68,0),(fy,l-4,0),(b,l+6,0),(by+1,h+(l-h)*.58,0),(by+5,h+16,0)])
        # the very small spaces between pendants show the upward sweep of wax
        for s in (-1,1):
            for x,pts in [
              (111,[(-30,212),(-63,222),(-75,250),(-75,272),(-77,294),(-60,290),(-57,244),(-26,224)]),
              (124,[(6,204),(-49,207),(-73,237),(-89,261),(-89,291),(-65,291),(-49,234),(5,218)]),
              (139,[(21,203),(-46,208),(-71,229),(-83,252),(-81,280),(-57,282),(-50,234),(20,219)]),
              (151,[(21,207),(-40,210),(-67,230),(-77,246),(-76,266),(-57,272),(-48,232),(20,224)]),
              (166,[(20,216),(-34,217),(-57,232),(-74,255),(-74,277),(-53,278),(-38,241),(18,237)]),
              (180,[(12,230),(-22,226),(-47,238),(-62,253),(-60,274),(-47,277),(-20,256),(11,247)]),
              (191,[(-3,247),(-19,241),(-36,247),(-46,255),(-46,267),(-34,272),(-16,267),(-4,261)])]:
                cols[x*s]=section(x*s,[(y,z,(6 if x==124 else (4 if x==139 else 0))*s) for y,z in pts])
        K=sorted(cols)
        drops=[(-71,-71,-96,467,16),(-17,-17,-108,535,17),(40,40,-111,582,17),(84,78,-94,451,14)]
        for s in (-1,1):drops.extend([(124*s,132*s,-85,372+(5 if s>0 else 0),14),(166*s,172*s,-70,343,13)])
        holes=set()
        for key,x,y,z,r in drops:
            i=K.index(key);a,m,b=[cols[k] for k in K[i-1:i+2]]
            holes.update([i-1,i])
            self.drop('drip',[m[4],b[4],b[5],m[5],a[5],a[4]],x,y,z,r,lambda zz:sw(x,zz),n=7)
        for i,(k,k1) in enumerate(zip(K,K[1:])):
            A=cols[k];B=cols[k1]
            self.link('shell',A,B,skip=[4] if i in holes else [])
            self.cut(A[5],B[5]);self.cut(A[0],B[0])
            if k in [-105,-104,105]:self.border(A)
        for s in (-1,1):
            self.fan('shell',cols[191*s],self.point(197*s,-24,258,sw(197*s,258)))
    def finish(self):
        import bpy,bmesh
        points=[None if p is None else (p[0]/S,p[1]/S,(H-p[2]+CANDLE_EXTENSION*ramp(p[2],82,11))/S) for p in self.v]
        bm=bmesh.new()
        verts=[None if a is None else bm.verts.new(a) for a in points]
        for f in self.f:bm.faces.new([verts[i] for i in f])
        for a,b in self.seams:
            e=bm.edges.get((verts[a],verts[b]))
            if e is not None:e.seam=True
            else:print('Unrouted cut',a,b)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        print(self.name,'boundary',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True),'short edges',sum(e.calc_length()<.008 for e in bm.edges))
        for face in bm.faces:face.smooth=True
        me=bpy.data.meshes.new(self.name)
        bm.to_mesh(me);bm.free();me.update()
        self.v=np.array([v for v in self.v if v is not None]);self.attrs=np.array([a for p,a in zip(points,self.attrs) if p is not None])
        self.w=[a for p,a in zip(points,self.w) if p is not None]
        for j,(x,y,z) in enumerate(self.v):
            ax=abs(x)
            if ax<67 or z<199 or z>400 or ax>183:continue
            if z>355 and ax<102:continue
            if 'head' in self.w[j]: continue
            a=ax-.162*(z-264)-.03*y
            blend=ramp(a,80,165)
            if self.name=='body' and z>301 and ax<100:blend=0
            if blend>0 or 'armL' in self.w[j] or 'armR' in self.w[j]:
                self.w[j]=between('chest','armR' if x>0 else 'armL',blend)
        self.f=np.array([p.vertices[:] for p in me.polygons])
        obj=bpy.data.objects.new(self.name,me);bpy.context.collection.objects.link(obj)
        self.obj=obj;self.me=me
        self.part=np.array(self.part)
        return obj
def create():
    models={}
    for name,fun in [('body','body'),('glow','eyes'),('shell','carapace')]:
        model=Sculpt();model.name=name;getattr(model,fun)();model.finish()
        models[name]=model
    print('Triangle count',sum(len(m.f) for m in models.values()))
    return models
