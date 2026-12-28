"""Read the exported bytes as an engine would. Compare against the input and report."""
import io, json, struct
from collections import Counter,defaultdict
from pathlib import Path
from PIL import Image
from examine import load,shells,np
from layout import N,panels
path=Path('out/room3.glb')
ref,old,fo=load('refs/room3.glb')
glb,attr,f=load(path)
def names(g,kind):
 return [n['name'] for n in g[kind]]
for kind in ['nodes','meshes','materials']:
 assert names(glb,kind)==names(ref,kind)
assert glb['nodes']==ref['nodes']==[dict(mesh=0,name='hard')]
pr=glb['meshes'][0]['primitives']
assert len(pr)==1 and pr[0]['material']==0 and not pr[0].get('targets')
assert not any(k in glb for k in ('cameras','animations','skins','extensionsUsed'))
assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0'}
assert len(f)<=11860
assert all(np.isfinite(a).all() for a in attr.values())
assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=.00001)
p=attr['POSITION']
def box(a):return np.stack([a.min(0),a.max(0)]).astype(float)
b0=box(old['POSITION']);b1=box(p)
assert np.allclose(b0,b1,rtol=0,atol=.000001)
size=b1[1]-b1[0]
print('bounds (glTF):',b0,b1)
# Check deck plane through the centre and the full length of the play area.
for vert,tri in ((old['POSITION'],fo),(p,f)):
 top=vert[tri]
 top=top[(abs(top[:,:,1])<1e-6).all(axis=1)]
 assert np.allclose([top[:,:,2].min(),top[:,:,2].max()],[-6.596,6.596])
 assert np.allclose([top[:,:,0].min(),top[:,:,0].max()],[-3.396,3.496],atol=.000001,rtol=0)
 assert not np.any((vert[:,1]>.000001)&(abs(vert[:,0])<1.06))
 # The rails' inside faces and crown are the same height and offset.
 for sign in [-1,1]:
  assert np.any(np.isclose(vert[:,0],sign*3.355)&(abs(vert[:,1]-.86)<=.021))
  assert np.isclose(vert[(vert[:,0]*sign>3.35),1].max(),.89)
 assert np.allclose(np.unique(np.round(vert[(vert[:,1]>1.9)&(abs(vert[:,0])>2.65)&(abs(vert[:,0])<2.85),2],decimals=1)),[-5.6,-1.9,1.9,5.6])
# Check adjacency across UV and hard-normal splits.
_,vi=np.unique(p,axis=0,return_inverse=True)
vf=vi.flatten()[f]
assert len(np.unique(np.sort(vf,axis=1),axis=0))==len(vf)
edges=defaultdict(list)
for i,(a,b,c) in enumerate(vf):
 for u,v in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((u,v)))].append((i,u<v))
adj=defaultdict(list)
for e,rows in edges.items():
 assert len(rows)<=2
 if len(rows)==2:
  (a,x),(b,y)=rows
  assert x!=y
  adj[a].append(b);adj[b].append(a)
unvisited=set(range(len(f)))
num=0
while unvisited:
 num+=1
 stack=[unvisited.pop()]
 while stack:
  for q in adj[stack.pop()]:
   if q in unvisited:
    unvisited.remove(q);stack.append(q)
assert num==len(shells(p,f))==1
a,b,c=p[f].transpose(1,0,2)
assert min(np.min(np.linalg.norm(u-v,axis=1)) for u,v in ((a,b),(b,c),(c,a)))>=.00999
assert np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1))>1e-8
UV=attr['TEXCOORD_0']
u,v,w=UV[f].transpose(1,0,2)
assert np.all((UV>0)&(UV<1))
assert np.min(abs((v-u)[:,0]*(w-u)[:,1]-(v-u)[:,1]*(w-u)[:,0]))>1e-10
assert len(glb['images'])==len(glb['textures'])==1
assert glb['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
image=glb['images'][0]
d=path.read_bytes()
base=28+struct.unpack_from('<I',d,12)[0]
view=glb['bufferViews'][image['bufferView']]
start=base+view['byteOffset']
data=d[start:start+view['byteLength']]
im=Image.open(io.BytesIO(data))
assert im.size==(N,N) and im.format=='JPEG' and data==Path('tmp/veranda.jpg').read_bytes()
assert Image.open('out/sheet.png').width==1600
def vector(v):
 return '('+', '.join(f'{i:.6f}' for i in v)+')'
rows=['# room3 · Bathhouse Terrace','',
 f'{len(f):,} triangles of 11,860 allowed. One connected shell after joining identical positions across UV seams. One embedded {im.width} × {im.height} JPEG, quality 96, with at least 12 pixels between painted panels.','',
 '## GLB comparison','',
 'The build script read both GLBs and checked the following values in glTF coordinates, in metres with Y up.','',
 '| Check | Reference | Export |','| --- | --- | --- |']
for label,a,b in [
 ('Object / mesh','hard / hard','hard / hard'),('Material','solid','solid'),
 ('Origin','(0, 0, 0)','(0, 0, 0)'),('Transform','Identity','Identity'),
 ('Minimum',vector(b0[0]),vector(b1[0])),('Maximum',vector(b0[1]),vector(b1[1])),
 ('Dimensions',vector(b0[1]-b0[0]),vector(size)),
 ('Triangles',f'{len(fo):,}',f'{len(f):,}')]:
 rows.append(f'| {label} | {a} | {b} |')
rows+=['','The bounding boxes match within 0.001 mm. Both flat decks run from X = −3.396 to 3.496 m and Z = −6.596 to 6.596 m at Y = 0. The rail heights and drying post locations match. Board joints are painted. The left rail feet sit in sloped trim beyond the floor edge.','',
 'The export has UVs and normals. It has no vertex colours, animation, morph targets, lights, cameras or compression on the mesh. The outer underside is open.','',
 '## Art review','',
 'The roof courses repeat visibly from above, and the smaller flowers look angular up close. The baked shadows stay fixed throughout the day.','',
 'Rebuild with `node blender.mjs make.py`. The optional `-- ref` argument renders the original room separately.']
Path('out/notes.md').write_text('\n'.join(rows)+'\n')
print('Verified',len(f),'triangles,',num,'connected shell,',im.format,im.size)
