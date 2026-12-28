import bpy,bmesh,math,numpy as np,struct,json
from pathlib import Path
from paint import uv
def parts(f):
    data=Path(f).read_bytes()
    j=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+j]),data[j+28:]
def box(name):
    data,_=parts('refs/'+name+'.glb')
    B={}
    for ob in data['nodes']:
        p=data['meshes'][ob['mesh']]['primitives'][0]
        a=data['accessors'][p['attributes']['POSITION']]
        l,b,y=a['min']; r,t,Y=a['max']
        B[ob['name']]=np.array([[l,-Y,b],[r,-y,t]])
    return B
class Surface:
    def __init__(self,ob='hard',mat='solid'):
        self.ob=ob;self.mat=mat
        self.points=[];self.mapping={};self.faces=[];self.uv=[]
    def idx(self,p):
        k=tuple(round(float(v),6) for v in p)
        if k not in self.mapping:
            self.mapping[k]=len(self.points)
            self.points.append(k)
        return self.mapping[k]
    def face(self,P,T,k):
        I=[];U=[]
        for p,t in zip(P,T):
            i=self.idx(p)
            if i not in I:
                I.append(i)
                U.append(uv(k,*t))
        if len(I)>2:
            self.faces.append(I);self.uv+=U
    def band(self,k,P,Q,bottom,top,x=None,wrap=True):
        n=len(P)
        if x is None:x=np.linspace(0,1,n+(1 if wrap else 0))
        for i in range(len(x)-1):
            j=(i+1)%n
            self.face([P[i],P[j],Q[j],Q[i]],[(x[i],bottom),(x[i+1],bottom),(x[i+1],top),(x[i],top)],k)
    def grid(self,k,rows,Y=None,X=None,wrap=False):
        if Y is None:Y=np.linspace(0,1,len(rows))
        for i in range(len(rows)-1):self.band(k,rows[i],rows[i+1],Y[i],Y[i+1],X,wrap)
    def fan(self,k,p,T,center,tcenter):
        for i in range(len(p)):
            self.face([p[i-1],p[i],center],[T[i-1],T[i],tcenter],k)
    def fit(self,B):
        p=np.array(self.points)
        self.points=((p-p.min(0))/np.ptp(p,axis=0)*(B[1]-B[0])+B[0]).tolist()
    def build(self,nm):
        me=bpy.data.meshes.new(nm)
        me.from_pydata(self.points,[],self.faces)
        me.update()
        lay=me.uv_layers.new(name='UVMap')
        lay.data.foreach_set('uv',np.asarray(self.uv,dtype='f').ravel())
        b=bmesh.new();b.from_mesh(me)
        bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
        bmesh.ops.triangulate(b,faces=list(b.faces),quad_method='BEAUTY')
        print(self.ob, self.mat,len(b.faces),'triangles',sum(e.is_boundary for e in b.edges),'open edges',sum(len(e.link_faces)>2 for e in b.edges),'nonmanifold')
        b.to_mesh(me);b.free();me.update()
        for poly in me.polygons:poly.use_smooth=True
        ob=bpy.data.objects.new(self.ob,me);bpy.context.collection.objects.link(ob)
        return ob
def glb(name,surfaces):
    """Serialize Blender's triangulated loops, keeping JPEG bytes and names literal."""
    targets=box(name)
    J=dict(asset=dict(version='2.0',generator='Tidelight / Blender 5.1'),scene=0,scenes=[dict(nodes=list(range(len(surfaces))))],nodes=[],meshes=[],materials=[],images=[],textures=[dict(source=0)],accessors=[],bufferViews=[])
    buf=bytearray()
    def put(raw,t=None):
        while len(buf)%4:buf.append(0)
        q=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
        if t:q['target']=t
        J['bufferViews'].append(q);buf.extend(raw)
        return len(J['bufferViews'])-1
    def tensor(data,kind,sz):
        v=np.array(data,dtype='<u2' if sz==1 else '<f4')
        a=dict(bufferView=put(v.tobytes(),34963 if sz==1 else 34962),componentType=5123 if sz==1 else 5126,count=len(v),type='SCALAR' if sz==1 else 'VEC'+str(sz))
        if kind=='POSITION':a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        J['accessors'].append(a)
        return len(J['accessors'])-1
    print(name)
    for s in surfaces:
        s.fit(targets[s.ob])
    if len(surfaces)==2:
        # Exactly match the two material boundaries, even after fitting
        # each component to its own original extents.
        from collections import Counter
        def seam(s):
            e=Counter(tuple(sorted((a,b))) for face in s.faces for a,b in zip(face,face[1:]+face[:1]))
            return sorted({i for pair,count in e.items() if count==1 for i in pair})
        host,insert=surfaces
        loop=seam(insert)
        q=np.array(insert.points)[loop]
        assert len(loop)==len(seam(host))
        for j in seam(host):
            ds=np.linalg.norm(q-host.points[j],axis=1)
            assert ds.min()<.03
            host.points[j]=insert.points[loop[ds.argmin()]]
    for i,s in enumerate(surfaces):
        nm=s.ob if s.ob!='hard-light' else 'hard.001'
        obj=s.build(nm)
        me=obj.data;lay=me.uv_layers.active.data
        coords=[];norm=[];uvs=[];indices=[];idx={}
        for l in me.loops:
            v=me.vertices[l.vertex_index]
            x,y,z=v.co;nx,ny,nz=v.normal
            u,w=lay[l.index].uv
            key=(l.vertex_index,u,w)
            if key not in idx:
                idx[key]=len(coords)
                coords.append((x,z,-y));norm.append((nx,nz,-ny));uvs.append((u,1-w))
            indices.append(idx[key])
        assert len(indices)%3==0
        attrs={k:tensor(v,k,j) for k,v,j in [('POSITION',coords,3),('NORMAL',norm,3),('TEXCOORD_0',uvs,2)]}
        J['nodes'].append(dict(mesh=i,name=s.ob))
        J['materials'].append(dict(name=s.mat,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75)))
        J['meshes'].append(dict(name=nm,primitives=[dict(attributes=attrs,indices=tensor(indices,'i',1),material=i)]))
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(me)
    J['images'].append(dict(name='Tidelight',mimeType='image/jpeg',bufferView=put(Path('atlas.jpg').read_bytes())))
    J['buffers']=[dict(byteLength=len(buf))]
    buf.extend(b'\0'*(-len(buf)%4))
    b=json.dumps(J,separators=(',',':')).encode()
    b+=b' '*(-len(b)%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(b)+len(buf),len(b),0x4e4f534a)+b+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
