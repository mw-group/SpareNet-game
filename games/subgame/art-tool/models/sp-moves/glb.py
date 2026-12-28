import numpy as np, struct, json, os

SPEEDS={'walk':1.4,'run':3.4,'carry-run':3.4}

class File:
 def __init__(self,path):
    f=open(path,'rb')
    def chunk():
        length,tag=struct.unpack('<I4s',f.read(8))
        return f.read(length)
    f.read(12)
    self.doc=json.loads(chunk())
    self.data=chunk()
    self.names=[n['name'] for n in self.doc['nodes']]
    self.skin=self.doc['skins'][0]
    self.bones=[self.names[i] for i in self.skin['joints']]
    self.parents={self.names[i]:n['name'] for n in self.doc['nodes'] for i in n.get('children',[])}
    self.parents['root']=None
    self.inv=self.get(6).reshape(-1,4,4).transpose(0,2,1).astype('d')
    self.rest=np.linalg.inv(self.inv)
    for k,i in [('pos',0),('uv',2),('idx',3),('w',4)]:setattr(self,k,np.concatenate([self.get(i),self.get(i+7)]))
    self.faces=np.r_[self.get(5),self.get(12)+len(self.get(0))].reshape(-1,3)
    self.tex=self.view(6)
 def view(self,i):
    v=self.doc['bufferViews'][i];p=v.get('byteOffset',0)
    return self.data[p:p+v['byteLength']]
 def get(self,i):
    a=self.doc['accessors'][i]
    return np.frombuffer(self.view(a['bufferView']),{5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 def weights(self,name):
    return (self.w*(self.idx==self.bones.index(name))).sum(1)
def append_actions(a,clips,path):
    # Preserve all non-animation buffer views, including the original JPEG.
    import copy
    doc=copy.deepcopy(a.doc); doc['animations']=[]
    doc['accessors']=doc['accessors'][:13]
    doc['bufferViews']=doc['bufferViews'][:14]
    data=bytearray(a.data[:a.doc['bufferViews'][14]['byteOffset']])
    def array(v):
        v=np.asarray(v,dtype='<f4').reshape(len(v),-1)
        assert np.isfinite(v).all()
        d={'bufferView':len(doc['bufferViews']),'componentType':5126,'count':len(v),'type':{1:'SCALAR',3:'VEC3',4:'VEC4'}[v.shape[1]]}
        if v.shape[1]==1:d.update(min=[float(v.min())],max=[float(v.max())])
        doc['accessors'].append(d)
        doc['bufferViews'].append(dict(buffer=0,byteLength=v.nbytes,byteOffset=len(data)))
        data.extend(v.tobytes())
        return len(doc['accessors'])-1
    for name,(vals,loop) in clips.items():
        time=array(np.arange(len(vals))/30)
        clip=dict(name=name,channels=[],samplers=[],extras=dict(loop=loop))
        if name in SPEEDS:clip['extras']['speed']=SPEEDS[name]
        if name in ('throw','throw-big'):clip['extras']['release']=.3 if name=='throw' else .8
        for k,b in enumerate(a.bones):
            if b=='root':continue
            i=a.names.index(b)
            for p,v,default in [('translation',vals[:,k,:3],[0]*3),('rotation',vals[:,k,3:7],[0,0,0,1]),('scale',vals[:,k,7:],[1]*3)]:
                orig=np.array(doc['nodes'][i].get(p,default))
                if p=='rotation':
                    v/=np.linalg.norm(v,axis=1,keepdims=True)
                    if orig@v[0]<0:v*=-1
                    for j in range(1,len(v)):
                        if v[j-1]@v[j]<0:v[j]*=-1
                if loop:
                    v[-1]=v[0] # glTF LINEAR uses shortest-path SLERP
                if np.abs(v-orig).max()<1.e-6:continue
                clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':i,'path':p}})
                clip['samplers'].append(dict(input=time,output=array(v),interpolation='LINEAR'))
        doc['animations'].append(clip)
    doc['buffers'][0]['byteLength']=len(data)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,len(js)+len(data)+28,len(js),0x4E4F534A))
        f.write(js);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)

def matrices(trs):
    t,q,s=trs[...,:3],trs[...,3:7],trs[...,7:]
    x,y,z,w=np.moveaxis(q,-1,0)
    m=np.zeros(q.shape+(4,))
    for i,r in enumerate([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]):
        m[...,i,:3]=np.stack(r,-1)*s
    m[...,:3,3]=t;m[...,3,3]=1
    return m

def sample(a,clip):
    n=len(a.get(clip['samplers'][0]['input']))
    trs=np.zeros((n,len(a.bones),10))
    for k,b in enumerate(a.bones):
        d=a.doc['nodes'][a.names.index(b)]
        trs[:,k]=d.get('translation',[0]*3)+d.get('rotation',[0,0,0,1])+d.get('scale',[1]*3)
    for ch in clip['channels']:
        target=ch['target'];b=a.names[target['node']]
        s=clip['samplers'][ch['sampler']]
        assert np.allclose(a.get(s['input'])[:,0],np.arange(n)/30,atol=1.3e-7,rtol=0)
        trs[:,a.bones.index(b),dict(translation=slice(3),rotation=slice(3,7),scale=slice(7,10))[target['path']]]=a.get(s['output'])
    assert trs[...,7:].min()>=.8 and trs[...,7:].max()<=1.25
    m=matrices(trs)
    for k,b in enumerate(a.bones[1:],1):
        m[:,k]=m[:,a.bones.index(a.parents[b])]@m[:,k]
    return m,trs

def deform(a,m):
    skin=(m@a.inv)[:,:,:3]
    mtx=np.einsum('nvkij,vk->nvij',skin[:,a.idx],a.w,optimize=True)
    return np.einsum('nvij,vj->nvi',mtx,np.c_[a.pos,np.ones(len(a.pos))])

def interpolate(a,keys,steps):
    """Decode glTF translations and shortest-path quaternion interpolation."""
    before,after=keys[:-1],keys[1:]
    left,right=before[:,:,3:7].copy(),after[:,:,3:7].copy()
    left/=np.linalg.norm(left,axis=-1,keepdims=True)
    right/=np.linalg.norm(right,axis=-1,keepdims=True)
    cosine=(left*right).sum(-1,keepdims=True)
    right=np.where(cosine<0,-right,right)
    angle=np.arccos(np.minimum(.9999999999,abs(cosine)))
    div=np.sin(angle)
    for t in steps:
        vals=(1-t)*before+t*after
        vals[:,:,3:7]=(np.sin((1-t)*angle)*left+np.sin(t*angle)*right)/div
        m=matrices(vals)
        for k,b in enumerate(a.bones[1:],1):m[:,k]=m[:,a.bones.index(a.parents[b])]@m[:,k]
        yield m

def curve_heights(a,keys,steps):
    """Floor tests at fractional samples using glTF shortest-path SLERP."""
    weights=np.zeros((len(a.pos),len(a.bones)),dtype='f')
    for k,b in enumerate(a.bones):weights[:,k]=a.weights(b)
    wp=(weights[:,:,None]*np.c_[a.pos,np.ones(len(a.pos))][:,None,:]).reshape(len(a.pos),-1)
    height=[]
    for m in interpolate(a,keys,steps):
        row=(m@a.inv)[:,:,1,:].reshape(len(m),-1)
        height.append((row@wp.T).min(1))
    return np.array(height)

def contact_allowance(a,keys,loop):
    # A local rotation takes a curved path even when its translation
    # keys are linear. Leave just enough clearance for the arc of the sole.
    steps=np.arange(1,12)/12
    h=curve_heights(a,keys,steps)
    need=np.maximum(0,-h.min(0))*1.018+.000002
    if not loop:
        # Preserve the authored endpoints shared by fall and recovery.
        need[0]=max(0,(-h[:,0]/steps).max())*1.025+.000002
        need[-1]=max(0,(-h[:,-1]/(1-steps)).max())*1.025+.000002
    up=np.maximum(np.r_[0,need],np.r_[need,0])
    if loop:up[0]=up[-1]=max(up[0],up[-1])
    else:up[0]=up[-1]=.000002
    return up
