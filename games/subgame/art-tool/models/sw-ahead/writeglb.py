from common import *
import copy
def publish(ms,clips):
 g=copy.deepcopy(hero);buf=bytearray()
 g['accessors']=[];g['bufferViews']=[];g['meshes']=[];g['animations']=[]
 g['nodes']=g['nodes'][:35]
 g['nodes'][30]['children']=[28,29,27]
 g['nodes'][28].update(name='body',mesh=0)
 g['nodes'][29]['mesh']=1
 g['materials'][0]['name']='Ash'
 g['textures']=[dict(source=0)]
 def view(raw):
  buf.extend(b'\0'*(-len(buf)%4));g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw)));buf.extend(raw)
  return len(g['bufferViews'])-1
 def access(a,k,comp=5126,bounds=False):
  a=np.array(a,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[comp])
  d=dict(bufferView=view(a.tobytes()),type=k,componentType=comp,count=len(a))
  if bounds:d.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
  g['accessors'].append(d);return len(g['accessors'])-1
 access(acc(hero,hbin,0),'MAT4')
 for n,m in zip(['body','sword'],ms):
  V,idx,rev=np.unique(np.column_stack((m.F.ravel(),m.uv.reshape(-1,2))),axis=0,return_index=True,return_inverse=True)
  J=V[:,0].astype(int)
  pos=m.P[J]@conv.T*.001
  T=V[:,1:].copy();T[:,1]=1-T[:,1]
  js=np.zeros((len(V),4),int);ws=np.zeros_like(js,float)
  for i,a in enumerate(J):
   w=m.W[a]
   for h,(k,x) in enumerate(sorted(w.items(),key=lambda item:-item[1])):
    js[i,h]=names.index(k);ws[i,h]=x/sum(w.values())
  at=dict(POSITION=access(pos,'VEC3',bounds=True),NORMAL=access(m.N[J]@conv.T,'VEC3'),TEXCOORD_0=access(T,'VEC2'),JOINTS_0=access(js,'VEC4',5121),WEIGHTS_0=access(ws,'VEC4'))
  g['meshes'].append(dict(name=n,primitives=[dict(attributes=at,indices=access(rev.ravel(),'SCALAR',5123),material=0)]))
 g['images']=[dict(name='Ash',mimeType='image/jpeg',bufferView=view(open('tmp/ash.jpg','rb').read()))]
 for name,frames in clips.items():
  a=dict(name=name,channels=[],samplers=[]);g['animations'].append(a)
  src=access(np.arange(len(frames))/30,'SCALAR',bounds=True)
  for n in names:
   for path in (['rotation','translation'] if n=='hips' else ['rotation']):
    if path=='rotation':
     vals=[quat(L[n][1]) for L in frames]
     for i in range(1,len(vals)):
      if vals[i-1]@vals[i]<0:vals[i]*=-1
    else:vals=[L[n][0] for L in frames]
    a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=ids[n],path=path)))
    a['samplers'].append(dict(input=src,output=access(vals,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
 if not clips:del g['animations']
 g['buffers']=[dict(byteLength=len(buf))]
 s=json.dumps(g,separators=(',',':')).encode()
 s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
 with open('out/sw-ahead.glb','wb') as f:f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
