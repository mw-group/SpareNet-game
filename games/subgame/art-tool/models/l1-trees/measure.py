import numpy as np, json,struct,glob
def read(name):
 b=open(name,'rb').read()
 l=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+l])
 def load(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  return np.frombuffer(b,dict([(5126,'f'),(5123,'H'),(5125,'I'),(5121,'B')])[a['componentType']],a['count']*dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']],28+l+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 p=g['meshes'][0]['primitives'][0]
 v=load(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
 f=load(p['indices']).reshape(-1,3)
 return v,f,g,load
def shells(v,f):
 eq={tuple(p):i for i,p in enumerate(v.round(5))}
 groups={}
 for face in f:
  a,b,c=(eq[tuple(v[i].round(5))] for i in face)
  s=set.union(*[groups.get(k,{k}) for k in (a,b,c)])
  for k in s:groups[k]=s
 return [v[list(s)] for s in {id(s):s for s in groups.values()}.values()]
if __name__=='__main__':
 for name in sorted(glob.glob('refs/*.glb')):
  v,f,g,_=read(name)
  print(name,len(f), v.min(0).round(3),v.max(0).round(3),np.ptp(v,axis=0).round(3))
  for p in shells(v,f):
   if len(p)>=6:print('  ',len(p),((p.max(0)+p.min(0))/2).round(3),np.ptp(p,axis=0).round(3))
