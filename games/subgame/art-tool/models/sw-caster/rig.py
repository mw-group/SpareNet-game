import numpy as np,json,struct
from pathlib import Path
from math import *
GL=np.array([[-1,0,0],[0,0,1],[0,1,0]]) # modelling frame in mm, right/front/up
BL=np.diag([-1,-1,1])
def vec(*a):return np.array(a,float)
class File:
 def __init__(self,name):
  data=Path(name).read_bytes()
  n=struct.unpack_from('<I',data,12)[0]
  g=self.g=json.loads(data[20:20+n]);self.buf=data[28+n:];self.nodes=g['nodes']
  if g.get('skins'):
   self.skin=g['skins'][0];self.joints=[self.nodes[i]['name'] for i in self.skin['joints']]
   self.ibm=self.fetch(self.skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
 def block(self,i):
  b=self.g['bufferViews'][i];start=b.get('byteOffset',0)
  return self.buf[start:start+b['byteLength']]
 def fetch(self,i):
  a=self.g['accessors'][i];w=dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']]
  return np.frombuffer(self.block(a['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=w*a['count'],offset=a.get('byteOffset',0)).reshape(-1,w)
 def geo(self,i):
  m=self.g['meshes'][i]['primitives'][0]
  d={k:self.fetch(v) for k,v in m['attributes'].items()}
  d['f']=self.fetch(m['indices']).reshape(-1,3).astype(int)
  d['p']=d['POSITION']@GL*1000
  d['uv']=d['TEXCOORD_0']*1024.
  if 'JOINTS_0' in d:d['w']=[{self.joints[j]:float(w) for j,w in zip(js,ws) if w>0} for js,ws in zip(d['JOINTS_0'],d['WEIGHTS_0'])]
  return d
hero=File('refs/sw-hero.glb')
old=[hero.geo(i) for i in range(4)]
bones=hero.joints
def quat(q):
 q=np.asarray(q,float).reshape(-1,4);x,y,z,w=(q/np.linalg.norm(q,axis=-1)[:,None]).T
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]).transpose(2,0,1)
def animation(file,n=8):
 parents={j:i for i,o in enumerate(file.nodes) for j in o.get('children',[])}
 names=[];data=[];times=[]
 loc=np.tile(np.eye(4),(len(file.nodes),n,1,1))
 for l,o in zip(loc,file.nodes):
  l[:,:3,:3]=quat(o.get('rotation',[0,0,0,1]))*np.array(o.get('scale',[1,1,1]))
  l[:,:3,3]=o.get('translation',[0,0,0])
 for a in file.g['animations']:
  dur=max(file.fetch(s['input'])[-1,0] for s in a['samplers'])
  t=np.linspace(0,dur,n,dtype=np.float64)
  local=loc.copy()
  for c in a['channels']:
   s=a['samplers'][c['sampler']];target=c['target'];key=target['path'];l=local[target['node']]
   ts=file.fetch(s['input']).ravel();val=file.fetch(s['output']).astype(float)
   assert s.get('interpolation','LINEAR')=='LINEAR'
   if key=='translation':l[:,:3,3]=np.stack([np.interp(t,ts,col) for col in val.T],1)
   elif key=='rotation':
    if len(ts)==1:l[:,:3,:3]=quat(val);continue
    i=np.clip(ts.searchsorted(t)-1,0,len(ts)-2)
    a1=val[i];b=val[i+1];r=np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)[:,None]
    dot=(a1*b).sum(1,keepdims=True);b=np.where(dot<0,-b,b)
    angle=np.arccos(np.minimum(abs(dot),.99999999))
    l[:,:3,:3]=quat((a1*np.sin((1-r)*angle)+b*np.sin(r*angle))/np.sin(angle))
   else:
    assert key=="scale";l[:,:3,:3]*=np.stack([np.interp(t,ts,col) for col in val.T],1)[:,None,:]
  def rec(i):return rec(parents[i])@local[i] if i in parents else local[i]
  data.append(np.stack([rec(i) for i in file.skin['joints']],1)@file.ibm)
  names.extend([a['name']]*n);times.extend(t)
 D=np.concatenate(data)
 D[:,:,:3,:3]=GL@D[:,:,:3,:3]@GL
 D[:,:,:3,3]=D[:,:,:3,3]@GL*1000
 return np.array(names),np.array(times),D
def motions():
 path=Path('tmp/mov.npz')
 if not path.exists() or path.stat().st_mtime<Path('refs/hero.glb').stat().st_mtime:
  names,t,D=animation(File('refs/hero.glb'))
  np.savez(path,n=names,t=t,D=D)
 o=np.load(path);return o['n'],o['t'],o['D']
def bottle():
 m=File('refs/flask.glb').geo(0)
 a=radians(176);M=np.linalg.inv(hero.ibm)[-1]
 p=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
 m['p']=((m['POSITION']@p.T+[.125,.0789,.0526])@M[:3,:3].T+M[:3,3])@GL*1000
 m['w']=[{'skirtB':1}]*len(m['p'])
 return m
if __name__=='__main__':
 n,t,D=motions();print(len(n),len(set(n)),bottle()['p'].min(0),bottle()['p'].max(0))
 R=np.linalg.inv(D[:,bones.index('hips')])[:,None]@D
 ks=['legR','legL','shinR','shinL','skirtF','skirtB','cape1','cape2']
 r=R[:,[bones.index(b) for b in ks]]
 angles=np.rint(np.degrees(np.arctan2(-r[:,:,1,2],r[:,:,2,2]))).astype(int)
 print(ks,angles.min(0),angles.max(0))
 for key in ['roll','run','sit-down','climb','maul-heavy','drink','heavy','pole-walk','die','guard','ready','down','great-heavy']:
  print(key,angles[n==key][1::2].tolist())
