import json,struct,glob,numpy as np
for f in sorted(glob.glob('refs/*.glb')):
 b=open(f,'rb').read(); size=struct.unpack_from('I',b,12)[0]; g=json.loads(b[20:size+20]); d=b[size+28:]
 def read(n):
  a=g['accessors'][n]; v=g['bufferViews'][a['bufferView']]
  return np.frombuffer(d[v['byteOffset']:v['byteOffset']+v['byteLength']],'<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
 p=read(0)[:,[0,2,1]]*[1,-1,1]; c=read(1)/65535; t=read(2).reshape(-1,3)
 groups=[]
 for tri in t:
  a=set(tuple(x) for x in p[tri])
  b=[]
  for gr in groups: 
   if a&gr:a.update(gr)
   else:b.append(gr)
  groups=b+[a]
 print(f,len(groups))
 def fmt(x):return ' '.join('%4d'%round(i*1000) for i in x)
 for a in sorted(groups,key=len,reverse=True)[:16]:
  pts=np.array(list(a))
  col=c[[tuple(v) in a for v in p]].mean(0)
  print(len(a),fmt(pts.min(0)),fmt(pts.max(0)),'#%02x%02x%02x'%tuple((np.power(col,1/2.2)*255).astype(int)))
