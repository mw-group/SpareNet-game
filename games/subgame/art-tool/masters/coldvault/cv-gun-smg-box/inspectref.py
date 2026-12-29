import numpy as np,json,struct
def read(f):
 b=open(f,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+n])
 buf=b[n+28:]
 def get(a):
  v=j['accessors'][a]; by=j['bufferViews'][v['bufferView']]
  return np.frombuffer(buf,dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[v['componentType']],count=v['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[v['type']],offset=by.get('byteOffset',0)+v.get('byteOffset',0)).reshape(v['count'],-1)
 return j,get
if __name__=='__main__':
 for f in ['refs/arms-police.glb','refs/vm-rifle-carbine.glb']:
  j,get=read(f)
  print(j.keys(),j['scenes'])
  for i,v in enumerate(j['nodes']):
   if 'arms' in f or 'mesh' in v or 'gun' in v['name']:print(i,v['name'], *(np.round(v[k],4) for k in ('translation','rotation','scale') if k in v),v.get('children',[]), v.get('skin',''))
   if 'mesh' in v:
    m=j['meshes'][v['mesh']]['primitives'][0]; p=get(m['attributes']['POSITION']);print(len(get(m['indices']))//3,p.min(0),p.max(0))
  for a in j.get('animations',[]):print(a['name'],len(a['channels']),get(a['samplers'][0]['input'])[[0,-1]].ravel())
  print(j['skins'][0])
