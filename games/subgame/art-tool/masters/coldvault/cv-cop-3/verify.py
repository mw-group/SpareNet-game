"""Read the exported bytes back from disk and compare to the supplied source, including sampler data."""
from pathlib import Path
from package_glb import glb,viewbytes
from PIL import Image
import numpy as np,io,json
from collections import Counter
def array(model,idx):
 g,b=model;a=g['accessors'][idx];n={'MAT4':16,'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
 return np.frombuffer(viewbytes(g,b,a['bufferView']),dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=n*a['count'],offset=a.get('byteOffset',0)).reshape(-1,n)
def bones(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
def lengths(model):
 result={}
 for a in model[0].get('animations',[]):
  times=[array(model,s['input']) for s in a['samplers']]
  result[a['name']]=float(max(t.max() for t in times)-min(t.min() for t in times))
 return result
def shells(p,t):
 # Geometric connectivity after identifying UV and shader splits.
 _,ids=np.unique(p,axis=0,return_inverse=True)
 par=np.arange(len(p))
 def find(k):
  while par[k]!=k:par[k]=par[par[k]];k=par[k]
  return k
 f=ids.ravel()[t]
 for i,j,k in f:
  r=find(i);par[find(j)]=r;par[find(k)]=r
 return Counter(find(a) for a in f[:,0])
def verify(m,ref,far):
 g,b=m
 assert bones(g)==bones(ref[0]) and g['nodes']==ref[0]['nodes']
 assert np.array_equal(array(m,g['skins'][0]['inverseBindMatrices']),array(ref,ref[0]['skins'][0]['inverseBindMatrices']))
 if far:assert not lengths(m)
 else:
  assert lengths(m)==lengths(ref)
  for a,other in zip(g['animations'],ref[0]['animations']):
   assert a['channels']==other['channels'] and a['name']==other['name']
   for s,t in zip(a['samplers'],other['samplers']):
    for k in ('input','output'):assert np.array_equal(array(m,s[k]),array(ref,t[k]))
 expected=1024 if far else 4096
 assert len(g['images'])==(3 if far else 6)
 for i in g['images']:
  image=Image.open(io.BytesIO(viewbytes(g,b,i['bufferView'])))
  assert image.size==(expected,expected) and image.format=='JPEG'
  assert image.quantization[0][:4]==[2,1,1,2]
  image.verify()
 assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body'
 V=[];T=[];count=0
 for p in g['meshes'][0]['primitives']:
  assert 'targets' not in p and 'extensions' not in p
  A={k:array(m,i) for k,i in p['attributes'].items()}
  assert set(A)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
  assert all(np.isfinite(v).all() for v in A.values())
  assert np.allclose(A['WEIGHTS_0'].sum(1),1.,atol=1e-5)
  assert A['JOINTS_0'].max()<len(bones(g))
  print('normals',np.linalg.norm(A['NORMAL'],axis=1).min(),'uv',A['TEXCOORD_0'].min(),A['TEXCOORD_0'].max())
  f=array(m,p['indices']).reshape(-1,3).astype(int);v=A['POSITION']
  assert f.max()<len(v)
  T.append(count+f);V.append(v);count+=len(v)
 P=np.vstack(V);F=np.vstack(T)
 assert len(F)<=(9000 if far else 40000)
 C=shells(P,F)
 tri=P[F];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
 print('faces',len(F),'shells',len(C),C.most_common(4),'bounds',P.min(0),P.max(0),'zero area',np.sum(area<1.e-12))
 return len(F),len(C),C.most_common(1)[0][1],P.min(0)[1],P.max(0)[1]
def run():
 ref=glb('refs/cv-moves.glb');m=glb('out/cv-cop-3.glb');far=glb('out/cv-cop-3-far.glb')
 a,b,c,base,top=verify(m,ref,False)
 d,e,h,low,high=verify(far,ref,True)
 N=len(bones(m[0]));M=len(lengths(m))
 fit=json.loads(Path('tmp/fit.json').read_text())
 clearance=max(fit['results'].values())
 assert clearance<=20 and abs(low)<1.e-5 and abs(base)<1.e-5
 text=f"""# Marksman · CV COP 3

| File | Triangles | Loose shells | Embedded maps |
| --- | ---: | ---: | --- |
| cv-cop-3.glb | {a:,} | {b} | body and head, 3 × 4096² each |
| cv-cop-3-far.glb | {d:,} | {e} | body, 3 × 1024² |

Shells count connected surfaces after welding exact UV and material splits. The main surface runs from the soles through the fingers to the crown ({c:,} triangles). Hardware, straps, pockets and laces account for the separate pieces. The figure is 1.78 m to the crown and {top:.3f} m over the headset. Both exports use metres and Y up.

The maps are sRGB base color, +Y tangent normal and packed linear occlusion / roughness / metallic in RGB. All are JPEG quality 95. Wear uses high-surface curvature and finite-distance contact shading.

## Rig check

`verify.py` compared the exported binary files with `refs/cv-moves.glb`. Both match all {N} joint names, hierarchy, rest transforms and inverse bind matrices. All {M} action names and durations match on the master. The largest duration difference is 0 seconds. The channel targets, times and values also match sample for sample. The far file has no animations.

## Review

Two frames per action were inspected with a temporary rifle on `hold.R`. The rifle appears only in previews. The bottom rows show run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order.

Across {fit['samples']:,} frames at 60 Hz, the deepest measured strap or webbing vertex inside the vest was {clearance:.1f} mm. This nearest-surface check does not certify every 4 mm clearance or every layer contact.

The inner elbow and trouser seat still compress in extreme poses. Eye detail relies on the color projection.
"""
 Path('out/notes.md').write_text(text)
if __name__=='__main__':run()
