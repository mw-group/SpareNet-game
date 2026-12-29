from rig import *
import copy
class Document:
 def __init__(self,vm):
    self.b=bytearray()
    self.j={'asset':{'version':'2.0','generator':'Canyon Station / Blender 5.1'},'scene':0,'scenes':[{'nodes':[0] if vm else []}],'nodes':copy.deepcopy(nodes) if vm else [],'meshes':[],'accessors':[],'bufferViews':[],
            'materials':[{'name':'Walnut and blued steel','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2}}],
            'images':[],'textures':[]}
    if vm:
        self.j['skins']=copy.deepcopy(arms.j['skins']);self.acc(arms.acc(0),'MAT4')
    for name in ['Bluing','Normal','ORM']:
        v=self.buffer(open('tmp/'+name+'.jpg','rb').read())
        self.j['textures'].append({'source':len(self.j['images'])})
        self.j['images'].append({'bufferView':v,'mimeType':'image/jpeg','name':name})
 def buffer(self,x):
    b=self.b;views=self.j['bufferViews']
    views.append({'buffer':0,'byteOffset':len(b),'byteLength':len(x)})
    b.extend(x);b.extend(bytes(-len(b)%4));return len(views)-1
 def acc(self,x,ty=None,bounds=False,dtype='f'):
    x=np.asarray(x,dtype=dtype).reshape(len(x),-1)
    a={'bufferView':self.buffer(x.tobytes()),'componentType':{'f':5126,'B':5121,'H':5123,'I':5125}[dtype],'type':ty or ('SCALAR' if x.shape[1]==1 else 'VEC'+str(x.shape[1])),'count':len(x)}
    if bounds:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
    ac=self.j['accessors'];ac.append(a);return len(ac)-1
 def part(self,t,name,joint=None):
    p=t[:,1:10].reshape(-1,3)@F
    n=t[:,10:19].reshape(-1,3)@F
    n=n/np.linalg.norm(n,axis=1)[:,None]
    if joint is not None:p+=home[38,:3,3]
    uv=t[:,19:25].reshape(-1,2)/4096;uv[:,1]=1-uv[:,1]
    x,idx=np.unique(np.c_[p@R0.T*.001,n@R0.T,uv].astype('f'),axis=0,return_inverse=True)
    ids=idx.reshape(-1,3)[:,[0,2,1]].ravel()
    at={'POSITION':self.acc(x[:,:3],bounds=True),'NORMAL':self.acc(x[:,3:6]),'TEXCOORD_0':self.acc(x[:,6:8])}
    node={'name':name,'mesh':len(self.j['meshes'])}
    if joint is not None:
        node['skin']=0;at['JOINTS_0']=self.acc(np.tile([joint,0,0,0],(len(x),1)),dtype='B')
        at['WEIGHTS_0']=self.acc(np.tile([1,0,0,0],(len(x),1)))
    pr={'attributes':at,'indices':self.acc(ids,dtype='H'),'material':0}
    self.j['meshes'].append({'name':name,'primitives':[pr]})
    self.j['scenes'][0]['nodes'].append(len(self.j['nodes']))
    self.j['nodes'].append(node)
 def animate(self,clip,count):
    A={'name':clip,'samplers':[],'channels':[]}
    T=self.acc(np.arange(count+1)/30,bounds=True)
    frames=[]
    for t in range(count+1):
        m=skinpose(clip,t);L=np.linalg.inv(m[[parents.get(i,0) for i in range(49)]])@m
        L[0]=mat(R0);frames.append(L)
    frames=np.array(frames)
    for i in range(49):
        q=np.array([quaternion(r) for r in frames[:,i]])
        for k in range(1,len(q)):
            if np.dot(q[k],q[k-1])<0:q[k]*=-1
        for path,s in [('translation',frames[:,i,:3,3]*.001),('rotation',q)]:
            A['channels'].append({'sampler':len(A['samplers']),'target':{'node':i,'path':path}})
            A['samplers'].append({'input':T,'output':self.acc(s),'interpolation':'LINEAR'})
    self.j.setdefault('animations',[]).append(A)
 def save(self,path):
    self.j['buffers']=[{'byteLength':len(self.b)}]
    s=json.dumps(self.j,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(s)+len(self.b)+28,len(s),b'JSON'));f.write(s)
        f.write(struct.pack('<I4s',len(self.b),b'BIN\0'));f.write(self.b)
if __name__=='__main__':
    for vm in (False,True):
        d=Document(vm)
        t=np.fromfile('tmp/'+('low' if vm else 'world')+'.bin','f').reshape(-1,29)
        if vm:
            for i,(name,joint,_) in enumerate(json.load(open('tmp/names.json'))):
                d.part(t[t[:,0]==i],'gun-'+name,[a['name'] for a in nodes].index(joint))
            for clip,count in clips.items():d.animate(clip,count)
        else:d.part(t,'w-pistol-old')
        d.save('out/'+('vm' if vm else 'w')+'-pistol-old.glb')
