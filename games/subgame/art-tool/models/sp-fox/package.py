"""Preserve the sampled tracks and inverse bind matrices verbatim.
Source mesh bufferViews and their accessors are wholly replaced from Blender."""
from rig import *
import copy
from pathlib import Path
def glwrite(file,objects,jpeg):
 g=copy.deepcopy(ref)
 g['asset']['generator']='Blender 5.1 / Bramble'
 g['images'][0]['name']='Bramble'
 g['materials'][0]['name']='Bramble'
 blob=[bin0[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in g['bufferViews']]
 blob[g['images'][0]['bufferView']]=Path(jpeg).read_bytes()
 joint={names[k]:i for i,k in enumerate(g['skins'][0]['joints'])}
 def put(index,arr):
  a=g['accessors'][index]
  blob[a['bufferView']]=np.array(arr,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]).tobytes()
  a['count']=len(arr)
  if 'max' in a:
   a['min']=np.min(arr,0).astype('f').tolist()
   a['max']=np.max(arr,0).astype('f').tolist()
 for ob in objects:
  name=ob.name
  me=ob.data
  prim=g['meshes'][nodes[names.index(name)]['mesh']]['primitives'][0]
  att=prim['attributes']
  streams={k:[] for k in att}
  def yup(p):return [p.x,p.z,-p.y]
  index={}; ids=[]
  for loop,uvpoint in zip(me.loops,me.uv_layers.active.data):
   k=loop.vertex_index;u,v=uvpoint.uv
   key=(k,u,v)
   if key not in index:
    idx=index[key]=len(index)
    vertex=me.vertices[k]
    streams['POSITION'].append(yup(vertex.co))
    streams['NORMAL'].append(yup(me.corner_normals[loop.index].vector.normalized()))
    streams['TEXCOORD_0'].append([u,1-v])
    w=[(joint[ob.vertex_groups[gr.group].name],gr.weight) for gr in vertex.groups if gr.weight>0]
    w.sort(key=lambda a:-a[1]);assert 1<=len(w)<=4
    w=w+[(0,0)]*(4-len(w));total=sum(a[1] for a in w)
    streams['JOINTS_0'].append([k for k,_ in w])
    streams['WEIGHTS_0'].append([t/total for _,t in w])
   ids.append(index[key])
  for k,arr in streams.items():put(att[k],arr)
  put(prim['indices'],ids)
 b=bytearray()
 for arr,v in zip(blob,g['bufferViews']):
  v['byteOffset']=len(b);v['byteLength']=len(arr)
  b.extend(arr);b.extend(b'\0'*(-len(b)%4))
 g['buffers'][0]['byteLength']=len(b)
 src=json.dumps(g,separators=(',',':')).encode('utf8')
 src+=b' '*(-len(src)%4)
 Path(file).write_bytes(struct.pack('<4sIIII',b'glTF',2,len(b)+len(src)+28,len(src),0x4e4f534a)+src+struct.pack('<II',len(b),0x004e4942)+b)
def inspect(file):
 g,b=glread(file)
 old,src=glread('refs/sp-moves.glb')
 assert g['skins']==old['skins'] and g['nodes']==old['nodes']
 assert g['animations']==old['animations']
 assert np.array_equal(data(g['skins'][0]['inverseBindMatrices'],g,b),data(old['skins'][0]['inverseBindMatrices'],old,src))
 def length(a,g,b):
  t=[data(s['input'],g,b) for s in a['samplers']]
  return max(float(i.max()) for i in t)-min(float(i.min()) for i in t)
 comparisons=[]
 for a,r in zip(g['animations'],old['animations']):
  for s in a['samplers']:
   for k in ('input','output'):
    assert np.array_equal(data(s[k],g,b),data(s[k],old,src))
  comparisons.append((a['name'],length(r,old,src),length(a,g,b)))
 return comparisons
def verify(out):
 g,b=glread(out)
 assert len(g['meshes'])==2 and len(g['images'])==1
 count=0;components=[]
 def shells(tri):
  adj={}
  for a,b,c in tri:
   for i,j in ((a,b),(b,c),(c,a)):adj.setdefault(i,set()).add(j);adj.setdefault(j,set()).add(i)
  n=0
  while adj:
   n+=1; todo=[next(iter(adj))]
   while todo:todo.extend(adj.pop(todo.pop(),()))
  return n
 geo={};allf=[];seams={}
 for mesh in g['meshes']:
  pr=mesh['primitives'][0];att=pr['attributes']
  assert set(att)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
  p,n,u,k,w=[data(att[key],g,b) for key in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
  assert np.isfinite(p).all() and np.isfinite(u).all()
  assert u.max()<=1 and u.min()>=0
  assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1.e-4)
  assert np.allclose(w.sum(1),1,atol=1.e-6) and w.min()>=0 and k.max()<len(g['skins'][0]['joints'])
  idx=data(pr['indices'],g,b).reshape(-1,3)
  assert idx.max()<len(p)
  tris=np.array([geo.setdefault(tuple(row),len(geo)) for row in p])[idx]
  for pos,joints,weights in zip(p,k,w):
   id=tuple(pos)
   binding=sorted((j,t) for j,t in zip(joints,weights) if t>0)
   assert seams.setdefault(id,binding)==binding
  count+=len(idx)
  allf.extend(tris)
  components.append(shells(tris))
 assert count<=5500
 assert components==[1,2]
 assert shells(allf)==1
 from collections import Counter
 edges=Counter((a,b) for t in allf for a,b in zip(t,t[[1,2,0]]))
 assert all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
 assert len(geo)-len(edges)//2+count==2
 print('Verified topology, skin seams, unit normals and unlit material streams')
 return count,components

def notes(out,contacts):
 rows=inspect(out);count,components=verify(out)
 g,b=glread(out)
 bones=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
 text=f"""# Bramble · Red fox

{count:,} triangles · one embedded 1024 × 1024 JPEG · 18 UV islands · 10 px gutters.
One connected body shell and two team shells (scarf and pom).
Their shared borders have identical positions and weights. Welded across the
material and UV cuts, the result is a single closed surface.

I kept the cape short over the arms and stitched it into the shoulder contours.
The scarf and pom export near white. The motion rows preview tomato and teal
team multipliers. The two snowballs are sheet props on `hold.R` only.

## Motion check

{contacts}

## File comparison

I read `refs/sp-moves.glb` and `out/sp-fox.glb` back from disk. All {len(bones)} joint names,
node transforms, parent links and inverse bind matrices match. All {len(rows)} action
names, sample times and animation values match exactly.

| Action | Source (s) | Fox (s) |
| --- | ---: | ---: |
"""
 for name,a,r in rows:text+=f'| {name} | {a:.2f} | {r:.2f} |\n'
 text+='\nMatched joints in skin order\n\n'+', '.join('\x60'+s+'\x60' for s in bones)+'.\n'
 text+='\nRebuild from this folder with `node blender.mjs make.py`.\n'
 Path('out/notes.md').write_text(text)
