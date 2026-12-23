import json,struct,collections
for name in ['house-a','far-house-a']:
 b=open('refs/'+name+'.glb','rb').read(); L=struct.unpack_from('<I',b,12)[0]; g=json.loads(b[20:20+L]);print(name)
 for i,a in enumerate(g['accessors']):
  if a['type']!='VEC3' or 'min' not in a:continue
  bv=g['bufferViews'][a['bufferView']];off=L+28+bv.get('byteOffset',0)+a.get('byteOffset',0)
  v=[tuple(round(x,3) for x in struct.unpack_from('<3f',b,off+j*bv.get('byteStride',12))) for j in range(a['count'])]
  if len(v)<100:print(sorted(set(v)));continue
  for k in range(3):print(collections.Counter(x[k] for x in v).most_common(45))
  for j in range(0,len(v),36):
   chunk=v[j:j+36]; print(j,[ (min(x),max(x)) for x in zip(*chunk)])
