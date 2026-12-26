"""Direct access to immutable glTF resources and sampled joint transforms."""
from motion import *
import json,struct
from collections import Counter,defaultdict
source='refs/sw-straightener.glb'
output='out/sw-moves-straightener.glb'
def rot(q):
 x,y,z,w=unit(np.array(q))
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Mesh:
 def __init__(self,src,m):
  self.name=m['name'];pr=m['primitives'][0];att=pr['attributes']
  p,n,j,w,u=[src.a(att[k]) for k in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0')]
  self.F=src.a(pr['indices']).astype(int).reshape(-1,3)
  self.U=u[self.F]*1024
  self.P=p@Rx(90).T
  self.pos=np.c_[self.P,np.ones(len(p))]
  self.weights=np.zeros((len(p),len(Bones)))
  self.names=np.array([list(src.ids)[idx] for idx in j[:,0]])
  ix=np.array([list(Bones).index(b) for b in src.ids])
  for i in range(4):self.weights[np.arange(len(p)),ix[j[:,i]]]+=w[:,i]
  _,self.weld=np.unique(self.P,axis=0,return_inverse=True);self.weld=self.weld.flatten()
  adj=defaultdict(set)
  for tri in self.weld[self.F]:
   for a in tri:adj[a].update(tri)
  seen=set();self.shells=[]
  for v in adj:
   if v in seen:continue
   group=[v];seen.add(v)
   for a in group:
    for b in adj[a]-seen:seen.add(b);group.append(b)
   self.shells.append(len(group))
 def pose(self,f):
  return np.einsum('ijk,ik->ij',(self.weights@f.skin().reshape(len(Bones),12)).reshape(-1,3,4),self.pos)
class GLB:
 def __init__(self,path=source):
  with open(path,'rb') as fp:
   fp.seek(12);self.g=json.loads(fp.read(struct.unpack('<II',fp.read(8))[0]));fp.read(8);self.buf=bytearray(fp.read())
  g=self.g;self.ns=g['nodes'];self.skin=g['skins'][0];self.ids={self.ns[i]['name']:i for i in self.skin['joints']}
  self.inv=self.a(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  self.atlas=self.b(g['images'][0]['bufferView'])
  self.meshes=[Mesh(self,m) for m in g['meshes']]
  self.anim={};self.frames={}
  for clip in g['animations']:
   ch={};name=clip['name']
   for c in clip['channels']:
    s=clip['samplers'][c['sampler']];assert s['interpolation']=='LINEAR'
    self.frames[name]=self.a(s['input']).ravel().astype(float)*30
    ch[self.ns[c['target']['node']]['name'],c['target']['path']]=self.a(s['output'])
   self.anim[name]=ch
 def b(self,i):
  bv=self.g['bufferViews'][i];j=bv.get('byteOffset',0)
  return self.buf[j:j+bv['byteLength']]
 def a(self,i):
  a=self.g['accessors'][i];tp={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
  return np.frombuffer(self.b(a['bufferView']),dtype=tp,offset=a.get('byteOffset',0),count=a['count']*n).reshape(-1,n)
 def pose(self,name,index):
  mats=[];cache={}
  ch=self.anim.get(name,{})
  for n,i in self.ids.items():
   def get(prop,default):
    if (n,prop) not in ch:return self.ns[i].get(prop,default)
    vals=ch[n,prop]
    if isinstance(index,tuple):
     j,t=index;u,v=vals[j],vals[j+1]
     if prop=='rotation':
      angle=np.arccos(np.clip(u@v,-1.,1.))
      if angle>.001:
       return (sin((1-t)*angle)*u+sin(t*angle)*v)/sin(angle)
     return lerp(u,v,t)
    return vals[index]
   a=np.eye(4)
   a[:3,:3]=rot(get('rotation',[0,0,0,1]))*get('scale',[1,1,1])
   a[:3,3]=get('translation',[0,0,0])
   parent=Bones[n][0]
   cache[n]=cache[parent]@a if parent else a
   mats.append(cache[n])
  f=Pose()
  for n,m in zip(self.ids,np.stack(mats)@self.inv):
   f.p[n]=Rx(90)@cache[n][:3,3]
   f.r[n]=Rx(90)@m[:3,:3]@Rx(-90)
  return f
 def save(self,path):
  g=self.g;buf=self.buf
  g['buffers'][0]['byteLength']=len(buf)
  a=json.dumps(g,separators=(',',':')).encode()
  a+=b' '*(-len(a)%4);buf+=b'\0'*(-len(buf)%4)
  with open(path,'wb') as fp:
   fp.write(struct.pack('<4sIII4s',b'glTF',2,len(a)+len(buf)+28,len(a),b'JSON')+a+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def fit_staff(src,name,t,f):
 """Seat the stone on the back. Project the moving shoulder and back
 onto the actual relieved profile. Only the strap clearance changes."""
 N=lengths[name]
 weight=min(ramp(t,1,7) if not name.endswith('parried') else 1,ramp(N-t,1,7))
 if not weight:return
 m=src.meshes[0]
 p=(m.pose(f)-f.p['staff'])@f.r['staff']
 ok=np.isin(m.names,['hips','spine','chest','neck','head','legR','legL','coatF','coatB','coatR','coatL','coatR2','coatL2','coatB2','coatF2'])
 # Inset profile cut into the original staff from tailor.extras.
 x,y,z=p[ok].T
 dist=np.interp(z,[0,.256,.56,1.13,1.38,1.6,1.76,2.1,2.9],[.273,.224,.16,.182,.185,.173,.196,.218,.218])-.278
 score=y-dist-np.maximum(0,abs(x)-.127)*2.4-np.maximum(0,-z)*1.6
 # Contact on the back takes precedence over folds of the skirt.
 delta=np.clip(score.max()+.010,-.27,.12)
 f.p['staff']=f.p['staff']+weight*delta*f.r['staff'][:,1]
