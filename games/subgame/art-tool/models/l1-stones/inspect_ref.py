import json,glob,numpy as np
def read(f):
 b=open(f,'rb').read();n=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+n])
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']];d={'VEC3':3,'SCALAR':1,'VEC2':2}[a['type']]
  return np.ndarray((a['count'],d),dtype=t,buffer=b,offset=n+28+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',d*np.dtype(t).itemsize),np.dtype(t).itemsize))
 p=j['meshes'][0]['primitives'][0];v=get(p['attributes']['POSITION'])[:,[0,2,1]];v[:,1]*=-1
 return v,get(p['indices']).reshape(-1,3),get(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None,j,b[n+28:]
def shells(v,faces):
 a=np.unique(v.round(5),axis=0,return_inverse=True)[1].ravel();g=np.arange(a.max()+1)
 for t in a[faces]:
  for i in t[1:]:
   if g[i]!=g[t[0]]:g[g==g[i]]=g[t[0]]
 return [v[g[a]==i] for i in np.unique(g)]
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*glb')):
  v,faces,*_=read(f);s=shells(v,faces);print(f,len(s))
  for p in sorted(s,key=lambda p:p[:,2].max())[:45 if 'gate' not in f else 4]: print(' '.join('%6.2f'%x for x in np.r_[p.min(axis=0),p.max(axis=0)]))
