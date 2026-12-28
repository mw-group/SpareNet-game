import numpy as np,json,struct,os
def readglb(path):
 with open(path,'rb') as f:
  f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4);j=json.loads(f.read(n));f.read(8);blob=f.read()
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
  return np.frombuffer(blob,dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=v.get("byteOffset",0)+a.get("byteOffset",0),count=a['count']*{'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
 return j,blob,get
j,b,get=readglb('refs/sp-moves.glb')
nodes=j['nodes'];names=[n['name']for n in nodes]
def mat(t,q,s):
 x,y,z,w=np.moveaxis(q,-1,0)
 r=np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
 m=np.zeros((*np.shape(x),4,4))
 m[...,:3,:3]=np.moveaxis(r,(0,1),(-2,-1))*s[...,None,:];m[...,:3,3]=t;m[...,3,3]=1
 return m
axes=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
def poses(action=None):
 if action:
  a=next(a for a in j['animations'] if a['name']==action);ts=np.linspace(0,max(get(s['input']).max() for s in a['samplers']),int(round(max(get(s['input']).max() for s in a['samplers'])*30))+1)
 else:ts=[0]
 params={k:np.tile(np.array([n.get(k,d)for n in nodes],float),(len(ts),1,1))for k,d in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1]*3)]}
 if action:
  for c in a['channels']:
   s=a['samplers'][c['sampler']];t=c['target'];p=t['path'];y=get(s['output']);x=get(s['input']).ravel()
   params[p][:,t['node']]=np.array([np.interp(ts,x,i) for i in y.T]).T
 params['rotation']/=np.linalg.norm(params['rotation'],axis=-1,keepdims=True)
 r=mat(*params.values())
 def child(i,a):
  r[:,i]=a@r[:,i]
  for k in nodes[i].get('children',[]):child(k,r[:,i])
 for i in j['scenes'][0]['nodes']:child(i,axes)
 return r
rest=poses()[0];inv=np.linalg.inv(rest)
anims={a['name']:poses(a['name'])@inv for a in j['animations']}
if __name__=='__main__':
 for i,x in enumerate(nodes):
  print(i,names[i],np.round(rest[i,:3,3],3),[names[k] for k in x.get('children',[])])
 print('ib',np.max(abs(inv[j['skins'][0]['joints']]@axes-get(6).reshape(-1,4,4).transpose(0,2,1))))
 for k in ['jaw','lid.L','brow.L','mouth.L','tongue','ear1.L','ear2.L','tail3']:
  i=names.index(k);print(k,'POSITION RANGE relative to head, world REST space in mm / rotation angle')
  for a,m in anims.items():
   x=np.linalg.inv(m[:,9])@m[:,i];t=(x@rest[i]-rest[i])[:,:3,3]*1000;rot=np.arccos(np.clip((np.trace(x[:,:3,:3],axis1=1,axis2=2)-1)/2,-1,1))*57.3
   print(a,len(x),np.round(t.min(0)).astype(int),np.round(t.max(0)).astype(int),np.round(rot.max(),1))
