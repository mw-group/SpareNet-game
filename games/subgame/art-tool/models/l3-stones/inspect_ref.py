import struct,numpy as np,json,glob
def read(file):
 b=open(file,'rb').read();l=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+l])
 def get(k):
  a=g['accessors'][k];v=g['bufferViews'][a['bufferView']]
  return np.frombuffer(b,{5123:'H',5125:'I',5126:'f'}[a['componentType']],a['count']*(3 if a['type']=='VEC3' else 1),28+l+v.get('byteOffset',0)+a.get('byteOffset',0))
 p=g['meshes'][0]['primitives'][0];x=get(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1];f=get(p['indices']).reshape(-1,3)
 return x.round(4),f
if __name__=='__main__':
 for file in sorted(glob.glob('refs/*.glb')):
  x,f=read(file);print(file)
  if 'stack' in file:
   for z in np.unique(x[:,2]):
    r=x[x[:,2]==z,:2];print(z,len(r),r.min(0),r.max(0))
  else:
   n=24 if 'wall' in file else (10 if 'drift' in file else 1)
   if n>1:
    for i in range(0,len(x),n):
     r=x[i:i+n];print(i,r.min(0),r.max(0))
   else:
    links=[]
    for tri in f:
     s=set(map(tuple,x[tri]))
     for old in links.copy():
      if s&old:links.remove(old);s|=old
     links.append(s)
    for s in links:print(len(s),np.min(list(s),axis=0),np.max(list(s),axis=0))
