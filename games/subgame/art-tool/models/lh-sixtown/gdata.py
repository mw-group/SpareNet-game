import numpy as np,json,struct
def read(path):
 b=open(path,"rb").read();l=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+l]),b[28+l:]
def get(g,data,i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(data,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
if __name__=='__main__':
 g,d=read('refs/man.glb')
 for a in g['animations']:
  print(a['name'])
  for c in a['channels']:
   t=c['target'];n=t['node'];v=get(g,d,a['samplers'][c['sampler']]['output']);base=np.array(g['nodes'][n].get(t['path'],dict(scale=[1]*3,rotation=[0,0,0,1],translation=[0]*3)[t['path']]))
   if t['path']=='rotation':
    angles=2*np.degrees(np.arccos(np.minimum(1,np.abs(v@base))))
    if angles.max()>1:print(g['nodes'][n]['name'],len(v),round(angles.max()),v[np.argmax(angles)].round(2))
   else:
    if abs(v-base).max()>.01: print(g['nodes'][n]['name'],t['path'],v.min(0).round(3),v.max(0).round(3))
