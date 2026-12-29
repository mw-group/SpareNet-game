from rig import *
from collections import Counter
import io
from PIL import Image
def bytesof(f,j,img):
 v=j['bufferViews'][img['bufferView']];buf=open(f,'rb').read()
 b=struct.unpack_from('<I',buf,12)[0]+28+v.get('byteOffset',0)
 return buf[b:b+v['byteLength']]
def checkmodels():
 images=[];counts=[]
 for index,file in enumerate(['out/vm-smg-box.glb','out/w-smg-box.glb']):
  j,get=read(file)
  assert len(j['materials'])==1 and len(j['images'])==3 and not any(k in j for k in ['cameras','extensionsRequired','lights'])
  assert 'skins' not in j if index else j['nodes'][:49]==nodes and np.array_equal(bind,get(j['skins'][0]['inverseBindMatrices']))
  if index:assert len(j['nodes'])==1
  else:assert all(n['name'].startswith('gun-') for n in j['nodes'][49:])
  images.append([bytesof(file,j,img) for img in j['images']])
  for b in images[-1]:
   img=Image.open(io.BytesIO(b));assert img.size==(4096,4096) and img.format=='JPEG'
  tri=0;link={};edges=Counter();normq=[];pos=[]
  def root(a):
   if a not in link:link[a]=a
   if link[a]!=a:link[a]=root(link[a])
   return link[a]
  for m in j['meshes']:
   for pr in m['primitives']:
    att={k:get(v) for k,v in pr['attributes'].items()}
    assert 'COLOR_0' not in att and 'JOINTS_1' not in att and 'targets' not in pr
    p=att['POSITION'];pos.append(p);fs=get(pr['indices']).reshape(-1,3)
    tri+=len(fs)
    if 'WEIGHTS_0' in att:assert np.allclose(att['WEIGHTS_0'].sum(1),1)
    assert np.all(np.isfinite(p))
    assert np.allclose(np.linalg.norm(att['NORMAL'],axis=1),1,atol=.0001)
    assert att['TEXCOORD_0'].min()>=0 and att['TEXCOORD_0'].max()<=1
    pts=[tuple(v) for v in p]
    area=np.linalg.norm(np.cross(p[fs[:,1]]-p[fs[:,0]],p[fs[:,2]]-p[fs[:,0]]),axis=-1)
    if min(area)<1e-12:print('collapsed',m['name'],sum(area<1e-12))
    for face in fs:
     for a,b in [(0,1),(1,2),(2,0)]:
      v,w=pts[face[a]],pts[face[b]]
      link[root(v)]=root(w);edges[tuple(sorted((v,w)))]+=1
  bad=sum(v!=2 for v in edges.values())
  shell=len(set(root(i) for i in link))
  counts.append((tri,shell))
  print(file,len(j['meshes']),'meshes',tri,'triangles',shell,'shells',bad,'nonmanifold edges',np.round(np.ptp(np.vstack(pos),axis=0)*1000,2))
  assert tri<=(7000 if index else 25000)
  if index==0:
   start={};end={}
   for a in j['animations']:
    name=a['name'];assert len(a['channels'])==98
    times=get(a['samplers'][0]['input']).ravel()
    assert np.allclose(times,np.arange(durations[name]+1)/30)
    values=[get(s['output']) for s in a['samplers']]
    assert all(np.all(np.isfinite(x)) for x in values)
    start[name]=np.concatenate([z[0] for z in values]);end[name]=np.concatenate([z[-1] for z in values])
   for name in durations:
    if name!='draw':assert np.allclose(start[name],start['aim-idle' if name in ['aim-idle','aim-fire'] else 'idle'],atol=.00002),name
    if name!='away':assert np.allclose(end[name],start['aim-idle' if name.startswith('aim') else 'idle'],atol=.00002),name
 assert images[0]==images[1]
 print('All three image payloads identical, bind pose and endpoints match.')
 return counts
def screening():
 poses=tracks()[1];objects=pickle.load(open('tmp/view.pkl','rb'))
 arm=[]
 for m in arms['meshes']:
  attrs={k:get(v) for k,v in m['primitives'][0]['attributes'].items()}
  p=attrs['POSITION']@C*1000;joints=attrs['JOINTS_0'];w=attrs['WEIGHTS_0']
  w=w/w.sum(1)[:,None]
  arm.append((p,joints,w))
 for a,ps in poses.items():
  cover=[];end=[];roots=0;mid=[]
  for k,p in enumerate(ps):
   points=[]
   for d in objects:
    b=ids[d['bone']];points.append((d['pos']-(rest[b]-rest[38]))@p[b,:3,:3].T+p[b,:3,3])
   xyz=np.vstack(points)
   def proj(x):
    q=x[x[:,1]>.004]
    uv=q[:,[0,2]]/q[:,1,None]*[.44148,-.78484]+.5
    return uv[(uv.min(1)>=0)&(uv.max(1)<=1)]
   vis=proj(xyz);mid.append(sum(np.linalg.norm(vis-.5,axis=1)<.02))
   # Screen-space occupancy sampled on a 96x54 grid
   mesh=xyz[::2]
   for v,j,w in arm:
    sk=p@np.linalg.inv(base)
    idx=np.arange(0,len(v),8);b=np.einsum('vi,vijk->vjk',w[idx],sk[j[idx]])
    transformed=np.einsum('vij,vj->vi',b[:,:3,:3],v[idx])+b[:,:3,3]
    mesh=np.vstack([mesh,transformed])
    roots+=len(proj(transformed[v[idx,1]<5]))
   xy=proj(mesh)
   if (a=='draw' and k==0) or (a=='away' and k==len(ps)-1):print(a,'vertices on screen',len(xy))
   cover.append(len(vis))
  print(a,'max centre',max(mid),'shoulder vertices',roots)
if __name__=='__main__':
 checkmodels()
 screening()
