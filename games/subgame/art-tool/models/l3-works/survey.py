import numpy as np, json,struct,glob,sys
def read(path):
 b=open(path,'rb').read();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);b=b[28+n:];p=j['meshes'][0]['primitives'][0]
 def get(a):
  a=j['accessors'][a];v=j['bufferViews'][a['bufferView']];s={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']];d={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
  return np.ndarray((a['count'],s),d,b,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',np.dtype(d).itemsize*s),np.dtype(d).itemsize))
 return get(p['attributes']['POSITION']),get(p['indices']).reshape(-1,3),j
def parts(v,f):
 v,ix=np.unique(v.round(5),axis=0,return_inverse=True);f=ix.ravel()[f];h=np.arange(len(v))
 for a,b,c in f:
  for d in (b,c):
   if h[a]!=h[d]:h[h==h[d]]=h[a]
 return [(v[h==a],len(f[h[f[:,0]]==a])) for a in np.unique(h)]
def fmt(p):return ' '.join('%6.3f'%i for i in p)
if __name__=='__main__':
 for path in sorted(sys.argv[1:] or glob.glob('refs/*.glb')):
  v,f,j=read(path);print(path,len(f))
  for i,(pt,t) in enumerate(parts(v,f)):
   print('%2d %3dt '%(i,t),fmt(pt.min(0)),' / ',fmt(pt.max(0)))
