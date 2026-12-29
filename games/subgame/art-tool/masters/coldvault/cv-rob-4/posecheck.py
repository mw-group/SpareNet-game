"""Check skinning and UV seam continuity at each distinct exported key time."""
import numpy as np
from verify import read,acc
def evaluate(g,b,act):
 n=len(g['skins'][0]['joints'])
 S=act['samplers']
 keys=np.unique(np.concatenate([acc(g,b,s['input']).ravel() for s in S]))
 t=np.tile([j.get('translation',[0,0,0]) for j in g['nodes'][:n]],(len(keys),1,1))
 q=np.tile([j.get('rotation',[0,0,0,1]) for j in g['nodes'][:n]],(len(keys),1,1))
 for ch in act['channels']:
  r=ch['target'];v=r['node']
  s=S[ch['sampler']]
  x=acc(g,b,s['input']).ravel();a=acc(g,b,s['output'])
  if not np.array_equal(x,keys):
   a=np.array([np.interp(keys,x,c) for c in a.T]).T
  if r['path']=='translation':t[:,v]=a
  elif r['path']=='rotation':q[:,v]=a
  else:assert r['path']=='scale' and np.allclose(a,1)
 q/=np.linalg.norm(q,axis=2,keepdims=True)
 x,y,z,w=q.transpose(2,0,1)
 M=np.zeros((len(keys),n,4,4),'f')
 M[:,:,:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]).transpose(2,3,0,1)
 M[:,:,:3,3]=t;M[:,:,3,3]=1
 for j,node in enumerate(g['nodes'][:n]):
  for s in node.get('children',[]):M[:,s]=np.einsum('nij,njk->nik',M[:,j],M[:,s])
 return np.einsum('bnij,njk->bnik',M,acc(g,b,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1))
def check():
 g,b=read('out/cv-rob-4.glb')
 transforms=np.concatenate([evaluate(g,b,a) for a in g['animations']])
 print(len(transforms),'key times across',len(g['animations']),'actions')
 for suffix in ['','-far']:
  g,b=read('out/cv-rob-4'+suffix+'.glb')
  def att(k):return np.concatenate([acc(g,b,p['attributes'][k]) for p in g['meshes'][0]['primitives']])
  W=att('WEIGHTS_0');J=att('JOINTS_0')
  P=att('POSITION');V=np.column_stack([P,np.ones(len(P),'f')])
  _,ids,reverse=np.unique(P,axis=0,return_index=True,return_inverse=True)
  dupl=ids[reverse.ravel()]
  gap=0
  for start in range(0,len(transforms),12):
   t=transforms[start:start+12,:,:3,:]
   total=0
   for j in range(4):
    mask=W[:,j]>0
    if not j:out=np.zeros((len(t),len(P),3),'f')
    out[:,mask]+=np.einsum('bnij,nj->bni',t[:,J[mask,j]],V[mask])*W[None,mask,j,None]
   assert np.isfinite(out).all()
   gap=max(gap,np.linalg.norm(out-out[:,dupl],axis=-1).max())
  print('file',suffix or 'master','largest seam gap mm',gap*1000)
  assert gap<1e-5
 return len(transforms)
if __name__=='__main__':check()
