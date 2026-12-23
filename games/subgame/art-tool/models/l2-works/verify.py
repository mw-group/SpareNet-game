from survey import *
from pathlib import Path
import io
from PIL import Image
limits=dict(mouth=1500,crane=460,gatepost=700,rail=96,lamp=260,flame=32,saw=420,board=200,sluice=380,trough=220,tub=520,**{'sluice-wheel':300,'mouth-far':110,'crane-far':60,'gatepost-far':60,'tub-full':620})
atlas=None
for n,lim in limits.items():
 name='m2-'+n+'.glb'
 P,F,j,d,get=unpack('out/'+name)
 ref=unpack('refs/'+name.replace('-far',''))[0]
 assert len(j['meshes'])==len(j['materials'])==len(j['nodes'])==len(j['images'])==1
 assert j['nodes']==[{'name':'hard-light' if n=='flame' else 'hard','mesh':0}]
 assert j['meshes'][0]['name']==j['nodes'][0]['name']
 assert len(F)<=lim and not j.keys()&{'animations','skins','cameras'}
 assert j['materials'][0]['name']==('lit_shine' if n=='flame' else 'set')
 assert set(j['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
 v=j['bufferViews'][j['images'][0]['bufferView']]
 buf=d[v['byteOffset']:v['byteOffset']+v['byteLength']]
 if atlas==None:
  atlas=buf;im=Image.open(io.BytesIO(buf));assert im.size==(1024,1024) and im.format=='JPEG'
 assert buf==atlas
 xyz=P[F]
 norm=get(1).reshape(-1,3)
 assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.001)
 assert F.max()<len(P)
 T=get(2).reshape(-1,2)[F]
 assert T.min()>0 and T.max()<1
 a,b=(T[:,1:]-T[:,0,None]).transpose(1,0,2)
 pix=abs(a[:,0]*b[:,1]-b[:,0]*a[:,1])
 areas=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
 assert areas.min()>1e-8
 den=np.sqrt(pix/areas)*1024
 size=np.ptp(P,axis=0)/np.ptp(ref,axis=0)-1
 lo=np.min(P,0)-np.min(ref,0);hi=np.max(P,0)-np.max(ref,0)
 shells=components(P,F)
 print(f'{name:23s} {len(F):4d}t  parts={len(shells):2d}  size % {np.round(size*100,1)} min {den.min():.2f} px/m, {sum(den<70)} below. {sum(den<1)} UV zeros.')
 assert np.all(abs(size)<=.05) and den.min()>1
 if not n.endswith('-far'):assert den.min()>=70
 if n.endswith('-far'):
  assert len(shells)==1 and T[:,:,0].min()>.50 and T[:,:,1].min()>.74
  _,I=np.unique(P.round(5),axis=0,return_inverse=True)
  tri=I.flatten()[F]
  edges=np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
  assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
  assert len(np.unique(edges,axis=0))==len(edges)
  assert (xyz[:,0]*np.cross(xyz[:,1],xyz[:,2])).sum()>0
 elif n in ['rail','trough']:
  frames=[np.unique(P[np.abs(P[:,1]-y)<.001][:,[0,2]],axis=0) for y in [-3,3]]
  assert np.array_equal(*frames) and not np.any(np.min(abs(xyz[:,:,1]),axis=1)>2.999)

  samples=np.c_[P[:,0],P[:,2],get(2).reshape(-1,2)]
  end_uv=[np.unique(samples[P[:,1]==y],axis=0) for y in [-3,3]]
  assert np.array_equal(*end_uv)
assert len(list(Path('out').glob('*.glb')))==16
assert Image.open('out/sheet.png').size[0]==1600
print('All checks passed, including both modular joins and identical embedded JPEGs.')
