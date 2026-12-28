"""Tables in Blender coordinates. Model positions are measured in metres."""
from math import pi, cos, sin, atan2, radians
import bpy
from mathutils import Vector, geometry

# One placement chart drives both the sculpted relief and its painted shading.
grass=[
    [(.104,.178,13),(-.349,.37,-18),(.238,-.31,-12)],
    [(.009,-.339,-22),(-.27,-.337,14),(-.143,.062,5)]]
daisy=[(.081,-.174),(.249,.069)]
stone=[(.347,.22),(-.282,-.001)]
petals=[
    [(-.167,.030,39,1),(.017,.069,-17,0),(-.305,-.37,86,0),(-.039,-.107,103,1),
     (-.151,.324,169,0),(.234,-.238,-10,0),(-.096,.273,10,1),(.089,-.039,53,0)],
    [(.214,-.08,96,1),(-.312,-.099,-8,0),(-.058,.295,178,0),(.127,.245,115,1),
     (.372,.221,44,0),(.174,.181,69,0),(.345,.121,-22,1),(.119,.045,13,0)]]
snow=[
    [(-.131,.080,.131,.080,.31),(-.257,-.098,.120,.082,-.14)],
    [(.230,.222,.139,.094,-.23),(.098,.016,.119,.098,.13)]]
moon=[
    [(.158,-.116,.081,.071,-.3),(.286,.285,.085,.078,.23),(.123,-.281,.077,.071,.13)],
    [(.293,-.173,.082,.074,-.3),(-.242,-.211,.086,.08,.23),(.226,.097,.076,.071,.13)]]
# Inlaid radiating marks share perimeter vertices with the parent surface.
spark={
  3:[[(.21465,-.279158),(-.131693,.296518),(-.077,-.07)],
     [(.135,.349659),(-.340879,.246),(.363588,.150561)]],
  4:[[(-.018,.123),(.076759389,-.175277106),(-.294008879,.297442532)],
     [(.009,-.077899934),(-.121813161,-.093),(.176016821,-.274427093)]]}
# board centres, half length, half width, local angle
boards=[(-.150,.308,.296,.138,0),(.308,.150,.296,.138,pi/2),
        (.150,-.308,.296,.138,0),(-.308,-.150,.296,.138,pi/2),(0,0,.15,.15,0)]
def coord(x,y,u,v,a):
    return (x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v)
def rr(w,h,r,N=3):
    pts=[]
    for i,(x,y) in enumerate([(w-r,-h+r),(w-r,h-r),(-w+r,h-r),(-w+r,-h+r)]):
        for j in range(N+1):
            a=(i-1+j/N)*pi/2
            pts.append((x+r*cos(a),y+r*sin(a)))
    return pts
def wave(j,k,t):
    a=pi*(2*t-1)
    return (.265-.24*k-.08*j)+(.033,.023,.031)[k]*sin(a*1.06+.64*k)+.007*cos(a*2.15+.85*k)
def uv(x,y):
    return x/1024,y/1024
def leaf_rect(n):
    return 774+(n%3)*85,878+(n//3)*50,74,40
def bottom_rect(n):
    return 775+(n%3)*85,774+(n//3)*52,72,41
def side_rect(n):
    return 6,775+42*n,756,28
def top_rect(n):
    return 6+256*(n%4),6+256*(n//4),244,244

class Form:
    spark_ratio=.65
    def __init__(self,i,j):
        self.i,self.j=i,j
        self.v=[]
        self.fs=[[],[]]
        self.holes=[]
        self.sharp=set()
    def vert(self,x,y,z):
        self.v.append((x,y,z))
        return len(self.v)-1
    def edge(self,ring):
        self.sharp.update(tuple(sorted((v,ring[k-1]))) for k,v in enumerate(ring))
    def flat_uv(self,id):
        x,y,_=self.v[id]
        x0,y0,w,h=top_rect(2*self.i+self.j)
        return uv(x0+w*(.5+x/.932),y0+h*(.5+y/.932))
    def face(self,vs,uvs=None,part=0):
        if uvs is None: uvs=[self.flat_uv(v) for v in vs]
        assert len(vs)==3
        self.fs[part].append((tuple(vs),tuple(uvs)))
    def quad(self,vs,uvs=None):
        if uvs is None: uvs=[self.flat_uv(v) for v in vs]
        for tri in [(0,1,2),(0,2,3)]:
            self.face([vs[k] for k in tri],[uvs[k] for k in tri])
    def band(self,low,high):
        for p,q in enumerate(low):
            self.quad([low[p-1],q,high[p],high[p-1]])
    def cap(self,ring,mid,part=0):
        for k,p in enumerate(ring):
            self.face((ring[k-1],p,mid),part=part)
    def fill(self):
        rings=[self.rim]+self.holes
        ids=[]; edges=[]; holes=[]
        for i,ring in enumerate(rings):
            s=len(ids)
            ids+=ring
            edges.extend((s+k,s+(k+1)%len(ring)) for k in range(len(ring)))
            if i: holes.append(set(ring))
        xy=[Vector(self.v[u][:2]) for u in ids]
        vs,_,tris,original,_,_=geometry.delaunay_2d_cdt(xy,edges,[],0,.000001,True)
        assert len(vs)==len(ids), (self.i,self.j,len(vs),len(ids))
        for tri in tris:
            t=tuple(ids[original[k][0]] for k in tri)
            def contains(ring):
                x,y=(sum(self.v[i][k] for i in t)/3 for k in [0,1])
                inside=False
                for z,a in enumerate(ring):
                    X,Y,_=self.v[a]
                    U,V,_=self.v[ring[z-1]]
                    if (Y>y)!=(V>y) and x<X+(U-X)*(y-Y)/(V-Y): inside=not inside
                return inside
            if any(h.issuperset(t) and contains(ring) for h,ring in zip(holes,self.holes)): continue
            self.face(t)
    def shell(self):
        i=self.i
        dz=-.020 if i==5 else 0.
        # Same footprint as the old modules. Keep the horizontal runs straight.
        style=[(.453,.068,-.12,1),(.478,.084,-.095,.79),
               (.480,.086,-.036,.246),(.466,.072,-.010,0),(.437,.043,0,0)]
        if i==5:
            style=[(.455,.053,-.12,1),(.479,.066,-.101,.83),
                   (.480,.067,-.026,.20),(.466,.053,0,0)]
        loops=[]
        for w,r,h,f in style:
            loops.append([self.vert(x,y,h+dz) for x,y in rr(w,w,r)])
        x,y,w,h=bottom_rect(i)
        def b_uv(v):
            a,b,_=self.v[v]
            return uv(x+w*(.5+a/.91),y+h*(.5+b/.91))
        mid=self.vert(0,0,dz-.12)
        for k,p in enumerate(loops[0]):
            tri=[p,loops[0][k-1],mid]
            self.face(tri,list(map(b_uv,tri)))
        x,y,w,h=side_rect(i)
        def suv(k,b):
            u=(k//4+(k%4)*.046)/4
            return uv(x+w*u,y+h*(1-style[b][-1]))
        for b in range(3):
            A,B=loops[b:b+2]
            for k in range(len(A)):
                l=(k+1)%len(A)
                self.quad([A[k],A[l],B[l],B[k]],
                          [suv(k,b),suv(k+1,b),suv(k+1,b+1),suv(k,b+1)])
        if i!=5: self.band(loops[-2],loops[-1])
        self.rim=loops[-1]
    def leaf(self,x,y,ang,g,l):
        # Three cross sections along a bent blade, out of the surface itself.
        a=radians(ang)
        p=l-1
        H=[.063,.088,.054][l]*(1-.055*(g==0 and l!=1))
        bend=p*.041 if p else (.025 if g!=0 else -.024)
        back=[-.014,.021,-.012][l]
        x,y=coord(x,y,.042*p,.009 if not p else -.008,a)
        def pt(u,v,h): return self.vert(*coord(x,y,u,v,a),h)
        def section(cx,cy,w,d,z,s):
            return [pt(cx+q*w,cy+r*d,z-s*q) for q,r in [(-1,0),(0,-1),(1,0),(0,1)]]
        low=section(0,0,.021,.0175,0,0)
        self.holes.append(low); self.edge(low)
        mid=section(bend*.31,back*.31,.024,.019,H*.56,bend*.21)
        if p:
            tip=[pt(bend-.013,back+.006,H-.008+p*.008),pt(bend,back-.013,H-.011),
                 pt(bend+.013,back+.006,H-.008-p*.008)]
            apex=pt(bend+.025*p,back-.006,H-.006)
            f=.79
        else:
            tip=[pt(bend-.010,back+.003,H-.006+bend*.24),pt(bend,back-.012,H-.009),
                 pt(bend+.010,back+.003,H-.006-bend*.24)]
            f=.91
        ox,oy,W,T=leaf_rect(g*3+l)
        def U(q,r):return uv(ox+W*q/4,oy+T*r)
        for k in range(4):
            b=(k+1)%4
            self.quad([low[k],low[b],mid[b],mid[k]],[U(k,0),U(k+1,0),U(k+1,.55),U(k,.55)])
        for k in range(2):
            self.quad([mid[k],mid[k+1],tip[k+1],tip[k]],
                      [U(k,.55),U(k+1,.55),U(k+1,f),U(k,f)])
        self.face([mid[2],mid[3],tip[2]],[U(2,.55),U(3,.55),U(2,f)])
        self.face([mid[3],mid[0],tip[0]],[U(3,.55),U(4,.55),U(4,f)])
        self.face([mid[3],tip[0],tip[2]],[U(3,.55),U(4,f),U(2,f)])
        if p:
            self.face([tip[0],tip[1],apex],[U(0,f),U(1,f),U(1,1)])
            self.face([tip[1],tip[2],apex],[U(1,f),U(2,f),U(1,1)])
            self.face([tip[2],tip[0],apex],[U(2,f),U(4,f),U(3,1)])
        else:
            self.face(tip,[U(4,f),U(3,1),U(2,f)])
    def mound(self,x,y,w,h,a,z,N,fac=1):
        outer=[]
        for k in range(N):
            t=k*2*pi/N
            outer.append(self.vert(*coord(x,y,w*cos(t),h*sin(t),a),0))
        self.holes.append(outer)
        if fac<1:
            inside=[self.vert(*coord(x,y,w*fac*cos(k*2*pi/N),h*fac*sin(k*2*pi/N),a),z*.83) for k in range(N)]
            self.band(outer,inside)
            outer=inside
        self.cap(outer,self.vert(x,y,z))
    def relief(self):
        i,j=self.i,self.j
        if i==0:
            for g,group in enumerate(grass[j]):
                for l in range(3):self.leaf(*group,g,l)
            self.mound(*daisy[j],.056,.053,0,.028,10)
        elif i==1:
            # A rippled dune has a long shallow slope and a short slip face.
            for k in range(3):
                N=7
                L=[];C=[];R=[]
                for l in range(N+2):
                    t=l/(N+1)
                    x=(2*t-1)*(.32-.024*(k%2))
                    y=wave(j,k,t)
                    f=sin(pi*t)**.68
                    if l==0 or l==N+1:
                        v=self.vert(x,y,0); L.append(v); C.append(v); R.append(v)
                    else:
                        L.append(self.vert(x,y-.043*f,0)); C.append(self.vert(x,y,.016*f))
                        R.append(self.vert(x,y+.067*f,0))
                self.holes.append(L+R[-2:0:-1])
                for P,Q in [(L,C),(C,R)]:
                    self.face([P[0],P[1],Q[1]])
                    for l in range(1,N): self.quad([P[l],P[l+1],Q[l+1],Q[l]])
                    self.face([P[N],P[N+1],Q[N]])
            self.mound(*stone[j],.043,.034,-.43,.028,7,.63)
        elif i==2:
            for x,y,a,c in petals[j]:
                self.mound(x,y,.035,.021,radians(a),.010,8)
        elif i in (3,4):
            for x,y,w,h,a in (snow if i==3 else moon)[j]:
                self.mound(x,y,w,h,a,.024 if i==3 else .022,10 if i==3 else 7)
            for x,y in spark[i][j]:
                w,h,z,u=(.020,.020,.004,.012) if i==3 else (.01626,.018,0,.016)
                seq=[]
                for n in range(8):
                    t=pi/4*n; f=self.spark_ratio if n%2 else 1
                    seq.append(self.vert(x+w*cos(t)*f,y+h*sin(t)*f,z))
                self.holes.append(seq)
                self.cap(seq,self.vert(x,y,u),1)
        elif i==5:
            for x,y,w,h,a in boards:
                # Outer panels turn around the centre in a pinwheel.
                P=[]
                for d,z,r in [(0,-.020,.032),(.018,-.002,.022)]:
                    ring=[]
                    for u,v in rr(w-d,h-d,r,1 if d else 2):
                        ring.append(self.vert(*coord(x,y,u,v,a),z))
                    P.append(ring)
                self.holes.append(P[0])
                A,B=P
                for n in range(4):
                    u,v=3*n,2*n
                    self.quad([A[u-1],A[u],B[v],B[v-1]])
                    self.face([A[u],A[u+1],B[v]])
                    self.face([A[u+1],A[u+2],B[v+1]])
                    self.face([A[u+1],B[v+1],B[v]])
                self.cap(P[1],self.vert(x,y,0))
    def make(self,materials):
        self.shell();self.relief();self.fill()
        print('Sculpt',self.i,self.j,len(self.v),'verts',sum(map(len,self.fs)),'tris')
        assert sum(map(len,self.fs))==2*len(self.v)-4
        for part,faces in enumerate(self.fs):
            if not faces:continue
            m=bpy.data.meshes.new(['hard','hard.001'][part])
            ids=sorted(set(v for t,uvs in faces for v in t)); index={v:k for k,v in enumerate(ids)}
            m.from_pydata([self.v[v] for v in ids],[],[tuple(index[v] for v in t) for t,uvs in faces])
            m.materials.append(materials[part])
            attr=m.uv_layers.new(name='Paint')
            for k,(vs,uvs) in enumerate(faces):
                m.polygons[k].use_smooth=True
                for t,st in enumerate(uvs): attr.data[3*k+t].uv=st
            for e in m.edges:
                if tuple(sorted(ids[k] for k in e.vertices)) in self.sharp: e.use_edge_sharp=True
            m.update()
            o=bpy.data.objects.new(['hard','hard-light'][part],m)
            bpy.context.scene.collection.objects.link(o)
            o.select_set(True)
