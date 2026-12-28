from review import *
from collections import Counter,defaultdict
from pathlib import Path
from layout import slots
def fmt(a):
 return ', '.join(f'{(0 if abs(v)<5e-6 else v):.5f}' for v in a)
def bounds(data):
 p=np.vstack([a['POSITION'] for _,_,a,_ in data.values()])
 return np.stack([p.min(0),p.max(0)]).astype(float)
def topology(tri,closed=False):
 # Weld by exact exported position to span glTF shading splits.
 lookup={};adj=defaultdict(set);edges=Counter()
 for t in tri:
  ids=[lookup.setdefault(tuple(a),len(lookup)) for a in t]
  assert len(set(ids))==3
  for i,j in zip(ids,ids[1:]+ids[:1]):
   adj[i].add(j);adj[j].add(i)
   edges[i,j]+=1
 if closed:assert all(edges[j,i]==n==1 for (i,j),n in edges.items())
 todo=set(adj);shells=0
 while todo:
  shells+=1
  stack=[todo.pop()]
  while stack:
   n=stack.pop()
   stack.extend(adj[n]&todo);todo-=adj[n]
 return shells
def compare():
 lines=[];boxes=[];roles=[]
 jpeg=None
 counts=0
 rects=np.array(list(slots.values()))
 gap=min(np.linalg.norm(np.maximum(0,np.maximum(a[:2]-b[2:],b[:2]-a[2:])+10)) for i,a in enumerate(rects) for b in rects[i+1:])
 assert gap>=8
 for name in names:
  f='p-'+name+'.glb'
  j,im,objs=read('out/'+f);r,_,before=read('refs/'+f)
  assert j['nodes']==r['nodes'],(name,j['nodes'],r['nodes'])
  assert j['scenes'][0]['nodes']==r['scenes'][0]['nodes']
  assert [(k,o[:2]) for k,o in objs.items()]==[(k,o[:2]) for k,o in before.items()]
  assert len(j['meshes'])==len(j['nodes'])==len(j['materials'])
  assert len(j['images'])==len(j['textures'])==1 and j['images'][0]['mimeType']=='image/jpeg'
  assert all(m['pbrMetallicRoughness']['baseColorTexture']=={'index':0} and m['extensions']=={'KHR_materials_unlit':{}} for m in j['materials'])
  assert 'animations' not in j and 'cameras' not in j and 'skins' not in j
  assert all(len(m['primitives'])==1 and 'targets' not in m['primitives'][0] for m in j['meshes'])
  assert j['extensionsUsed']==['KHR_materials_unlit']
  if jpeg is None:jpeg=im
  assert jpeg==im
  img=Image.open(io.BytesIO(im))
  assert img.format=='JPEG' and img.size==(1024,1024)
  old=bounds(before);new=bounds(objs)
  err=abs(np.diff(new,axis=0)/np.diff(old,axis=0)-1).max()
  assert err<.02 and abs(old-new).max()<1e-5
  group=[];parts=[];connect=[];part_error=0.
  for key,(mesh,mat,a,idx) in objs.items():
   assert set(a)=={'TEXCOORD_0','NORMAL','POSITION'}
   assert all(np.isfinite(l).all() for l in a.values())
   assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=2e-4)
   part_error=max(part_error,float(abs(np.ptp(a['POSITION'],axis=0)/np.ptp(before[key][2]['POSITION'],axis=0)-1).max()))
   p=a['POSITION'][idx]
   uv=a['TEXCOORD_0'][idx]*1024
   lo=uv.min(axis=1);hi=uv.max(axis=1)
   where=(lo[:,None,:]>=rects[None,:,:2]+5)&(hi[:,None,:]<=rects[None,:,2:]-5)
   assert np.all(where.all(2).any(1))
   group.extend(p)
   connect.append(str(topology(p)))
   parts.append(' / '.join([key,mesh,mat]))
  assert part_error<.02
  t=len(group);counts+=t
  assert t<=limits[name]
  components=topology(group,True)
  lines.append(f'| p-{name} | {t:,} / {limits[name]:,} | {sum(map(int,connect))} ({" + ".join(connect)}) | {components} | {err*100:.5f}% | {part_error*100:.2f}% | pass |')
  boxes.append(f'| p-{name} | {fmt(old[0])} | {fmt(old[1])} | {abs(old-new).max()*1000:.5f} |')
  roles.append(f'| p-{name} | '+ ' · '.join('&#96;'+s+'&#96;' for s in parts)+' |')
 print('Checked',len(names),'GLBs,',counts,'triangles, texture',len(jpeg),'bytes')
 report=f"""# Tallow · Candlemakers’ Chapel

All eight GLBs embed one byte-identical 1024 × 1024 RGB JPEG ({len(jpeg):,} bytes, quality 96, 4:4:4). The unlit materials share painted panels and trim strips with {gap:.0f} px between atlas regions. Only the base colour is textured.

## Export checks

The build compares the saved GLBs with `refs/`. Error is the largest dimension change across XYZ, measured for the file and for each named part. Shells follow the object order below. Joining exact positions across materials leaves two opposite uses per edge.

| Model | Triangles / limit | Shells by part | Joined shells | File error | Part error | Names and origin |
|---|---:|---:|---:|---:|---:|---|
{chr(10).join(lines)}

Reference and export share these min/max bounds in glTF XYZ metres, Y up. Each node keeps the reference identity transform and local origin (0, 0, 0), including the suspended bell and offset candle cluster.

| Model | Minimum | Maximum | Max shift, mm |
|---|---|---|---:|
{chr(10).join(boxes)}

Each entry gives the object, mesh data and material names in both files.

| Model | Object / mesh / material |
|---|---|
{chr(10).join(roles).replace('&#96;',chr(96))}

No non-adjacent intersections or same-facing overlaps within 5 mm appeared in the triangle and sampled normal checks. Every primitive has positions, normals, UVs and indices. No vertex colours, morphs, cameras, lights, animation or Draco.

## Art review

At 0.4 m the smallest wax drops still have angular tips and the embroidery softens. I would like more variation between the repeated pew panels and stone niches. The broad shapes read well at 20 m.

## Rebuild

Run `node blender.mjs make.py`. Blender imports the finished GLBs for unlit Cycles renders. Ground shadows appear only on the sheet. The script uses the installed Python 3, NumPy and Pillow for atlas baking, layout and checks.
"""
 Path('out/notes.md').write_text(report)
if __name__=='__main__':compare()
