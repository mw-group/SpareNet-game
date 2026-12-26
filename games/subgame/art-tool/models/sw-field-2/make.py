"""Run with node blender.mjs make.py. Artwork uses pixel coordinates, origin top left."""
import os,sys,struct,json,hashlib,time,math
from pathlib import Path
from collections import Counter,defaultdict
from math import sin,cos,pi,radians,sqrt,atan2
import bpy, bmesh
from mathutils import Vector
import numpy as np
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
start=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
out=ROOT/'out'
out.mkdir(exist_ok=True)
jpg=Path('refs/drop.jpg').read_bytes()
digest=hashlib.sha256(jpg).hexdigest()
assert digest=='3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b'
atlas=bpy.data.images.load(str(ROOT/'refs/drop.jpg'))
assert tuple(atlas.size)==(1024,1024)
surface=bpy.data.materials.new('set')
surface.use_nodes=True
nt=surface.node_tree
nt.nodes.clear()
im=nt.nodes.new('ShaderNodeTexImage')
im.image=atlas
em=nt.nodes.new('ShaderNodeEmission')
nt.links.new(im.outputs[0],em.inputs[0])
nt.links.new(em.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
# Named crops, edges inset. v always measured down the source sheet.
ink=(474,17,484,146)
coal=(760,690,831,1011)
ebony=(614,690,674,1014)
oak=(545,690,605,1014)
oak2=(681,693,740,1014)
ash=(851,690,914,1013)
light=(934,690,1013,1013)
trio=(394,688,528,871)
mould=(834,193,894,283)
edge=(930,306,1013,321)
lip=(824,310,909,330)
rail=(825,30,902,11)
newel=(927,8,967,193)
leg=(983,9,1015,193)
lime=(12,456,212,664)
linen=(8,368,217,673)
tick=(235,368,525,445)
felt=(8,807,138,871)
paper=(537,363,691,676)
brick=(703,364,851,676)
slate=(234,688,377,820)
panel=(502,26,617,339)
door=(651,10,725,346)
back=(733,10,805,345)
def rev(p): return (p[2],p[1],p[0],p[3])
def flip(p): return (p[0],p[3],p[2],p[1])
def dist(a,b): return math.dist(a,b)
def mean(a):return tuple(np.mean(a,axis=0))
def mix(a,b,t):return tuple(i+(j-i)*t for i,j in zip(a,b))
def roundpt(p):return tuple(round(float(k),6) for k in p)
def turn(p,k=1):return p[k:]+p[:k]
def sides(p):return zip(p,turn(p))
def flatcoords(P,axis=None):
    p=np.array(P)
    if axis is not None:return p[:,list(axis)]
    e=p[1]-p[0];e/=np.linalg.norm(e)
    z=np.cross(p-p[0],np.roll(p,-1,axis=0)-p[0]).sum(axis=0)
    z/=np.linalg.norm(z)
    return np.array([(p-p[0])@e,(p-p[0])@np.cross(z,e)]).T
def crop(q,rect,fit=True,rot=False,h=.5,v=.5):
    q=np.array(q,dtype=float)
    if rot:q=q[:,::-1]
    q-=q.min(0)
    extent=q.max(0)
    origin=np.array(rect[:2])
    span=np.array(rect[2:])-origin
    scale=span/np.maximum(extent,1.e-7)
    if fit:scale=np.clip(scale,-1.38*min(abs(scale)),1.38*min(abs(scale)))
    return origin+(span-extent*scale)*[h,v]+q*scale

def triangles(P):
    n=len(P)
    if n==3:return [(0,1,2)]
    q=flatcoords(P)
    def ar(i,j,k):
        a,b=q[j]-q[i];c,d=q[k]-q[i]
        return a*d-b*c
    ring=list(range(n));t=[]
    while len(ring)>3:
        best=-1;where=-1
        for k,i in enumerate(ring):
            a=ring[k-1];b=ring[(k+1)%len(ring)]
            A=ar(a,i,b)
            if A<=4.e-6:continue
            if any(min(ar(a,i,p),ar(i,b,p),ar(b,a,p))>=-4.e-6 for p in ring if p not in (a,i,b)):continue
            score=A/(dist(q[a],q[i])**2+dist(q[i],q[b])**2+dist(q[b],q[a])**2)
            if score>best:best=score;where=k
        if where<0:raise ValueError(('ear',P,ring))
        t.append((ring[where-1],ring[where],ring[(where+1)%len(ring)]))
        ring.pop(where)
    t.append(tuple(ring))
    return t

# Fit a painterly projection on a sloping panel. Cap principal stretch in
# the surface metric, including on the non-planar parts of a loft.
def constrain(points,uv):
    q=flatcoords(points)
    D=(q[1:]-q[0])
    A=np.linalg.solve(D,uv[1:]-uv[0])
    u,s,w=np.linalg.svd(A)
    if s[0] < 1.e-6:raise ValueError(('uv',points,uv))
    if s[1]*1.49>=s[0]:return uv
    c=uv.mean(0)
    M=(q-q.mean(0))@((u*[1.48*s[1],s[1]])@w)
    if s[1]<1.e-5:raise ValueError(('projection',points,uv))
    space=np.maximum(uv.max(0)-uv.min(0),.6)
    f=min(1.,min(space/np.maximum(np.ptp(M,axis=0),1.e-8)))
    return np.clip(c,uv.min(0)-M.min(0)*f,uv.max(0)-M.max(0)*f)+M*f
class Body:
    def __init__(self):
        self.p={};self.f=[];self.t=[]
    def id(self,p):
        p=roundpt(p)
        return self.p.setdefault(p,len(self.p))
    def poly(self,p,rect=oak,axis=None,rot=False,fit=True,uv=None,coord=None,h=.5,v=.5):
        p=[roundpt(i) for i in p]
        if uv is None:
            xy=flatcoords(p,axis) if coord is None else np.array(coord)
            uv=crop(xy,rect,fit,rot,h,v)
        uv=np.array(uv,float)
        for T in triangles(p):
            points=[p[i] for i in T]
            area=np.linalg.norm(np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0])))
            if area<1.e-8:raise ValueError(('area',p,T))
            u=constrain(points,uv[list(T)])
            self.f.append([self.id(t) for t in points])
            self.t.append([(x/1024,1-y/1024) for x,y in u])
    def strip(self,a,b,rect=oak,loop=True,rot=False,fit=True,v=.5,h=.5):
        for i in range(len(a)-int(not loop)):
            j=(i+1)%len(a)
            sel=rect[i%len(rect)] if isinstance(rect,list) else rect
            if sel is None:continue
            face=[a[i],a[j],b[j],b[i]]
            width=(dist(a[i],a[j])+dist(b[i],b[j]))/2
            height=(dist(a[i],b[i])+dist(a[j],b[j]))/2
            self.poly(face,sel,rot=rot,fit=fit,v=v,h=h,coord=[(0,height),(width,height),(width,0),(0,0)])
    def mesh(self,name,openflip=False):
        me=bpy.data.meshes.new('hard')
        me.from_pydata(list(self.p),[],self.f)
        me.materials.append(surface)
        layer=me.uv_layers.new(name='UVMap')
        for i,t in enumerate(self.t):
            for k,p in enumerate(t):layer.data[3*i+k].uv=p
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.normal_update()
        # Open parts have a prescribed outside.
        if name in ('mat','deck','line','knot','rope'):
            pending=set(bm.faces)
            while pending:
                comp={pending.pop()};stack=list(comp)
                while stack:
                    for e in stack.pop().edges:
                        for face in e.link_faces:
                            if face in pending:
                                pending.remove(face);stack.append(face);comp.add(face)
                def score(f):
                    p=f.calc_center_median()
                    if name=='deck':return (1 if p.z>-.12 else -1)*f.normal.z
                    if name in ('rope','knot'):return p.x*f.normal.x+p.y*f.normal.y
                    return f.normal.z
                if sum(score(f)*f.calc_area() for f in comp)<0:
                    bmesh.ops.reverse_faces(bm,faces=list(comp))
        bad=sum((not e.is_contiguous and not e.is_boundary) for e in bm.edges)
        bd=sum(e.is_boundary for e in bm.edges)
        assert not bad,(name,bad)
        if name not in ('rope','line','deck','knot','mat'):
            if bd:
                print('HOLES',name,bd,[[roundpt(v.co) for v in e.verts] for e in bm.edges if e.is_boundary][:12],flush=True)
            assert not bd
        unvisited=set(bm.verts);nc=0
        while unvisited:
            q=[unvisited.pop()];nc+=1
            while q:
                a=q.pop()
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b in unvisited:unvisited.remove(b);q.append(b)
        bm.to_mesh(me)
        bm.free();me.update()
        return me,nc,bd

def glb(me,path):
    # Export Blender loop attributes as indexed corners. Raw JPEG copied verbatim.
    rows={};indices=[]
    for f in me.polygons:
        assert len(f.loop_indices)==3
        nx,ny,nz=f.normal
        for li in f.loop_indices:
            x,y,z=me.vertices[me.loops[li].vertex_index].co
            u,v=me.uv_layers.active.data[li].uv
            r=(x,z,-y,nx,nz,-ny,u,1-v)
            indices.append(rows.setdefault(r,len(rows)))
    buf=bytearray();views=[];access=[]
    def write(b,target=None):
        while len(buf)%4:buf.append(0)
        view=dict(buffer=0,byteLength=len(b),byteOffset=len(buf))
        if target:view['target']=target
        views.append(view);buf.extend(b)
        return len(views)-1
    a=np.array(list(rows),dtype='<f4')
    for attr in (a[:,:3],a[:,3:6],a[:,6:]):
        access.append(dict(bufferView=write(attr.tobytes(),34962),componentType=5126,count=len(a),type='VEC'+str(attr.shape[1]),min=attr.min(0).tolist(),max=attr.max(0).tolist()))
    access.append(dict(bufferView=write(np.array(indices,dtype='<u2').tobytes(),34963),componentType=5123,count=len(indices),type='SCALAR'))
    tex=write(jpg)
    doc=dict(asset=dict(version='2.0',generator='Dropfields / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
        meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        extensionsUsed=['KHR_materials_unlit'],materials=[dict(name='set',extensions=dict(KHR_materials_unlit={}),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
        textures=[dict(source=0,sampler=0)],images=[dict(name='drop',bufferView=tex,mimeType='image/jpeg')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=access)
    s=json.dumps(doc,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    raw=path.read_bytes()
    pos=28+len(s)+views[tex]['byteOffset']
    assert hashlib.sha256(raw[pos:pos+len(jpg)]).hexdigest()==digest
def box(x0,x1,y0,y1,z):return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
def ring(cx,cy,z,rx,ry,N,a=0):return [(cx+rx*cos(a+i*2*pi/N),cy+ry*sin(a+i*2*pi/N),z) for i in range(N)]
def band(p,x,y,X,Y):
    return (p[0]+x*(p[2]-p[0]),p[1]+y*(p[3]-p[1]),p[0]+X*(p[2]-p[0]),p[1]+Y*(p[3]-p[1]))
limits={'gable':(260,24),'mattress':(140,20),'table':(150,20),'mat':(20,2),'mirror':(70,24),'deck':(60,4),'rope':(64,18),'knot':(320,40),'plot':(130,30),'crate-open':(110,24),'marks':(70,16),'line':(40,12)}
exec(compile(Path('parts.py').read_text(),'parts.py','exec'))
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args==['verify']:
        exec(compile(Path('verify.py').read_text(),'verify.py','exec'),globals())
        return
    stats={};failures=[]
    for name,L in limits.items():
        builder=globals().get(name.replace('-','_'))
        if not builder or args and name not in args:continue
        for far in [False,True]:
            filename='sw-'+name+('-far' if far else '')
            try:
                m=Body()
                builder(m,far)
                me,nc,bd=m.mesh(name)
                xyz=np.array(list(m.p))
                count=len(me.polygons)
                print(filename,count,'/',L[far],nc,'shells',bd,'open',xyz.min(0).round(4),xyz.max(0).round(4),flush=True)
                assert count<=L[far],(filename,count)
                glb(me,out/(filename+'.glb'))
                stats[filename]=[count,nc,bd]
                bpy.data.meshes.remove(me)
            except Exception:
                import traceback
                traceback.print_exc()
                failures.append(filename)
    print('Blender build',round(time.monotonic()-start,2),'s',digest,flush=True)
    if failures:raise RuntimeError(failures)
    if len(stats)==24:Path('tmp/counts.json').write_text(json.dumps(stats))
main()
