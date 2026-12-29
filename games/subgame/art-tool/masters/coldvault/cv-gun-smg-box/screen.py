import ctypes
from rig import *
def test():
 lib=ctypes.CDLL(os.path.abspath('tmp/coverage.dylib'));f=lib.coverage
 f.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
 obj=pickle.load(open('tmp/view.pkl','rb'))
 offsets=np.cumsum([0]+[len(a['pos']) for a in obj])
 faces=np.vstack([d['tri']+i for i,d in zip(offsets,obj)]).astype('i4')
 aa=[]
 for m in arms['meshes']:
  att={k:get(v) for k,v in m['primitives'][0]['attributes'].items()}
  w=att['WEIGHTS_0'];w=w/w.sum(1)[:,None]
  aa.append((att['POSITION']@C*1000,att['JOINTS_0'],w,get(m['primitives'][0]['indices']).reshape(-1,3).astype('i4')))
 inv=np.linalg.inv(base)
 for a,ps in tracks()[1].items():
  freq=[]
  for k,p in enumerate(ps):
   def posed(d):
    b=ids[d['bone']]
    return (d['pos']-(rest[b]-rest[38]))@p[b,:3,:3].T+p[b,:3,3]
   pts=np.ascontiguousarray(np.vstack([posed(d) for d in obj]),dtype='f')
   gun=f(pts.ctypes.data,len(pts),faces.ctypes.data,len(faces),1)
   sk=p@inv
   for v,j,w,tri in aa:
    b=np.einsum('vi,vijk->vjk',w,sk[j])
    t=np.ascontiguousarray(np.einsum('vij,vj->vi',b[:,:3,:3],v)+b[:,:3,3],dtype='f')
    allp=f(t.ctypes.data,len(t),tri.ctypes.data,len(tri),0)
   freq.append((gun,allp))
  freq=np.array(freq)/576
  print(a,'screen coverage % (gun, combined)',np.round(freq.max(0),2),'peak frame',freq.argmax(0))
  if a in ['draw','away']:print('offscreen',freq[0 if a=='draw' else -1])
if __name__=='__main__':test()
