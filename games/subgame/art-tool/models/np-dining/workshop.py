from math import pi,cos,sin,sqrt,atan2
import bpy,bmesh,paint
import numpy as np
from mathutils import Vector,Matrix
specs=dict(dine=(400,1.2,1.2,.76),setting=(500,.46,.34,.14),diner=(450,.46,.52,.9),piano=(1100,1.5,.65,1.25),stool=(250,.38,.38,.5),side=(500,1.8,.5,.95),candle=(250,.13,.13,.38),lift=(1200,1.9,1.9,2.5),gate=(500,1.5,.06,2.2),cart=(500,1,.6,1.7),linen=(500,1.2,.45,1.9),easel=(250,.55,.5,1.2),door2=(600,.9,.05,2.3),entrance=(900,2.2,.35,2.7))
W='walnut';D='dark';P='post';F='panel';T='trim';U='turned';G='gold';B='brass';R='rose';M='moss';C='cloth';A='sidewood';L='lyre'
UV=[(0,0),(1,0),(1,1),(0,1)]
VT=[(0,1),(0,0),(1,0),(1,1)]
def rect(w,d,z,cx=0,cy=0):
    return [(cx+a*w/2,cy+b*d/2,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
def roundrect(w,d,z,r,cx=0,cy=0):
    a=w/2;b=d/2
    return [(cx+x,cy+y,z) for x,y in [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]]
def xz(w,h,y,cx=0,cz=0):
    return [(a,y,b) for a,b,c in rect(w,h,0,cx,cz)]
def circ(n,z,r,cx=0,cy=0,ang=0):
    return [(cx+r*cos(ang+2*pi*i/n),cy+r*sin(ang+2*pi*i/n),z) for i in range(n)]
def project(pts,ax=(0,1),bounds=None):
    a,b=ax
    if bounds==None:
        x0=min(v[a] for v in pts);x1=max(v[a] for v in pts)
        y0=min(v[b] for v in pts);y1=max(v[b] for v in pts)
    else:x0,y0,x1,y1=bounds
    return [((v[a]-x0)/max(.000001,x1-x0),(v[b]-y0)/max(.000001,y1-y0)) for v in pts]
def uvclip(t,u,v):
    if type(t)==tuple:
        t,a,b,c,d=t
        u=a+(c-a)*u;v=b+(d-b)*v
    X,Y,w,h=paint.palette[t]
    return ((X+min(1,max(0,u))*w)/1024,(Y+min(1,max(0,v))*h)/1024)
def choose(t,i):
    return t[i%len(t)] if type(t)==list else t
def quad(t,a,b,c,d,uv=UV):
    face(t,[a,b,c,d],uv)
def face(t,pts,uv=None,ax=(0,1),bounds=None):
    if not t:return
    if uv==None:uv=project(pts,ax,bounds)
    f=[];tex=[]
    for p,(u,v) in zip(pts,uv):
        k=tuple(round(float(x),7) for x in p)
        idx=curr.verts.setdefault(k,len(curr.verts))
        if idx in f:continue
        f.append(idx)
        tex.append(uvclip(t,u,v))
    if len(f)>2:
        curr.polys.append(f)
        curr.uv.extend(tex)
def band(a,b,t,v0=0,v1=1,wrap=1,mode=0,closed=True,skip=()):
    n=len(a);count=n if closed else n-1
    assert n==len(b)
    for i in range(count):
        if i in skip:continue
        j=(i+1)%n
        u0=i*wrap/count%1 if wrap else 0
        u1=u0+wrap/count if wrap else 1
        uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        if mode:uv=[(v,u) for u,v in uv]
        quad(choose(t,i),a[i],a[j],b[j],b[i],uv)
def skin(rings,tex,ends=(None,None),wrap=0,v=None,mode=0,ax=(0,1)):
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        band(a,b,choose(tex,i),v[i] if v else 0,v[i+1] if v else 1,wrap,mode)
    face(ends[0],rings[0],ax=ax);face(ends[1],rings[-1],ax=ax)
    return rings
def lathe(n,profile,tex,ends=(None,None),cx=0,cy=0,ang=0,wrap=1,v=None):
    return skin([circ(n,h,r,cx,cy,ang) for h,r in profile],tex,ends,wrap,v)
def tube(path,r,n,t,axis,cap=None,ang=0,wrap=1,mode=0):
    axis=Vector(axis).normalized()
    rings=[]
    for i,p in enumerate(path):
        delta=Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])
        q=axis.cross(delta).normalized()
        rings.append([tuple(Vector(p)+choose(r,i)*(q*cos(2*pi*j/n+ang)+axis*sin(2*pi*j/n+ang))) for j in range(n)])
    if cap:
        for p,k in [(rings[0],0),(rings[-1],1)]:
            verts=np.array(p)
            face(choose(cap,k),p,ax=np.argsort(verts.ptp(axis=0))[-2:] if hasattr(verts,'ptp') else np.argsort(np.ptp(verts,axis=0))[-2:])
    if t==B and len(rings)>3:
        skin(rings,t,wrap=wrap,mode=mode,v=np.linspace(.04,.958,len(rings)).tolist())
    else:skin(rings,t,wrap=wrap,mode=mode)
    return rings
def reliefwall(a,b,t,ax=(0,2),ed=T):
    band(a,b,ed,wrap=0);face(t,b,ax=ax)
def rotation(verts,ix=1):
    return verts[ix:]+verts[:ix]
models={}
class Mesh:
    def __init__(self,name,pivot=(0,0,0),shine=False):
        self.name=name;self.origin=pivot;self.shine=shine
        self.verts={};self.polys=[];self.uv=[]
    def bake(self):
        data=bpy.data.meshes.new(self.name)
        data.from_pydata([Vector(k)-Vector(self.origin) for k in self.verts],[],self.polys)
        assert not data.validate(),self.name
        tex=data.uv_layers.new(name='Inlay')
        for k,uv in enumerate(self.uv):tex.data[k].uv=uv
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        # Smooth continuously around shaped profiles, preserve carpenters' arrises.
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle()<1.1
        bad=sum(not e.is_manifold for e in bm.edges)
        flat=sum(f.calc_area()<.0000001 for f in bm.faces)
        if bad or flat:print(self.name,'boundary or multiple',bad,'tiny polygons',flat)
        shells=0;remaining=set(bm.verts)
        while remaining:
            shells+=1;stack=[remaining.pop()]
            while stack:
                v=stack.pop()
                for e in v.link_edges:
                    w=e.other_vert(v)
                    if w in remaining:remaining.remove(w);stack.append(w)
        bm.to_mesh(data);bm.free()
        data.update();data.calc_loop_triangles()
        ob=bpy.data.objects.new(self.name,data)
        bpy.context.scene.collection.objects.link(ob);ob.location=self.origin
        ob['shells']=shells
        ob['warm']=self.shine
        return ob
def part(name,pivot=(0,0,0),shine=False):
    global curr
    curr=Mesh(name,pivot,shine)
    source.append(curr)
    return curr
def model(func):
    global source
    name=func.__name__
    source=[]
    part('np-'+name)
    func()
    obj=[m.bake() for m in source]
    models[name]=obj
    points=np.array([k for m in source for k in m.verts])
    count=sum(len(o.data.loop_triangles) for o in obj)
    print(name,count,'of',specs[name][0],sum(o['shells'] for o in obj),'shells',np.round(np.ptp(points,axis=0),4), flush=True)
def seat_transition(a,b,t):
    # Loft 8 sides to 12 with an aligned vertex on each quadrant boundary.
    for i in range(4):
        p,q,r=[a[(2*i+j)%8] for j in range(3)]
        s,u,v,w=[b[(3*i+j)%12] for j in range(4)]
        quad(t,p,q,u,s)
        face(t,[q,v,u],[(.5,0),(1,1),(0,1)])
        quad(t,q,r,w,v)
def patch_socket(panel,ring,t,ax=(0,2)):
    # Flat panel with a polygonal opening, projected continuously over the joins.
    # Loops both run from lower left toward lower right.
    a,b=ax
    bounds=(min(v[a] for v in panel),min(v[b] for v in panel),max(v[a] for v in panel),max(v[b] for v in panel))
    n=len(ring)
    for j in range(4):
        first=round(j*n/4);last=round((j+1)*n/4)
        face(t,[panel[j],panel[(j+1)%4]]+[ring[k%n] for k in range(last,first-1,-1)],ax=ax,bounds=bounds)
