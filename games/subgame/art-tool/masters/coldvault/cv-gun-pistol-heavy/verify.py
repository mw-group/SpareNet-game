from common import *
from motion import times
from PIL import Image
from io import BytesIO
from collections import Counter
def count(gg,bin,view):
 points=[];triangles=[];nv=0
 for m in gg['meshes']:
  if view:assert m['name'].startswith('gun-')
  for p in m['primitives']:
   assert p['material']==0
   def attr(k):return read(gg,bin,p['attributes'][k])
   v=attr('POSITION')
   q=attr('TEXCOORD_0')
   assert q.min()>=0 and q.max()<=1
   assert np.all(np.isfinite(v)) and np.all(np.isfinite(q))
   assert np.allclose(np.linalg.norm(attr('NORMAL'),axis=1),1,atol=.00005)
   assert not any(k.startswith('COLOR') for k in p['attributes'])
   if view:
    assert np.allclose(attr('WEIGHTS_0').sum(1),1)
    assert np.max(attr('JOINTS_0'))<49
   idx=read(gg,bin,p['indices']).astype(int).reshape(-1,3)
   assert idx.max()<len(v)
   triangles.extend(idx+nv);points.extend(v);nv+=len(v)
 pos,ix=np.unique(points,axis=0,return_inverse=True)
 print('dimensions in mm',np.round(np.ptp(pos,axis=0)*1000,3))
 tri=ix.ravel()[np.array(triangles)]
 edges=Counter((int(a),int(b)) for t in tri for a,b in zip(t,t[[1,2,0]]))
 assert all(c==1 and edges[(b,a)]==1 and a!=b for (a,b),c in edges.items())
 parents=list(range(len(pos)))
 def root(i):
  while parents[i]!=i:i=parents[i]
  return i
 for a,b in edges:parents[root(a)]=root(b)
 shells=len(set(root(i) for i in range(len(pos))))
 assert len(tri)<=(24000 if view else 7000)
 print('triangles and shells',len(tri),shells)
 return len(tri),shells
def tex(g,b,i):
 v=g['bufferViews'][g['images'][i]['bufferView']];j=v.get('byteOffset',0);return b[j:j+v['byteLength']]
def main():
 ar,d=glb('refs/arms-police.glb')
 g,b=glb('out/vm-pistol-heavy.glb')
 w,v=glb('out/w-pistol-heavy.glb')
 assert len(w['nodes'])==len(w['meshes'])==1 and 'skins' not in w
 assert ar['nodes'][:49]==g['nodes'][:49] and np.array_equal(read(ar,d,0),read(g,b,0))
 assert len(g['images'])==len(w['images'])==3 and g['materials']==w['materials']
 for i in range(3):
  im=tex(g,b,i)
  assert tex(w,v,i)==im
  image=Image.open(BytesIO(im));assert image.size==(4096,4096) and image.format=='JPEG'
  image.verify()
 print('maps match byte for byte, rest pose and inverse binds match')
 assert {a['name'] for a in g['animations']}==set(times)
 clips={}
 for action in g['animations']:
  n=action['name'];values=[]
  assert len(action['channels'])==98
  for s in action['samplers']:
   inp=read(g,b,s['input'])
   assert np.allclose(inp.ravel(),np.arange(times[n]+1)/30)
   o=read(g,b,s['output'])
   if o.shape[1]==4:assert np.allclose(np.linalg.norm(o,axis=1),1)
   assert np.all(np.isfinite(o))
   values.append(o)
  clips[n]=np.hstack(values)
 for n,a in clips.items():
  if n!='draw':assert np.allclose(a[0],clips['aim-idle' if n in ('aim-idle','aim-fire') else 'idle'][0])
  if n!='away':assert np.allclose(a[-1],clips['aim-idle' if n.startswith('aim-') else 'idle'][0])
 print('all 11 clips checked at 30 Hz')
 vm,vs=count(g,b,True);wm,ws=count(w,v,False)
 doc=f'''# Heavy pistol

| File | Triangles | Closed shells | Mesh objects |
| --- | ---: | ---: | ---: |
| vm-pistol-heavy.glb | {vm:,} | {vs} | {len(g['meshes'])} |
| w-pistol-heavy.glb | {wm:,} | {ws} | 1 |

The two files embed byte-identical 4096 × 4096 JPEGs at quality 95. The set includes sRGB base colour, a +Y tangent normal map and linear occlusion, roughness and metallic in R, G and B. The reference arms only appear on the sheet. The view model uses their 49 joints and inverse bind matrices, with one joint per weapon vertex.

The pistol measures about 262 × 160 × 41 mm. No previous pistol was supplied for a size comparison. The world origin is inside the grip.

## Actions

30 frames per second. Times are seconds from clip start. Out marks full clearance of the well, in marks seating and ready marks the return to firing control. The seven-round magazine passes below frame for the swap.

| Name | Length | Loop | Out | In | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
'''
 for name,duration in times.items():
  events={'reload':(22,50,66),'reload-empty':(23,53,78),'draw':(None,None,21),'fire':(None,None,18),'aim-in':(None,None,6),'aim-fire':(None,None,21),'look':(None,None,90)}.get(name,(None,None,None))
  vals=['—' if e is None else f'{e/30:.3f}' for e in events]
  loop='yes' if name in ('idle','run','aim-idle') else 'no'
  doc+=f'| {name} | {duration/30:.2f} | {loop} | '+ ' | '.join(vals)+' |\n'
 doc+='''
The empty reload locks the slide back and releases it at 2.00 s. The muzzle and port joints are keyed to the pistol. The shot and ejection effects are left to the game.

## Remaining compromises

The shared gloves compress into one another around the thumbs. The magazine exchange reuses one mesh below frame. The smallest fasteners and grip diamonds rely on the maps and lose relief at grazing angles.

## Rebuild

From the project directory run `node blender.mjs make.py`. The source paintings and concept are kept next to the script. The model build uses Blender 5.1, the installed system Python with NumPy and Pillow, and clang++ for the ray bake.
'''
 open('out/notes.md','w').write(doc)
if __name__=='__main__':main()
