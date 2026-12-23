from pathlib import Path
import json,struct,io
import numpy as np
from PIL import Image
from collections import Counter
limits={'front':3200,'hand':40,'wall-high':520,'wall-long':420,'wall-low':200,'wall-end':400,'pillar':230,'arch':520,'floor':28,'gallery':300,'stairs':300,
        'front-far':220,'wall-high-far':60,'wall-long-far':40,'wall-end-far':36,'arch-far':50}
def read(path):
 b=path.read_bytes()
 size=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+size])
 assert len(b)==struct.unpack_from('<I',b,8)[0]
 def chunk(i):
  v=j['bufferViews'][i];offset=28+size+v.get('byteOffset',0)
  return b[offset:offset+v['byteLength']]
 def data(i):
  a=j['accessors'][i];ary=np.frombuffer(chunk(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']])
  return ary.reshape(a['count'],-1)
 pr=j['meshes'][0]['primitives'][0]
 return j,pr,data
def inspect(path,details=False):
 j,p,d=read(path)
 name=path.stem[3:]
 t=d(p['indices']).reshape(-1,3)
 v,n,uv=[d(p['attributes'][s]) for s in ('POSITION','NORMAL','TEXCOORD_0')]
 r=read(Path('refs')/path.name.replace('-far',''))
 ref=r[2](r[1]['attributes']['POSITION'])
 bounds=np.ptp(v,axis=0)/np.ptp(ref,axis=0)
 assert abs(bounds-1).max()<.0501,(name,bounds)
 assert p['material']==0 and len(j['materials'])==1 and j['materials'][0]['name']=='set' and len(j['meshes'])==1 and j['meshes'][0]['name']=='hard'
 assert sorted(p['attributes'])==['NORMAL','POSITION','TEXCOORD_0']
 assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
 b=path.read_bytes();size=struct.unpack_from('<I',b,12)[0];view=j['bufferViews'][j['images'][0]['bufferView']]
 start=28+size+view['byteOffset'];im=b[start:start+view['byteLength']]
 assert Image.open(io.BytesIO(im)).size==(1024,1024)
 assert np.isfinite(v).all() and uv.min()>=0 and uv.max()<=1
 a,b,c=v[t].transpose(1,0,2);area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
 x,y,z=uv[t].transpose(1,0,2)*1024
 du=abs((y-x)[:,0]*(z-x)[:,1]-(y-x)[:,1]*(z-x)[:,0])
 tex=np.sqrt(du/np.maximum(area,.000001))
 U,w=np.unique(v,axis=0,return_inverse=True);ids=w.ravel()[t]
 e=Counter(tuple(sorted((int(i),int(j)))) for f in ids for i,j in zip(f,np.roll(f,1)))
 groups={}
 for f in ids:
  united=set(f)
  for i in f:united.update(groups.get(i,()))
  for i in united:groups[i]=united
 shells=len(set(map(id,groups.values())))
 edge=[(i,j) for (i,j),num in e.items() if num==1]
 assert len(t)<=limits[name],name
 assert np.allclose(np.linalg.norm(n,axis=1),1.,atol=1e-5)
 assert np.all(area>1e-6) and np.all(du>1e-4) and max(e.values())==2
 assert len(j['nodes'])==1 and j['nodes'][0]==dict(name='hard',mesh=0)
 assert len(j['meshes'][0]['primitives'])==1 and not {'cameras','animations','skins'}&j.keys()
 assert np.max(abs(v.max(0)-ref.max(0)))<=.1 and np.max(abs(v.min(0)-ref.min(0)))<=.1,name
 if name.endswith('-far'):
  assert shells==1 and all(max(U[i,1],U[q,1])<0 for i,q in edge)
 else:assert min(tex)>=70
 print(name,len(t),shells,'deg',sum(area<1e-6),'badUV',sum(du<1e-4), 'px/m',round(tex.min(),2),sum(tex<70),'edges >2',sum(c>2 for c in e.values()),'loose+',sum(max(U[i,1],U[q,1])>0 for i,q in edge))
 if details and '-far' not in name:
  for i in np.argsort(tex)[:30]:
   if tex[i]<70:print(' ',int(tex[i]),np.round(v[t[i]].mean(0),3),np.round(uv[t[i]].mean(0)*1024))
 return im
if __name__=='__main__':
 import sys
 assert {p.stem[3:] for p in Path('out').glob('*.glb')}==set(limits)
 assert Image.open('out/sheet.png').width==1600
 images=[inspect(path,'extra' in sys.argv) for path in sorted(Path('out').glob('*.glb'))]
 assert len(images)==16 and all(x==images[0] for x in images)
 print('one shared image,',len(images[0]),'bytes')
