"""Audit published GLBs directly. Also confirms texel density by triangle area."""
from publish import exported,assets,jpg
from PIL import Image
from collections import Counter
import numpy as np,struct,json,hashlib,io,itertools
def metadata(f):
 b=open(f,'rb').read()
 assert b[:4]==b'glTF' and len(b)==struct.unpack_from('<I',b,8)[0]
 return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
def dims(g):
 t=g['accessors'][g['meshes'][0]['primitives'][0]['attributes']['POSITION']]
 return np.array(t['max'])-t['min']
trims=json.load(open('tmp/far.json'))
margins=[]
for a,b in itertools.combinations(trims,2):
 x,y,w,h=trims[a];i,j,r,s=trims[b]
 margins.append((max(i-x-w,x-i-r,j-y-h,y-j-s),a,b))
assert min(margins)[0]>=8,min(margins)
im=Image.open(io.BytesIO(jpg))
assert im.size==(1024,1024) and im.format=='JPEG'
print('JPEG',im.size,hashlib.sha256(jpg).hexdigest(),'min margin',min(margins))
for name in assets:
 p,n,u,f,m=exported(name)
 m=metadata('out/m4-'+name+'.glb')
 r=metadata('refs/m4-'+name.replace('-far','')+'.glb')
 size=dims(m)/dims(r)
 assert np.max(np.abs(size-1))<=.05,(name,size)
 assert len(m['nodes'])==len(m['materials'])==len(m['meshes'])==len(m['images'])==1
 assert m['meshes'][0]['name']=='hard' and m['materials'][0]['name']=='set'
 assert list(m['meshes'][0]['primitives'][0]['attributes'])==['POSITION','NORMAL','TEXCOORD_0']
 v,idx=np.unique(p,axis=0,return_inverse=True)
 faces=idx.reshape(-1)[f]
 edges=Counter((a,b) for face in faces for a,b in zip(face,np.roll(face,-1)))
 assert max(edges.values())==1,name
 if name.endswith('-far') or name in ['cabin','sock','bullwheel']:
  assert all((b,a) in edges for a,b in edges),name
 a,b,c=p[f].transpose(1,0,2)
 A=np.linalg.norm(np.cross(b-a,c-a),axis=1)
 a,b,c=u[f].transpose(1,0,2)*1024
 D=np.sqrt(abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))/A)
 if not name.endswith('-far'):assert min(D)>69.99,(name,min(D))
 print(name,'triangles',len(f),'size %',np.round(100*size,2),'min px/m',round(min(D),2))
assert Image.open('out/sheet.png').width==1600
