import bpy,bmesh
from finishes import uv
import numpy as np
from math import pi, sin,cos,hypot, atan2
from mathutils import Vector
from collections import Counter,defaultdict

specs={
 'crate':(1.2,1.2,1.2,400), 'crate-low':(1.6,1,1,400),
 'crate-steel':(2,1,1,600), 'container':(3,2.4,2.5,900),
 'barrel':(.6,.6,.9,350), 'barrel-three':(1.3,1.3,1.05,700),
 'barrier':(2.2,.6,1,300), 'sandbags':(2.4,.7,1,900),
 'pallets':(1.2,1,1,500), 'gold':(1.4,.9,1.3,700)}
quad=[(0,0),(1,0),(1,1),(0,1)]
def rect(a=0,b=0,c=1,d=1):
    return [(a,b),(c,b),(c,d),(a,d)]
def clamp(t):return min(1,max(0,t))
def rev(flip,a=0,b=1):return (b,a) if flip else (a,b)
def strip(a,b,sides):
    return [a[sides[0]],a[sides[1]],b[sides[1]],b[sides[0]]]
def key(p):return tuple(round(float(t),6) for t in p)
class Mesh:
    def __init__(self,name):
        self.name=name
        self.verts=[]; self.faces=[]; self.tex=[];self.mat=[]
        self.pieces=[]
        self.part()
    def part(self):
        self.ids={}
        self.pieces.append((len(self.verts),len(self.faces)))
    def pt(self,p):
        p=key(p)
        if p not in self.ids:
            self.ids[p]=len(self.verts)
            self.verts.append(p)
        return self.ids[p]
    def face(self,pts,tile,coords=quad):
        assert len(pts)==len(coords),(pts,tile,coords)
        f=[self.pt(p) for p in pts]
        take=[i for i in range(len(f)) if f[i]!=f[i-1]]
        if len(take)<3:return
        self.faces.append([f[i] for i in take])
        self.mat.append(tile)
        self.tex.append([uv(tile,*coords[i]) for i in take])
    def merge(self):
        # Insert shared knots in long edges of planar panel boundaries, UVs interpolated.
        xyz=np.array(self.verts)
        pieces=self.pieces+[(len(xyz),len(self.faces))]
        for (start,j),(end,k) in zip(pieces,pieces[1:]):
            if k==j:continue
            X=xyz[start:end]
            counts=Counter()
            for f in self.faces[j:k]:
                for a,b in zip(f,f[1:]+f[:1]):counts[tuple(sorted((a,b)))]+=1
            for i in range(j,k):
                f=self.faces[i];t=self.tex[i];F=[];T=[]
                for m,(a,b) in enumerate(zip(f,f[1:]+f[:1])):
                    F.append(a);T.append(t[m])
                    if counts[tuple(sorted((a,b)))]==2:continue
                    d=xyz[b]-xyz[a]; offs=X-xyz[a]
                    q=(offs@d)/(d@d)
                    v=np.where((q>1.e-5)&(q<.99999)&(np.sum((offs-q[:,None]*d)**2,axis=1)<3.e-12))[0]
                    for z in sorted(v,key=lambda z:q[z]):
                        F.append(z+start)
                        T.append(tuple(np.array(t[m])*(1-q[z])+np.array(t[(m+1)%len(f)])*q[z]))
                self.faces[i]=F;self.tex[i]=T
    def build(self,mat):
        self.merge()
        objmesh=bpy.data.meshes.new(self.name)
        objmesh.from_pydata(self.verts,[],self.faces)
        objmesh.update()
        u=objmesh.uv_layers.new(name='Station')
        for p,ts in zip(objmesh.polygons,self.tex):
            for l,pair in zip(p.loop_indices,ts):u.data[l].uv=pair
        bm=bmesh.new()
        bm.from_mesh(objmesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bad=[e for e in bm.edges if not e.is_manifold]
        if bad:print(self.name,'OPEN',len(bad),[(key(e.verts[0].co),key(e.verts[1].co)) for e in bad[:8]])
        chunks=0
        todo=set(bm.verts)
        while todo:
            chunks+=1
            wave=[todo.pop()];polys=set()
            while wave:
                v=wave.pop();polys.update(v.link_faces)
                for e in v.link_edges:
                    w=e.other_vert(v)
                    if w in todo:todo.remove(w);wave.append(w)
            vol=sum(p.calc_center_median().dot(p.normal)*p.calc_area() for p in polys)/3.
            if vol<0:bmesh.ops.reverse_faces(bm,faces=list(polys))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        deg=[f for f in bm.faces if f.calc_area()<1.e-9]
        if deg:print(self.name,'DEGENERATE',len(deg))
        from mathutils.bvhtree import BVHTree
        bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        intersections=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
        if intersections:
            print('WARN intersection',self.name,len(intersections),[[key(bm.faces[k].calc_center_median()) for k in pair] for pair in intersections[:4]])
        n=len(bm.faces)
        bm.to_mesh(objmesh);bm.free()
        objmesh.update()
        obj=bpy.data.objects.new(self.name,objmesh)
        bpy.context.collection.objects.link(obj)
        objmesh.materials.append(mat)
        print('BUILD',self.name,'triangles',n,'/',specs[self.name][-1],'shells',chunks,'bounds',key(np.ptp(np.array(self.verts),axis=0)),flush=True)
        return obj,(n,chunks,len(bad),len(deg))

def facefn(center,axis,tall):
    o=np.array(center); u=np.array(axis);v=np.array(tall);n=np.cross(u,v)
    return lambda a,b,h=0:tuple(o+a*u+b*v+h*n)
def plane(m,P,s0,t0,s1,t1,d,tile,coords=quad):
    m.face([P(s,t,d) for s,t in rect(s0,t0,s1,t1)],tile,coords)
def grid(m,P,w,h,nx,ny,d,tile='boards'):
    for i in range(nx):
        for j in range(ny):
            s,t=rev(i%2 if nx%2==0 else i==nx-1)
            a,b=rev(j%2)
            plane(m,P,w*(i/nx-.5),h*(j/ny-.5),w*((i+1)/nx-.5),h*((j+1)/ny-.5),d,tile,rect(s,a,t,b))
def crate(m):
    w,d,h=specs[m.name][:3];be=.018
    halves=np.array([w/2,d/2,h/2])
    mid=np.array([0,0,h/2])
    axes=np.eye(3)
    # Six recessed mortised panels inside an iron-bound continuous chamfer.
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3
        a,b=halves[i]-be,halves[j]-be
        if k==1:i,j=j,i;a,b=b,a
        for sign in [-1,1]:
            P=facefn(mid+sign*halves[k]*axes[k],axes[i]*(sign if k!=1 else -sign),axes[j])
            if k==2 and sign<0:
                plane(m,P,-a,-b,a,b,0,"boards")
                continue
            rail=.122; A,B=a-rail,b-rail
            for su in [-1,1]:
                for sv in [-1,1]:
                    plane(m,P,su*A,sv*B,su*a,sv*b,0,'corner')
            for sw in range(2):
                l,r=(B,A) if sw else (A,B)
                Q=(lambda u,v,z=0:P(v,u,z)) if sw else P
                for s in [-1,1]:
                    for n in [-1,1]:
                        plane(m,Q,l*n,s*r,0,s*(r+rail),0,'rail' if s==1 or sw else 'timber',rect(0,0 if s==1 else 1,1,1 if s==1 else 0))
                    m.face([Q(-l,s*r),Q(l,s*r),Q(l-.012,s*(r-.012),-.043),Q(-l+.012,s*(r-.012),-.043)],'timber',rect(0,.81 if s<0 and not sw else .39,1,.02))
            if k==1 and (sign<0 or w<1.5):
                brace(m,P,A-.012,B-.012,3 if A>.56 else 2)
            else:
                grid(m,P,2*A-.024,2*B-.024,3 if A>.56 else 2,3 if B>.56 else 2,-.043)
    # Rolled edge bindings. Long spans use the timber cross-section.
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3
        a=halves[k]-be
        for su in [-1,1]:
            for sv in [-1,1]:
                def verge(t,r):
                    return mid+axes[k]*t+axes[i]*su*(halves[i]-r*be)+axes[j]*sv*(halves[j]-(1-r)*be)
                for t,l,end in [(-a,-a+.122,1),(-a+.122,a-.122,0),(a-.122,a,1)]:
                    m.face([verge(t,0),verge(l,0),verge(l,1),verge(t,1)],'pipe' if end else 'timber',rect(.24,.62,.86,.9))
    for u in [-1,1]:
        for v in [-1,1]:
            for z in [-1,1]:
                m.face([mid+[u,v,z]*(halves-be+ax*be) for ax in axes],'steel',[(.1,.55),(.39,.9),(.55,.72)])
def ring(a,b,z,c=.04):
    return [(-a+c,-b,z),(a-c,-b,z),(a,-b+c,z),(a,b-c,z),(a-c,b,z),(-a+c,b,z),(-a,b-c,z),(-a,-b+c,z)]
def interp(a,b,f):return tuple((1-f)*np.array(a)+f*np.array(b))
def band(m,p,q,tiles,y0=0,y1=1,n=1):
    for i in range(len(p)):
        j=(i+1)%len(p)
        count=(n[i] if type(n) is list else n)
        for k in range(count):
            tile=tiles[i] if type(tiles)==list else tiles
            u,v=rev(k%2)
            m.face([interp(p[i],p[j],k/count),interp(p[i],p[j],(k+1)/count),interp(q[i],q[j],(k+1)/count),interp(q[i],q[j],k/count)],tile,rect(u,y0,v,y1))
def cap(m,p,tile,box=(0,0,1,1),axes=(0,1)):
    v=np.array(p)[:,axes]
    a,b,c,d=box
    m.face(p,tile,(v-v.min(0))/np.ptp(v,axis=0)*[c-a,d-b]+[a,b])
def rib(tile):
    if tile=='ochre':return [(0,.31,'green',0,.31),(.31,.69,'ochre',0,1),(.69,1,'green',.69,1)]
    return [(0,1,'green',0,1)]
def case(m):
    # Chamfered base pan and feet cast into the corners
    r=ring(.981,.481,.078,.048)
    bot=[]
    for i in range(0,8,2):
        j=(i+2)%8
        e,f=interp(r[i],r[i+1],.147/(1.866 if i%4==0 else .866)),interp(r[i+1],r[i],.147/(1.866 if i%4==0 else .866))
        g=interp(r[j],r[j+1],.147/(1.866 if j%4==0 else .866))
        ctr=tuple(np.array(f)+np.array(g)-np.array(r[i+1])-np.array(r[j])+np.array([r[j][0] if i%4==0 else r[i+1][0],r[i+1][1] if i%4==0 else r[j][1],.078]))
        foot=[f,r[i+1],r[j],g,ctr]
        low=[(x*.992,y*.984,0) for x,y,z in foot]
        band(m,low,foot,'steel',0,.72)
        cap(m,low,'steel',(0,0,1,.24))
        bot.extend([e,f,ctr])
    cap(m,bot,'steel',(0,0,1,.27))
    base=ring(.973,.473,.11);shoulder=ring(.973,.473,.778)
    band(m,r,base,'pipe',.19,.72)
    # Single-skin pressings, a pair of flush recessed pulls at the ends
    for i in range(8):
        j=(i+1)%8
        if i%2:
            m.face(strip(base,shoulder,(i,j)),'steel',[(0,.36),(0,.91),(1,.91),(1,.36)])
            continue
        n=8 if i%4==0 else 4
        ux=np.array(base[j])-np.array(base[i]);ux=ux/np.linalg.norm(ux)
        normal=np.cross(ux,[0,0,1])
        def F(t,v,d=0):
            return np.array(interp(interp(base[i],base[j],t/n),interp(shoulder[i],shoulder[j],t/n),v))+normal*d
        for k in range(n):
            if n==4 and k in (1,2):
                m.face([F(k,0),F(k+1,0),F(k+1,.61),F(k,.61)],'green')
                if k==1:
                    for a,b,l,r,tex in [(1,1.28,0,.19,'green'),(1.28,2.72,0,1,'handle'),(2.72,3,.81,1,'green')]:
                        m.face([F(a,.61),F(b,.61),F(b,1),F(a,1)],tex,rect(l,0,r,1))
                continue
            tile='ochre' if (n==8 and k==(5 if i==0 else 2)) else 'green'
            for l,r,tex,s,t in rib(tile):
                m.face([F(k+l,0),F(k+r,0),F(k+r,1),F(k+l,1)],tex,rect(s,0,t,1))
    p=shoulder
    lastz=.778
    for a,z,s,t in [(.996,.795,0,.165),(.996,.856,.165,.43),(.978,.868,.43,.53),(.978,.957,.53,.93),(.943,1,.93,1)]:
        q=ring(a,a-.5,z,.043)
        for i in range(8):
            j=(i+1)%8
            segs=[0,1] if i%2 else ([0,.5,1] if i%4 else [0,.18,.28,.5,.666,.709,.76,.861,1])
            if i==4:segs=[1-v for v in reversed(segs)]
            for k,(l,r) in enumerate(zip(segs,segs[1:])):
                latch=i==0 and k in [1,6] and z<.99
                hinge=i==4 and k in [1,6] and z<=.868
                stripe=i==0 and k==4 or i==4 and k==3
                ts='ochre' if stripe else 'latch' if latch else ('corner' if hinge else ('steel' if i%2 else 'lip'))
                if latch:
                    st=rect(0,(lastz-.778)/.179,1,(z-.778)/.179)
                elif hinge:st=rect(0,s/.53,1,t/.53)
                elif stripe:st=rect(.065,.25+.48*s,.935,.25+.48*t)
                elif z==1:st=rect(0,.55,1,.993)
                else:st=rect(0,s,1,t)
                def trim(R,u):
                    x,y,h=interp(R[i],R[j],u)
                    # The latch pad bridges both beads and stops below the turned lid edge.
                    if i==0 and u in (.18,.28,.76,.861) and .779<h<.97:y=-.50
                    return (x,y,h)
                m.face([trim(p,l),trim(p,r),trim(q,r),trim(q,l)],ts,st)
        p=q;lastz=z
    # Pressed lid
    caprim=[(x,y,1) for x,y in rect(-.9,-.4,.9,.4)]
    for i in range(4):
        a,b=caprim[i],caprim[(i+1)%4]
        c,d=p[2*i],p[2*i+1]
        for l,r in zip([0,.666,.709],[.666,.709,1]) if i in [0,2] else [(0,1)]:
            if i==2:l,r=1-r,1-l
            m.face([interp(a,b,l),interp(c,d,l),interp(c,d,r),interp(a,b,r)],'ochre' if r-l<.05 else 'lip',[(0,.58),(0,.89),(1,.89),(1,.58)])
        m.face([p[2*i+1],p[(2*i+2)%8],caprim[(i+1)%4]],'steel',[(.2,.92),(.8,.92),(.4,.6)])
    for i in range(8):
        for a,b,tex,l,r in rib('ochre' if i==5 else 'green'):
            for s in [-1,1]:
                plane(m,facefn((0,0,1),(1,0,0),(0,1,0)),(i+a-4)*.225,s*.4,(i+b-4)*.225,0,0,tex,rect(l,1,r,.38))

def brace(m,P,a,b,n):
    # Clip the inset boards at each side of a mortised diagonal batten.
    delta=.061*hypot(a,b)/(a*b)
    def proj(u,v):return P(a*u,b*v,-.043)
    for i in range(n):
        for j in range(2):
            left,right=-1+2*i/n,-1+2*(i+1)/n
            for side in [-1,1]:
                pts=rect(left,j-1,right,j)
                poly=[]
                for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
                    t=(y-x)*side-delta
                    q=(v-u)*side-delta
                    if t>=0:poly.append((x,y))
                    if t*q<0:poly.append((x+(u-x)*t/(t-q),y+(v-y)*t/(t-q)))
                if not poly:continue
                m.face([proj(x,y) for x,y in poly],'boards',[(abs((i==n-1)-(x-left)/(right-left)),1-abs(y)) for x,y in poly])
    for s in [-1,1]:
        A=(-s,-s);B=(-s+s*delta,-s);C=(-s,-s+s*delta)
        D=(s*delta/2,-s*delta/2);E=(-s*delta/2,s*delta/2)
        m.face([proj(*pt) for pt in (A,B,D,E,C)],'rail',[(0,.5),(.06,0),(1,0),(1,1),(.06,1)])

def cask(m,cx,cy,z0,angle,n,levels,seed):
    m.part()
    circ=[i*2*pi/n+angle for i in range(n)]
    prev=None
    for h,r,v in levels:
        pts=[]
        for i,t in enumerate(circ):
            # Broad local buckling pushes the rollers and belly in without losing the rim.
            dent=max(0,cos(t+1.15+seed))**9
            crease=max(0,cos(t-2.3-seed))**13
            dr=.032*dent*(.68+.32*sin(h*9))+.021*crease
            edge=min(1,h*4,(.9-h)*4)
            R=r-edge*(dr+.003*sin(3*t+h*13))
            z=z0+h+edge*(.015*dent*sin(12*h)-.009*crease)
            pts.append((cx+R*cos(t),cy+R*sin(t),z))
        if prev is None:
            cap(m,pts,'lid')
        else:
            for i in range(n):
                j=(i+1)%n
                def u(k): return abs((4*k/n)%2-1)
                m.face(strip(prev,pts,(i,j)),'teal',rect(u(i),last,u(i+1),v))
        prev=pts;last=v
    m.face(pts,'lid',[(.5+.496*cos(t+seed),.5+.496*sin(t+seed)) for t in circ])
def drum(m):
    cask(m,0,0,0,0,16,[(0,.293,0),(.024,.3,.024),(.045,.282,.048),
         (.265,.281,.298),(.293,.3,.326),(.317,.282,.354),(.568,.282,.632),
         (.595,.3,.661),(.626,.282,.695),(.898,.3,1),(.879,.273,.967)],.2)

def skid(m,w,d,z,h,angle=0,cx=0,cy=0,top=True):
    # One connected fork pallet. End profiles are perforated through the stringers.
    m.part()
    def P(x,y,t):return (x*cos(angle)-y*sin(angle)+cx,x*sin(angle)+y*cos(angle)+cy,z+t*h)
    X=[-w/2,-w*.395,-w*.064,w*.064,w*.395,w/2]
    for sign in [-1,1]:
        y=sign*d*.5
        for u,v in [(0,.18),(.77,1)]:
            for i in range(2 if u and top else 1):
                m.face([P(x,y,t) for x,t in rect(-w/2+i*w/2,u,i*w/2 if u and top else w/2,v)],'timber',rect(i,.3 if u else .04,1-i,.82 if u else .3))
        for i in [0,2,4]:
            a,b=X[i:i+2]
            m.face([P(x,y,t) for x,t in rect(a,.18,b,.77)],'timber',rect(.04+.018*sin(z*21+i),.02,.41+.063*cos(z*34),.89))
    for i,x in enumerate(X):
        a,b=(0,1) if i in (0,5) else (.18,.77)
        if i in (0,5):
            for k in [0,1]:
                l,r=rev((k+int(z*6.2))%2,.046*(1+sin(42*z)),1-.025*(1+cos(36*z)))
                m.face([P(x,y,t) for y,t in rect(d*(k-1)*.5,a,d*k*.5,b)],'timber',rect(l,0,r,1))
        else:
            m.face([P(x,y,t) for y,t in rect(-d*.5,a,d*.5,b)],'timber',rect(.02,.005,.997,.56))
    for i in (1,3):
        for h1 in [.18,.77]:
            if h1==.18:
                m.face([P(x,y,h1) for x,y in rect(X[i],-d/2,X[i+1],d/2)],'timber',rect(.93,0,.12,.31))
            else:
                m.face([P(x,y,h1) for x,y in rect(X[i],-d/2,X[i+1],d/2)],'steel',rect(0,.035,1,.38))
    m.face([P(x,y,0) for x,y in rect(-w/2,-d/2,w/2,d/2)],'boards')
    if top:
        for i in range(3):
            for j in range(2):
                m.face([P(x,y,1) for x,y in rect(w*(i/3-.5),d*(j/2-.5),w*((i+1)/3-.5),d*((j+1)/2-.5))],'boards',rect(i%2,j,1-i%2,1-j))
    else:
        m.face([P(x,y,1) for x,y in rect(-w/2,-d/2,w/2,d/2)],'boards')
def pallets(m):
    for i,a in enumerate([0,.026,-.022,.035,-.03,.014]):
        skid(m,1.156,.964,i*.168,.160,a,.013*sin(i*3.6),.008*sin(i*4.5),i==5)
def drumset(m):
    skid(m,1.30,1.30,0,.147,top=True)
    centers=[(-.307,-.250),(.307,-.250),(0,.282)]
    for k,(cx,cy) in enumerate(centers):
        cask(m,cx,cy,.15,0,12,[(0,.295,0),(.254,.283,.285),(.293,.30,.326),(.595,.30,.661),(.627,.282,.695),(.9,.299,1),(.877,.276,.963)],k*2.6)
    m.part()
    # Continuous webbing follows the convex hull of the three barrels.
    loops=[]
    for r,z in [(.321,.558),(.332,.558),(.332,.635),(.321,.635)]:
        p=[]
        for k,(x,y) in enumerate(centers):
            for j in range(4):
                t=pi*(k*2/3+5/6+j*2/9)
                p.append((x+r*cos(t),y+r*sin(t),z))
        loops.append(p)
    for i in range(4):
        if i!=1:
            band(m,loops[i],loops[(i+1)%4],'steel',0,.26)
            continue
        for j in range(12):
            a,b,c,d=strip(loops[1],loops[2],(j,(j+1)%12))
            if j!=3:
                m.face([a,b,c,d],'strap')
            else:
                # Fold-over cam buckle set into the front length of webbing.
                for k,(l,r) in enumerate(zip([0,.28,.326,.485,.53],[.28,.326,.485,.53,1])):
                    a0,a1=interp(a,b,l),interp(a,b,r)
                    b0,b1=interp(d,c,l),interp(d,c,r)
                    def press(p,t):return (p[0],p[1]-.019*int(.3<t<.5),p[2])
                    m.face([press(a0,l),press(a1,r),press(b1,r),press(b0,l)],['strap','steel','latch','steel','strap'][k],[(0,1),(0,0),(1,0),(1,1)] if k==2 else quad)
                for p,q in [(a,b),(d,c)]:
                    fold=[interp(p,q,.28),interp(p,q,.53),press(interp(p,q,.485),.485),press(interp(p,q,.326),.326)]
                    m.face(fold,'steel',rect(.1,.3,.52,.55))

def barrier(m):
    # Casting with a kicked out toe and two drafted fork recesses.
    profile=[(0,.289),(.033,.3),(.151,.3),(.195,.287),(.39,.183),(.439,.172),(.726,.134),(.962,.113),(1,.078)]
    def P(x,z,w,sign):
        loss=max(0,1-abs(x-.55)*8)*.013 if sign<0 else 0
        if abs(x)>1.099:
            loss=.002 if x<0 else .005
            if z>.151:
                x-=np.sign(x)*(.024+.012*sin(z*24+4*x+2*sign))
        if z<=.151:loss=0
        return (x,sign*(w-loss),z-(loss*.72 if z>.98 else 0))
    def end(x,z,w,s):
        if z<=.151:return P(x,z,w,s)
        bevel=.026+.011*sin(25*z-7*x+4*s)
        return x,s*(w-bevel),z-(.012 if z>.98 else 0)
    for s in [-1,1]:
        for i,((a,b),(c,d)) in enumerate(zip(profile,profile[1:])):
            if i<2:continue
            for j in range(4):
                l,r=rev(j%2)
                if i>=6:
                    tile='stripe';l,r=0,1
                    y,Y=(0,.88) if i==6 else (.88,1)
                else:
                    tile='cast'
                    y,Y=[(0,0),(0,0),(.30,.405),(.405,.879),(.879,1),(.88,.295)][i]
                t=-1.1+j*.55
                m.face([P(t,a,b,s),P(t+.55,a,b,s),P(t+.55,c,d,s),P(t,c,d,s)],tile,rect(l,y,r,Y))
        # Bottom corners of each pocket are eased for fork tines
    path=[(-1.1,0),(-.708,0),(-.69,.095),(-.66,.122),(-.44,.122),(-.41,.095),(-.392,0),(0,0),
          (.392,0),(.41,.095),(.44,.122),(.66,.122),(.69,.095),(.708,0),(1.1,0)]
    for i,((x,z),(X,Z)) in enumerate(zip(path,path[1:])):
        u,v=rev(i%2,.01,.99)
        for s in [-1,1]:
            m.face([P(x,z,.30,s),P(X,Z,.30,s),P(X,.151,.30,s),P(x,.151,.30,s)],'cast',rect(u,0,v,.30))
        m.face([P(x,z,.3,-1),P(X,Z,.3,-1),P(X,Z,.3,1),P(x,z,.3,1)],'cast',rect(.01,0,.998,.63))
    for x in [-1.1,1.1]:
        levels=[(0,.3)]+profile[2:]
        for i,((z,w),(Z,W)) in enumerate(zip(levels,levels[1:])):
            a,b=[(0,.365),(.29,.42),(.42,.89),(.79,.901),(.88,.25),(0,.88),(.88,1)][i]
            m.face([end(x,z,w,-1),end(x,z,w,1),end(x,Z,W,1),end(x,Z,W,-1)],'stripe' if i>=5 else 'cast',rect(.01,a,.99,b))
            for sign in [-1,1]:
                if i==0:continue
                m.face([P(x,z,w,sign),P(x,Z,W,sign),end(x,Z,W,sign),end(x,z,w,sign)],'cast',
                       rect(.24,.855,.24+(Z-z)*1.88,.991))
        m.face([P(x,1,.078,-1),P(x,1,.078,1),end(x,1,.078,1),end(x,1,.078,-1)],'cast',rect(.24,.807,.62,.974))
    for i in range(4):
        t=-1.1+i*.55
        m.face([P(t,1,.078,-1),P(t+.55,1,.078,-1),P(t+.55,1,.078,1),P(t,1,.078,1)],'cast',rect(i%2,.65,1-i%2,.997))

def sandbags(m):
    rand=np.random.default_rng(712)
    def r(s=1):return rand.uniform(-s,s)
    # A common displacement field keeps neighbouring courses in register.
    def surface(x,y,level):
        return level*.25+(sin(x*5.7+.83*level+y*3.1)*.008+sin(8*y)*.004 if 0<level<4 else 0)
    for k in range(4):
        xs=[-1.198,-.612+r(.04),r(.04),.606+r(.04),1.198] if k%2==0 else [-1.19,-.885+r(.03),-.3+r(.04),.303+r(.029),.882+r(.03),1.19]
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            m.part()
            cx=(a+b)*.5;dx=(b-a)*.5-.003
            cy=r(.022);dy=.309+r(.011)-.005*k
            side=r(.035)
            lean=r(.025);skew=r(.034);pinch=r(.022)
            rings=[]
            for h,(u,v,ratio) in enumerate([(.954,.86,0),(1.,1.,.5),(.941,.838,1)]):
                c=.17+r(.046)+(h!=1)*.046
                outline=[(-1+c,-1),(1-c,-1),(1,-1+c),(1,1-c),(1-c,1),(-1+c,1),(-1,1-c),(-1,-1+c)]
                pts=[]
                for i,(s,t) in enumerate(outline):
                    x=cx+dx*(s*u+(lean*t+skew)*(h-1))
                    y=cy+dy*(v*t+side*s+pinch*(h-1)+r(.027))
                    z=surface(x,y,k+ratio)
                    if h==0:z+=.005 if k else 0.
                    elif h==2:z-=.005 if k<3 else r(.018)+.019
                    else:z+=r(.017)
                    pts.append((x,y,z))
                rings.append(pts)
            top,mid,base=rings[2],rings[1],rings[0]
            def sideuv(i,v,sec):
                flip=(j+k+sec)%3==1
                lo=.004 if (2*j+k+sec)%4 in [1,2] else .077
                u=[lo,lo+(1-lo)*.14,1-(1-lo)*.11,.998][3-i if flip else i]
                return u,v
            for i in range(8):
                nxt=(i+1)%8
                z=(i+1)%4
                sec=(i+1)//4%2
                def tx(j,v):
                    if z==3:return (.005+.99*j,v)
                    return sideuv(z+j,v,sec)
                fold=(.36+.27*(.5+.5*sin(5*j+4*k+i)))
                if i in [0,4]:
                    ax,ay,az=interp(mid[i],mid[nxt],fold)
                    tip=(ax,ay+(.023+.008*sin(cx*6+k))*(1 if i else -1),az+.022*sin(13*cx+i+k))
                for h,(lo,hi) in enumerate([(base,mid),(mid,top)]):
                    v1,v2=(0,.455+skew) if h==0 else (.455+skew,1)
                    verts=strip(lo,hi,(i,nxt))
                    xy=[tx(0,v1),tx(1,v1),tx(1,v2),tx(0,v2)]
                    if i in [0,4]:
                        apex=interp(tx(0,.477),tx(1,.477),fold)
                        for e in ([0,1,3] if not h else [1,2,3]):
                            m.face([verts[e],verts[(e+1)%4],tip],'sack',[xy[e],xy[(e+1)%4],apex])
                    else:m.face(verts,'sack',xy)
            cap(m,base,'cloth')
            if k==3:
                # A pair of cloth panels follows the crown and meets along the high fold.
                crown=[(cx+dx*u*.94,cy+side*dy*u,1.+r(.012)) for u in [-1,0,1]]
                for a,b,c in [(7,6,0),(2,3,2)]:
                    m.face([top[a],top[b],crown[c]],'sack',[(.08,.925),(.91,.925),(.5,1)])
                for a,b,c,d,l,f in [(7,0,1,2,0,2),(3,4,5,6,2,0)]:
                    points=[top[a],top[b],top[c],top[d],crown[f],crown[1],crown[l]]
                    m.face(points,'cloth',[(0,.21),(.16,0),(.84,0),(1,.21),(1,1),(.5,1),(0,1)])
            else:cap(m,top,'cloth')

def container(m):
    # Unbroken welded perimeter frame, cast corner apertures & channels.
    for k,(a,b,v,n) in enumerate([(1.5,1.2,1,7),(1.2,1.5,1,6),(1.5,1.2,-1,7),(1.2,1.5,-1,6)]):
        P=facefn((0,-v*b,0) if k%2==0 else (v*b,0,0),(v,0,0) if k%2==0 else (0,v,0),(0,0,1))
        A=a-.155;low=.162;high=2.338
        for sign in [-1,1]:
            for z,Z in [(0,low),(high,2.5)]:
                plane(m,P,sign*A,z,sign*a,Z,0,'lock',rect(0,.012,1,.988))
            for t in range(4):
                m.face([P(sign*x,z) for x,z in rect(A,low+t*.544,a,low+(t+1)*.544)],'beam',[(0,0),(0,1),(1,1),(1,0)])
        for t in range(n):
            left=-A+2*A*t/n; right=-A+2*A*(t+1)/n
            plane(m,P,left,0,right,low,0,'beam',rect(t%2,.0,1-t%2,.82))
            plane(m,P,left,high,right,2.5,0,'beam',rect(t%2,.04,1-t%2,1))
        deep=-.082
        # Return flanges
        for l,r in [(-A,A),(A,-A)]:
            z=low if l<0 else high
            if k==3:
                m.face([P(l,z),P(r,z),P(r,z,deep),P(l,z,deep)],'beam' if z==low else 'steel',rect(.32,.0,.73,.35))
            m.face([P(l,low),P(l,high),P(l,high,deep),P(l,low,deep)],'beam',rect(.21,.02,.85,.41))
        if k==3:
            # Twin doors with deep central overlap and continuous lock stiles.
            for s in [-1,1]:
                m.face([P(x,z,deep) for x,z in rect(0,low,.035*s,high)],'steel',[(0,.05),(0,.6),(1,.6),(1,.05)])
                for j in range(2):
                    l=.035+j*.505;r=l+.505
                    # The top and bottom parts of the bar are reused without the lever.
                    z=low
                    for H,t,T in [(.398,0,.665),(.398,0,.665),(.186,.676,1),(.398,0,.665),(.398,0,.665),(.398,0,.665)]:
                        m.face([P(s*x,Z,deep) for x,Z in rect(l,z,r,z+H)],'lever',rect(j,t,1-j,T))
                        z+=H
            continue
        for j in range(n):
            sections=[(0,0),(.234,0),(.388,.055),(.81,.055),(1,0)] if k%2==0 and j in (0,n-1) else [(0,0),(1,0)]
            for z in [low,high]:
                x0=-A+2*A*j/n;x1=x0+2*A/n
                pts=[P(x0,z),P(x1,z)]+[P(x0+t*(x1-x0),z,deep+h) for t,h in reversed(sections)]
                m.face(pts,'beam' if z==low else 'steel',[(0,.55),(1,.55)]+[(t,.05+h*6) for t,h in reversed(sections)])
            for (u,h),(U,H) in zip(sections,sections[1:]):
                x,X=[-A+2*A*(j+t)/n for t in [u,U]]
                for i in range(4):
                    t=low+i*.544
                    m.face([P(x,t,deep+h),P(X,t,deep+H),P(X,t+.544,deep+H),P(x,t+.544,deep+h)],'red',rect(u,i%2,U,1-i%2))
    P=facefn((0,0,0),(1,0,0),(0,1,0))
    plane(m,P,-1.5,-1.2,1.5,1.2,0,'steel',rect(.1,.03,.9,.31))
    for i in range(7):
        for j in range(4):
            plane(m,P,-1.5+i*3/7,-1.2+j*.6,-1.5+(i+1)*3/7,-1.2+(j+1)*.6,2.5,'red',rect(0,j%2,1,1-j%2))

def gold(m):
    # Welded cage. The holes are real through-holes and the rods share their roots with the tray.
    z0=.166;floor=.263;rim=1.239;end=1.30
    def ring4(w,d,z):return [(x,y,z) for x,y in rect(-w,-d,w,d)]
    base=ring4(.70,.45,z0)
    floorout=ring4(.70,.45,floor); floorin=ring4(.656,.406,floor)
    low=ring4(.70,.45,rim); high=ring4(.70,.45,end)
    inside=ring4(.656,.406,rim); lip=ring4(.656,.406,end)
    cap(m,base,'steel',(0,0,1,.3))
    band(m,base,floorout,'steel')
    cap(m,floorin,'steel',(0,0,1,.47))
    band(m,low,high,'pipe',.03,1)
    band(m,high,lip,'steel',.72,.97)
    band(m,inside,lip,'steel',.18,.76)
    for i in range(4):
        j=(i+1)%4
        v=Vector(floorout[j])-Vector(floorout[i]);length=v.length;v.normalize()
        n=4 if i%2==0 else 1
        def pt(u,d,z):
            p=Vector(floorout[i])+u*v+d*Vector((-v.y,v.x,0));p.z=z
            return tuple(p)
        cuts=[0,.044]
        for l in range(n):
            center=(l+1)*length/(n+1)
            cuts.extend([center-.013,center+.013])
        cuts.extend([length-.044,length])
        for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
            if k%2==0:
                m.face([pt(u,0,z) for u,z in rect(a,floor,b,rim)],'pipe',[(0,0),(0,1),(1,1),(1,0)])
                if k>0 and k<len(cuts)-2:
                    m.face([pt(u,.044,z) for u,z in rect(a,floor,b,rim)],'pipe',[(0,.2),(0,.64),(1,.64),(1,.2)])
            else:
                for u in [a,b]:
                    m.face([pt(u,d,z) for d,z in rect(0,floor,.044,rim)],'steel',[(0,.11),(0,.46),(1,.46),(1,.11)])
                for z in (floor,rim):
                    m.face([pt(u,d,z) for u,d in rect(a,0,b,.044)],'steel',rect(0,.13,1,.54 if z==floor else .24))
    # Loaded truck wheels, with a flat bottom and crown.
    for x in [-.533,.533]:
        for y in [-.353,.353]:
            m.part()
            wheels=[]
            for delta in [-.038,.038]:
                pts=[]
                for i in range(8):
                    t=(i+.5)*pi/4
                    pts.append((x+.095*cos(t),y+delta,.082*(1+sin(t)/cos(pi/8))))
                cap(m,pts,'wheel',axes=(0,2));wheels.append(pts)
            band(m,*wheels,'steel',.035,.14)
    # Stagger the shoulders of the top row of bullion. Model the mass and bake the joints.
    m.part()
    ingots=[ring4(w,d,z) for w,d,z in [(.59,.346,.268),(.59,.346,.554),(.542,.315,.571),(.534,.305,.635)]]
    cap(m,ingots[0],'steel',(0,0,1,.18))
    band(m,ingots[0],ingots[1],'bullion',.0,1,[3,2,3,2])
    band(m,ingots[1],ingots[2],'bullion',.89,1,[3,2,3,2])
    band(m,ingots[2],ingots[3],'bullion',.806,.997,[3,2,3,2])
    for i in range(3):
        for j in range(2):
            m.face([(x,y,.635) for x,y in rect(-.534+.356*i,-.305+.305*j,-.534+.356*(i+1),-.305+.305*(j+1))],'bullion',rect(i%2,j,1-i%2,1-j))
    for j,(x,y,h,r,angle) in enumerate([(-.398,-.043,.571,.191,-.13),(0,-.066,.642,.193,.16),(.398,.029,.547,.191,-.097)]):
        m.part()
        prev=None
        for level,(u,f) in enumerate([(0,.93),(.28,1),(.579,.81),(.773,.26),(.835,.29),(1,.491)]):
            pts=[]
            for i in range(6):
                t=i*pi/3+angle
                z=.639+u*h
                if level==5:z+=.018*sin(7*i-3*j)
                pts.append((x+cos(t)*f*r+u*u*.052*(1-j),y+sin(t)*f*.25+.043*u,z))
            if prev is None:cap(m,pts,'money',(.23,0,.73,.08))
            else:
                for i in range(6):
                    s,t=[0,.152,.848,1,.848,.152,0][i:i+2]
                    if level<=3:
                        s,t=[(.995,.732),(.96,.721),(.374,.01),(.03,.37),(.103,.867),(.99,.715)][i]
                        if i<3 and j==1:s,t=.39*s,.39*t
                    m.face(strip(prev,pts,(i,(i+1)%6)),'money',rect(s,last,t,u))
            last=u
            prev=pts
        cap(m,pts,'money',(.22,.888,.71,.999))
