"""Read the GLBs as the game will and write the comparison from their binary data."""
from pathlib import Path
import json,struct,io
import numpy as np
from PIL import Image
from layout import rect
class Asset:
 def __init__(self,path):
  b=Path(path).read_bytes()
  magic,v,size,n,k=struct.unpack('<4sIII4s',b[:20])
  assert (magic,v,size,k)==(b'glTF',2,len(b),b'JSON')
  self.g=g=json.loads(b[20:20+n])
  self.bin=b[28+n:]
  assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==1
  self.names=tuple(g[k][0]['name'] for k in ('nodes','meshes','materials'))
  node=g['nodes'][0]
  assert node['mesh']==0 and not set(node)&set(('rotation','translation','scale','matrix','camera','skin'))
  self.origin=np.zeros(3)
  assert len(g['meshes'][0]['primitives'])==1
  self.prim=prim=g['meshes'][0]['primitives'][0]
  self.attr=attr=prim['attributes']
  self.p=self.access(attr['POSITION'])
  self.t=self.access(prim['indices']).reshape(-1,3)
  self.P=self.p[:,[0,2,1]]*np.array([1.,-1.,1.])
  self.lo,self.hi=self.P.min(0),self.P.max(0)
  self.dim=self.hi-self.lo
 def access(self,i):
  a=self.g['accessors'][i]
  components={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
  return np.frombuffer(self.view(a['bufferView']),{5126:'<f',5123:'<H',5125:'<I'}[a['componentType']],count=a['count']*components,offset=a.get('byteOffset',0)).reshape(-1,components)
 def view(self,i):
  v=self.g['bufferViews'][i]
  start=v.get('byteOffset',0)
  return self.bin[start:start+v['byteLength']]
 def shells(self):
  pos,ind=np.unique(self.P.round(5),axis=0,return_inverse=True)
  tri=ind.ravel()[self.t]
  comp=list(range(len(pos)))
  def root(i):
   while i!=comp[i]:
    comp[i]=comp[comp[i]]
    i=comp[i]
   return i
  for x,y,z in tri.tolist():
   comp[root(y)]=root(x)
   comp[root(z)]=root(x)
  return len(set(root(i) for i in range(len(pos))))
 def contact(self,axis,value,pair,bounds):
  x=self.P
  keep=np.isclose(x[:,axis],value,atol=.00001,rtol=0)
  for j,lo,hi in bounds:keep&=(x[:,j]>lo-1e-5)&(x[:,j]<hi+1e-5)
  q=x[keep]
  assert len(q), (axis,value,bounds)
  return q[:,pair].min(),q[:,pair].max()
a=Asset('refs/hall3.glb');b=Asset('out/hall3.glb')
assert a.names==b.names and np.all(a.origin==b.origin)
assert len(b.t)<=30070 and np.max(abs(b.dim/a.dim-1))<.02
assert not set(b.g)&set(('extensionsUsed','skins','animations','cameras'))
assert b.prim['material']==0 and 'targets' not in b.prim and set(b.attr)=={'POSITION','NORMAL','TEXCOORD_0'}
norm=b.access(b.attr['NORMAL'])
assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.001)
uv=b.access(b.attr['TEXCOORD_0'])
assert np.isfinite(uv).all()
q=uv[b.t]*2048
assert np.all(np.abs(np.linalg.det(q[:,1:]-q[:,:1]))>1e-9)
assert len(b.g['images'])==1 and b.g['images'][0]['mimeType']=='image/jpeg'
assert b.g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
im=Image.open(io.BytesIO(b.view(b.g['images'][0]['bufferView'])))
assert im.format=='JPEG' and im.size==(2048,2048)
# A complete UV triangle must lie inside one of the padded swatches.
flags=np.zeros(len(q),dtype=int)
for name,(x,y,w,h) in rect.items():
 good=((q.min(1)>[x+8,y+8])&(q.max(1)<[x+w-8,y+h-8])).all(axis=1)
 assert good.any(),name
 flags+=good
assert np.all(flags==1)
for f in (a,b):
 for s in (-1,1):
  v=f.contact(0,s*.765,2,[(1,-17.42,-.01)])
  assert np.allclose(v,(-.043,.043),atol=.00001),v
  v=f.contact(0,s*.765,1,[(1,-18,0),(2,-.043,.043)])
  assert np.allclose(v,(-17.978,-.022),atol=.00001),v
  v=f.contact(0,s*.78,2,[(1,-20.55,-17.6)])
  assert v[0]<=-.135+.00001 and v[1]>=1.135-.00001
 assert np.isclose(f.contact(1,-20.4,0,[(2,-.25,1.15)])[1],.8,atol=.021)
 assert np.allclose(f.contact(1,-20.36,2,[(0,-.8,.8)]),(.16,.24))
 assert np.allclose(f.contact(2,-.281,1,[(0,-.8,.8)]),(-20.6,-19.3))
 assert np.allclose(f.contact(2,0,0,[(1,.065,8.995)]),(-4.596,4.596))
 assert np.allclose(f.contact(2,.005,1,[(0,-4.6,4.6)]),(.005,.055))
# Reject any triangle projecting into the playing corridor in front of the machine.
pt=b.P[b.t]
lo=pt.min(1);hi=pt.max(1)
bad=(lo[:,0]<.76499)&(hi[:,0]>-.76499)&(lo[:,1]<-.011)&(hi[:,1]>-17.429)&(lo[:,2]<.998)&(hi[:,2]>-.1)
assert not bad.any(),np.where(bad)[0]
def triple(t):return ' × '.join(f'{x:.5f}' for x in t)
def ptstr(t):return '('+', '.join(f'{x:.5f}' for x in t)+')'
def compare(f):
 return [*f.names,ptstr(f.origin),'Identity',ptstr(f.lo),ptstr(f.hi),triple(f.dim),f'{len(f.t):,}',f'{f.shells():,}']
rows=zip(['Mesh object','Mesh data','Material','Origin (m)','Node transform','Minimum XYZ (m)','Maximum XYZ (m)','Size XYZ (m)','Triangles','Loose shells'],compare(a),compare(b))
data='\n'.join(f'| {label} | {old} | {new} |' for label,old,new in rows)
report=f"""# hall3

{len(b.t):,} triangles of 30,070. One 2048 × 2048 JPEG is embedded as base colour. The shared atlas has 8 pixels of edge padding on each side of every swatch. The image includes the wood grain, wear, highlights and shadows.

## GLB comparison

The verifier read both binary meshes and converted the coordinates to Blender XYZ. It counted connected shells after welding identical positions to five decimal places, including the individual leaves and flowers.

| Check | refs/hall3.glb | out/hall3.glb |
| --- | --- | --- |
{data}

Maximum size change is {np.max(abs(b.dim/a.dim-1))*100:.5f}%. Both use glTF +Y up and the same orientation. The export has normals and UVs, with no vertex colours, morph targets, lights, cameras or Draco compression.

The approach is at Z = 0 m and the foul strip at Z = 0.005 m. The inner rails reach X = ±0.765 m and the pit walls X = ±0.780 m. The rear stop remains at Y = −20.40 m with its bumper at −20.36 m. The catch tray is at Z = −0.281 m. The central opening is clear as in the reference. The backdrop seen through it on the sheet is only for presentation.

## Limitations

The repeating shadows on the side walkways are most noticeable from above. The basket leaves look angular in close-up. The floor has no underside.

## Rebuild

Run `node blender.mjs make.py` in the project directory. The script calls the installed Python with NumPy and Pillow for painting and sheet layout. Blender builds the mesh, exports it and renders the reimported GLB with emission.
"""
assert Image.open('out/sheet.png').width == 1600
Path('out/notes.md').write_text(report)
print(report)
