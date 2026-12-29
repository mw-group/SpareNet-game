import bpy,bmesh,os,sys,json,struct,math
import numpy as np
from math import sin,cos,tau,pi,hypot,atan2,sqrt
from mathutils import Vector,Matrix
from enamel import tex,maps
from collections import defaultdict
from itertools import chain
V=Vector
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
limits={'vault-door':3200,'safe-cage':1800,'door-steel':500,'door-double':900,'shutter':500,'stairs':700,'rail':200,'ladder':300,'window':300,'tube-lamp':200,'lamp-cage':250,'camera':300,'siren':250}
assets={};mats={};report={}
limits={k:v*8 for k,v in limits.items()}
high=False
flat={}
images=[]
def setup(with_maps=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assets.clear();mats.clear();flat.clear();images.clear()
    if with_maps:
        for i,path in enumerate(maps):
            img=bpy.data.images.load(os.path.abspath(path))
            if i:img.colorspace_settings.name='Non-Color'
            images.append(img)
    for i,name in enumerate(('Foundry','Foundry_cut','Foundry_shine')):
        for lit,target in [(True,mats),(False,flat)]:
            m=bpy.data.materials.new(name if lit else 'Flat_'+name);m.use_nodes=True
            target[i]=m
            if not with_maps:continue
            t=m.node_tree;t.nodes.clear()
            def node(n):return t.nodes.new('ShaderNode'+n)
            def sample(im):
                a=node('TexImage');a.image=im
                return a
            def link(a,b):t.links.new(a,b)
            im=sample(images[0])
            if not lit or i==2:
                e=node('Emission');link(im.outputs[0],e.inputs[0])
            else:
                e=node('BsdfPrincipled')
                normal=node('NormalMap');link(sample(images[1]).outputs[0],normal.inputs['Color'])
                link(normal.outputs[0],e.inputs['Normal'])
                orm=node('SeparateColor');link(sample(images[2]).outputs[0],orm.inputs[0])
                link(orm.outputs[1],e.inputs['Roughness']);link(orm.outputs[2],e.inputs['Metallic'])
                a=node('MixRGB');a.blend_type='MULTIPLY';a.inputs[0].default_value=.7
                link(im.outputs[0],a.inputs[1]);link(orm.outputs[0],a.inputs[2])
                link(a.outputs[0],e.inputs[0])
            output=e.outputs[0]
            if i==1:
                mix=node('MixShader');tr=node('BsdfTransparent')
                a=node('Math');a.operation='GREATER_THAN';a.inputs[1].default_value=.49
                link(im.outputs[1],a.inputs[0]);link(a.outputs[0],mix.inputs[0])
                link(tr.outputs[0],mix.inputs[1]);link(output,mix.inputs[2]);output=mix.outputs[0]
            link(output,node('OutputMaterial').inputs[0])
def res(n):
    return 3*n if high else n
class Part:
    def __init__(self,name,pivot=None):
        self.name=name;self.pivot=pivot
        self.verts={};self.faces=[];self.uv=[];self.mat=[]
    def face(self,pts,key,uv=None):
        if not key:return
        if uv is None:uv=[(0,0),(1,0),(1,1),(0,1)]
        if type(key)==tuple:
            key,a,b,c,d=key
            uv=[(a+u*(c-a),b+v*(d-b)) for u,v in uv]
        ids=[];uvs=[]
        for p,(u,v) in zip(pts,uv):
            i=self.verts.setdefault(tuple(round(float(x),6) for x in p),len(self.verts))
            if i in ids:continue
            ids.append(i);uvs.append(tex(key,u,v))
        if len(ids)<3:return
        self.faces.append(ids);self.uv.extend(uvs)
        self.mat.append(1 if key in ('grid','wire') else 2 if key in ('hot','neon') else 0)
    def quad(self,pts,k,u=0,v=0,U=1,W=1):
        self.face(pts,k,[(u,v),(U,v),(U,W),(u,W)])
    def realize(self,off):
        me=bpy.data.meshes.new(self.name)
        pivot=V(self.pivot)+off if self.pivot is not None else V((0,0,0))
        me.from_pydata([V(p)+off-pivot for p in self.verts],[],self.faces)
        for m in mats.values():me.materials.append(m)
        for p,i in zip(me.polygons,self.mat):p.material_index=i
        uv=me.uv_layers.new(name='Atlas')
        for a,(u,v) in zip(uv.data,self.uv):a.uv=(u,1-v)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.normal_update()
        for p in bm.faces:p.smooth=True
        for edge in bm.edges:
            edge.smooth=edge.is_manifold and edge.calc_face_angle()<math.radians(63 if self.name in ('camera','bulkhead') else 39)
        bm.to_mesh(me);bm.free();me.update()
        ob=bpy.data.objects.new(self.name,me)
        bpy.context.collection.objects.link(ob);ob.location=pivot
        ob["role"]=self.name
        if high:
            mod=ob.modifiers.new('Machined fillets','BEVEL')
            mod.width=.0024;mod.segments=5;mod.limit_method='ANGLE';mod.angle_limit=.48
            mod.use_clamp_overlap=True
            mod.harden_normals=True
        return ob
def crop(k,a,b,c,d):return (k,a,b,c,d)
shade=('iron',.15,.55,.95,.79)
brite=('steel',.13,.15,.83,.33)
dark=('beam',.09,.23,.29,.41)
gold=('yellow',.07,.1,.94,.47)
olive=('jade',.27,.38,.85,.54)
pale=('milk',.1,.2,.85,.52)
chrome=('steel',.07,.06,.96,.52)
# joined tube with arbitrary mitres. End caps may be omitted where welded.
def connect(m,a,b,k,lo=0,hi=1,spin=0,rep=1):
    n=len(a)
    for j in range(n):
        i=(j+1)%n
        if isinstance(k,list): key=k[j%len(k)]
        else:key=k
        u0=(j+spin)%int(n/rep)*rep/n;u1=u0+rep/n
        if isinstance(k,list):u0,u1=0,1
        m.face([a[j],b[j],b[i],a[i]],key,[(lo,u0),(hi,u0),(hi,u1),(lo,u1)])
def lid(m,pts,k,offset=0):
    n=len(pts)
    if not k:return
    if n==4 and k not in ('eye','dial','cap'):m.face(pts,k)
    else:m.face(pts,k,[(.5+.49*cos(offset+j*tau/n),.5-.49*sin(offset+j*tau/n)) for j in range(n)])
def section(c,A,B,w,h,bevel=0):
    c=V(c);a=w/2;b=h/2;t=bevel
    pts=[(-a,-b),(a,-b),(a,b),(-a,b)] if not t else [(-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),(a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t)]
    return [c+A*x+B*y for x,y in pts]
def extrude(m,loops,keys,k0=None,k1=None):
    lid(m,loops[0],k0);lid(m,loops[-1],k1)
    for i,(a,b) in enumerate(zip(loops,loops[1:])):connect(m,a,b,keys[i])
def beam(m,a,b,w,h,k,axis=X,caps=(None,None),cuts=1,bevel=0):
    a,b=V(a),V(b);d=(b-a).normalized();B=d.cross(axis).normalized();A=B.cross(d)
    assert A.length>.9
    loops=[section(a.lerp(b,i/cuts),A,B,w,h,bevel) for i in range(cuts+1)]
    extrude(m,loops,[k]*cuts,*caps)
def circle(c,A,B,r,n,off=0):
    return [V(c)+r*(A*cos(off+j*tau/n)+B*sin(off+j*tau/n)) for j in range(n)]
def tube(m,a,b,r,k,n=6,axis=X,caps=(None,None),offset=0,rep=2,cuts=1):
    a,b=V(a),V(b);D=(b-a).normalized();B=D.cross(axis).normalized();A=B.cross(D)
    if n>6:n=res(n)
    loops=[circle(a.lerp(b,i/cuts),A,B,r,n,offset) for i in range(cuts+1)]
    for i in range(cuts):connect(m,loops[i],loops[i+1],k,rep=rep)
    lid(m,loops[0],caps[0],offset);lid(m,loops[-1],caps[1],offset)
def band(m,a,b,key,rep=1,start=0,end=1,shift=0):
    n=len(a)
    for j in range(n):
        i=(j+1)%n
        u=((j+shift)%(n//rep))*rep/n
        m.quad([a[j],a[i],b[i],b[j]],key,u,start,u+rep/n,end)
def turn(m,c,A,B,profile,keys,n,caps=(None,None),offset=0,rep=1,close=False):
    D=B.cross(A)
    if n>6:n=res(n)
    loops=[circle(V(c)+D*z,A,B,r,n,offset) for r,z in profile]
    if close:loops.append(loops[0])
    for a,b,key in zip(loops,loops[1:],keys):
        if type(key)==dict:band(m,a,b,**key)
        else:band(m,a,b,key,rep)
    lid(m,loops[0],caps[0],offset);lid(m,loops[-1],caps[1],offset)
    return loops
def rim(m,c,R,r,k,n=24,sides=6):
    loops=[]
    n=res(n);sides=res(sides)
    for i in range(n):
        a=tau*i/n;T=cos(a)*X+sin(a)*Z
        loops.append(circle(V(c)+R*T,T,Y,r,sides))
    for a,b in zip(loops,loops[1:]+loops[:1]):connect(m,a,b,k,rep=2)
def plate(m,x0,x1,z0,z1,y,key,nx=1,nz=1):
    for j in range(nz):
        t=z1-(z1-z0)*j/nz;b=t-(z1-z0)/nz
        for i in range(nx):
            l=x0+(x1-x0)*i/nx;r=l+(x1-x0)/nx
            m.quad([(l,y,t),(r,y,t),(r,y,b),(l,y,b)],key)
def save(name,*parts):
    pts=np.array(list(chain.from_iterable(p.verts for p in parts)))
    low=pts.min(axis=0);hi=pts.max(axis=0)
    off=V((-(low[0]+hi[0])/2,-(low[1]+hi[1])/2,-low[2]))
    obs=[p.realize(off) for p in parts]
    if high:
        assets[name]=obs;return
    nt=sum(len(o.data.loop_triangles) for o in obs)
    ns=0
    for o in obs:
        bm=bmesh.new();bm.from_mesh(o.data)
        rem=set(bm.verts)
        while rem:
            s=[rem.pop()];ns+=1
            while s:
                v=s.pop()
                for e in v.link_edges:
                    vv=e.other_vert(v)
                    if vv in rem:rem.remove(vv);s.append(vv)
        bm.free()
    print(name,nt,'/',limits[name],ns,'shells',np.round(hi-low,4),flush=True)
    assets[name]=obs;report[name]=(nt,ns)

# Preserve the shared encoded images verbatim across all files.
def export_glb(name,obs):
    binary=bytearray();views=[];acc=[];nodes=[];meshes=[];material=[]
    def view(b):
        while len(binary)%4:binary.append(0)
        views.append(dict(buffer=0,byteOffset=len(binary),byteLength=len(b)))
        binary.extend(b)
        return len(views)-1
    def data(a,kind):
        arr=np.array(a,dtype='<H' if kind=='SCALAR' else '<f')
        info=dict(bufferView=view(arr.tobytes()),componentType=5123 if kind=='SCALAR' else 5126,count=len(arr),type=kind)
        if kind=='VEC3':info.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        acc.append(info);return len(acc)-1
    def axes(t):return (t[0],t[2],-t[1])
    for ob in obs:
        prim=[];me=ob.data;uv=me.uv_layers.active.data
        nodes.append(dict(name=ob["role"],mesh=len(meshes),translation=axes(ob.location)))
        me.calc_tangents()
        groups=defaultdict(list)
        for tri in me.loop_triangles:groups[tri.material_index].append(tri)
        for idx,tris in groups.items():
            if idx not in material:material.append(idx)
            cache={};p=[];n=[];t=[];tan=[];indices=[]
            for tri in tris:
                for j in tri.loops:
                    v=me.vertices[me.loops[j].vertex_index]
                    loop=me.loops[j]
                    key=(v.index,tuple(loop.normal),tuple(uv[j].uv),tuple(loop.tangent),loop.bitangent_sign)
                    if key not in cache:
                        cache[key]=len(p)
                        p.append(axes(v.co));n.append(axes(loop.normal));tan.append((*axes(loop.tangent),-loop.bitangent_sign));t.append((uv[j].uv.x,1-uv[j].uv.y))
                    indices.append(cache[key])
            prim.append(dict(attributes=dict(POSITION=data(p,'VEC3'),NORMAL=data(n,'VEC3'),TANGENT=data(tan,'VEC4'),TEXCOORD_0=data(t,'VEC2')),indices=data(indices,'SCALAR'),material=material.index(idx)))
        meshes.append(dict(name=nodes[-1]['name'],primitives=prim))
    materials=[]
    for idx in material:
        d=dict(name=mats[idx].name,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))
        if idx==2:d.update(extensions={'KHR_materials_unlit':{}})
        if idx==1:d.update(alphaMode='MASK',alphaCutoff=.49)
        materials.append(d)
    im=[dict(name=path.split('/')[-1].split('.')[0],mimeType='image/png' if not i else 'image/jpeg',bufferView=view(open(path,'rb').read())) for i,path in enumerate(maps)]
    g=dict(asset=dict(version='2.0',generator='Foundry / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=list(range(len(obs))))],nodes=nodes,meshes=meshes,materials=materials,images=im,textures=[dict(source=i) for i in range(3)],buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=acc)
    if 2 in material:g["extensionsUsed"]=["KHR_materials_unlit"]
    j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
    binary.extend(bytes((-len(binary))%4))
    with open('out/'+name+'.glb','wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(binary),len(j),0x4e4f534a))
        f.write(j);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
