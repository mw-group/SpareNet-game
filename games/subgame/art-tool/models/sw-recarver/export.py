"""Assemble a single glTF skin and bake the controller into local joint keys."""
from paint import *
from collections import defaultdict
import json,struct
swap=np.array([[-1,0,0],[0,0,1],[0,1,0.]])
rest_offset=v(0,0,.02)
def mat(q):
    x,y,z,w=q
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
def quaternion(R):
    # largest of the four diagonal terms, robust for 180-degree rotations
    a,b,c=R.diagonal()
    i=np.argmax([a,b,c,a+b+c])
    m=np.array([[1+a-b-c,R[0,1]+R[1,0],R[0,2]+R[2,0],R[2,1]-R[1,2]],
                [0,1-a+b-c,R[1,2]+R[2,1],R[0,2]-R[2,0]],
                [0,0,1-a-b+c,R[1,0]-R[0,1]],[0,0,0,1+a+b+c]])
    return unit(m[i]+np.triu(m,1)[:,i])
def orient(m):
    # UV charts and topology have independent winding. Orient neighbours by
    # half-edge, then select the outward side by enclosed signed volume.
    edges=defaultdict(list);graph=defaultdict(list)
    for i,row in enumerate(m.F):
        for j,k in zip(row,row[1:]+row[:1]):
            edges[tuple(sorted((j,k)))].append((i,1 if k>j else -1))
    for l in edges.values():
        if len(l)==2:
            (i,a),(j,b)=l
            graph[i].append((j,-a*b));graph[j].append((i,-a*b))
        else:assert len(l)==1
    flags={};m.shells=0;pts=np.array(m.V)
    for j in range(len(m.F)):
        if j in flags:continue
        island=[j];flags[j]=1;m.shells+=1
        for i in island:
            for k,d in graph[i]:
                if k not in flags:flags[k]=flags[i]*d;island.append(k)
                else:assert flags[k]==flags[i]*d
        vol=0
        for i in island:
            p=pts[m.F[i]]
            vol+=np.dot(np.cross(p[1:-1],p[2:]).sum(0),p[0])*flags[i]
        if vol<0:
            for i in island:flags[i]*=-1
    for i,s in flags.items():
        if s<0:m.F[i].reverse();m.UV[i].reverse()
def triangulate(m):
    orient(m)
    keys={};ff=[];tri=[];tags=[]
    for row,us,t in zip(m.F,m.UV,m.labels):
        loop=[]
        for index,p in zip(row,us):
            key=(index,*[round(a,8) for a in uv(t,p)])
            loop.append(keys.setdefault(key,len(keys)))
        n=len(row)
        js=list(range(n))
        if n==4:
            a,b,c,d=(m.V[i] for i in row)
            delta=norm(b-d)-norm(a-c)
            # Equidistant diagonals in the approved body. Resolve ties
            # explicitly so the topology is independent of BLAS rounding.
            if m.name=='body' and abs(delta)<1e-13:
                turn=row[0] in (483,523,849,859,874,879,899,1061)
            else:turn=delta<0
            if turn:js=[1,2,3,0]
        for j in range(2,n):
            seq=[js[0],js[j-1],js[j]]
            ff.append([loop[q] for q in seq]);tri.append([row[q] for q in seq]);tags.append(t)
    m.ix=np.array([k[0] for k in keys])
    m.uv=np.array([[k[1],1-k[2]] for k in keys])
    m.tri=np.array(tri);m.ff=np.array(ff);m.tags=np.array(tags)
    p=np.array(m.V)[m.tri]
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    normal=np.zeros_like(m.V)
    for ids in m.tri.T:np.add.at(normal,ids,n)
    normal/=np.maximum(1e-10,np.linalg.norm(normal,axis=1,keepdims=True))
    m.normals=normal
    uvp=m.uv[m.ff]
    areas=abs(np.linalg.det(uvp[:,1:]-uvp[:,:1]))*.5
    assert areas.min()>1e-11 and np.linalg.norm(n,axis=1).min()>1e-9
    return areas.sum()
def init(ms):
    area=sum(triangulate(m) for m in ms)
    print('charts',area,'shells',[(m.name,m.shells) for m in ms])
def bind():
    B={}
    for n,(par,a,b) in bones.items():
        if par is None:B[n]=swap.T
        else:
            axis=unit(b-a)
            ref=Y if abs(axis[1])<.96 else Z
            B[n]=axes(unit(np.cross(axis,ref)),axis)
    return B
def keys():
    for name,fun in [('idle',idle),('idle2',idle2),('walk2',walk2)]:
        N=lengths[name]
        ts=np.arange(0,N+.001,.5 if name=='walk2' else 1.)
        ts=np.unique(np.r_[ts,.1,N-.1])
        poses=[fun(t) for t in ts]
        poses[-1]=poses[0]
        yield name,ts,poses
def samples(B,ts,poses):
    for n,(p,a,b) in bones.items():
        rots=[]
        for f in poses:
            R=B[p].T@f.rot[p].T@f.rot[n]@B[n] if p else I
            q=quaternion(R)
            if rots and np.dot(rots[-1],q)<0:q=-q
            rots.append(q)
        rots=np.stack(rots)
        delta=(rots[1]-rots[-2]*np.sign(rots[-1]@rots[0]))*.5
        delta-=rots[0]*(delta@rots[0])
        rots[1]=unit(rots[0]+delta);rots[-2]=unit(rots[-1]-delta*np.sign(rots[-1]@rots[0]))
        yield n,'rotation',rots
        if n=='hips':
            L=np.array([swap@f.pos[n] for f in poses])
            d=(L[1]-L[-2])/2
            L[1]=L[0]+d;L[-2]=L[0]-d
            yield n,'translation',L
def write(ms,path='out/sw-recarver.glb'):
    B=bind()
    buf=bytearray()
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Recarver'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='sw-recarver',children=[1])],skins=[],meshes=[],animations=[],accessors=[],bufferViews=[],buffers=[],materials=[dict(name='Scree',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
    def blob(data):
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data);return len(g['bufferViews'])-1
    def acc(arr,fmt,code=5126,extent=False):
        a=np.ascontiguousarray(arr,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[code])
        d=dict(bufferView=blob(a.tobytes()),componentType=code,count=len(a),type=fmt)
        if extent:d.update(min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist())
        g['accessors'].append(d)
        return len(g['accessors'])-1
    g['images']=[dict(name='Scree',mimeType='image/jpeg',bufferView=blob(open('tmp/scree.jpg','rb').read()))]
    ids={n:i+1 for i,n in enumerate(names)}
    ib=[]
    for n,(parent,a,b) in bones.items():
        w=a+(rest_offset if parent else O)
        node=dict(name=n)
        if parent:
            g['nodes'][ids[parent]].setdefault('children',[]).append(ids[n])
            node['translation']=(B[parent].T@(w-bones[parent][1]-(rest_offset if parent!='root' else O))).tolist()
        inv=np.eye(4);inv[:3,:3]=B[n].T@swap.T;inv[:3,3]=-B[n].T@w
        ib.append(inv.T)
        g['nodes'].append(node)
    g['skins'].append(dict(name='sw-recarver',joints=list(ids.values()),skeleton=1,inverseBindMatrices=acc(ib,'MAT4')))
    for m in ms:
        joints=np.zeros((len(m.V),4),dtype=int);weights=np.zeros_like(joints,float)
        for i,wt in enumerate(m.W):
            assert abs(sum(wt.values())-1)<1e-6 and len(wt)<=4
            for j,(name,w) in enumerate(sorted(wt.items(),key=lambda item:-item[1])):
                joints[i,j]=names.index(name);weights[i,j]=w
        attrs=dict(POSITION=acc((np.array(m.V)[m.ix]+rest_offset)@swap.T,'VEC3',extent=True),NORMAL=acc(m.normals[m.ix]@swap.T,'VEC3'),TEXCOORD_0=acc(m.uv,'VEC2'),JOINTS_0=acc(joints[m.ix],'VEC4',5121),WEIGHTS_0=acc(weights[m.ix],'VEC4'))
        g['nodes'][0]['children'].append(len(g['nodes']))
        g['nodes'].append(dict(name=m.name,skin=0,mesh=len(g['meshes'])))
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,indices=acc(m.ff.ravel(),'SCALAR',5123),material=0)]))
    for name,t,poses in keys():
        an=dict(name=name,samplers=[],channels=[])
        g['animations'].append(an)
        src=acc(t/30,'SCALAR',extent=True)
        for n,prop,data in samples(B,t,poses):
            if name=='idle':g['nodes'][ids[n]][prop]=data[0].tolist()
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=ids[n],path=prop)))
            an['samplers'].append(dict(input=src,output=acc(data,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
    g['buffers']=[dict(byteLength=len(buf))]
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4);buf.extend(b'\0'*(-len(buf)%4))
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(buf),len(doc),b'JSON')+doc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
