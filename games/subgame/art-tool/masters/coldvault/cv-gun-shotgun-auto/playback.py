import sys,os
from rig import *
view,V=read('out/vm-shotgun-auto.glb')
worldasset,W=read('out/w-shotgun-auto.glb')
def channels():
 return {a['name']:{(c['target']['node'],c['target']['path']):V(a['samplers'][c['sampler']]['output']) for c in a['channels']} for a in view['animations']}
clips=channels()
bind=np.array(C(0),float).reshape(49,4,4).transpose(0,2,1)
def skeleton(name,f):
 a=clips[name]
 w=world([mat(a[i,'translation'][f],a[i,'rotation'][f]) for i in range(49)])
 return np.array(D)@np.array(w)@bind
def arrays(doc,get):
 for mesh in doc['meshes']:
  k=mesh['primitives'][0]
  a={n:get(i) for n,i in k['attributes'].items()}
  yield a,get(k['indices']).ravel().astype('i')
def pose(a,s):
 if s is None:M=np.array(D)[None,:3,:]
 else:
  j=a['JOINTS_0']
  if np.all(j[:,0]==j[0,0]) and a['WEIGHTS_0'][:,0].min()==1:M=s[j[0,0],None,:3,:]
  else:M=(s[j,:,:][:,:,:3,:]*a['WEIGHTS_0'][:,:,None,None]).sum(1)
 transform=lambda v:np.einsum('ijk,ik->ij',M[:,:,:3],v)
 pos=transform(a['POSITION'])+M[:,:,3]
 n=transform(a['NORMAL'])
 return pos*1000,n/np.maximum(1e-9,np.linalg.norm(n,axis=1)[:,None])
def write_arms():
 paths=[]
 with open('refs/arms-police.glb','rb') as f:
  f.seek(12);offset=28+struct.unpack('I',f.read(4))[0]
  for i in B['images']:
   w=B['bufferViews'][i['bufferView']];path='tmp/'+i['name']+'.jpg'
   f.seek(offset+w.get('byteOffset',0));open(path,'wb').write(f.read(w['byteLength']));paths.append(path)
 return paths
def frames():
 return [('idle',33),('run',9),('fire',2),('aim-idle',0),('reload',21),('reload',51),('reload-empty',74),('look',24)]
