from rig import *
from collections import Counter
from PIL import Image
from io import BytesIO
def components(v,f):
 _,idx=np.unique(v,axis=0,return_inverse=True);f=idx.reshape(-1)[f]
 ed=Counter(tuple(sorted((i,j))) for a,b,c in f for i,j in [(a,b),(b,c),(c,a)])
 adj={}
 for x,y in ed:adj.setdefault(x,[]).append(y);adj.setdefault(y,[]).append(x)
 num=0
 while adj:
  queue=[next(iter(adj))]
  for x in queue:queue.extend(adj.pop(x,[]))
  num+=1
 return num,Counter(ed.values())
def geometry(doc,buf):
 for me in doc['meshes']:
  p=me['primitives'][0]
  yield {k:access(doc,buf,i) for k,i in p['attributes'].items()}, access(doc,buf,p['indices']).reshape(-1,3)
def frames(doc,buf):
 for an in doc['animations']:
  tracks=[access(doc,buf,s['output']) for s in an['samplers']]
  times=access(doc,buf,an['samplers'][0]['input'])[:,0]
  assert np.allclose(times,np.arange(len(times))/30)
  yield an['name'],np.array([worlds([trans(tracks[2*i][j],tracks[2*i+1][j]) for i in range(49)]) for j in range(len(times))])
def check():
 imgs=[]
 for name in ['w','vm']:
  doc,buf=readglb('out/'+name+'-mg-belt.glb')
  meshcount=0;tri=0;shells=0
  bad=0
  for attr,f in geometry(doc,buf):
   v=attr['POSITION'];tris=v[f];a=tris[:,1]-tris[:,0];q=tris[:,2]-tris[:,0]
   area=np.linalg.norm(np.cross(a,q),axis=1)
   assert np.all(np.isfinite(v)) and area.min()>0
   assert np.max(abs(np.linalg.norm(attr['NORMAL'],axis=1)-1))<1e-4
   assert np.max(abs(np.linalg.norm(attr['TANGENT'][:,:3],axis=1)-1))<1e-4
   assert np.max(abs((attr['NORMAL']*attr['TANGENT'][:,:3]).sum(1)))<1e-4
   uv=attr['TEXCOORD_0'];assert uv.min()>=0 and uv.max()<=1
   ns,edges=components(v,f)
   assert list(edges.keys())==[2], (doc['meshes'][meshcount]['name'], edges)
   if name=='vm':assert np.allclose(attr['WEIGHTS_0'].sum(1),1)
   else:print('bounds',np.ptp(v,axis=0))
   shells+=ns;tri+=len(f);meshcount+=1
  assert tri<=(35000 if name=='vm' else 7000)
  if name=='w':assert meshcount==1 and 'skins' not in doc and 'animations' not in doc
  else:assert all(m['name'].startswith('gun-') for m in doc['meshes'])
  print(name,tri,shells,meshcount)
  for j,img in enumerate(doc['images']):
   vw=doc['bufferViews'][img['bufferView']];off=vw['byteOffset'];data=buf[off:off+vw['byteLength']]
   im=Image.open(BytesIO(data));assert im.size==(4096,4096) and im.format=='JPEG'
   if name=='w':imgs.append(data)
   else:assert data==imgs[j]
 assert doc['nodes'][:49]==g['nodes'][:49] and np.array_equal(access(doc,buf,doc['skins'][0]['inverseBindMatrices']),access(g,b,0))
 animation=dict(frames(doc,buf))
 for name,ws in animation.items():
  print(name,len(ws)-1,round((len(ws)-1)/30,3),end=' ')
  first='aim-idle' if name in ['aim-fire','aim-idle'] else 'idle'
  last='aim-idle' if name.startswith('aim-') else 'idle'
  if name!='draw':assert np.allclose(ws[0],animation[first][0],atol=2.e-6)
  if name!='away':assert np.allclose(ws[-1],animation[last][0],atol=2.e-6)
  print('largest angle',np.rad2deg(np.arccos(np.clip((np.sum(ws[1:,:,:3,:3]*ws[:-1,:,:3,:3],(2,3))-1)/2,-1,1))).max().round(3))
if __name__=='__main__':check()
