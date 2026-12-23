from inspectrefs import read
from collections import Counter,defaultdict
import numpy as np,glob,os,sys
from palette import tiles
import hashlib
def metrics(file,verbose=0):
 g,b,x,tt,t=read(file)
 name=os.path.basename(file)[3:-4]
 def dim(x):return np.ptp(x,0)
 ref=read('refs/m3-'+name.replace('-far','')+'.glb')[2]
 attr=g['meshes'][0]['primitives'][0]['attributes']
 assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==len(g['images'])==1
 assert g['meshes'][0]['name']=='hard' and g['materials'][0]['name']=='set' and set(attr)==set(['POSITION','NORMAL','TEXCOORD_0'])
 v=g['bufferViews'][g['images'][0]['bufferView']]
 data=b[v.get('byteOffset',0):][:v['byteLength']]
 a=np.linalg.norm(np.cross(*(x[tt[:,i]]-x[tt[:,0]] for i in [1,2])),axis=1)
 uv=t[tt]*1024
 det=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
 density=np.sqrt(det/np.maximum(a,1e-10))
 fail=density<69.99
 pts,ids=np.unique(x.round(5),axis=0,return_inverse=True)
 A=ids[tt]
 edge=Counter(tuple(sorted((i,j))) for f in A for i,j in zip(f,[f[1],f[2],f[0]]))
 parents=list(range(len(pts)))
 def root(i):
  if i!=parents[i]:parents[i]=root(parents[i])
  return parents[i]
 for i,j in edge:parents[root(i)]=root(j)
 groups=Counter(root(i) for i in A[:,0])
 bad=[(pts[i],pts[j]) for (i,j),n in edge.items() if n==1]
 doubles=sum(v>2 for v in edge.values())
 print('%13s tri %4d /%2d shells /%3d open %2d multi %3d xyz0 %3d uv0, <70 %3d (%.1f%%), sizes '%(name,len(A),len(groups),len(bad),doubles,sum(a<1e-7),sum(det<1e-4),sum(fail),100*a[fail].sum()/a.sum()),(100*dim(x)/dim(ref)-100).round(2))
 if verbose:
  print('shells',sorted(groups.values(),reverse=True))
  if name.endswith('far'):print(bad[:20])
  if verbose==2:
   for key,(X,Y,W,H,*_) in tiles.items():
    ii=(uv.mean(1)[:,0]>X)&(uv.mean(1)[:,0]<X+W)&(uv.mean(1)[:,1]>Y)&(uv.mean(1)[:,1]<Y+H)&fail
    if ii.any():print('%10s %d t. %.2f sqm md %.1f '%(key,ii.sum(),a[ii].sum()/2,np.median(density[ii])),x[tt[ii]][np.argmax(a[ii])].mean(0).round(2))
 assert len(tt)<=LIMITS[name] and a.min()>1.e-7 and det.min()>1e-5, name
 assert not doubles and (abs(dim(x)/dim(ref)-1)<.05).all(),name
 assert 'animations' not in g and 'cameras' not in g and 'skins' not in g
 assert not g['meshes'][0]['primitives'][0].get('targets')
 assert not g['meshes'][0]['primitives'][0].get('extensions')
 assert 'matrix' not in g['nodes'][0] and 'translation' not in g['nodes'][0]
 assert g['materials'][0].get('alphaMode','OPAQUE')=='OPAQUE'
 assert g['images'][0]['mimeType']=='image/jpeg' and data[:2]==b'\xff\xd8'
 assert b'\x08\x04\x00\x04\x00\x03' in data[:1024]
 assert len(set(tuple(sorted(face)) for face in A))==len(A)
 assert (uv>=0).all() and (uv<=1024).all()
 # Every triangle is contained within one padded swatch.
 inside=np.zeros(len(tt),bool)
 for key,(X,Y,W,H,*_) in tiles.items():
  inside|=((uv>=[X+4,Y+4])&(uv<=[X+W-4,Y+H-4])).all((1,2))
 assert inside.all(),name
 if name.endswith('-far'):
  assert len(groups)==1 and not bad
  directed=Counter((i,j) for f in A for i,j in zip(f,[f[1],f[2],f[0]]))
  assert all(directed[e]==directed[e[::-1]]==1 for e in edge)
 else:assert not fail.any(),name
 return name,len(tt),len(groups),hashlib.sha256(data).hexdigest()
LIMITS={'house-a':2400,'house-a-far':150,'house-b':2500,'house-b-far':150,'seamark':2700,'seamark-far':170,'bell':380,'gate':1000,'gate-far':70,'room':620,'shutter':300,'wheel':380}
def notes():
 import struct
 rows=[metrics('out/m3-'+name+'.glb') for name in LIMITS]
 assert len(set(r[-1] for r in rows))==1
 assert struct.unpack('>II',open('out/sheet.png','rb').read(24)[16:24])==(1600,2800)
 detail=['# The Drowned Coast','',
 'All twelve files embed the same 1024 × 1024 JPEG. Each uses one opaque material `set` and one mesh `hard`. Shells count connected components after welding matching positions across UV seams.','',
 '| Model | Triangles | Limit | Shells |','|---|---:|---:|---:|']
 detail+=['| m3-%s | %d | %d | %d |'%(name,n,LIMITS[name],k) for name,n,k,_ in rows]
 detail+=['','## Checks','',
 'The near models reach 70 px/m by UV area per triangle. The far models use small projections in the lower right of the same sheet. Each is a single closed shell. The tower leans 6° with the tide band and ledges in its local frame.','',
 '## Remaining compromises','',
 'The far cottages keep all six stilts and the diagonal braces. Their ladder and rails drop out at the switch. The tower’s upper stone courses repeat more than I’d like. I compared the transition in unlit Blender views. Its visibility in the game depends on the camera and display.','',
 'Rebuild with `node blender.mjs make.py` in the parent directory. The retained source paintings are `materials.jpg`, `carvings.jpg`, and `tide.jpg`.']
 open('out/notes.md','w').write('\n'.join(detail)+'\n')

if __name__=='__main__':
 check=[metrics(p,2 if len(sys.argv)>1 else 0) for p in (sys.argv[1:] or sorted(glob.glob('out/*.glb')))]
 print(len(set(row[-1] for row in check)),'distinct JPEGs')

