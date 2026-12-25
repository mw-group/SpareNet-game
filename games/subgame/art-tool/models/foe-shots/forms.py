"""Hand-laid meshes. Atlas coordinates in pixels, measured down from the top."""
from math import pi,sin,cos,sqrt,radians
import numpy as np
import bpy,bmesh

TAU=2*pi
def uvbox(x,y,w,h):
    return lambda u,v:(x+w*u,y+h*v)

class Form:
    def __init__(self,name):
        self.name=name
        self.p=[];self.f=[];self.xy=[];self.flags=[]
        self.slot=0
    def point(self,p):
        self.p.append(tuple(p))
        return len(self.p)-1
    def face(self,indices,uv):
        if isinstance(uv,dict):uv=[uv[i] for i in indices]
        if callable(uv):uv=[uv(i) for i in indices]
        if len(indices)==4:
            for ids in ((0,1,2),(2,3,0)):
                self.face([indices[k] for k in ids],[uv[k] for k in ids])
            return
        assert len(set(indices))==3
        self.f.append(list(indices));self.xy.extend(uv);self.flags.append(self.slot)
    def build(self,materials):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.p,[],self.f)
        layer=me.uv_layers.new(name="Paint")
        for loop,(u,v) in zip(layer.data,self.xy):loop.uv=u/512,1-v/512
        for name in materials:me.materials.append(bpy.data.materials[name])
        for f,n in zip(me.polygons,self.flags):
            f.material_index=n
            f.use_smooth=True
        me.update()
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges)
        bm.to_mesh(me);bm.free()
        me.update()
        ob=bpy.data.objects.new(self.name,me)
        bpy.context.collection.objects.link(ob)
        return ob
    def strip(self,A,B,ua,ub,flip=()):
        # Two closed loops with a seam at vertex 0. Merge their knots.
        n=len(A);m=len(B)
        i=j=0
        while i<n or j<m:
            a=(i+.5)/n if i<n else 2
            b=(j+.5)/m if j<m else 2
            p=[A[i%n]];uv=[ua(i/n)]
            if a<=b:
                i+=1;p.append(A[i%n]);uv.append(ua(i/n))
            if b<=a:
                p.append(B[(j+1)%m]);uv.append(ub((j+1)/m))
            p.append(B[j%m]);uv.append(ub(j/m))
            if b<=a:j+=1
            if i in flip and len(p)==4:p=p[1:]+p[:1];uv=uv[1:]+uv[:1]
            self.face(p,uv)
    def fan(self,A,k,ua,tip):
        for i,a in enumerate(A):
            self.face([a,A[(i+1)%len(A)],k],[ua(i/len(A)),ua((i+1)/len(A)),tip])

# Flight direction -Y. Front and back share a gently cupped, clipped paper edge.
def letter():
    m=Form('page')
    # Seven points on each long edge, with a soft lift at the tips of the folds.
    outline=[(0,-.200),(.108,-.193),(.165,-.160),(.187,-.113),
             (.177,.122),(.155,.180),(.095,.194),(0,.199)]
    outline+= [(-x,y) for x,y in outline[-2:0:-1]]
    def bend(x,y):
        return .013+.072*(abs(x)/.187)**2.85+.003*(y/.2)**2+.009*(x/.187)*(y/.2)
    # UVs follow the real plan so the emboss stays round across the central fold.
    def xy(i):
        x,y=m.p[i][:2];return x/.374+.5,.5-y/.400
    top=[m.point((x,y,bend(x,y))) for x,y in outline]
    base=[m.point((x*.985,y*.985,bend(x,y)-.024)) for x,y in outline]
    for face in range(2):
        p=base if face else top
        box=uvbox(167,8,145,144) if face else uvbox(8,8,144,144)
        def inside(i):return box(*xy(i))
        a,b=[m.point((sgn*.066,.002,-.009 if face else .034)) for sgn in [1,-1]]
        for j,(L,R,h) in enumerate([(0,7,a),(7,14,b)]):
            for i in range(L,R):m.face([p[i],p[(i+1)%14],h],inside)
        for i in [0,7]:m.face([p[i],a,b],inside)
    # Border is rolled out just outside the cover artwork
    for i in range(14):
        j=(i+1)%14
        def edge(k,r=72):
            u,v=xy(k)
            return (80+(2*u-1)*r,80+(2*v-1)*r)
        m.face([top[i],top[j],base[j],base[i]],[edge(i),edge(j),edge(j,75.5),edge(i,75.5)])
    return m

# A folded dart. Cross sections include the keel and both swept-up ears.
def plane():
    m=Form('page')
    # upper surface runs from inner spine to rolled tip, lower from tip to keel
    # (inner width, span, inner y, outer y, central deck, shoulder, tip, keel)
    sections=[
       (.018,.039,-.302,-.308,.014,.018,.014,-.028),
       (.026,.116,-.043,-.062,.026,.025,.027,-.074),
       (.031,.166,.133,.105,.023,.024,.032,-.095),
       (.030,.195,.166,.233,.016,.021,.066,-.083)]
    loops=[]; deck={};hull={}
    # Two unfolded, tapered islands. Rim and trailing edges have a separate ribbon.
    for j,(a,w,y,Y,z,h,H,k) in enumerate(sections):
        loop=[]
        for s in (1,-1):
            ay=y
            if j==3:ay=.187
            l=.018 if j<2 else (.026 if j==2 else .031)
            q=[(a,ay,h),(w-l*.65,Y-(.023 if j==3 else 0), H-(.023 if j==3 else .003)),(w,Y,H),
               (w-.004,Y+.004,H-(.040 if j==3 else .019)),(a*.95,ay+.003,h-.021),(a*.52,ay-(.021 if j==3 else 0),k)]
            # At the narrow collar one inner point does double duty.
            if j<3:q.pop(1)
            side=[m.point((s*x,b,c)) for x,b,c in q]
            loop=loop+side if s==1 else side[::-1]+loop
            for i in side[:-3]:
                x,b,c=m.p[i];deck[i]=(x/.390+.5,(b+.308)/.548)
            for index,i in enumerate(side[-3:]):
                x,b,c=m.p[i]
                hull[i]=(.5+s*([w/.39,.22*w/.195,.032*w/.195][index]),(b+.308)/.548)
        loops.append(loop)
    def upper(i):
        u,v=deck[i];return 71+(u-.5)*132,166+158*v
    def lower(i):
        u,v=hull[i];return 209+(u-.5)*126,166+158*v
    for j in range(3):
        A,B=loops[j:j+2]
        m.face([A[4],A[5],B[len(B)//2],B[len(B)//2-1]],upper)
        m.face([A[-1],A[0],B[0],B[-1]],lower)
        for s in (1,-1):
            # Work from spine to keel on each half
            def side(P):return P[len(P)//2:] if s==1 else P[:len(P)//2][::-1]
            P,Q=side(A),side(B)
            m.face([P[0],P[1],Q[1],Q[0]],upper)
            if j==2:m.face([P[1],Q[2],Q[1]],upper)
            for k in (3,2):m.face([P[-k],P[1-k],Q[1-k],Q[-k]],lower)
            def rim(i,d):
                x,y,z=m.p[i]
                return 282+171*(y+.308)/.548,282+(s+1)*7.3+5.9*d
            m.face([P[-4],Q[-4],Q[-3],P[-3]],[rim(P[-4],0),rim(Q[-4],0),rim(Q[-4],1),rim(P[-4],1)])
    # Concave rear cap, fan out from each inner fold
    L=loops[-1]
    def back(i):
        x,y,z=m.p[i];return 366+408*x,312+(.067-z)*84
    for P in (L[6:],L[:6][::-1]):
        m.face([P[0],P[1],P[3],P[4]],back);m.face([P[1],P[2],P[3]],back)
    m.face([L[5],L[6],L[10],L[1]],back)
    m.face([L[1],L[10],L[11],L[0]],back)
    # Rose-coloured beak grows directly out of the open front loop.
    # Three superfluous control points are collapsed after lofting.
    A=loops[0]
    # loop starts at left keel and passes over the crown
    B=[m.point(p) for p in [(-.026,-.384,.013),(-.001,-.373,.045),(.028,-.384,.013),(.001,-.381,-.012)]]
    B=B[-1:]+B[:-1]
    box=uvbox(463,281,44,43)
    m.strip(A,B,lambda u:box(u,1),lambda u:box(u,.50))
    C=[m.point(p) for p in [(.001,-.447,-.005),(-.013,-.437,.020),(.014,-.437,.020)]]
    m.strip(B,C,lambda u:box(u,.5),lambda u:box(u,.286))
    m.fan(C,m.point((.001,-.5,-.043)),lambda u:box(u,.286),box(.50,0))
    # Weld the keel at the collar and let the long top folds taper into
    # the shoulders of the plane. All three edges have continuous UVs.
    for a,b in [(loops[0][-1],loops[0][0]),(loops[1][4],loops[2][4]),(loops[1][5],loops[2][5])]:
        if a==loops[0][-1]:m.p[b]=(0.,-.302,-.028)
        for i,f in enumerate(m.f):
            if a in f:
                k=f.index(a);f[k]=b
                x,y=m.xy[i*3+k]
                m.xy[i*3+k]=(209,y) if a==loops[0][-1] and y<220 else (box(1,1) if a==loops[0][-1] else upper(b))
            if b==loops[0][0] and b in f:
                k=f.index(b);x,y=m.xy[i*3+k]
                if y<220:m.xy[i*3+k]=(209,y)
        for i in range(len(m.f)-1,-1,-1):
            if len(set(m.f[i]))!=3:
                del m.f[i],m.flags[i],m.xy[i*3:i*3+3]
    # Strip the three unused vertices
    live=sorted(set(i for f in m.f for i in f))
    m.f=[[live.index(i) for i in f] for f in m.f]
    m.p=[m.p[i] for i in live]
    return m

def spark():
    m=Form('glow')
    # Asymmetric flame. Sections elliptical in the YZ plane.
    orb=uvbox(326,6,180,148)
    pole=m.point((.166,0,-.011))
    core=[(.125,.105,.103,-.008,.15,8),
          (.027,.169,.165,-.005,.32,9),
          (-.079,.139,.135,.005,.50,8),
          (-.143,.088,.084,.052,.665,6),
          (-.222,.044,.043,.056,.84,4)]
    for j,(x,w,h,z,t,n) in enumerate(core):
        row=[]
        for i in range(n):
            a=TAU*i/n-pi/2
            row.append(m.point((x-.006*sin(2*a+j),w*cos(a),z+h*sin(a))))
        v=lambda u:orb(u,t)
        if j==0:m.fan(row,pole,v,orb(.5,0))
        else:m.strip(prev,row,lambda u:orb(u,last),v)
        prev,last=row,t
    m.fan(row,m.point((-.292,-.012,.122)),v,orb(.5,1))
    m.slot=1
    # Spine of a loose twisted briar. One triangular rib at each station.
    # Elevation angles are staggered so it cradles the ball instead of fencing it in.
    # A rising, lopsided helix: swing under the tail, run across the
    # foreground low, then turn up around the bright leading edge.
    az=[80,119,153,185,217,250,280,311,343,376,409,445,480]
    zs=[-.135,-.141,-.124,-.106,-.094,-.096,-.073,-.018,.031,.057,.080,.119,.153]
    rad=[.186,.192,.194,.201,.20,.204,.205,.204,.2,.199,.198,.194,.191]
    paths=[]
    for degree,z,radius in zip(az,zs,rad):
        r=sqrt(radius**2-z*z)
        paths.append(np.array([r*cos(radians(degree)),r*sin(radians(degree)),z]))
    def unit(a):return a/np.linalg.norm(a)
    stem=uvbox(282,166,224,50)
    rows=[]
    for j,p in enumerate(paths):
        T=unit(paths[min(len(paths)-1,j+1)]-paths[max(0,j-1)])
        S=unit(np.cross(T,p));N=np.cross(S,T)
        r=[.016,.029,.034,.031,.032,.037,.040,.037,.031,.038,.037,.035,.021][j]
        # broad face outside, seam on underside
        rows.append([m.point(p+r*(k*N+l*S)) for k,l in ((-.64,0),(.55,-1.12),(.60,1.12))])
    # Elongate the tips and break up the long strokes with thorn outgrowths.
    # Each shoot replaces one of the broad facets of the vine.
    thorns={2:((-.239,.011,-.177),0),5:((.013,-.221,.032),1),
            10:((-.071,.214,.188),2),8:((.208,-.025,.165),3)}
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        def uv(J,K):return stem(J/12,K/3)
        for k in range(3):
            l=(k+1)%3
            P=[a[k],a[l],b[l],b[k]]
            U=[uv(j,k),uv(j,k+1),uv(j+1,k+1),uv(j+1,k)]
            if j in thorns and k==(0 if j in (5,8) else 1):
                q,id=thorns[j]
                tip=m.point(q)
                box=uvbox(400+id*29,226,19,45)
                if id in [1,2]:
                    # A second bend along the light-facing rim.
                    t=np.array(q)
                    v=m.point(.58*np.array(m.p[P[2]])+.42*t+.019*unit(np.array(m.p[P[2]])-m.p[P[0]])
                                +np.array([0,-.012,0])*(id==1))
                    for n in range(4):
                        a1=P[n];a2=P[(n+1)%4]
                        u1=box(n/4,1);u2=box((n+1)/4,1)
                        peak=box(.5,0)
                        mid=box(.5,.466)
                        if n==1:
                            m.face([a1,a2,v],[u1,u2,mid]);m.face([a1,v,tip],[u1,mid,peak])
                        elif n==2:
                            m.face([a1,a2,v],[u1,u2,mid]);m.face([v,a2,tip],[mid,u2,peak])
                        else:m.face([a1,a2,tip],[u1,u2,peak])
                else:m.fan(P,tip,lambda u:box(u,1),box(.5,0))
            else:m.face(P,U)
    p=m.point((.085,.128,-.117))
    q=m.point((-.086,.043,.162))
    for g,P,T in [(0,rows[0],p),(1,rows[-1],q)]:
        box=uvbox(7,167+28*g,16,17)
        m.fan(P,T,lambda u:box(u,1),box(.5,0))
    # Pin the six extrema, while retaining the sweep through the centre.
    def fit(q,lo,hi):
        return (q-q.min())*(hi-lo)/np.ptp(q)+lo
    x,y,z=np.array(m.p).T
    m.p=list(zip(fit(x,-.292,.208),fit(y,-.210,.212),fit(z,-.19,.19)))
    return m

def crown():
    m=Form('thorn')
    def xyz(a,r,s,z):
        return r*cos(a)-s*sin(a),r*sin(a)+s*cos(a),z
    # Interlock the eight diamonds around the ring. One low saddle between shoots.
    nb=8;da=TAU/nb
    offset=-.046
    saddles=[];shoots=[]
    for j in range(nb):
        a=offset+da*(j-.5)
        d=.039*sin(5*a)
        saddles.append([m.point(xyz(a,r,0,h)) for r,h in
                         [(.945+d,-.145+d*.5),(1.37+d,-.154-d*.36),(1.18+d,.247+.048*cos(a*3))]])
    for j in range(nb):
        a=offset+j*da
        d=.021*sin(3*a)
        shoots.append([m.point(xyz(a,r,0,h)) for r,h in [(.777+d,-.028),(1.449+d,-.020)]])
    for j in range(nb):
        a=offset+j*da
        L,R=saddles[j],saddles[(j+1)%nb]
        I,O=shoots[j]
        box=uvbox(5+j*64,507,54,-154)
        A=[I,L[2],O,R[2]]
        base=[.08,.228,.08,.228,.08]
        def ua(u):return box(u,base[int(round(u*4))])
        for c,S in enumerate([L,R]):
            def x(t):return 1-t if c else t
            uvs={I:box(x(0),.08),O:box(.5,.08),S[2]:box(x(.25),.228),
                 S[0]:box(x(.013),0),S[1]:box(x(.30),0)}
            for f in [(I,S[2],S[0]),(O,S[1],S[2])]:m.face(f,uvs)
            u=(2*j+1)*31.25+6;v=u+(2*c-1)*31.25
            m.face([I,S[0],S[1],O],[(u,334),(v,334),(v,343),(u,343)])
        # irregular curling profiles. The shoulder and the golden cap have opposing sweeps.
        h=[1.34,.91,1.46,1.15,1.30,.91,1.385,1.055][j]
        r=[1.69,1.53,1.658,1.63,1.625,1.606,1.607,1.67][j]
        handed=[1,-1,1,1,-1,1,-1,-1][j]
        drift=[.04,-.05,.04,.025,-.045,-.068,.04,-.058][j]
        fat=[1.0,.93,1.05,.91,1.01,.94,1.01,.965][j]
        # loops run inner, left, outer, right
        b=1.098+.061*sin(j*4)
        t=-.112*handed+drift
        B=[m.point(xyz(a,b+dr*fat,t+ds*fat,h*y)) for dr,ds,y in
               [(-.184,-.022,.462),(.014,-.243,.433),(.209,.011,.371),(-.008,.246,.446)]]
        b=r-.298;t=.125*handed+drift
        C=[m.point(xyz(a,b+dr*fat,t+ds*fat,h*y)) for dr,ds,y in
                [(-.147,0,.837),(.103,-.162,.72),(.091,.154,.714)]]
        tip=m.point(xyz(a,r,-.086*handed+drift,h))
        m.strip(A,B,ua,lambda u:box(u,.465),[2,4])
        m.strip(B,C,lambda u:box(u,.465),lambda u:box(u,.764))
        m.fan(C,tip,lambda u:box(u,.764),box(.50,1))
    # Letters snagged on the low outside of two shoots. A V in the edge is a real rip.
    for k,j in enumerate([6,2]):
        a=offset+j*da
        angle=radians([-22,26][k])
        box=uvbox(282+58*k,227,44,43)
        points=[(-.5,.5),(.5,.5),(.5,-.47),(.213,-.45),(.06,-.245),(-.5,-.5)]
        width=.56 if k==0 else .52
        P=[]
        for i,(u,v) in enumerate(points):
            s=u*width;z=v*.39
            p=s*cos(angle)-z*sin(angle)
            h=s*sin(angle)+z*cos(angle)+.285
            p0,p1=np.array(m.p[shoots[j][1]]),np.array(m.p[40+8*j+2])
            touch=p0+(p1-p0)*(h-p0[2])/(p1[2]-p0[2])
            r=touch[0]*cos(a)+touch[1]*sin(a)+.028
            P.append((r,p,h))
        for l in (0,1):
            ids=[m.point(xyz(a,r-.022*l,s,z)) for r,s,z in P]
            chart=box if not l else (uvbox(110,166,42,41) if not k else uvbox(249,166,22,29))
            uv=[chart(.5+u,.5-v) for u,v in points]
            for f in [(0,1,4),(4,1,2),(4,2,3),(4,5,0)]:
                m.face([ids[i] for i in f],[uv[i] for i in f])
            if l:
                for i in range(6):
                    t=(i+1)%6
                    def pad(a):
                        x,y=a;return x+(x-box(.5,.5)[0])*.093,y+(y-box(.5,.5)[1])*.093
                    u=[box(.5+a,.5-b) for a,b in points]
                    m.face([ids[i],ids[t],U[t],U[i]],[pad(u[i]),pad(u[t]),u[t],u[i]])
            else:U=ids
    return m
