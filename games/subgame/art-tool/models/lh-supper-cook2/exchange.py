"""glTF skin export. Keep the original sampled transform channels and 32-bit bind poses."""
from pathlib import Path
import numpy as np
import json,struct,collections
try:
    from mathutils import Vector, Matrix, Quaternion
except ImportError:pass

src='refs/cook2.glb'
dst='out/lh-supper-cook2.glb'
def read(file):
    raw=Path(file).read_bytes()
    assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),raw[n+28:]
def fetch(g,d,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0)
    typ={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']]
    size={'MAT4':16,'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
    return np.frombuffer(d,dtype=typ,count=a['count']*size,offset=o).reshape(a['count'],size)
def rig(g,d):
    skin=g['skins'][0]
    return [g['nodes'][n]['name'] for n in skin['joints']],fetch(g,d,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
def skinning(hero):
    M=hero.data
    names,_=rig(*read(src))
    j=np.zeros((len(M.vertices),4),np.uint8)
    w=np.zeros_like(j,dtype=np.float32)
    for i,v in enumerate(M.vertices):
        for k,(weight,name) in enumerate(sorted([(g.weight,hero.vertex_groups[g.group].name) for g in v.groups],reverse=True)):
            j[i,k]=names.index(name)
            w[i,k]=weight
    assert abs(w.sum(1)-1).max()<1e-6
    return j,w
def save(hero):
    g,d=read(src)
    buf=bytearray()
    M=hero.data
    def view(bs,target=None):
        buf.extend(bytes(-len(buf)%4))
        v={'buffer':0,'byteLength':len(bs),'byteOffset':len(buf)}
        if target:v['target']=target
        g['bufferViews'].append(v)
        buf.extend(bs)
        return len(g['bufferViews'])-1
    def acc(arr,kind='f',limits=False,elem=False):
        if kind=='f':arr=np.array(arr,dtype='<f4');ct=5126
        elif kind=='b':arr=np.array(arr,dtype='u1');ct=5121
        else:arr=np.array(arr,dtype='<u2');ct=5123
        a=dict(bufferView=view(arr.tobytes(),34963 if elem else 34962),componentType=ct,count=len(arr),type='SCALAR' if elem else 'VEC'+str(arr.shape[1]))
        if limits:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        g['accessors'].append(a)
        return len(g['accessors'])-1
    old=read(src)[0]
    g['asset']={'version':'2.0','generator':'Blender 5.1 / galley'}
    g['bufferViews']=[];g['accessors']=[]
    M.calc_loop_triangles()
    lut={};remap=[];uv=[];indices=[]
    for f in M.loop_triangles:
        for l in f.loops:
            i=M.loops[l].vertex_index
            u,v=M.uv_layers.active.data[l].uv[:]
            k=(i,u,v)
            if k not in lut:
                lut[k]=len(lut)
                remap.append(i)
                uv.append((u,1-v))
            indices.append(lut[k])
    def yup(p):return (p.x,p.z,-p.y)
    j,w=skinning(hero)
    attrib=dict(POSITION=acc([yup(M.vertices[i].co) for i in remap],limits=True),
                NORMAL=acc([yup(M.vertices[i].normal.normalized()) for i in remap]),TEXCOORD_0=acc(uv),
                JOINTS_0=acc(j[remap],'b'),WEIGHTS_0=acc(w[remap]))
    g['meshes']=[dict(name=hero.name,primitives=[dict(attributes=attrib,material=0,indices=acc(indices,'s',elem=True))])]
    # Copy sample data so even nonzero clip starts, constant channels and sparse channels stay intact.
    converted={}
    def transfer(idx,limits=False):
        if idx not in converted:
            v=fetch(old,d,idx)
            a=old['accessors'][idx].copy()
            a.update(bufferView=view(v.tobytes()))
            if limits:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
            converted[idx]=len(g['accessors'])
            g['accessors'].append(a)
        return converted[idx]
    g['skins'][0]['inverseBindMatrices']=transfer(g['skins'][0]['inverseBindMatrices'])
    for clip in g['animations']:
        for s in clip['samplers']:
            s['input']=transfer(s['input'],True)
            s['output']=transfer(s['output'])
    g['images']=[dict(name='Harbor',bufferView=view(Path('tmp/atlas.jpg').read_bytes()),mimeType='image/jpeg')]
    g['textures']=[dict(source=0)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['materials'][0]['doubleSided']=False
    buf.extend(bytes(-len(buf)%4))
    g['buffers']=[dict(byteLength=len(buf))]
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    Path(dst).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(doc)+len(buf),len(doc),0x4E4F534A)+doc+struct.pack('<II',len(buf),0x004E4942)+buf)
    print('export',len(remap),len(indices)//3,len(buf))
def clipinfo(g,d):
    return {c['name']:(min(float(fetch(g,d,s['input']).min()) for s in c['samplers']),max(float(fetch(g,d,s['input']).max()) for s in c['samplers'])) for c in g['animations']}
def matrices(g,d,name,t):
    skin=g['skins'][0]
    nodes=[dict(n) for n in g['nodes']]
    clip=next(a for a in g['animations'] if a['name']==name)
    def quat(q):return Quaternion((q[3],q[0],q[1],q[2])).normalized()
    for ch in clip['channels']:
        s=clip['samplers'][ch['sampler']]
        times=fetch(g,d,s['input']).flatten();values=fetch(g,d,s['output'])
        i=max(0,np.searchsorted(times,t,side='right')-1);j=min(i+1,len(times)-1)
        target=ch['target'];path=target['path']
        f=0. if i==j or s.get('interpolation')=='STEP' else np.clip((t-times[i])/(times[j]-times[i]),0,1)
        a=values[i];b=values[j]
        if path=='rotation':
            q=quat(a).slerp(quat(b),float(f))
            nodes[target['node']][path]=[q.x,q.y,q.z,q.w]
        else:nodes[target['node']][path]=a+f*(b-a)
    tm={}
    def calc(k,par):
        n=nodes[k]
        mat=par@Matrix.LocRotScale(Vector(n.get('translation',[0,0,0])),quat(n.get('rotation',[0,0,0,1])),Vector(n.get('scale',[1,1,1])))
        tm[k]=mat
        for c in n.get('children',[]):calc(c,mat)
    for k in g['scenes'][0]['nodes']:calc(k,Matrix.Identity(4))
    conv=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
    return conv @ np.array([tm[k] for k in skin['joints']]) @ rig(g,d)[1] @ conv.T
class Motion:
    def __init__(self,hero):
        M=hero.data
        self.g,self.d=read(src)
        self.p=np.array([v.co[:] for v in M.vertices])
        self.v=np.column_stack((self.p,np.ones(len(self.p))))
        self.j,self.w=skinning(hero)
        M.calc_loop_triangles()
        self.tri=np.array([t.vertices[:] for t in M.loop_triangles])
        self.sets=[set(t) for t in self.tri]
        self.info=clipinfo(self.g,self.d)
    def pose(self,name,f):
        skin=matrices(self.g,self.d,name,f/24)
        return np.einsum('vk,vkij,vj->vi',self.w,skin[self.j,:3,:],self.v)
    def inspect(self,steps=1):
        import sculpt
        from mathutils.bvhtree import BVHTree
        for name,(a,b) in self.info.items():
            count=collections.Counter()
            worst=collections.Counter()
            records={}
            for f in np.arange(round(a*24),round(b*24)+.01,1./steps):
                p=self.pose(name,f)
                tree=BVHTree.FromPolygons(p.tolist(),self.tri.tolist(),all_triangles=True)
                bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not self.sets[i]&self.sets[j]]
                count[f]=len(bad)
                for i,j in bad:
                    key=tuple(sorted([sculpt.ID[i],sculpt.ID[j]]))
                    worst[key]+=1
                    records[key]=(f,tuple(np.round(self.p[self.tri[i]].mean(0)*1000).astype(int).tolist()),tuple(np.round(self.p[self.tri[j]].mean(0)*1000).astype(int).tolist()))
            print(name,count.most_common(3),worst)
            for k in records:print('   ',k,records[k])
def close_test(M):
    from mathutils.bvhtree import BVHTree
    import sculpt
    tris=[t.vertices[:] for t in M.loop_triangles]
    tree=BVHTree.FromPolygons([v.co for v in M.vertices],tris,all_triangles=True)
    close=[]
    for v in M.vertices:
        for pt,nrm,idx,dist in tree.find_nearest_range(v.co,.004):
            if v.index not in tris[idx] and v.normal.dot(nrm)>.5:
                close.append((v.index,sculpt.ID[idx],tuple(round(k*1000) for k in v.co),round(dist*1000,3)))
    print('close',len(close),close[:20])
