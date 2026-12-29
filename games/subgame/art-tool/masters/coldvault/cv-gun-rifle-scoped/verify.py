from readref import *
from collections import Counter
from rig import frames
from PIL import Image
import io
maps=[]
for part in ('w','vm'):
 obj,d=read('out/'+part+'-rifle-scoped.glb')
 assert obj.get('skins',[])==([] if part=='w' else [dict(r['skins'][0])])
 assert len(obj['images'])==3 and len(obj['materials'])==1 and 'cameras' not in obj
 if part=='vm':
  assert {x['name'] for x in obj['animations']}==set(frames)
  assert all(x['name'].startswith('gun-') or x['name']=='lens' for x in obj['meshes'])
  assert sum(x['name']=='lens' for x in obj['meshes'])==1
  assert obj['nodes'][:49]==r['nodes'][:49]
  assert np.array_equal(get(0,obj,d),get(0,a,c))
  poses={}
  for an in obj['animations']:
   frame=np.array([get(s['input'],obj,d) for s in an['samplers']])
   assert abs(frame[0,-1,0]*30-frames[an['name']])<.0002
   poses[an['name']]=np.concatenate([get(s['output'],obj,d) for s in an['samplers']],axis=1)
  idle=poses['idle'][0];aim=poses['aim-idle'][0]
  for name,vals in poses.items():
   for j in [0,-1]:
    expected=idle
    if name=='draw' and j==0 or name=='away' and j==-1:continue
    if name in ['aim-idle','aim-fire'] or name=='aim-in' and j==-1:expected=aim
    assert abs(vals[j]-expected).max()<.00002,(name,j,abs(vals[j]-expected).max())
 count=0
 for i,im in enumerate(obj['images']):
  v=obj['bufferViews'][im['bufferView']];p=v['byteOffset']
  img=d[p:p+v['byteLength']];assert Image.open(io.BytesIO(img)).size==(4096,4096)
  if part=='vm':assert maps[i]==img
  else:maps.append(img)
 total=0;bad=0
 for mesh in obj['meshes']:
  for p in mesh['primitives']:
   att={key:get(v,obj,d) for key,v in p['attributes'].items()}
   f=get(p['indices'],obj,d).reshape(-1,3);total+=len(f)
   n=att['NORMAL'];uv=att['TEXCOORD_0'];X=att['POSITION']
   assert abs(np.linalg.norm(n,axis=1)-1).max()<.001
   assert 'COLOR_0' not in att and 'targets' not in p
   assert uv.min()>=0 and uv.max()<=1
   if part=='vm':assert (att['WEIGHTS_0'].sum(1)==1).all()
   verts,ids=np.unique(X,axis=0,return_inverse=True)
   ed=Counter()
   parents=list(range(len(verts)))
   def root(x):
    while x!=parents[x]:x=parents[x]
    return x
   for tri in ids[f]:
    for i,j in zip(tri,np.roll(tri,1)):
     ed[tuple(sorted((i,j)))]+=1;parents[root(i)]=root(j)
   assert set(ed.values())=={2}, (mesh['name'],Counter(ed.values()))
   count+=len(set(map(root,parents)))
   t,u,v=X[f].transpose(1,0,2)
   norm=np.cross(u-t,v-t)
   rev=(norm*n[f].sum(1)).sum(1)<-1.e-10
   if rev.sum():print(mesh['name'],'inverted',rev.sum(),len(f))
   bad+=rev.sum()
 assert total<=(32500 if part=='vm' else 7000) and bad==0
 assert part=='vm' or len(obj['meshes'])==1
 print(part,'tris',total,'shells',count,'possible inversions',bad)
