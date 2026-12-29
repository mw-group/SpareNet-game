from collections import defaultdict
import json, struct
from enamel import uv
assets={}
limits=dict(zip('turbine pump tank pipe-straight pipe-bend pipe-valve ducts switchgear desk-control cable-drum crane'.split(),(2600,1100,700,160,300,700,400,700,1100,500,2200)))
img=bpy.data.images.load(str(root/'enamel.jpg'))
mat=bpy.data.materials.new('Foundry')
mat.use_nodes=True
tr=mat.node_tree
tex=tr.nodes.new('ShaderNodeTexImage');tex.image=img;tr.nodes.active=tex
tr.links.new(tex.outputs[0],tr.nodes['Principled BSDF'].inputs[0])
V=Vector
def lerp(a,b,p):return a+(b-a)*p
def point(p):return tuple(round(v,6) for v in p)
def avg(seq):return sum(map(V,seq),V())/len(seq)
def square(u=0,v=0,U=1,D=1):return [(u,D),(U,D),(U,v),(u,v)]
def region(t,u=0,v=0,U=1,D=1):return (t,u,v,U,D)
def paintquad(p,t):
    if t is None:return
    if callable(t):return t(p)
    if type(t)==str:t=(t,)
    M.face(p,t[0],square(*t[1:]))
def rotated(t):return lambda p:paintquad(p[1:]+p[:1],t)
light=region('steel',.05,.155,.95,.284)
dark=region('steel',0,.76,1,1)
black=region('flange',.30,.31,.7,.68)
aqua=region('teal',0,.27,1,.59)
bright=region('teal',0,.09,1,.28)
shade=region('teal',0,.65,1,.97)
sun=region('gold',0,.08,1,.31)
umber=region('gold',0,.56,1,.88)
class Body:
    def __init__(self,name):
        global M
        M=self
        self.name=name
        self.pts={}
        self.splits={}
        self.polys=[]
        self.tc=[]
    def face(self,p,t,co):
        assert len(p)==len(co)
        ids=[self.pts.setdefault(point(v),len(self.pts)) for v in p]
        assert len(ids)==len(set(ids)),(self.name,p)
        self.polys.append(ids)
        self.tc.append([uv(t,*xy) for xy in co])
    def split(self,a,b,t=.5):
        p=V(a).lerp(V(b),t)
        self.splits.setdefault((point(a),point(b)),[]).append((t,point(p)))
        return p
    def finish(self):
        divided=[]
        # Insert the matching vertex in adjacent flanges and returns.
        for (a,b),points in self.splits.items():
            if a not in self.pts or b not in self.pts:continue
            ia,ib=self.pts[a],self.pts[b]
            for pp,tex in zip(self.polys,self.tc):
                if ia not in pp or ib not in pp:continue
                i,j=pp.index(ia),pp.index(ib)
                ins,rev=(i+1,False) if (i+1)%len(pp)==j else (j+1,True)
                assert (i+1)%len(pp)==j or (j+1)%len(pp)==i
                if len(points)>1:divided.append((pp,tex,pp[(ins+1)%len(pp)]))
                aUV,bUV=tex[i],tex[j]
                for t,pt in sorted(points,reverse=not rev):
                    if pt not in self.pts:continue
                    coord=tuple(lerp(u,v,t) for u,v in zip(aUV,bUV))
                    pp.insert(ins,self.pts[pt]);tex.insert(ins,coord)
        # Fan from the opposite corner so the tiny return never triangulates
        # with three vertices on its straight edge.
        for pp,tex,k in divided:
            offset=pp.index(k)
            seq=pp[offset:]+pp[:offset];uvs=tex[offset:]+tex[:offset]
            pp[:]=seq[:3];tex[:]=uvs[:3]
            for j in range(2,len(seq)-1):
                self.polys.append([seq[0],seq[j],seq[j+1]])
                self.tc.append([uvs[0],uvs[j],uvs[j+1]])
        pts=list(self.pts)
        links=defaultdict(list)
        for i,face in enumerate(self.polys):
            for a,b in zip(face,face[1:]+face[:1]):links[tuple(sorted([a,b]))].append((i,a<b))
        adj=defaultdict(list)
        for k,s in links.items():
            if len(s)==2:
                (a,b),(c,d)=s
                adj[a].append((c,b==d));adj[c].append((a,b==d))
            assert len(s)<=2,(self.name,k,s)
        # Consistent winding of each continuous skin, even around the branch sockets
        flip={}
        shells=0
        for i in range(len(self.polys)):
            if i in flip:continue
            shells+=1
            stack=[i];flip[i]=False;cc=[]
            while stack:
                j=stack.pop()
                cc.append(j)
                for k,f in adj[j]:
                    if k not in flip:flip[k]=flip[j]^f;stack.append(k)
                    else:assert flip[k]==flip[j]^f
            vol=0.
            for j in cc:
                vs=[V(pts[v]) for v in self.polys[j]]
                for a,b in zip(vs[1:],vs[2:]):vol+=vs[0].dot(a.cross(b))*(-1 if flip[j] else 1)
            for j in cc:
                if flip[j]^(vol<0):
                    self.polys[j].reverse();self.tc[j].reverse()
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(pts,[],self.polys)
        me.materials.append(mat)
        uvs=me.uv_layers.new()
        uvs.data.foreach_set('uv',np.asarray([v for c in self.tc for v in c],dtype=np.float32).ravel())
        me.update()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=radians(38))
        me.calc_loop_triangles()
        obj=bpy.data.objects.new(self.name,me)
        sc.collection.objects.link(obj)
        obj['shells']=shells
        obj['boundary']=sum(len(s)==1 for s in links.values())
        print(self.name,len(me.loop_triangles),'tris',shells,'shells',obj['boundary'],'open',flush=True)
        return obj

def finish(*more):
    obj=M.finish(); group=[obj]+list(more)
    assets[obj.name]=group
    ps=np.array([tuple(v.co) for o in group for v in o.data.vertices])
    print('size',np.round(np.ptp(ps,axis=0),4),'center',np.round((ps.min(axis=0)+ps.max(axis=0))*.5,4))

# A cylindrical skin can be swept around an arbitrary centreline. Trim bands,
# radial caps and axial paint get independent projections on the same loops.
def ring(c,r,n,A=(0,0,1),B=(0,-1,0),offset=0):
    return [V(c)+r*(cos(a)*V(A)+sin(a)*V(B)) for a in ((j+offset)*tau/n for j in range(n))]
def axring(axis,c,s,r,n,off=0):
    if axis=='x':return ring((s,*c),r,n,offset=off)
    if axis=='y':return ring((c[0],s,c[1]),r,n,B=(1,0,0),offset=off)
    return ring((*c,s),r,n,(1,0,0),(0,1,0),off)
def radial(j,n,r=1,offset=0):
    a=tau*(j+offset)/n
    return (.5+.5*r*sin(a),.5-.5*r*cos(a))
def cap(R,t,scale=1,offset=0):
    if not t:return
    if type(t)==str:t=region(t)
    s,x,y,w,h=t
    M.face(R,s,[(lerp(x,w,u),lerp(y,h,v)) for u,v in [radial(j,len(R),scale,offset) for j in range(len(R))]])
def trim(t,N=1,v0=0,v1=1):return ('trim',t,N,v0,v1)
def disk(t,r,R,off=0):return ('disk',t,r,R,off)
def ramp(t,u=0,w=1,phase=0,v0=0,v1=1):return ('ramp',t,u,w,phase,v0,v1)
def mirror(x):return 1-abs(x%2-1)
def bridge(P,Q,t,skip=(),station=0):
    if t==None:return
    n=len(P);assert n==len(Q)
    if type(t)==str:t=ramp(t)
    for j in range(n):
        if j in skip:continue
        k=(j+1)%n
        p=[P[j],P[k],Q[k],Q[j]]
        if callable(t):t(p,j,n);continue
        if t[0]=='disk':
            _,s,r,R,o=t
            co=[radial(a,n,b,o) for a,b in [(j,r),(j+1,r),(j+1,R),(j,R)]]
        if t[0]=='trim':
            _,s,N,v0,v1=t
            f=floor((j+.5)*N/n)
            a=j*N/n-f;b=(j+1)*N/n-f
            co=[(a,v0),(b,v0),(b,v1),(a,v1)]
        if t[0]=='ramp':
            _,s,u,w,phase,v0,v1=t
            a,b=[lerp(v0,v1,mirror((i-phase)*2/n)) for i in (j,j+1)]
            co=[(u,a),(u,b),(w,b),(w,a)]
            if s=='teal' and n==20 and phase==0:
                # Across the barrel, use the long grain around the casting.
                x0=mirror(j)
                x1=mirror(j+1)
                def roll(i):
                    m=min(i,n-i)
                    # The highlight stays level on the shoulder, with more
                    # texture area reserved for the skirt of the casing.
                    c=[.051,.136,.229,.322,.418,.51,.60,.69,.76,.826,.874][m]
                    z=[.05,.048,.027,.037,.086,.123,.13,.13,.13,.13,.12][m]*(-1 if station%2 else 1)
                    return c-z,c+z
                c,C=roll(j);d,D=roll(j+1)
                co=[(x0,c),(x1,d),(x1,D),(x0,C)]
        M.face(p,s,co)
def lathe(axis,c,n,spec,start=None,end=None,holes={},off=0):
    rings=[axring(axis,c,s,r,n,off) for s,r,*_ in spec]
    cap(rings[0],start,offset=off)
    for j,(p,q) in enumerate(zip(rings,rings[1:])):
        bridge(p,q,spec[j+1][2],holes.get(j,()),j)
    cap(rings[-1],end,offset=off)
    return rings

def rimloop(rings,i,I,j,J):
    n=len(rings[0])
    return ([rings[i][k%n] for k in range(j,J)]+[rings[k][J%n] for k in range(i,I)]
           +[rings[I][k%n] for k in range(J,j,-1)]+[rings[k][j%n] for k in range(I,i,-1)])
def match(p,q):
    assert len(p)==len(q)
    return min((r[i:]+r[:i] for r in [q,q[::-1]] for i in range(len(q))),key=lambda c:sum((V(a)-V(b)).length_squared for a,b in zip(c,p)))
def socket(edge,R,t):
    bridge(match(R,edge),R,t)

def swept(path,r,n,t,normal=(0,1,0),ends=(None,None),radii=None,phase=0):
    path=list(map(V,path));rr=[]
    for i,p in enumerate(path):
        d=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        B=V(normal).cross(d).normalized()
        A=d.cross(B).normalized()
        rr.append(ring(p,r if radii==None else radii[i],n,A,B))
    cap(rr[0],ends[0])
    for i,(a,b) in enumerate(zip(rr,rr[1:])):
        bridge(a,b,t if type(t)!=list else t[i])
    cap(rr[-1],ends[1])
    return rr

def plan(x,y,z,w,d,b=0):
    a=w/2;c=d/2
    xy=[(-a+b,-c),(a-b,-c),(a,-c+b),(a,c-b),(a-b,c),(-a+b,c),(-a,c-b),(-a,-c+b)]
    return [(x+u,y+v,z) for u,v in (xy if b else xy[::2])]
def flat(P,t):
    if t==None:return
    if type(t)==str:t=region(t)
    s,u,v,U,D=t
    a=np.array(P)
    i,j=sorted(np.argsort(np.ptp(a,axis=0))[-2:])
    lo=a.min(axis=0);hi=a.max(axis=0)
    M.face(P,s,[(lerp(u,U,(p[i]-lo[i])/(hi[i]-lo[i])),lerp(D,v,(p[j]-lo[j])/(hi[j]-lo[j]))) for p in a])
def walls(p,q,t):
    n=len(p)
    for j in range(n):
        k=(j+1)%n
        paintquad([p[j],p[k],q[k],q[j]],t[j%len(t)] if type(t)==list else t)
def block(x,y,b,spec,top=None,bottom=None):
    rr=[]
    for z,w,d,*args in spec:
        p=plan(x,y,z,w,d,b)
        if rr:walls(rr[-1],p,args[0])
        rr.append(p)
    flat(rr[0],bottom);flat(rr[-1],top)
    return rr
def side(t,e=light):return [t,e]
def capgrid(x0,x1,y0,y1,z,t,n):
    for k in range(n):
        x=lerp(x0,x1,k/n);X=lerp(x0,x1,(k+1)/n)
        paintquad([(x,y0,z),(X,y0,z),(X,y1,z),(x,y1,z)],t)
# Pipe fittings, Ø500 pipe, Ø600 collars and common 10-sided mating rings
exec(Path('join.py').read_text())
def piping():
    for name in ['pipe-straight','pipe-bend','pipe-valve']:
        Body(name)
        bend=name=='pipe-bend'
        valve=name=='pipe-valve'
        L=.75 if valve else 1.50
        edge=.30*sin(2*pi/5)
        def elbow(a,r):
            a=radians(a)
            return ring((-(.75+edge)/2+.75*sin(a),(.75+edge)/2-.75*cos(a),.30),r,10,(0,0,1),(sin(a),-cos(a),0))
        def ends(i):
            def R(x,r):
                if bend:
                    if i<0:return elbow(x,.0+r)
                    return elbow(90-x,r)
                return axring('x',(0,.30),i*(L-x),r,10)
            a,b=R(0,.30),R(6.5 if bend else .085,.30)
            c=R(6.5 if bend else .085,.25)
            cap(a,"flange")
            bridge(a,b,trim('lip',10))
            bridge(b,c,disk('flange',1,.78))
            return c
        A=ends(-1);B=ends(1)
        if bend:
            rr=[A]+[elbow(6.5+77*i/9,.25) for i in range(1,9)]+[B]
            for i,(a,b) in enumerate(zip(rr,rr[1:])):bridge(a,b,ramp('pipe',mirror(i/4),mirror((i+1)/4)))
        elif not valve:
            P=[A]+[axring('x',(0,.3),x,.25,10) for x in [-.47,.47]]+[B]
            for i in range(3):bridge(P[i],P[i+1],ramp('pipe',i%2,1-i%2))
        else:
            R=lathe('x',(0,.3),10,[(-.325,.25),(-.315,.275,'steel'),(-.265,.275,trim('band',2)),
                   (-.13,.299,'teal'),(.13,.299,'teal'),
                   (.265,.275,'teal'),(.315,.275,trim('band',2)),(.325,.25,'steel')],holes={3:[9,0,1]})
            bridge(A,R[0],ramp('pipe',0,.24))
            bridge(B,R[-1],ramp('pipe',.73,.99))
            # Tilt the operator spindle thirty six degrees toward the aisle.
            N=V((0,-sin(pi/5),cos(pi/5)))
            T=V((0,cos(pi/5),sin(pi/5)))
            C=V((0,0,.30))
            def hoop(s,r,n=8):return ring(C+s*N,r,n,(1,0,0),T)
            lower=hoop(.313,.18)
            socket(rimloop(R,3,4,-1,2),lower,'teal')
            for s,r,t in [(.36,.18,trim('band',2)),(.36,.132,disk('flange',1,.74)),(.435,.084,'teal'),(.451,.088,'gold'),(.466,.044,'gold'),(.594,.032,'steel'),(.607,.066,'wheel'),(.666,.066,'wheel'),(.68,.04,'steel')]:
                q=hoop(s,r)
                if s==.666:
                    hub=[lower,q]
                    bridge(lower,q,t,[7,0,2,3,4,5])
                else:bridge(lower,q,t)
                lower=q
            cap(q,'steel')
            # Round cast wheel with three integral spokes
            w=18
            wheel=[hoop(.635+.030*sin(i*tau/6),.303+.029*cos(i*tau/6),w) for i in range(6)]
            for i in range(6):
                bridge(wheel[i],wheel[(i+1)%6],trim('wheel',3,mirror((i-1)/3),mirror(i/3)),[0,6,12] if i in [2,3] else [])
            for j in [0,6,12]:
                p=rimloop(wheel,2,4,j,j+1)
                a=(j+.5)*tau/w
                D=V((1,0,0))*cos(a)+T*sin(a)
                E=N.cross(D)
                h=[-1,2,4][j//6]
                q=rimloop(hub,0,1,h,h+2)
                socket(p,q,'wheel')
        finish()

def duct():
    Body('ducts')
    def section(x,r,b=.017):return [(x,u,v) for u,v,z in plan(0,.30,x,2*r,2*r,b)]
    def face(t,bevel):
        return [t,bevel,t,bevel,t,bevel,t,bevel]
    last=None
    for x in [-1.5,-.75,0,.75,1.5]:
        for k in ([2,3,5] if x==-1.5 else [0,1,3] if x==1.5 else [0,1,3,5]):
            dx,r,t=[(-.036,.276,None),(-.036,.3,'band'),(-.036,.30,'steel'),(.036,.30,'lip'),(.036,.30,'steel'),(.036,.276,'band')][k]
            if x==-1.5 and k==2:dx=0
            if x==1.5 and k==3:dx=0
            q=section(x+dx,r)
            if last is None:flat(q,black)
            if last:
                if k==0:
                    mid=section(x-.375,.276)
                    for a,b,u,v in [(last,mid,0,.5),(mid,q,.5,1)]:
                        for j in range(8):
                            h=(j+1)%8
                            poly=[a[j],a[h],b[h],b[j]]
                            if j%2:paintquad(poly,light if j in (1,3) else dark)
                            else:
                                V0,V1=(1,0) if j!=2 else (0,1)
                                M.face(poly,'duct',[(u,V0),(u,V1),(v,V1),(v,V0)])
                else:
                    for j in range(8):
                        h=(j+1)%8
                        poly=[last[j],last[h],q[h],q[j]]
                        paintquad(poly,(dark if j in (0,7) else light) if j%2 or t=='steel' else t)
            last=q
    flat(last,black)
    finish()


def vents(p,j,n):
    a=j if j<n//2 else n-j-1
    m=n//2
    if 1<=a<m-1:
        v=(a-1)/(m-2);Vv=(a)/(m-2)
        if n==20:
            v=((a-1)%4)/4;Vv=v+.25
        if j>=m:v,Vv=Vv,v
        M.face(p,'vent',[(0,v),(0,Vv),(1,Vv),(1,v)])
    else:
        y=mirror(2*j/n);Y=mirror(2*(j+1)/n)
        M.face(p,'teal',[(0,y),(0,Y),(1,Y),(1,y)])

def foundation(rings,feet,h,w,d,narrow=False):
    # Machine beds. The top plate and hollow cast pedestals share their outlines.
    y=d*.5
    b=h*.36
    spans=[]
    for i,J,half,spread in feet:
        j=len(rings[0])//2-half
        edge=rimloop(rings,i,J,j,j+2*half)
        x0=float(rings[i][0][0])-h*.18;x1=float(rings[J][0][0])+h*.18
        spans.append((x0,x1,edge,half,spread))
    xs=[-w*.5+b]+[x for l,r,*_ in spans for x in [l,r]]+[w*.5-b]
    hull=[];bottom=[];mid=[]
    for k,(x,X) in enumerate(zip(xs,xs[1:])):
        a=(x,-y+b,h);b0=(X,-y+b,h)
        if k%2==0:
            if not narrow and X-x>1.0:
                # Split broad spans into smaller painted plates
                m=round((X-x)/.55)
                for l in range(m):hull.append((lerp(x,X,l/m),-y+b,h))
            else:hull.append(a)
        else:hull.append(a)
    hull.append((xs[-1],-y+b,h))
    for x,X in zip(xs,xs[1:]):
        if not any(abs(x-l)<1e-6 for l,r,*_ in spans):
            cut=[z[0] for z in hull if x<=z[0]<=X+1e-6]
            for u,v in zip(cut,cut[1:]):
                left=[(u,-y+b,h)];right=[(v,-y+b,h)]
                for l,r,edge,half,d0 in spans:
                    if abs(u-r)<.0001:left.extend([(u,lerp(-d0,d0,i/(2*half)),h) for i in range(2*half+1)])
                    if abs(v-l)<.0001:right.extend([(v,lerp(-d0,d0,i/(2*half)),h) for i in range(2*half+1)])
                P=left+[(u,y-b,h),(v,y-b,h)]+right[::-1]
                if narrow:flat(P,region('steel',0,.66,1,.986))
                else:
                    # Repeated steel under the shaft, keeping a common edge at the saddles.
                    P0=[-y+b]+[lerp(-1.054,1.054,i/4) for i in range(5)]+[y-b]
                    for j,(y0,y1) in enumerate(zip(P0,P0[1:])):
                        p=[(u,y0,h),(v,y0,h),(v,y1,h),(u,y1,h)]
                        # Reuse the dark red-brown oxide band on the underside of the pipe.
                        # The long direction follows the iron bed between machined feet.
                        v0,v1=(.62,.998) if j%2==0 else (.998,.62)
                        paintquad(p,region('pipe',0,v0,1,v1))
    for x,X,edge,half,r in spans:
        for s in [-1,1]:
            paintquad([(x,s*(y-b),h),(X,s*(y-b),h),(X,s*r,h),(x,s*r,h)],dark)
        foot=[(x,lerp(-r,r,i/(2*half)),h) for i in range(2*half)]+[(x,r,h)]+[(X,lerp(r,-r,i/(2*half)),h) for i in range(2*half)]+[(X,-r,h)]
        # Tapered saddle rising into the outer casing
        step=[(a,b0,h*1.37) for a,b0,_ in foot]
        link=match(step,edge)
        assert len(link)==len(step)
        for i in range(len(step)):
            j=(i+1)%len(step)
            front=abs(foot[i][1]-foot[j][1])<1e-4
            paintquad([foot[i],foot[j],step[j],step[i]],'band' if front else dark)
            paintquad([step[i],step[j],link[j],link[i]],aqua if front else shade)
    # Perimeter casting, shadow line at the floor and rolled top lip
    outline=hull+[(x,-v,z) for x,v,z in hull[::-1]]
    ext=[(x*(w/(w-2*b)),copysign(y,v),h*.22) for x,v,z in outline]
    ground=[(x,v,0) for x,v,z in ext]
    walls(ground,ext,black)
    if narrow:walls(ext,outline,'bed')
    else:
        for i in range(len(ext)):
            k=(i+1)%len(ext)
            p=[ext[i],ext[k],outline[k],outline[i]]
            if outline[i][0]==outline[k][0]:
                p=p[:3]+[(outline[k][0],copysign(1,outline[k][1])*t,h) for t in [1.054,.527,0,-.527,-1.054]]+[p[3]]
                flat(p,'bed')
            elif abs(outline[i][0]-outline[k][0])<.30:paintquad(p,region('bed',.0,0,.27,1.))
            else:paintquad(p,'bed')

def turbine():
    Body('turbine')
    # One longitudinal skin from the dark draft tube through the scroll,
    # shaft, coupling cheeks and generator to the far inspection cover
    n=20
    s=[(-2.22,.433),(-2.5,.459,ramp('steel',0,1,0,.98,.77)),
       (-2.5,.633,disk('flange',.725,1)),(-2.388,.633,trim('lip',4)),
       (-2.388,.517,disk('flange',1,.81)),(-2.18,.529,'teal'),
       (-2.12,.628,'teal'),(-2.105,.791,disk('scroll',.75,1)),
       (-2.023,.791,trim('band',4)),(-1.921,.941,'teal'),
       (-1.778,1.012,'teal'),(-1.53,1.04,'teal'),(-1.33,1.04,'teal'),
       (-1.1,1.016,'teal'),(-.945,.938,'teal'),(-.862,.814,'teal'),
       (-.82,.818,'steel'),(-.76,.818,trim('band',4)),
       (-.76,.284,disk('scroll',1,.345)),(-.624,.26,'teal'),
       (-.624,.306,'gold'),(-.50,.306,'gold'),(-.487,.171,'steel'),
       (-.15,.171,'steel'),(-.141,.306,'steel'),(-.017,.306,'gold'),
       (-.017,.251,'gold'),(.073,.251,'steel'),(.073,.527,disk('scroll',.46,1)),
       (.158,.527,trim('band',4)),(.158,.748,disk('scroll',.715,1)),
       (.221,.861,'teal'),(.331,.912,'teal'),
       (.53,.932,'teal'),(.597,.932,trim('band',4)),
       (1.24,.909,vents),(1.864,.909,vents),(1.873,.932,'teal'),
       (1.94,.932,trim('band',4)),
       (2.13,.912,'teal'),(2.23,.87,'teal'),(2.306,.765,'teal'),
       (2.325,.673,'teal'),(2.325,.479,disk('scroll',1,.715)),
       (2.423,.47,'teal'),(2.5,.378,'steel')]
    feet=[(9,10,2,1.054),(13,14,2,1.054),(32,33,2,1.054),(38,39,2,1.054)]
    holes={i:range(8,12) for i,*_ in feet}
    for i in range(9,14):holes[i]=[*holes.get(i,[]),1,2,3,4]
    R=lathe('x',(0,1.36),n,s,black,'scroll',holes)
    foundation(R,feet,.214,4.965,2.60)
    # Swept intake replaces a cut-out across five stations of the scroll
    mouth=rimloop(R,9,14,1,5)
    neck=lathe('y',(-1.43,1.817),18,[(-1.074,.389),(-1.135,.40,'teal'),
          (-1.202,.389,'teal'),(-1.202,.497,disk('flange',.78,1)),
          (-1.30,.497,trim('lip',3)),(-1.30,.356,disk('flange',1,.715)),
          (-1.137,.347,ramp('steel',0,1,0,.73,1))],None,black)
    # Carry the crown highlight into the intake, fade into oxide on the lower return
    p=match(neck[0],mouth)
    for j in range(18):
        k=(j+1)%18
        face=[p[j],p[k],neck[0][k],neck[0][j]]
        def flow(l):return .58*mirror(l/9)+.42*max(.015,min(.985,(2.40-p[l].z)/1.24))
        M.face(face,'teal',[(.05,flow(j)),(.05,flow(k)),(.95,mirror(k/9)),(.95,mirror(j/9))])
    # Brass impulse line and a separate Bourdon gauge
    line=swept([(-.76,-.078,1.82),(-.60,-.078,1.82),(-.531,-.078,1.84),(-.504,-.078,1.904),(-.504,-.078,1.98),(-.504,-.078,2.015),(-.504,-.078,2.064)],.023,6,
          ['cord','cord','cord','cord','gold','gold'],radii=[.023,.023,.023,.023,.023,.034,.032])
    pierce(rimloop(R,17,18,0,1),[line[0]])
    dial=dialbody(-.504,-.078,2.064+.152*cos(pi/12),.152,12)
    pierce(rimloop(dial,1,2,5,6),[line[-1]])
    finish()

def dialbody(x,y,z,r,n=14):
    return lathe('y',(x,z),n,[(y+r*.37,r*.75),(y+r*.34,r,'steel'),(y-r*.25,r,'steel'),
              (y-r*.37,r,'gold')],'steel','gauge',off=.5)

def pump():
    Body('pump')
    n=14
    s=[(-.90,.24),(-.839,.24,trim('lip',2)),(-.839,.165,disk('flange',1,.69)),
       (-.74,.166,'teal'),(-.74,.319,disk('scroll',.49,1)),(-.687,.32,trim('band',2)),
       (-.637,.389,'teal'),(-.49,.412,'teal'),(-.33,.389,'teal'),(-.259,.315,'teal'),
       (-.25,.131,disk('scroll',1,.41)),(-.204,.134,'steel'),(-.193,.099,'steel'),
       (-.172,.119,'gold'),(-.072,.119,'gold'),(-.055,.10,'gold'),
       (.012,.10,'steel'),(.012,.24,disk('scroll',.4,1)),(.08,.314,'teal'),
       (.191,.338,'teal'),(.626,.338,vents),(.735,.338,'teal'),(.75,.346,'steel'),
       (.80,.346,trim('band',2)),(.864,.30,'teal'),(.90,.205,'teal')]
    R=lathe('x',(0,.55),n,s,'flange','scroll',{6:[6,7,13,0],7:[13,0],18:[6,7],20:[6,7]})
    feet=[(6,7,1,.37),(18,19,1,.332),(20,21,1,.332)]
    foundation(R,feet,.097,1.79,.90,True)
    Q=lathe('z',(-.49,0),8,[(.966,.139),(1.036,.123,trim('teal',2)),
              (1.036,.186,disk('flange',.67,1)),(1.1,.186,trim('lip',2))],None,'flange')
    socket(rimloop(R,6,8,-1,1),Q[0],'teal')
    finish()
exec(Path('runset.py').read_text())
exec(Path('proof.py').read_text())
exec(Path('audit.py').read_text())
exec(Path('deliver.py').read_text())
exec(Path('lettering.py').read_text())
if 'inspect' in args:exec(Path('gamescan.py').read_text())
