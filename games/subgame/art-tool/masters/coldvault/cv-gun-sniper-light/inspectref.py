import json,struct,numpy as np
def read(path):
 b=open(path,'rb').read()
 l=struct.unpack('<I',b[12:16])[0]
 return json.loads(b[20:20+l]),b[28+l:]
def arr(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(data,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
if __name__=='__main__':
 for p in ('arms-police','vm-rifle-carbine'):
  g,data=read('refs/'+p+'.glb');print(g.keys(),g['scenes'])
  for i,n in enumerate(g['nodes']):
   if p.startswith('vm') or 'mesh' in n: print(i,n['name'],np.round(n.get('translation',[0]*3),4),np.round(n.get('rotation',[0,0,0,1]),3),n.get('children',''),n.get('scale',''))
   if 'mesh' in n:
    for q in g['meshes'][n['mesh']]['primitives']:
     a=arr(q['attributes']['POSITION']);print(np.round(a.min(axis=0),4),np.round(a.max(axis=0),4))
  print(g['skins'])
  for a in g.get('animations',[]): print(a['name'],len(a['channels']),arr(a['samplers'][0]['input'])[[0,-1],0])
