from forms import *
from mathutils import Quaternion as Q,Euler
import json,struct,copy,os
def readglb(path):
 b=open(path,'rb').read()
 l=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+l]),b[28+l:]
def unpack(glb,i):
 j,data=glb
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
 d={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]
 n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.frombuffer(data,d,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
ref=readglb('refs/arms-police.glb')
J=ref[0];nodes=J['nodes'][:49]
ids={q['name']:i for i,q in enumerate(nodes)}
inv=unpack(ref,J['skins'][0]['inverseBindMatrices'])
G=M(((-1,0,0),(0,0,1),(0,1,0)))
A=M(((1,0,0),(0,0,1),(0,-1,0)))
rest=[G.to_4x4()@M(m.T).inverted() for m in inv.reshape(-1,4,4)]
parents={j:i for i,n in enumerate(nodes) for j in n.get('children',[])}
times={'idle':2.5,'run':.6,'draw':.6,'pull':.6,'hold':1.,'throw':.5,'roll':.5,'away':.3}
class File:
 def __init__(self):
  self.bin=bytearray()
  self.j={'asset':{'generator':'Station / Blender 5.1','version':'2.0'},'nodes':[],'bufferViews':[],'accessors':[],'scene':0,'scenes':[{'nodes':[]}],'materials':[],'images':[],'textures':[],'meshes':[]}
 def data(self,b):
  n=len(self.j['bufferViews'])
  self.j['bufferViews'].append(dict(buffer=0,byteOffset=len(self.bin),byteLength=len(b)))
  self.bin+=b+b'\0'*(-len(b)%4)
  return n
 def acc(self,x,ct=5126,mn=False):
  a=np.array(x,dtype={5126:'<f',5123:'<H',5121:'B'}[ct])
  a=a.reshape(len(a),-1)
  n=len(self.j['accessors'])
  info=dict(bufferView=self.data(a.tobytes()),componentType=ct,count=len(a),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]])
  if mn:info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  self.j['accessors'].append(info)
  return n
 def save(self,n):
  self.j['buffers']=[dict(byteLength=len(self.bin))]
  js=json.dumps(self.j,separators=(',',':'),allow_nan=False).encode();js+=b' '*(-len(js)%4)
  with open('out/'+n+'.glb','wb') as file:
   file.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(self.bin),len(js),b'JSON'));file.write(js)
   file.write(struct.pack('<I4s',len(self.bin),b'BIN\0'));file.write(self.bin)
 def primitive(self,vd,tri,bones,vm,k,mat):
  rot=np.array(G if vm else A)
  p=(vd[:,:3]-(np.array([0,0,grip[k]]) if vm else 0))@rot.T*.001
  if vm:p+=np.array(G@rest[38].translation)
  tangent=np.column_stack((vd[:,6:9]@rot.T,-vd[:,9]))
  attr=dict(POSITION=self.acc(p,mn=True),NORMAL=self.acc(vd[:,3:6]@rot.T),TANGENT=self.acc(tangent),TEXCOORD_0=self.acc(vd[:,10:]*[1,-1]+[0,1]))
  if vm:
   attr['JOINTS_0']=self.acc([[ids[b],0,0,0] for b in bones],5121)
   attr['WEIGHTS_0']=self.acc(np.tile([1,0,0,0],(len(p),1)))
  return dict(attributes=attr,indices=self.acc(tri.ravel(),5123),material=mat)
 def model(self,k,vm,anim=True):
  n=('vm' if vm else 'w')+'-nade-'+names[k]
  j=self.j
  for i,tag in enumerate(['base','normal','orm']):
   j['images'].append(dict(name='Station '+tag,bufferView=self.data(open('tmp/'+tag+'.jpg','rb').read()),mimeType='image/jpeg'))
   j['textures'].append(dict(source=i))
  j['materials']=[dict(name='Depot enamel',pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicRoughnessTexture={'index':2}),normalTexture={'index':1},occlusionTexture={'index':2})]
  a=np.load('tmp/'+names[k]+'.npz')
  prim=[self.primitive(a['vd'],a['tri'],a['bones'],vm,k,0)]
  if vm and k==3 and os.path.exists('tmp/lit.npz'):
   a=np.load('tmp/lit.npz')
   m=copy.deepcopy(j['materials'][0]);m.update(name='Ember_shine',emissiveFactor=[1,.72,.34],emissiveTexture={'index':0})
   j['materials'].append(m)
   prim.append(self.primitive(a['vd'],a['tri'],a['bones'],vm,k,1))
  j['meshes']=[dict(name=n,primitives=prim)]
  obj=dict(name=n,mesh=0)
  if vm:
   obj['skin']=0
   j['nodes']=copy.deepcopy(nodes)
   j['skins']=[dict(joints=list(range(49)),inverseBindMatrices=self.acc(inv),skeleton=0)]
   j['scenes'][0]['nodes']=[0,49]
   if anim:self.animate(k)
  else:j['scenes'][0]['nodes']=[0]
  j['nodes'].append(obj)
  self.save(n)
 def animate(self,k):
  from motion import pose
  self.j['animations']=[]
  for name,d in times.items():
   ts=np.linspace(0,d,round(d*60)+1)
   anim=dict(name=name,channels=[],samplers=[])
   frames=[pose(k,name,t) for t in ts]
   tacc=self.acc(ts,mn=True)
   for i in range(49):
    local=[p[parents[i]].inverted()@p[i] if i else G.to_4x4()@p[0] for p in frames]
    a=np.array([q.translation for q in local])
    b=np.array([list(q.to_quaternion()) for q in local])[:,[1,2,3,0]]
    for l in range(1,len(b)):
     if b[l].dot(b[l-1])<0:b[l]*=-1
    channels=[('translation',a),('rotation',b)]
    if k==3 and i==46:channels.append(('scale',np.array([q.to_scale() for q in local])))
    for path,val in channels:
     anim['channels'].append(dict(sampler=len(anim['samplers']),target={'node':i,'path':path}))
     anim['samplers'].append(dict(input=tacc,output=self.acc(val),interpolation='LINEAR'))
   self.j['animations'].append(anim)
