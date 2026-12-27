"""Welded metre meshes with per-corner trim coordinates. Small deterministic glTF writer."""
import numpy as np, json, struct
from collections import defaultdict
from pathlib import Path
from math import *
# Each tuple is a continuous useful part of the atlas. Atlas units are pixels.
trims={
 'iron':(12,505,640,230),'dark':(16,506,633,69),'grey':(308,518,142,118),
 'wood':(674,10,340,340),'paper':(307,801,146,214),'pages':(471,801,198,46),
 'rock':(687,801,328,46),'slate':(15,807,89,198),
 'glint':(472,935,542,12),'shine':(472,929,542,22),
 'lip':(472,864,542,17),'satin':(472,872,542,28),'quiet':(472,883,542,16),
 'deep':(472,901,542,9),'ink':(472,952,542,8),'worn':(472,944,542,9),
 'band':(472,978,542,37)}
def unit(v):
    return v/np.linalg.norm(v)
def map_flat(pts,kind='iron',density=148,seed=0):
    p=np.array(pts,float)
    dif=np.roll(p,-1,axis=0)-p
    u=unit(dif[np.argmax(np.linalg.norm(dif,axis=1))])
    n=unit(np.cross(p-p[0],dif).sum(axis=0))
    z=(p-p[0]).dot(np.stack((u,np.cross(n,u))).T)
    z-=z.min(0)
    dx,dy=z.max(0)
    for k in [kind,'iron']:
        x,y,w,h=trims[k]
        d=min(density,w/max(dx,.0001),h/max(dy,.0001))
        if d>=100:break
    if d<99:print('shortfall',kind,dx,dy,d)
    return z*d+[x+(w-dx*d)*((.31+seed*.387)%1),y+(h-dy*d)*((.53+seed*.689)%1)]

def earclip(pts):
    p=np.asarray(pts,float)
    n=np.cross(p-p[0],np.roll(p,-1,axis=0)-p[0]).sum(0)
    p=np.delete(p,np.argmax(abs(n)),1)
    def area(a,b,c):
        u,v=p[b]-p[a],p[c]-p[a]
        return u[0]*v[1]-u[1]*v[0]
    s=1 if sum(area(0,i,i+1) for i in range(1,len(p)-1))>0 else -1
    ids=list(range(len(p)))
    while len(ids)>3:
        best=-1
        for j,b in enumerate(ids):
            a,c=ids[j-1],ids[(j+1)%len(ids)]
            score=area(a,b,c)*s
            if score<=1e-8:continue
            if any(min(area(a,b,i)*s,area(b,c,i)*s,area(c,a,i)*s)>-1e-8 for i in ids if i not in (a,b,c)):continue
            score/=np.sum((p[c]-p[a])**2)
            if score>best:best=score;res=(a,b,c)
        if best<0:raise ValueError(('earclip',pts,ids))
        yield res
        ids.remove(res[1])
    yield tuple(ids)
class Mesh:
    def __init__(self):
        self.v=[]; self.lookup={}; self.faces=[];self.uv=[];self.tags=[]
    def vertex(self,p):
        p=tuple(round(float(f),7) for f in p)
        if p not in self.lookup:self.lookup[p]=len(self.v);self.v.append(p)
        return self.lookup[p]
    def face(self,ps,uv='iron',d=148,seed=None,tag=None,flip=False):
        if seed is None:seed=len(self.faces)
        if isinstance(uv,str):uv=map_flat(ps,uv,d,seed)
        vs=[self.vertex(p) for p in ps]
        ids=range(len(vs))
        if len(vs)==3:ts=[(0,1,2)]
        elif len(vs)==4:ts=[(0,1,3),(1,2,3)] if flip else [(0,1,2),(0,2,3)]
        else:ts=earclip(ps)
        for t in ts:
            f=[vs[i] for i in t]
            if len(set(f))!=3:raise ValueError(ps)
            self.faces.append(f)
            self.uv.append([uv[i] for i in t])
            self.tags.append(tag or (str(seed)+'_'+str(len(self.faces))))
    def bridge(self,a,b,uv='iron',**kwargs):
        for i in range(len(a)):
            self.face([a[i-1],a[i],b[i],b[i-1]],uv,**kwargs)
    def orient(self):
        edges=defaultdict(list)
        for i,f in enumerate(self.faces):
            for j,a in enumerate(f):
                b=f[j-1]
                edges[min(a,b),max(a,b)].append((i,a<b))
        adj=defaultdict(list)
        for e,fs in edges.items():
            assert len(fs)<=2,(e,fs,self.v[e[0]],self.v[e[1]])
            if len(fs)==2:
                (i,a),(j,b)=fs
                adj[i].append((j,a==b));adj[j].append((i,a==b))
        rev={};parts=[]
        for i in range(len(self.faces)):
            if i in rev:continue
            pending=[i];rev[i]=False
            for j in pending:
                for n,s in adj[j]:
                    if n not in rev:pending.append(n);rev[n]=rev[j]^s
                    assert rev[n]==rev[j]^s
            parts.append(pending)
        for i,flip in rev.items():
            if flip:self.faces[i].reverse(); self.uv[i].reverse()
        for part in parts:
            if all(len(adj[i])==3 for i in part):
                v=np.asarray(self.v)[np.array(self.faces)[part]]
                if (v[:,0]*np.cross(v[:,1],v[:,2])).sum()<0:
                    for i in part:self.faces[i].reverse();self.uv[i].reverse()
        return len(parts),sum(len(fs)==1 for fs in edges.values())

def export(name,m):
    import bpy
    parts,borders=m.orient()
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(m.v,[],m.faces)
    mesh.update()
    layer=mesh.uv_layers.new(name='UVMap')
    for c,uv in zip(layer.data,np.array(m.uv).reshape(-1,2)):
        c.uv=(uv[0]/1024,1-uv[1]/1024)
    assert not mesh.validate(verbose=True)
    for p in mesh.polygons:p.use_smooth=True
    mesh.set_sharp_from_angle(angle=radians(37))
    mesh.update()
    table={}; data=[]; indices=[]
    for tri in mesh.loop_triangles:
        for j in tri.loops:
            x,y,z=mesh.vertices[mesh.loops[j].vertex_index].co
            nx,ny,nz=mesh.corner_normals[j].vector
            u,v=layer.data[j].uv
            pt=(x,z,-y,nx,nz,-ny,u,1-v)
            if pt not in table:table[pt]=len(data);data.append(pt)
            indices.append(table[pt])
    bpy.data.meshes.remove(mesh)
    arr=np.array(data,dtype='<f4')
    buf=bytearray();views=[];acc=[]
    def add(raw,target=None):
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
        if target:view['target']=target
        views.append(view);buf.extend(raw);buf.extend(bytes(-len(buf)%4))
        return len(views)-1
    for a,t in zip([arr[:,:3],arr[:,3:6],arr[:,6:],np.array(indices,'<u2')],['VEC3','VEC3','VEC2','SCALAR']):
        scalar=t=='SCALAR'
        ac=dict(bufferView=add(a.tobytes(),34963 if scalar else 34962),type=t,count=len(a),componentType=5123 if scalar else 5126)
        if not acc:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(ac)
    jpg=add(Path('tmp/trim.jpg').read_bytes())
    prim=dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)
    mat=dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}})
    asset=dict(asset=dict(version='2.0',generator='The Beam / Blender 5.1'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
        meshes=[dict(name='hard',primitives=[prim])],materials=[mat],extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0,sampler=0)],
        samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],images=[dict(mimeType='image/jpeg',bufferView=jpg)],
        buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    header=json.dumps(asset,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    Path('out/'+name+'.glb').write_bytes(glb)
    print('%-20s %3d triangles %d shells %d boundary edges'%(name,len(m.faces),parts,borders))

def read(name):
    data=Path('out/'+name+'.glb').read_bytes()
    jlen=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+jlen])
    def raw(i):
        b=doc['bufferViews'][i];o=28+jlen+b['byteOffset']
        return data[o:o+b['byteLength']]
    pos,norm,uv,faces=[np.frombuffer(raw(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(-1,dim) for a,dim in zip(doc['accessors'],[3,3,2,3])]
    def yup(a):return np.stack([a[:,0],-a[:,2],a[:,1]],axis=1)
    return yup(pos),yup(norm),uv,faces,raw(doc['images'][0]['bufferView'])
