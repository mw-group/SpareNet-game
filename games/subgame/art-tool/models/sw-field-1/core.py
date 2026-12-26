"""Blender mesh builder. All UV design is in top-down painting coordinates."""
import bpy, numpy as np, json,struct,math,collections
from mathutils import Vector,geometry
from pathlib import Path
from math import *
from collections import defaultdict
rects=json.load(open('paint/layout.json'))
jpeg=Path('paint/set.jpg').read_bytes()
caps={'leaf':(84,12),'wardrobe':(120,12),'clock':(96,12),'bed':(130,20),
      'chairs':(190,40),'chair':(76,16),'heap':(130,16),'heap-top':(120,16)}
def uv(k,u,v):
    if type(k)==tuple:
        tex,a,b,c,d=k
        return uv(tex,a+u*(c-a),b+v*(d-b))
    if k.startswith('-'):return uv(k[1:],1-u,v)
    if k.startswith('>'):return uv(k[1:],1-v,u)
    l,t,r,b=rects[k]
    return ((l+(r-l)*u)/1024,1-(t+(b-t)*v)/1024)
def square(k):return [uv(k,u,v) for u,v in [(0,1),(1,1),(1,0),(0,0)]]
def norm(vals):
    lo,hi=min(vals),max(vals)
    assert hi-lo>1e-7,(lo,hi)
    return [(v-lo)/(hi-lo) for v in vals]
def proj(v,k,ix=0,iy=2):
    return [uv(k,u,1-w) for u,w in zip(norm([p[ix] for p in v]),norm([p[iy] for p in v]))]
def ring(w,d,z,cy=0,cx=0):
    return [(cx-w,cy-d,z),(cx+w,cy-d,z),(cx+w,cy+d,z),(cx-w,cy+d,z)]
def bridge(a,b,i):
    j=(i+1)%len(a)
    return [a[i],a[j],b[j],b[i]]
class Shell:
    def __init__(self,n,far=False):
        self.name='sw-'+n+('-far' if far else '')
        self.cap=caps[n][int(far)]
        self.pos={};self.tri=[]
    def face(self,v,k,axes=None):
        ids=[self.pos.setdefault(tuple(round(z,6) for z in p),len(self.pos)) for p in v]
        if isinstance(k,list):t=k
        elif axes:t=proj(v,k,*axes)
        elif len(v)==4:t=square(k)
        else:t=proj(v,k)
        assert len(t)==len(v) and len(set(ids))==len(v),(v,t)
        # Triangulate on the drawn face, retaining per-corner UVs.
        if len(v)>4:
            vec=[Vector(p) for p in v]
            tt=geometry.tessellate_polygon([vec])
            if len(tt) and not isinstance(tt[0][0],int): tt=[[vec.index(q) for q in e] for e in tt]
            assert len(tt)==len(v)-2,(v,tt)
        else:tt=[(0,1,2)]+([(0,2,3)] if len(v)==4 else [])
        for tri in tt:self.tri.append([(ids[i],t[i]) for i in tri])
    def patch(self,v,k,coords):
        self.face(v,[uv(k,*ab) for ab in coords])
    def belt(self,a,b,mats,skip=()):
        for i in range(len(a)):
            if i not in skip:self.face(bridge(a,b,i),mats[i] if isinstance(mats,list) else mats)
    def loft(self,rings,bands,under='ink',top='wide'):
        if under:self.face(rings[0],under,(0,1))
        for a,b,k in zip(rings,rings[1:],bands):self.belt(a,b,k)
        if top:self.face(rings[-1],top,(0,1))
    def finish(self):
        # Flood the edge graph to orient all triangles, then check signed volume per component.
        points=np.array(list(self.pos)); et=defaultdict(list); link=defaultdict(list)
        for i,t in enumerate(self.tri):
            for (a,_),(b,_) in zip(t,t[1:]+t[:1]):et[min(a,b),max(a,b)].append((i,a>b))
        free=[]
        for edge,pairs in et.items():
            if len(pairs)==1:free.append(edge);continue
            assert len(pairs)==2,(self.name,points[list(edge)],pairs)
            (i,a),(j,b)=pairs
            link[i].append((j,a==b));link[j].append((i,a==b))
        if free and not self.name.startswith('sw-heap'):
            raise ValueError((self.name,'open',points[np.array(free)]))
        count=0; sign={}
        for i in range(len(self.tri)):
            if i in sign:continue
            count+=1;sign[i]=False;queue=[i]
            for j in queue:
                for b,s in link[j]:
                    f=sign[j]^s
                    if b in sign:assert sign[b]==f
                    else:sign[b]=f;queue.append(b)
            v=points[[[e[0] for e in self.tri[j]] for j in queue]]
            n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])*np.array([1-2*sign[j] for j in queue])[:,None]
            assert np.linalg.norm(n,axis=1).min()>1e-6,(self.name,v[np.argmin(np.linalg.norm(n,axis=1))])
            opened=any(et[edge][0][0] in queue for edge in free)
            flip=(n[:,1].sum()>0 if opened else (n*v[:,0]).sum()<0)
            for j in queue:
                if sign[j]^flip:self.tri[j].reverse()
        mesh=bpy.data.meshes.new('hard')
        mesh.from_pydata(list(self.pos),[],[[i for i,t in tri] for tri in self.tri])
        layer=mesh.uv_layers.new(name='Paint')
        layer.data.foreach_set('uv',np.asarray([t for tri in self.tri for i,t in tri],np.float32).ravel())
        mesh.update()
        obj=bpy.data.objects.new('hard',mesh)
        bpy.context.collection.objects.link(obj)
        print(self.name,len(mesh.polygons),'/',self.cap,'shells',count,'rim',len(free),points.min(0),points.max(0),flush=True)
        assert len(mesh.polygons)<=self.cap
        write_glb(self.name,obj)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
def write_glb(name,obj):
    """Write the applied Blender loops with a single lossless copy of the JPEG payload."""
    mesh=obj.data; mesh.calc_loop_triangles()
    streams={};idx=[]
    for tri in mesh.loop_triangles:
        for l in tri.loops:
            x,y,z=mesh.vertices[mesh.loops[l].vertex_index].co
            i,j,k=tri.normal
            u,v=mesh.uv_layers.active.data[l].uv
            idx.append(streams.setdefault((x,z,-y,i,k,-j,u,1-v),len(streams)))
    data=np.array(list(streams),'<f4')
    views=[];acc=[];buf=bytearray()
    def add(src,target=None):
        d=dict(buffer=0,byteOffset=len(buf),byteLength=len(src))
        if target:d['target']=target
        views.append(d);buf.extend(src);buf.extend(b'\0'*(-len(buf)%4))
        return len(views)-1
    for arr,T in zip([data[:,:3],data[:,3:6],data[:,6:],np.array(idx,'<u2')],['VEC3','VEC3','VEC2','SCALAR']):
        floats=T!='SCALAR'
        a=dict(bufferView=add(arr.tobytes(),34962 if floats else 34963),componentType=5126 if floats else 5123,count=len(arr),type=T)
        if not acc:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        acc.append(a)
    img=add(jpeg)
    desc={'asset':{'version':'2.0','generator':'Dropfields / Blender '+bpy.app.version_string},
      'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'hard','mesh':0}],
      'meshes':[{'name':'hard','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
      'extensionsUsed':['KHR_materials_unlit'],
      'materials':[{'name':'set','extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}}],
      'textures':[{'source':0}],'images':[{'bufferView':img,'mimeType':'image/jpeg'}],
      'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
    doc=json.dumps(desc,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(doc)+len(buf)+28,len(doc),0x4e4f534a)+doc+struct.pack('<2I',len(buf),0x004e4942)+buf)
