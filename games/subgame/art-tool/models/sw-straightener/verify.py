"""Read and reskin the exported GLB independently of Blender."""
from control import *
from collections import Counter,defaultdict
import json,struct,io
from PIL import Image
def quat(q):
 x,y,z,w=unit(np.array(q))
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class File:
 def __init__(self,path='out/sw-straightener.glb'):
  with open(path,'rb') as f:
   f.seek(12);g=json.loads(f.read(struct.unpack('<II',f.read(8))[0]));f.read(8);self.buf=f.read()
  self.g=g;self.ns=g['nodes'];self.skin=g['skins'][0];self.ids={self.ns[i]['name']:i for i in self.skin['joints']}
  self.parent={j:i for i,n in enumerate(self.ns) for j in n.get('children',[])}
  self.inv=self.a(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  self.tex=Image.open(io.BytesIO(self.b(g['images'][0]['bufferView'])))
  self.anim={}
  for clip in g['animations']:
   channels={}
   for c in clip['channels']:
    s=clip['samplers'][c['sampler']];assert s['interpolation']=='LINEAR'
    t=self.a(s['input']).ravel();k=self.a(s['output'])
    assert np.allclose(t*30,np.arange(len(t)),atol=1.e-4)
    assert np.allclose(k[0],k[-1],atol=.00001)
    channels[c['target']['node'],c['target']['path']]=k
   self.anim[clip['name']]=channels
 def b(self,i):
  bv=self.g['bufferViews'][i];j=bv.get('byteOffset',0)
  return self.buf[j:j+bv['byteLength']]
 def a(self,i):
  a=self.g['accessors'][i];tp={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
  return np.frombuffer(self.b(a['bufferView']),dtype=tp,offset=a.get('byteOffset',0),count=a['count']*n).reshape(-1,n)
 def matrices(self,clip=None,time=0):
  cache={};channels=self.anim.get(clip,{})
  def joint(i):
   if i in cache:return cache[i]
   n=self.ns[i]
   def key(p,val):
    if (i,p) not in channels:return np.array(n.get(p,val),float)
    v=channels[i,p];t=int(time)
    a=v[t];b=v[min(t+1,len(v)-1)]
    return lerp(a,b,time-t)
   A=np.eye(4);A[:3,:3]=quat(key('rotation',[0,0,0,1]))*key('scale',[1,1,1]);A[:3,3]=key('translation',[0,0,0])
   if i in self.parent:A=joint(self.parent[i])@A
   cache[i]=A
   return A
  tr=np.stack([joint(i) for i in self.skin['joints']])@self.inv
  self.joints={self.ns[i]['name']:Rx(90)@cache[i][:3,3] for i in self.skin['joints']}
  out=tr.copy();out[:,:3,:3]=Rx(90)@tr[:,:3,:3]@Rx(-90);out[:,:3,3]=tr[:,:3,3]@Rx(90).T
  return {self.ns[i]['name']:m for i,m in zip(self.skin['joints'],out)}
 def meshes(self):
  for m in self.g['meshes']:
   pr=m['primitives'][0];att=pr['attributes']
   assert set(att)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
   p,n,j,w,u=[self.a(att[k]) for k in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0')]
   f=self.a(pr['indices']).reshape(-1,3)
   assert np.max(abs(np.sum(w,axis=1)-1))<1e-4
   pts=p@Rx(90).T
   uv=u[f]*1024;d=uv[:,1]-uv[:,0];e=uv[:,2]-uv[:,0]
   area=abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])*.5
   _,idx=np.unique(p,axis=0,return_inverse=True)
   idx=idx.ravel()
   adj=defaultdict(set);edges=Counter()
   for face in idx[f]:
    for i,k in zip(face,np.roll(face,1)):
     adj[i].add(k);adj[k].add(i);edges[tuple(sorted((i,k)))]+=1
   shells=[];seen=set()
   for i in adj:
    if i in seen:continue
    shell=[i];seen.add(i)
    for l in shell:
     for v in adj[l]:
      if v not in seen:seen.add(v);shell.append(v)
    shells.append(len(shell))
   print(m['name'],len(f),'tris, welded shells',shells,'bad edges',sum(v!=2 for v in edges.values()),'min UV area',area.min(),'coverage',area.sum()/1024**2,'dimensions',np.ptp(pts,axis=0))
   yield pts,j,w,f,uv
 def validate(self):
  print(self.tex.format,self.tex.size,len(self.ids),'joints')
  print('ruler parent',self.ns[self.parent[self.ids['ruler']]]['name'])
  print('rest max errors',max(np.max(abs(v-np.eye(4))) for v in self.matrices().values()))
  list(self.meshes())
  for name,ch in self.anim.items():
   print(name,'missing',set(self.ids)-{self.ns[i]['name'] for i,p in ch if 'mesh' not in self.ns[i]})
   N=clips[name];errors=Counter();dif=defaultdict(list)
   for t in range(N+1):
    tr=self.matrices(name,t);src=frame(name,t)
    for n in Bones:
     a=tr[n][:3,:3];b=self.joints[n]
     errors[n]=max(errors[n],float(np.max(abs(a-src.r[n]))),float(np.max(abs(b-src.p[n]))))
   print('control errors',errors.most_common(4))
   if name.startswith('walk'):
    speed=1.7 if name=='walk' else 2
    for k,start,length in [('footR',-10,N*.535),('footL',N/2-10,N*.535),('ruler',-8,N*.245)]:
     pts=[]
     for t in np.arange(start,start+length+.0001,.25):
      mat=self.matrices(name,t%N)[k];p=B(k)
      pts.append((mat[:3,:3]@p+mat[:3,3])-Y*speed*t/30)
     print(k,'travel error mm',np.round(np.ptp(pts,axis=0)*1000,3))
if __name__=='__main__':File().validate()

def contacts(file):
 # Check the actual vertices along the soles and across the blade's end,
 # including fractional times and the seam where the loop wraps.
 meshes=list(file.meshes())
 names=[file.ns[i]['name'] for i in file.skin['joints']]
 for name,speed in [('walk',1.7),('walk2',2.)]:
  N=clips[name]
  for joint,start,duration in [('footR',-10,N*.535),('footL',N/2-10,N*.535),('ruler',-8,N*.245)]:
   p,j,w,_,_=meshes[1 if joint=='ruler' else 0]
   sel=(p[:,2]<.012)&(j[:,0]==names.index(joint))
   p,j,w=p[sel],j[sel],w[sel]
   positions=[]
   for t in np.r_[np.arange(start,start+duration,.2),start+duration]:
    tr=file.matrices(name,t%N)
    matrices=np.asarray([tr[n] for n in names])
    pts=np.einsum('nij,nj->ni',(matrices[j]*w[:,:,None,None]).sum(1),np.column_stack([p,np.ones(len(p))]))
    pts[:,1]-=t*speed/30
    positions.append(pts[:,:3])
   drift=np.linalg.norm(np.ptp(positions,axis=0),axis=1).max()*1000
   print(name,joint,'max drift bound',round(float(drift),3),'mm on',len(p),'sole/end vertices')
   assert drift<20
 for name,channels in file.anim.items():
  j=file.ids['root']
  assert all(np.allclose(k,k[0]) for (i,path),k in channels.items() if i==j)
  slopes=[]
  for (i,path),k in channels.items():
   if path=='translation':
    e=k[-2]-k[-1]+k[1]-k[0]
   else:
    e=quat(k[0]).T@quat(k[1])-quat(k[-2]).T@quat(k[-1])
   slopes.append(np.linalg.norm(e))
  print(name,'seam tangent residual',max(slopes))
  assert max(slopes)<1e-4
if __name__=='__main__':contacts(File())
