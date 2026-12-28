import struct,json,numpy as np
def read(p):
 b=open(p,'rb').read()
 n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);buf=b[28+n:]
 def get(i):
  a=g['accessors'][i]
  v=g['bufferViews'][a['bufferView']]
  d={5126:'<f',5125:'<u4',5121:'<u1',5123:'<u2'}[a['componentType']]
  return np.frombuffer(buf,d,count=a['count']*{'VEC3':3,'VEC4':4,'MAT4':16,'VEC2':2,'SCALAR':1}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 return g,get
if __name__=='__main__':
 g,get=read('refs/ines.glb');p=g['meshes'][0]['primitives'][0];print(p);a=p['attributes']
 print(g['accessors'][:6])
 pos=get(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
 print(pos.min(0),pos.max(0))
 for j in range(7):
  mask=get(a['JOINTS_0'])[:,0]==j
  if mask.sum():print(j,mask.sum(),pos[mask].min(0),pos[mask].max(0))
 for an in g['animations']:
  print(an['name'],[g['nodes'][c['target']['node']]['name']+'.'+c['target']['path'][0] for c in an['channels']])
  print([(len(get(s['input'])), get(s['input'])[-1,0].item(),s.get('interpolation','LINEAR')) for s in an['samplers']])
 print(g.keys())
