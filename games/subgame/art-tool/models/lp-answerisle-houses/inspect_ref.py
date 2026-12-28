import struct,json,glob,numpy as np
def read(f):
 b=open(f,'rb').read();l=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+l])
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];tp={5126:'f4',5123:'u2',5125:'u4'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
  return np.frombuffer(b,dtype=tp,count=a['count']*n,offset=28+l+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
 for m in j['meshes']:
  p=m['primitives'][0];a=p['attributes'];yield m['name'],acc(a['POSITION'])[:,[0,2,1]],acc(p['indices']).reshape(-1,3),acc(a['COLOR_0'])
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*.glb')):
  for name,v,idx,c in read(f):
   print(f,name)
   for k,ct in zip(*np.unique((c//1000).astype(int),axis=0,return_counts=True)):
    m=(c//1000==k).all(axis=1);a=v[m]
    print('%02x%02x%02x'%tuple((255*(c[m][0]/65535)**.45).astype(int)),ct,' '.join('%.2f..%.2f'%(i,j) for i,j in zip(a.min(0),a.max(0))))
