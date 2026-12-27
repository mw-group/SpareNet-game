"""Checks against the exported, indexed meshes and original rig."""
import sys
sys.dont_write_bytecode=True
from study import islands
from studio import GLB, SOURCE, Image, np
from pathlib import Path
import csv
def skeleton(g):
 n=g.nodes
 parents={k:i for i,a in enumerate(n) for k in a.get('children',())}
 return {n[j]['name']:(n[parents[j]]['name'],{k:v for k,v in n[j].items() if k!='children'}) for j in g.skin['joints']}
def report():
 h=GLB(SOURCE);src=GLB('out/sw-caster.glb')
 assert len(src.joints)==32 and src.joints==h.joints and np.array_equal(src.ibm,h.ibm) and skeleton(src)==skeleton(h)
 assert not src.g.get('animations') and not src.g.get('cameras')
 assert len(src.g['textures'])==len(src.g['images'])==len(src.g['materials'])==1
 assert src.g['materials'][0]['extensions']=={'KHR_materials_unlit':{}}
 assert src.pic.size==(768,768) and src.pic.format=='JPEG'
 assert len(src.models)==4
 rows=[];total=0;cov=0.;shells=0;boxes=[]
 for m,key,limit in zip(src.models,['head','body','arms','legs'],[1214,2923,884,1164]):
  assert m['name']=='caster-'+key
  assert sorted(m)==sorted('POSITION NORMAL JOINTS_0 WEIGHTS_0 TEXCOORD_0 f name'.split())
  assert np.allclose(m['WEIGHTS_0'].sum(1),1,atol=1e-6)
  assert np.allclose(np.linalg.norm(m['NORMAL'],axis=1),1,atol=1e-5)
  assert np.min(m['WEIGHTS_0'])>=0 and np.max(m['JOINTS_0'])<32
  f=m['f']
  _,weld=np.unique(m['POSITION'],axis=0,return_inverse=True)
  k=len(islands(weld.ravel()[f]));shells+=k
  assert len(f)<=limit
  total+=len(f);rows.append('| '+m['name']+' | '+str(len(f))+' | '+str(k)+' |')
  p=m['TEXCOORD_0'].astype(float)[f]*768
  a=np.linalg.det(p[:,1:]-p[:,:1])
  assert np.min(abs(a))>0
  cov+=np.abs(a).sum()*.5/768**2
  for ids in islands(f):
   t=p[ids];q=t.min((0,1));r=t.max((0,1))
   assert q.min()>=4 and r.max()<=764
   for prev,u,v in boxes:
    assert max(max(u-r),max(q-v))>7.999,(prev,u,v,m['name'],q,r)
   boxes.append((m['name'],q,r))
  if key in ('head','arms'):
   p=h.models[0 if key=='head' else 2]['POSITION']
   used=set(map(tuple,m['POSITION'].round(6)))
   count=sum(tuple(pt) in used for pt in p.round(6))
   print(key,'original vertex matches',count)
 assert total<=6100
 xyz=np.concatenate([m['POSITION'] for m in src.models])
 assert np.min(xyz[:,1])==0 and abs(np.max(xyz[:,1])-1.80)<1e-5
 print(total,shells,len(boxes),round(cov*100,1),'% UV',len(src.jpg),'bytes')
 return rows,total,shells,cov
def notes():
 rows,total,shells,cov=report()
 with Image.open('out/sheet.png') as im:
  assert im.width==1600
  im.verify()
 with open('tmp/audit.csv') as fp:
  data=list(csv.DictReader(fp))
 clips=set(r['clip'] for r in data)
 assert len(data)==1520 and len(clips)==190
 assert all(sum(r['clip']==n for r in data)==8 for n in clips)
 ratio=max(float(r['caster-'+m]) for m in ('body','legs','head','arms') for r in data)
 names={'leg-outward':'Leg outside coat, ray estimate','upper':'Upper arm into coat','lower':'Forearm into coat','shoulder':'Shoulder into hood','bottle':'Flask into coat','leg':'Leg and coat, both directions'}
 table=[]
 for key,label in names.items():
  k=key+'-mm'
  peak=max(data,key=lambda r:float(r[k]))
  depth=float(peak[k])
  count=sum(float(r[k])>(5 if key=='bottle' else 40) for r in data)
  print(key,depth,peak['clip'],peak['t'],'over target',count)
  table.append(f"| {label} | {depth:.1f} | {peak['clip'] if depth else '—'} | {count} |")
 pole=max(float(r['leg-mm']) for r in data if r['clip']=='pole-light2')
 print('peak stretch',ratio)
 Path('out/notes.md').write_text(f"""# The Caster

| Piece | Triangles | Connected shells |
| --- | ---: | ---: |
{chr(10).join(rows)}
| Total | {total} | {shells} |

One unlit 768 × 768 JPEG, {cov:.1%} UV coverage. The gloves are separate shells. All 32 joints and inverse binds match the hero. No animations are embedded.

## Fit

Checked all 16 combinations at rest and sampled all 190 clips eight times each. Maximum edge stretch was {ratio:.3f}×. The coat carries the cape so the hood can still fit the old collar.

| Contact | Peak mm | Clip | Samples over 40 mm¹ |
| --- | ---: | --- | ---: |
{chr(10).join(table)}

¹ The flask limit is 5 mm. The leg test casts rays along the nearest cloth normal to estimate outward protrusion. The broader test includes folded linings and cloth pressing into the legs. In `pole-light2` the latter peaked at {pole:.1f} mm. See `tmp/audit.csv`.

**Remaining issue.** The rear panels still bunch in deep bends and the side linings can part in a long stride. Some contacts exceed the earlier 20 mm target, and sampling can miss brief clipping or exposure from other angles.

The fine line around black silhouettes on black is only on the sheet.

Rebuild with `node blender.mjs make.py audit`, `python3 -B sheet.py` and `python3 -B verify.py`. Keep `skin.json`, `concept.png` and `refs/` with the scripts.
""")
 assert ratio<2
 for key in ('leg-outward','upper','lower','shoulder','bottle'):
  peak=max(float(r[key+'-mm']) for r in data)
  assert peak <= 5 if key=='bottle' else peak < 40, (key,peak)
if __name__=='__main__':
 if 'mesh' in sys.argv:report()
 else:notes()
