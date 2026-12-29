from collections import defaultdict
import json, struct
from enamel import uv
assets={}
limits=dict(zip('turbine pump tank pipe-straight pipe-bend pipe-valve ducts switchgear desk-control cable-drum crane'.split(),(2600,1100,700,160,300,700,400,700,1100,500,2200)))
limits={k:v*8 for k,v in limits.items()}
img,norm,orm=[bpy.data.images.load(str(root/f)) for f in maps]
norm.colorspace_settings.name='Non-Color'
orm.colorspace_settings.name='Non-Color'
mat=bpy.data.materials.new('Foundry')
mat.use_nodes=True
tr=mat.node_tree
bs=tr.nodes['Principled BSDF']
def link(a,b):tr.links.new(a,b)
def make_tex(i):
    t=tr.nodes.new('ShaderNodeTexImage');t.image=i;return t
tex=make_tex(img);tn=make_tex(norm);to=make_tex(orm)
normal_node=tr.nodes.new('ShaderNodeNormalMap')
sep=tr.nodes.new('ShaderNodeSeparateColor')
link(to.outputs[0],sep.inputs[0])
link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
link(tn.outputs[0],normal_node.inputs['Color']);link(normal_node.outputs[0],bs.inputs['Normal'])
tint=tr.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.62
link(tex.outputs[0],tint.inputs[1]);link(sep.outputs[0],tint.inputs[2]);link(tint.outputs[0],bs.inputs[0])
tr.nodes.active=tex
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
dark=region('iron',0,.74,1,1)
black=region('shadow',.06,.36,.92,.96)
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
        assert all(-1.e-5<=v<=1.00001 for pt in co for v in pt),(t,co)
        ids=[self.pts.setdefault(point(v),len(self.pts)) for v in p]
        assert len(ids)==len(set(ids)),(self.name,p)
        if t in ('iron','bolt','steel','gold','teal','wheel','cord') and len(co)==4:
            size1=(V(p[1])-V(p[0])).length
            size2=(V(p[-1])-V(p[0])).length
            if size1<.30 and size2<.30 and abs(co[0][0]-co[1][0])>.85 and abs(co[0][1]-co[-1][1])>.83:
                h=.19+min(.51,size2*1.6);w=.13+min(.52,size1*1.75)
                a=.14;b=.15 if t in ['steel','teal','wheel','gold'] else .09
                co=[(a+u*w,b+v*h) for u,v in co]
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
        me.set_sharp_from_angle(angle=radians(39))
        import bmesh
        bm=bmesh.new();bm.from_mesh(me)
        if not high_stage:bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method="BEAUTY",ngon_method="BEAUTY")
        bm.to_mesh(me);bm.free();me.update()
        if not high_stage:reserve_texels(me)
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
            start=ceil(f*n/N-.5);stop=ceil((f+1)*n/N-.5)
            a=(j-start)/(stop-start);b=(j+1-start)/(stop-start)
            if s=='seat' and stop-start==4:
                marks=[0,.339,.661,.834,1]
                a,b=marks[j-start:j-start+2]
            co=[(a,v0),(b,v0),(b,v1),(a,v1)]
        if t[0]=='ramp':
            _,s,u,w,phase,v0,v1=t
            a,b=[lerp(v0,v1,mirror((i-phase)*2/n)) for i in (j,j+1)]
            if abs(a-b)<1e-6:b=a+.03 if a<.8 else a-.03
            co=[(u,a),(u,b),(w,b),(w,a)]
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
exec(Path('join.py').read_text())
def frame(p):
    a,b,c,d=map(V,p)
    X=(b-a).normalized();Y=(d-a).normalized()
    return (a+b+c+d)*.25,X,Y,X.cross(Y).normalized()
def quad(p,x,y,w,h):
    c,A,B,N=frame(p)
    a=c+A*x+B*y
    return [a+A*i*w*.5+B*j*h*.5 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def extrude(P,N,steps,end=None):
    c=avg(P)
    last=P
    for d,k,t in steps:
        q=[c+(V(v)-c)*k+V(N)*d for v in P]
        walls(last,q,t)
        last=q
    if end:paintquad(last,end)
    return last
def post(c,X,Y,N,n,spec,end=None,off=0):
    rr=[ring(V(c)+V(N)*s,r,n,X,Y,off) for s,r,*_ in spec]
    for j,(P,Q) in enumerate(zip(rr,rr[1:])):bridge(P,Q,spec[j+1][2])
    cap(rr[-1],end,offset=off)
    return rr
def screw(c,N,r,h=None,level=1):
    N=V(N).normalized()
    X=N.orthogonal().normalized();Y=N.cross(X)
    if h==None:h=r*.84
    if r<.028 or h<.021:level=0
    h=max(h,.011)
    b=min(max(.009,r*.26),h*.45)
    sp=[(0,r)]
    if level==2:
        sp+=[(.01,r,'iron'),(.01,r*.76,'bolt')]
        r*=.76
    if level:sp+=[(h-b,r,'iron'),(h,r*.78,'bolt')]
    else:sp+=[(h,r,'iron')]
    return post(c,X,Y,N,6,sp,'bolt',off=c[0]*7)[0]
def studs(p,locations,r,normal=None,level=1,h=None):
    c,X,Y,N=frame(p)
    if normal!=None:N=V(normal)
    holes=[screw(c+X*u+Y*v,N,r,h,level) for u,v in locations]
    pierce(p,holes)
def bolts(R,j,n,r,h=None,level=1,phase=0,indices=None):
    # Radial flange. Each stud is extruded from a cut in the annular face.
    A,B=R[j:j+2]
    center=avg(A);u=(A[0]-center).normalized()
    delta=avg(R[-1])-avg(R[0])
    for i in indices if indices!=None else range(phase,len(A),len(A)//n):
        k=(i+1)%len(A)
        p=[A[i],A[k],B[k],B[i]]
        c=avg(p)
        N=(A[k]-A[i]).cross(B[i]-A[i]).normalized()
        sign=1 if (avg(R[min(j+2,len(R)-1)])-avg(R[max(j-1,0)])).dot(N)>0 else -1
        outward=(A[0]-center).length < (B[0]-center).length
        N*=sign*(-1 if outward else 1)
        pierce(p,[screw(c,N,r,h,level)])
exec(Path('pipework.py').read_text())
exec(Path('rotors.py').read_text())
exec(Path('fittings.py').read_text())
exec(Path('electronics.py').read_text())
exec(Path('crane.py').read_text())
exec(Path('process.py').read_text())
