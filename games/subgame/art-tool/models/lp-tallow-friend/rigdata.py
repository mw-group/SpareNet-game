import numpy as np,json,struct
def read(fp):
 b=open(fp,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[n+28:]
def accessor(file,n):
 j,buf=file
 a=j['accessors'][n]; v=j['bufferViews'][a['bufferView']]
 return np.frombuffer(buf,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*dict(VEC3=3,VEC2=2,VEC4=4,MAT4=16,SCALAR=1)[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def xyz(p):
 return p[...,[0,2,1]]*np.array([1,-1,1])
if __name__=='__main__':
 f=read('refs/friend.glb');j,b=f
 for m in j['meshes']:
  at=m['primitives'][0]['attributes']
  p,w,jo,c=[accessor(f,at[i]) for i in ['POSITION','WEIGHTS_0','JOINTS_0','COLOR_0']]
  p=xyz(p)
  for i,ix in enumerate(j['skins'][0]['joints']):
   sel=jo[range(len(p)),w.argmax(1)]==i
   if sel.any():
    q=p[sel]
    print(m['name'],j['nodes'][ix]['name'],len(q),q.min(0).round(4),q.max(0).round(4))
    if j['nodes'][ix]['name']=='lamp':
     for z in np.arange(.47,.87,.02):
      sub=q[abs(q[:,2]-z)<.01]
      if len(sub):print(' ',z.round(3),sub.min(0).round(4),sub.max(0).round(4))
 for a in j['animations']:
  print(a['name'],a['samplers'][0],accessor(f,a['samplers'][0]['input']).flatten().round(3))
def motion(file,act):
 j,buf=file
 ns=j['nodes']
 an=next(a for a in j['animations'] if a['name']==act)
 times=max([accessor(file,s['input']).ravel() for s in an['samplers']],key=len)
 n=len(times)
 m=np.tile(np.eye(4),(n,len(ns),1,1))
 for ch in an['channels']:
    s=an['samplers'][ch['sampler']];t=ch['target']; i=t['node']
    d=accessor(file,s['output'])
    if len(d)!=n:d=np.array([np.interp(times,accessor(file,s['input']).ravel(),v) for v in d.T]).T
    if t['path']=='translation':m[:,i,:3,3]=d
    if t['path']=='rotation':
        x,y,z,w=d.T
        m[:,i,:3,:3]=np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
            [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]).transpose(2,0,1)
 for i in j['skins'][0]['joints']:
    for k in ns[i].get('children',[]):m[:,k]=m[:,i]@m[:,k]
 mb=m[:,j['skins'][0]['joints']]
 return times,xyz(mb[:,:,:3,3]),mb@accessor(file,j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
