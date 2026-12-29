"""Validate the actual binary files rather than the generator state."""
import os,struct,json,io,hashlib
import numpy as np
from PIL import Image
def load(path):
 b=open(path+'.glb','rb').read()
 magic,v,sz,l,kind=struct.unpack_from('<4sIII4s',b)
 assert magic==b'glTF' and sz==len(b) and v==2 and kind==b'JSON'
 return json.loads(b[20:20+l]),b[28+l:]
def raw(g,i):
 v=g[0]['bufferViews'][i];st=v.get('byteOffset',0)
 return g[1][st:st+v['byteLength']]
def acc(g,i):
 a=g[0]['accessors'][i]
 z=np.frombuffer(raw(g,a['bufferView']),{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']],offset=a.get('byteOffset',0))
 assert np.isfinite(z).all()
 return z.reshape(a['count'],-1)
def count(v,f):
 _,idx=np.unique(v,axis=0,return_inverse=True);idx=idx.ravel()
 parent=list(range(len(v)))
 def get(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]]
   i=parent[i]
  return i
 for a,b,c in idx[f]:parent[get(b)]=get(a);parent[get(c)]=get(a)
 return len(set(get(i) for i in idx))
def pose_check(g):
 j=g[0];ends={}
 assert j['nodes'][:49]==ref[0]['nodes'][:49]==gun[0]['nodes'][:49]
 ib=lambda r:acc(r,r[0]['skins'][0]['inverseBindMatrices'])
 assert np.array_equal(ib(g),ib(ref)) and np.array_equal(ib(ref),ib(gun))
 assert j['skins'][0]['joints']==ref[0]['skins'][0]['joints']
 assert len(j['animations'])==8
 for a in j['animations']:
  dur={'idle':2.5,'run':.6,'draw':.6,'pull':.6,'hold':1.,'throw':.5,'roll':.5,'away':.3}[a['name']]
  tracks={}
  for c in a['channels']:
   s=a['samplers'][c['sampler']];t=acc(g,s['input']).ravel();p=acc(g,s['output'])
   assert np.allclose(t,np.linspace(0,dur,round(60*dur)+1))
   path=c['target']['path']
   if path=='rotation':
    assert np.allclose(np.linalg.norm(p,axis=1),1,atol=1.e-5)
    assert np.all(np.sum(p[1:]*p[:-1],axis=1)>=0)
   tracks[c['target']['node'],path]=p
  assert all((i,path) in tracks for i in range(49) for path in ['translation','rotation'])
  ends[a['name']]=tracks
 for a,b in [('idle','idle'),('run','run'),('hold','hold'),('draw','idle'),('idle','run'),('idle','away'),('idle','pull'),('pull','hold'),('hold','throw'),('hold','roll'),('away','draw')]:
  for key,p in ends[a].items():
   v=ends[b][key][0];u=p[-1]
   assert np.linalg.norm(u-v)<1.e-5 or (key[1]=='rotation' and np.linalg.norm(u+v)<1.e-5),(a,b,key,u,v)
def run():
 imgs=None
 info={}
 for k,n in enumerate(['blast','smoke','stun','fire']):
  for vm in [False,True]:
   name=('vm' if vm else 'w')+'-nade-'+n
   g=load('out/'+name);j=g[0]
   assert 'cameras' not in j and 'extensionsUsed' not in j and len(j['meshes'])==1
   assert len(j['nodes'])==(50 if vm else 1)
   if vm:pose_check(g)
   else:assert not j.get('skins') and not j.get('animations')
   cur=[raw(g,i['bufferView']) for i in j['images']]
   assert len(cur)==3
   if imgs is None:
    imgs=cur
    for b in imgs:
     im=Image.open(io.BytesIO(b))
     assert im.format=='JPEG' and im.size==(4096,4096)
     t=io.BytesIO();Image.new('RGB',(8,8)).save(t,format='JPEG',quality=95)
     assert Image.open(t).quantization==im.quantization
     print(len(b),hashlib.sha256(b).hexdigest())
   assert cur==imgs
   nt=0;ns=0
   for i,pr in enumerate(j['meshes'][0]['primitives']):
    a={q:acc(g,t) for q,t in pr['attributes'].items()}
    assert 'COLOR_0' not in a and 'targets' not in pr
    assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=1e-4)
    assert np.allclose(np.linalg.norm(a['TANGENT'][:,:3],axis=1),1,atol=1e-4)
    assert (a['TEXCOORD_0']>=0).all() and (a['TEXCOORD_0']<=1).all()
    tri=acc(g,pr['indices']).reshape(-1,3);nt+=len(tri)
    p=a['POSITION'];ns+=count(p,tri)
    aa,bb,cc=p[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(bb-aa,cc-aa),axis=1)
    assert area.min()>1e-13,(name,area.min())
    if vm:
     assert a['JOINTS_0'].max()<49 and (a['WEIGHTS_0'].sum(axis=1)==1).all()
     if i==0:
      assert np.array_equal(worldUV,a['TEXCOORD_0']) and np.array_equal(worldtri,tri)
      assert np.allclose((p-p[0])*[-1,1,-1],worldp-worldp[0],atol=1.e-6)
    else:
     worldUV=a['TEXCOORD_0'];worldtri=tri;worldp=p
     assert p[:,1].min()==0
     dims=np.ptp(p,axis=0)[[0,2,1]]*1000
   assert nt<=([6000,5000,5000,6500][k] if vm else 7000)
   info[name]=dict(tris=nt,shells=ns,mm=dims.round(1).tolist())
   print(name,nt,ns,dims.round(1))
 json.dump(info,open('tmp/metrics.json','w'),indent=2)
 print('Passed material, geometry, skeleton, action timing and transition checks.')
def notes():
 from pathlib import Path
 stats=json.loads(Path('tmp/metrics.json').read_text())
 rows=[]
 for n in ['blast','smoke','stun','fire']:
  a=stats['w-nade-'+n];b=stats['vm-nade-'+n]
  dim=" × ".join(f"{x:.1f}" for x in a["mm"])
  rows.append(f"| nade-{n} | {a['tris']:,} | {b['tris']:,} | {a['shells']} / {b['shells']} | {dim} |")
 header='# Canyon Station · Throwables\n\n| Pair | World tris | View tris | World / view shells | Body and fittings, W × D × H (mm) |\n|---|---:|---:|---:|---:|\n'
 body='\n\nAll eight files embed the same three 4096 × 4096 JPEGs at quality 95, 4:4:4. Base colour includes contact shade. The tangent normal uses +Y. ORM channels are occlusion, roughness and metallic. The atlas uses 20 px gutters between charts. Shell counts weld UV splits and include the view bottle’s lit flame.\n\n**Release on throw and roll at 0.150 s** (frame 9 at 60 fps, zero based). Use the world object from that instant if the engine handles flight. Hide the view mesh after handoff to avoid drawing both. The clips include a short flight for preview. Draw and away connect the lowered pose to idle. Pull connects idle to hold. Only the sheet adds the supplied police arms.\n\n**Limitations.** No older throwable meshes were supplied, so dimensions were fitted to the police glove. I could not verify a 5% match to prior collision bounds. The amber glass is opaque. The flame is a small emissive mesh. Close inspection can show glove contact clipping, and small fittings intersect at their seats. I have not certified 1 mm clearance at every joint.\n'
 Path('out/notes.md').write_text(header+'\n'.join(rows)+body)
if __name__=='__main__':
 ref=load('refs/arms-police');gun=load('refs/vm-rifle-carbine')
 run()
 notes()
