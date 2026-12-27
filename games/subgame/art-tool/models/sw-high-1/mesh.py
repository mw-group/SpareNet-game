import bpy, math, json, struct
from math import cos,sin,pi,sqrt,hypot,tau
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
import atlas
import numpy as np
out=Path('out')
out.mkdir(exist_ok=True)
def point(v):
    return tuple(round(float(a),6) for a in v)
def xyz(p,i,v):
    t=list(p); t[i]=v
    return tuple(t)
def rect(x0,y0,x1,y1,z):
    return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
def boxuv(u=0,v=0,U=1,V=1):
    return [(u,v),(U,v),(U,V),(u,V)]
def strip(a,b,i):
    j=(i+1)%len(a)
    return [a[i],a[j],b[j],b[i]]
def proj(points,key,axis=None,offset=(.5,.5),scale=176):
    # Metric planar projection in the tangent frame.
    pts=np.array(points)
    center=pts.mean(0)
    d=pts-center
    normal=np.cross(d,np.roll(d,-1,0)).sum(0)
    normal=normal/np.linalg.norm(normal)
    if axis is None:
        e=np.roll(pts,-1,0)-pts
        axis=e[(e*e).sum(1).argmax()]
    tangent=axis-np.dot(axis,normal)*normal
    if np.linalg.norm(tangent)<1e-5:return proj(points,key,None,offset,scale)
    tangent=tangent/np.linalg.norm(tangent)
    uv=d@np.stack([tangent,np.cross(normal,tangent)]).T
    size=np.array(atlas.clips[key][2:])
    span=np.ptp(uv,axis=0)
    unit=min(scale,(size/(span+1e-8)).min())
    return ((uv-uv.min(0))*unit+(size-span*unit)*offset)/size
class Model:
    def __init__(self,name,far=False):
        self.name='sw-'+name+('-far' if far else '')
        self.pts=[];self.ids={};self.polys=[];self.uvs=[];self.tags=[]
    def vert(self,p):
        p=point(p)
        if p not in self.ids:
            self.ids[p]=len(self.pts);self.pts.append(p)
        return self.ids[p]
    def f(self,vs,key,uv=None,**kw):
        vs=list(vs)
        ids=[self.vert(p) for p in vs]
        if uv is None: uv=proj(vs,key,**kw)
        if callable(uv):uv=[uv(*p) for p in vs]
        assert len(uv)==len(ids)
        x,y,w,h=atlas.clips[key]
        tex=[((x+u*w)/1024,1-(y+v*h)/1024) for u,v in uv]
        if not all(-.001<=q<=1.001 for pt in uv for q in pt): raise ValueError((key,vs,uv))
        assert len(set(ids))==len(ids),vs
        self.polys.append(ids);self.uvs.append(tex);self.tags.append(key)
    def band(self,a,b,key,uv=None,**kw):
        for i in range(len(a)):self.f(strip(a,b,i),key,uv,**kw)
    def orient(self):
        edges=defaultdict(list)
        for i,face in enumerate(self.polys):
            for a,b in zip(face,face[1:]+face[:1]):
                edges[min(a,b),max(a,b)].append((i,a<b))
        self.border=[]
        adj=defaultdict(list)
        for edge,uses in edges.items():
            assert len(uses)<=2,(self.name,edge,uses)
            if len(uses)==1:
                self.border.append([self.pts[i] for i in edge])
            else:
                (a,p),(b,q)=uses
                adj[a].append((b,p==q));adj[b].append((a,p==q))
        self.shells=0;reverse={}
        for i in range(len(self.polys)):
            if i in reverse:continue
            comp=[i];reverse[i]=False
            for j in comp:
                for k,x in adj[j]:
                    if k not in reverse:
                        comp.append(k);reverse[k]=reverse[j]^x
                    else:assert reverse[k]==reverse[j]^x
            self.shells+=1;vol=0
            for j in comp:
                pts=[Vector(self.pts[k]) for k in self.polys[j]]
                for k in range(2,len(pts)):
                    vol+=pts[0].dot(pts[k-1].cross(pts[k]))*(-1 if reverse[j] else 1)
            for j in comp:
                if reverse[j]^(vol<0):
                    self.polys[j].reverse();self.uvs[j].reverse()
        for a,b in self.border:
            if not (self.name.startswith('sw-rim') and a[0]==b[0] and abs(a[0])==1):
                raise ValueError(('open edge',self.name,a,b))
    def build(self,material):
        self.orient()
        me=bpy.data.meshes.new('hard')
        me.from_pydata(self.pts,[],self.polys)
        me.update()
        assert not me.validate(verbose=True)
        ob=bpy.data.objects.new(self.name,me)
        bpy.context.collection.objects.link(ob)
        me.materials.append(material)
        uv=me.uv_layers.new(name='UVMap')
        for poly,tex in zip(me.polygons,self.uvs):
            for j,t in zip(poly.loop_indices,tex):uv.data[j].uv=t
        me.calc_loop_triangles()
        self.tris=len(me.loop_triangles)
        print(self.name,self.tris,'triangles',self.shells,'shells',len(self.border),'open edges',flush=True)
        return me
def saveglb(m,me,jpg):
    # One texture, one primitive. Split normals at the edges of painted planes.
    values=[];index={};idx=[]
    def y_up(p):return (p[0],p[2],-p[1])
    adjusted=texcoords(m,me)
    for tri,tex in zip(me.loop_triangles,adjusted):
        assert tri.area>1e-9,(m.name,tri.polygon_index,m.polys[tri.polygon_index])
        for corner,(u,t) in zip(tri.loops,tex):
            v=me.vertices[me.loops[corner].vertex_index]
            k=(*y_up(v.co),*y_up(me.polygons[tri.polygon_index].normal),u,t)
            if k not in index:index[k]=len(values);values.append(k)
            idx.append(index[k])
    data=bytearray();views=[];acc=[]
    def append(b,target=None):
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(b)}
        if target: view['target']=target
        views.append(view); data.extend(b); data.extend(bytes((-len(data))%4))
        return len(views)-1
    ar=np.array(values,'<f4')
    for a,kind in [(ar[:,:3],'VEC3'),(ar[:,3:6],'VEC3'),(ar[:,6:],'VEC2'),(np.array(idx,'<u2'),'SCALAR')]:
        is_i=kind=='SCALAR'
        ac={'bufferView':append(a.tobytes(),34963 if is_i else 34962),'count':len(a),'type':kind,'componentType':5123 if is_i else 5126}
        if not acc:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(ac)
    im=append(jpg)
    j=dict(asset={'version':'2.0','generator':'The High Pan / Blender '+bpy.app.version_string},
      scene=0,scenes=[{'nodes':[0]}],nodes=[{'mesh':0,'name':m.name}],
      meshes=[{'name':'hard','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
      extensionsUsed=['KHR_materials_unlit'],materials=[{'name':'set','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},'extensions':{'KHR_materials_unlit':{}}}],
      textures=[{'source':0}], images=[{'bufferView':im,'mimeType':'image/jpeg','name':'set'}],
      buffers=[{'byteLength':len(data)}],bufferViews=views,accessors=acc)
    b=json.dumps(j,separators=(',',':')).encode()
    b+=b' '*((-len(b))%4)
    (out/(m.name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(b)+len(data),len(b),b'JSON')+b+struct.pack('<I4s',len(data),b'BIN\0')+data)

def texcoords(m,me):
    """Constrain the two singular values of the surface-to-trim map.
    On tight corners rotate to follow the longest side when necessary."""
    tris=list(me.loop_triangles)
    faces=np.array([tuple(f.vertices) for f in tris])
    p=np.array(m.pts)[faces]
    uv=np.array([[tuple(me.uv_layers[0].data[j].uv) for j in f.loops] for f in tris])
    uv[:,:,1]=1-uv[:,:,1]
    uv*=1024
    D=p[:,1:]-p[:,:1]
    G=uv[:,1:]-uv[:,:1]
    U,s,V=np.linalg.svd(np.linalg.pinv(D)@G,full_matrices=False)
    for i in np.flatnonzero((s[:,1]<101)|(s[:,0]>s[:,1]*1.495)):
        trim=m.tags[tris[i].polygon_index]
        x,y,w,h=atlas.clips[trim]
        size=np.array([w,h])
        a,b=s[i]
        if b>1.e-5:
            small=max(104,b,min(1.08*b,a/1.4))
            large=min(small*1.42,max(104,a))
            tmp=(p[i]-p[i].mean(0))@(U[i]*[large,small])@V[i]
        else:tmp=None
        if tmp is None or np.max(np.ptp(tmp,axis=0)/size)>min(large,small)/101:
            tri=p[i]
            vec=np.roll(tri,1,0)-tri
            tangent=vec[np.linalg.norm(vec,axis=1).argmax()]
            tangent/=np.linalg.norm(tangent)
            bi=np.cross(tangent,np.cross(*D[i]))
            bi/=np.linalg.norm(bi)
            tmp=(tri-tri.mean(0))@np.stack([tangent,bi],1)*max(108,min(212,b))
        tmp/=max(1,np.max(np.ptp(tmp,axis=0)/size))
        center=np.clip(uv[i].mean(0)-[x,y],-tmp.min(0),size-tmp.max(0))
        uv[i]=[x,y]+center+tmp
    return uv/1024
