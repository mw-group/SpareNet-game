import bmesh
from collections import defaultdict
limits={'sign':(90,12),'chest':(130,12),'ladder':(72,8),'rail':(96,12),'basket':(240,24),'bridge':(150,20),'pan':(420,40),'gateleaf':(170,16),'counter':(200,24),'eaves':(84,12),'burden':(90,12)}
models={}
stats={}
def uv(t,u,v):
    a,b,c,d=trims[t] if isinstance(t,str) else t
    return (a+(c-a)*u,b+(d-b)*v)
def part(t,u=0,v=0,r=1,b=1):
    return (*uv(t,u,v),*uv(t,r,b))
def wood(i=3,l=0,r=1,v=0,b=1):return part('wood',l,(i+v)/8,r,(i+b)/8)
def q(t):return [uv(t,*p) for p in [(0,1),(1,1),(1,0),(0,0)]]
def project(p,t,indices=(0,1),reverse=False):
    x,y=np.array(p).T[list(indices)]
    x=(x-x.min())/max(1e-6,np.ptp(x))
    y=(y-y.min())/max(1e-6,np.ptp(y))
    return [uv(t,1-a if reverse else a,1-b) for a,b in zip(x,y)]
def dots(n,angle=0):return [(cos(angle+2*pi*i/n),sin(angle+2*pi*i/n)) for i in range(n)]
def poly(x,y,z,r,s,n,a=0):return [(x+i*r,y+j*s,z) for i,j in dots(n,a)]
def rect(x,y,z,h,k):return [(x-h,y-k,z),(x+h,y-k,z),(x+h,y+k,z),(x-h,y+k,z)]
def column(x,y,z,h,k):return [(x-h,y-k,z),(x+h,y-k,z),(x+h,y+k,z),(x-h,y+k,z)]
def joinname(key,far):return 'sw-'+key+('-far' if far else '')
class Model:
    def __init__(self,key,far=False):
        self.key=key
        self.far=far
        self.name=joinname(key,far)
        self.p=[];self.f=[];self.tx=[];self.dictionary={}
    def vert(self,p):
        p=tuple(round(float(i),6) for i in p)
        if p not in self.dictionary:
            self.dictionary[p]=len(self.p)
            self.p.append(p)
        return self.dictionary[p]
    def face(self,p,t,axes=(0,1)):
        ids=[self.vert(i) for i in p]
        assert len(set(ids))==len(ids),(self.name,ids,p)
        self.f.append(ids)
        if isinstance(t,list) or isinstance(t,np.ndarray):a=t
        elif len(p)==4:a=q(t)
        else:a=project(p,t,axes)
        assert len(a)==len(p),(t,p)
        self.tx.extend([(j/1024,1-k/1024) for j,k in a])
    def sleeve(self,A,B,ts,omit=(),turn=False):
        for i,a in enumerate(A):
            if i in omit:continue
            j=(i+1)%len(A)
            t=ts[i] if type(ts)==list else ts
            if t is None:continue
            p=[a,A[j],B[j],B[i]]
            self.face(p if not turn else [p[0],p[3],p[2],p[1]],t)
    def line(self,A,B,width,t='rope',shade='shade',up=(0,0,1),end=None):
        # Four real sides, tangent basis follows the direction of pull.
        v=(Vector(B)-Vector(A)).normalized()
        if abs(v.dot(Vector(up)))>.96:up=(0,1,0)
        e=v.cross(Vector(up)).normalized()
        f=e.cross(v).normalized()
        def ring(p,w):return [tuple(Vector(p)+(e*i+f*j)*w*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.sleeve(ring(A,width),ring(B,width if end is None else end),[shade,t,t,shade],turn=True)
    def build(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.p,[],self.f)
        me.update()
        me.uv_layers.new(name='UV').data.foreach_set('uv',np.array(self.tx,'f').ravel())
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='BEAUTY')
        bm.to_mesh(me)
        bm.free()
        me.update()
        pts=np.array(self.p)
        n=len(me.polygons)
        groups=[{i} for i in range(len(self.p))]
        for e in me.edges:
            a,b=e.vertices
            if groups[a]!=groups[b]:
                linked=groups[a]|groups[b]
                for j in linked:groups[j]=linked
        shells=len(set(map(id,groups)))
        smallest=min(p.area for p in me.polygons)
        assert smallest>1e-8,(self.name,smallest)
        assert n<=limits[self.key][self.far],(self.name,n,limits[self.key][self.far])
        models[self.name]=me
        stats[self.name]=dict(count=n,shells=shells,bounds=[pts.min(0).tolist(),pts.max(0).tolist()])
        log(self.name,n,shells,pts.min(0),pts.max(0))
def meshdata(me):
    points=np.array([v.co for v in me.vertices],'f')
    ids=np.array([l.vertex_index for l in me.loops])
    normals=np.array([p.normal for p in me.polygons],'f').repeat(3,axis=0)
    st=np.array([t.uv for t in me.uv_layers.active.data],'f')
    st[:,1]=1-st[:,1]
    return points[ids],normals,st
def export(name,me,jpg):
    # Directly serialize Blender's evaluated triangle corners. This prevents
    # a material exporter recompressing, re-naming or duplicating the atlas.
    p,n,t=meshdata(me)
    def gl(v):return v[:,[0,2,1]]*[1,1,-1]
    data,index=np.unique(np.c_[gl(p),gl(n),t].astype('<f4'),axis=0,return_inverse=True)
    binary=bytearray()
    views=[];acc=[]
    def push(b,target=None):
        item=dict(buffer=0,byteLength=len(b),byteOffset=len(binary))
        if target:item.update(target=target)
        views.append(item)
        binary.extend(b)
        binary.extend(b'\x00'*(-len(binary)%4))
        return len(views)-1
    for startcol,endcol,ty in [(0,3,'VEC3'),(3,6,'VEC3'),(6,8,'VEC2')]:
        v=data[:,startcol:endcol]
        acc.append(dict(bufferView=push(v.tobytes(),34962),componentType=5126,count=len(v),type=ty,min=v.min(0).tolist(),max=v.max(0).tolist()))
    acc.append(dict(bufferView=push(index.astype('<u2').tobytes(),34963),componentType=5123,count=index.size,type='SCALAR'))
    m=dict(name='set',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}})
    doc=dict(asset=dict(version='2.0',generator='Weighing Gate | Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],materials=[m],extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0)],images=[dict(bufferView=push(jpg),mimeType='image/jpeg',name='set')],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    (root/'out'/(name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(binary),len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def publish():
    jpg=Path('tmp/set.jpg').read_bytes()
    for name,me in models.items():export(name,me,jpg)
    Path('tmp/stats.json').write_text(json.dumps(stats,indent=2))
