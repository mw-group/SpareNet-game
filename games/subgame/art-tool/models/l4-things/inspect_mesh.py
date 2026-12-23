import glob,json,struct,numpy as np,sys
def readfile(f):
 d=open(f,'rb').read(); k=struct.unpack_from('<I',d,12)[0]; j=json.loads(d[20:20+k]); b=d[k+28:]
 def arr(i):
  a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
  return np.frombuffer(b, {5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']],count=a['count']*n,offset=a.get('byteOffset',0)+v.get('byteOffset',0)).reshape(-1,n)
 p=j['meshes'][0]['primitives'][0]; pos=arr(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]; u=arr(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None
 return pos,arr(p['indices']).reshape(-1,3),u
def shells(pos,inds):
 pts,inv=np.unique(pos.round(5),return_inverse=True,axis=0); faces=inv.flatten()[inds]; group=np.arange(len(pts))
 for t in faces:
  w=group[t]
  for a in w[1:]: group[group==a]=w[0]
 for i in np.unique(group):
  yield pts[group==i], (group[faces[:,0]]==i)
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*.glb')):
  print(f)
  for i,(xyz,ix) in enumerate(shells(*readfile(f)[:2])):
   print(i,ix.sum(),xyz.min(axis=0).round(3),xyz.max(axis=0).round(3))
   if f.split('-')[1].split('.')[0] in sys.argv: print(xyz.round(3))
