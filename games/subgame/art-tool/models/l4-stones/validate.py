"""Check the final delivered buffers, including seams shared by the material partitions."""
from review import load, gettex, preview
import io, json, hashlib, struct
from collections import Counter
from pathlib import Path
from PIL import Image
import numpy as np
import sys

def counts(p):
 pts,ii=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
 tri=ii.reshape(-1,3)
 links=np.arange(len(pts))
 for _ in range(len(pts)):
  old=links.copy()
  np.minimum.at(links,tri,links[tri].min(axis=1)[:,None])
  links=links[links]
  if np.array_equal(old,links):break
 e=Counter((f[i-1],f[i]) for f in tri for i in range(3))
 assert max(e.values())==1,'inconsistent winding or non-manifold edge'
 boundary=[(a,b) for a,b in e if e[b,a]==0]
 return len(np.unique(links)),pts,tri,boundary

def ground(pts,tri,x,y=0):
 p=pts[tri]
 a=p[:,0,:2];b=p[:,1,:2]-a;c=p[:,2,:2]-a;d=[x,y]-a
 def det(b,c):return b[:,0]*c[:,1]-b[:,1]*c[:,0]
 area=det(b,c)
 u=det(d,c)/(area+1e-15);v=det(b,d)/(area+1e-15);w=1-u-v
 h=(p[:,:,2]*np.array([w,u,v]).T).sum(1)
 return h[(area>1e-8)&(w>=-1e-6)&(u>=-1e-6)&(v>=-1e-6)].max()

def main():
 limits=json.loads(Path('tmp/limits.json').read_text())
 atlas=None
 rows=[];dims=[];densities=[];max_error=0
 samples={'wall-long':[(-2.4,3.55),(-1.2,3.35),(0,3.55),(1.2,3.35),(2.4,3.55)],
  'wall-low':[(-1.875,1.65),(-.625,1.45),(.625,1.65),(1.875,1.45)],
  'wall-end':[(-.8,4.75),(.8,4.55)],'rock-a':[(0,2.6)],'rock-b':[(0,6.2)],'rock-c':[(0,1.1)],
  'pillar':[(0,4.46)],'gate':[(0,5.9)],'fall':[(0,9.38)]}
 actual={p.stem.removeprefix('m4-') for p in Path('out').glob('*.glb')}
 assert actual==set(limits),actual^set(limits)
 for key,limit in limits.items():
  near=key.removesuffix('-far');isfar=key!=near
  p,t,jpg,info=load(key)
  assert len(p)<=limit and t.min()>=0 and t.max()<=1,key
  assert len(info['images'])==len(info['textures'])==1
  if atlas is None:
   atlas=jpg
   im=Image.open(io.BytesIO(jpg));assert im.format=='JPEG' and im.size==(1024,1024)
  assert atlas==jpg,key
  tags={'hard':'set'}
  if near=='icicles':tags={}
  if near in ('icicles','fall'):tags['hard-light']='lit_shine'
  assert [o['name'] for o in info['nodes']]==list(tags)
  assert [m['name'] for m in info['meshes']]==list(tags)
  assert [m['name'] for m in info['materials']]==list(tags.values())
  raw=Path('out/m4-'+key+'.glb').read_bytes()
  off=28+struct.unpack_from('<I',raw,12)[0]
  for m in info['meshes']:
   prim=m['primitives'][0]
   assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
   a=info['accessors'][prim['attributes']['NORMAL']]
   view=info['bufferViews'][a['bufferView']]
   normals=np.frombuffer(raw,'<f4',count=a['count']*3,offset=off+view['byteOffset']).reshape(-1,3)
   assert np.abs(np.linalg.norm(normals,axis=1)-1).max()<.001,(key,'normals')
  b=Path('refs/m4-'+near+'.glb').read_bytes()
  ref=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
  spans=np.array([[a['min'],a['max']] for a in ref['accessors'] if a['type']=='VEC3' and 'min' in a]).reshape(-1,3)
  delta=np.abs(np.ptp(p,(0,1))/np.ptp(spans,0)[[0,2,1]]-1)
  assert delta.max()<.05 and abs(p[:,:,2].min()-spans[:,1].min())<.01,(key,delta)
  dims.append(delta.max())
  shell,pts,tri,boundary=counts(p)
  assert shell==(6 if key=='icicles' else 1),key
  if isfar or key=='icicles':
   assert not boundary and np.linalg.det(p).sum()>0,key
  elif key=='peaks':
   n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
   assert ((n[:,:2]*p[:,:,:2].mean(1)).sum(1)<0).all()
  else:
   assert np.max(pts[np.array(boundary),2])<-.05,(key,boundary)
  area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
  uvarea=np.abs(np.linalg.det((t[:,1:]-t[:,0:1])*1024))
  density=np.sqrt(uvarea/area)
  assert area.min()>1e-7 and uvarea.min()>1e-7,key
  if not isfar and key!='peaks':
   assert density.min()>=70,(key,density.min())
   densities.append(density.min())
   for x,h in samples.get(key,[]):
    err=abs(ground(pts,tri,x)-h)
    assert err<.05,(key,x,h,err)
    max_error=max(err,max_error)
  edge=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).min()
  assert edge>=.05,(key,edge)
  print('%16s  %4d/%4d  shells %s  boundary %3d   min px/m %7.2f'%(key,len(tri),limit,shell,len(boundary),density.min()))
  rows.append(f'| m4-{key} | {len(tri)} | {limit} | {shell} |')
 assert Image.open('out/sheet.png').width==1600
 print('Shared JPEG',hashlib.sha256(atlas).hexdigest())
 print('Largest extent error %.2f%%, minimum local density %.3f, largest top sample error %.4f m'%(max(dims)*100,min(densities),max_error))
 notes='''# High Pass

All 18 GLBs embed the same opaque 1024 × 1024 JPEG. The sheet shows each model twice with the atlas reduced to 512 × 512. The two mountain views look out from inside the pass.

| Model | Triangles | Limit | Shells |
| --- | ---: | ---: | ---: |
'''+'\n'.join(rows)+'''

Shells count connected surfaces after matching positions across UV and material seams. The fall has two mesh nodes sharing one rim. All six distance shells are closed. The near models that meet the ground are open underneath.

I used the solid wall-end reference as the collision boundary and set the beginning of the arch into its upper courses. The six icicles follow the written count. The old row had nine.

The gate carving softens and the crag loses some undercut at the distance switch. Repeated highlights on the ice are still visible from straight ahead. I checked rendered comparisons at 60 m scale, without the live game camera.
'''
 Path('out/notes.md').write_text(notes)
if __name__=='__main__':main()
