"""Read back and audit the final binary assets."""
import numpy as np,json,os,io,hashlib
from PIL import Image
from rig import *
from package import actions
def components(vertices,faces):
 _,remap=np.unique(np.round(vertices,6),axis=0,return_inverse=True)
 remap=remap.ravel();ids=remap[faces];p=np.arange(max(remap)+1)
 def root(i):
  while i!=p[i]:
   p[i]=p[p[i]];i=p[i]
  return i
 for a,b,c in ids:
  a=root(a);p[root(b)]=a;p[root(c)]=a
 _,sizes=np.unique([root(f[0]) for f in ids],return_counts=True)
 return len(sizes),sorted(sizes)[:5]
def verify():
 stats={};imgs=None
 for k in ['drill','cutter']:
  for vm in [True,False]:
   fn=('vm-' if vm else 'w-')+k
   obj,get,body=glb('out/'+fn)
   assert len(obj['meshes'])==len(obj['materials'])==1
   prim=obj['meshes'][0]['primitives'][0];at={k:get(v) for k,v in prim['attributes'].items()}
   f=get(prim['indices']).reshape(-1,3)
   pos=at['POSITION'];uv=at['TEXCOORD_0']
   assert min(f.ravel())==0 and max(f.ravel())==len(pos)-1 and np.isfinite(pos).all()
   assert np.all((uv>0)&(uv<1)) and 'COLOR_0' not in at
   assert abs(np.linalg.norm(at['NORMAL'],axis=1)-1).max()<1e-4
   a,b,c=uv[f].transpose(1,0,2)
   area=((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])
   assert len(f)<=({'drill':17500,'cutter':9000}[k] if vm else 7000)
   assert 'extensionsUsed' not in obj
   shells,tiny=components(pos,f)
   lens=np.ptp(pos,axis=0)[[0,2,1]]*1000
   print(fn,len(f),shells,tiny,'spans',lens,'UV zero/flip',sum(area==0),sum(area>0),'area',abs(area).sum()/2)
   stats[fn]=[len(f),shells,list(map(int,np.rint(lens)))]
   hashes=[]
   for im in obj['images']:
    v=obj['bufferViews'][im['bufferView']];off=v['byteOffset'];raw=body[off:off+v['byteLength']]
    texture=Image.open(io.BytesIO(raw))
    assert texture.size==(4096,4096) and texture.format=='JPEG' and texture.quantization[0][0]==2
    hashes.append(hashlib.sha256(raw).hexdigest())
   if imgs is None:imgs=hashes
   assert imgs==hashes
   if vm:
    assert obj['nodes'][:49]==nodes
    assert np.array_equal(get(obj['skins'][0]['inverseBindMatrices']),acc(0))
    assert len(obj['nodes'])==50 and np.allclose(at['WEIGHTS_0'].sum(axis=1),1)
    assert [q['name'] for q in obj['animations']]==list(actions)
    start=None
    for a in obj['animations']:
     name=a['name'];t=get(a['samplers'][0]['input'])
     assert abs(t[-1][0]-actions[name])<1e-6 and t[0,0]==0 and len(a['channels'])==98
     for samp in a['samplers']:
      q=get(samp['output']);assert np.isfinite(q).all()
      if q.shape[1]==4:
       assert np.allclose(np.linalg.norm(q,axis=1),1) and np.min(np.sum(q[1:]*q[:-1],axis=1))>.65
     if start is None:start=anim(a,0,get)
     if name!='draw':assert np.allclose(start,anim(a,0,get),atol=2e-6)
     if name!='away':assert np.allclose(start,anim(a,-1,get),atol=2e-6)
     if name in ('away','draw'):
      M=anim(a,0 if name=='draw' else -1,get)
      for h,r in [(obj,get),glb('refs/arms-police')[:2]]:
       xforms=M@r(h['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
       for msh in h['meshes']:
        d={k:r(v) for k,v in msh['primitives'][0]['attributes'].items()}
        w=np.einsum('ni,nijk->njk',d['WEIGHTS_0'],xforms[d['JOINTS_0']])
        p=np.einsum('nij,nj->ni',w[:,:3,:3],d['POSITION'])+w[:,:3,3]
        assert not np.any((p[:,2]>.01)&(p[:,1]>-p[:,2]*.6371)),msh['name']
   else:
    assert 'skins' not in obj and 'animations' not in obj
    assert np.min(pos[:,1])<1e-6 and np.min(pos[:,1])>=0
    if k=='drill':assert obj['nodes'][1]['name']=='drill-on' and abs(obj['nodes'][1]['translation'][2]+pos[:,2].max())<1e-6
 assert all(np.allclose(stats['w-'+k][2],stats['vm-'+k][2],rtol=.05) for k in ['cutter','drill'])
 print('identical maps',imgs)
 json.dump(stats,open('tmp/verified.json','w'))
if __name__=='__main__':verify()
