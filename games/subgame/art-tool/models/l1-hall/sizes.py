import struct,json,glob
import numpy as np
def read(f):
 b=open(f,'rb').read();L=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+L]);data=b[28+L:]
 def ac(k):
  a=d['accessors'][k];v=d['bufferViews'][a['bufferView']];return np.frombuffer(data,dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]).reshape(a['count'],-1)
 for n in d['nodes']:
  if 'mesh' not in n: continue
  for p in d['meshes'][n['mesh']]['primitives']:
   x,y,z=ac(p['attributes']['POSITION']).T;verts=np.c_[x,-z,y]
   yield n,verts,ac(p['indices']).reshape(-1,3)
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*.glb')):
  if 'village' in f:continue
  print(f)
  for n,v,i in read(f):
   print(n,len(i),v.min(0),v.max(0))
   for z in np.unique(v[:,2].round(3))[:47]:
    r=v[v[:,2].round(3)==z];print(z,len(r),r[:,:2].min(0),r[:,:2].max(0))
