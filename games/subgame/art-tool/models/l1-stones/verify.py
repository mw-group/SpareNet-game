"""Independent checks of the packaged binary glTF files. Also writes the delivery notes."""
from pathlib import Path
from PIL import Image
from io import BytesIO
from collections import Counter
import numpy as np
from layout import ORDER,base
from inspect_ref import read,shells
from trims import R
LIMITS=dict(zip(ORDER,[700,450,600,420,200,260,180,100,80,170,160,100,900,500,2600,60,50,40,80,50,260]))
def main():
 out=Path('out')
 assert {p.stem for p in out.glob('*.glb')}==set(ORDER)
 atlas=Path('tmp/atlas.jpg').read_bytes()
 image=Image.open(BytesIO(atlas));assert image.size==(1024,1024) and image.format=='JPEG'
 rows=[];worst=0;density=1e6
 for name in ORDER:
  v,t,st,j,b=read(out/(name+'.glb'))
  near=not name.endswith('-far')
  assert len(j['nodes'])==len(j['meshes'])==len(j['materials'])==len(j['images'])==len(j['textures'])==1
  assert j['nodes'][0]==dict(mesh=0,name='hard') and j['meshes'][0]['name']=='hard'
  assert not {'animations','cameras','lights','skins'}.intersection(j)
  mat=j['materials'][0]
  assert mat['name']=='set' and 'KHR_materials_unlit' in mat['extensions'] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
  p=j['meshes'][0]['primitives'][0]
  assert set(p['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'} and p['material']==0 and 'targets' not in p
  img=j['images'][0];assert img['mimeType']=='image/jpeg'
  view=j['bufferViews'][img['bufferView']];start=view['byteOffset']
  assert b[start:start+view['byteLength']]==atlas
  assert len(t)<=LIMITS[name] and t.max()<len(v) and np.isfinite(v).all() and np.isfinite(st).all()
  ref=read('refs/'+base(name)+'.glb')[0]
  diff=max(abs(np.ptp(v,axis=0)/np.ptp(ref,axis=0)-1))
  worst=max(diff,worst)
  assert diff<.05 and abs(v.min(0)[2]-ref.min(0)[2])<.05,(name,diff)
  q=v[t];s=st[t]*1024
  cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
  area=np.linalg.norm(cross,axis=1)
  assert min(area)>1e-8
  normal=j['accessors'][p['attributes']['NORMAL']]
  view=j['bufferViews'][normal['bufferView']]
  n=np.frombuffer(b,dtype='<f4',count=len(v)*3,offset=view['byteOffset']).reshape(-1,3)[:,[0,2,1]]
  n[:,1]*=-1
  assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4)
  assert min(np.sum(cross*n[t[:,0]],1)/area)>.999
  den=np.sqrt(abs(np.linalg.det(s[:,1:]-s[:,:1]))/area)
  if near:
   density=min(density,min(den))
   assert min(den)>=70,(name,min(den))
  covered=np.zeros(len(s),bool)
  for a,c,d,e in R.values():
   covered|=((s.min(1)>=[a+4.48,c+4.48])&(s.max(1)<=[d-4.48,e-4.48])).all(1)
  assert covered.all(),(name,s[~covered][:2])
  verts,inv=np.unique(v.round(5),axis=0,return_inverse=True)
  triangles=inv.ravel()[t]
  edges=Counter((x,y) for tri in triangles for x,y in zip(tri,np.roll(tri,-1)))
  assert max(edges.values())==1,name
  parts=shells(v,t)
  if not near:
   assert len(parts)==1 and all((y,x) in edges for x,y in edges)
   assert np.sum(cross*q[:,0])>0
  if name in ('pier','bridge','plinth','pillar'):
   z={'pier':.9,'bridge':1.75,'plinth':1.11,'pillar':4.4}[name]
   top=np.all(abs(q[:,:,2]-z)<.0001,axis=1)
   surface=cross[top,2].sum()/2
   print(name,z,'m',round(float(surface),2),'square metres')
   assert surface>{'pier':21,'bridge':40,'plinth':7,'pillar':1}[name]
  rows.append(f'| {name} | {len(t)} / {LIMITS[name]} | {len(parts)} |')
 print('Shared JPEG',len(atlas),'bytes. Largest size difference %.2f%%. Minimum near density %.2f px/m.'%(100*worst,density))
 lines=['# Valley ruins and timber','',
 'All 21 GLBs embed the same 1024 × 1024 JPEG. The unlit sheet uses a 512 × 512 reduction. Density is measured by triangle area on the full atlas. The near models reach at least 70 px/m.','',
 'The bridge deck sits at 1.75 m and the pier at 0.90 m. The sheet hides buried sections. Shells count connected pieces after welding coincident positions, including individual grass blades, leaves and thorns.','',
 '| Mesh file | Triangles / limit | Shells |','|---|---:|---:|',*rows,'',
 '## Review','',
 'The bridge switch is the most visible. Its far shell keeps the rail openings, drops two intermediate legs and simplifies the uprights. The far pier loses its middle bollard tops. The gate loses thorn and petal detail at distance. Some moss transitions on the boulders still look angular up close.','',
 'The 60 m comparison assumes 1080 pixels vertically and a 60° vertical field of view. I did not test the switch inside the game.','']
 (out/'notes.md').write_text('\n'.join(lines))
if __name__=='__main__':main()
