from stress import *
def tailor(m,D):
 if 'arms' in m.name:return
 W=wmatrix(m);N=len(W);E=m.E;P=np.c_[m.p,np.ones(N)]
 # Limit each stitch to its four most relevant bones. Neighbours supply
 # candidates where a rigid panel comes up against an articulated seam.
 votes=1.7*W.copy()
 for e in (E,E[:,::-1]):
  np.add.at(votes,e[:,0],W[e[:,1]]*.16)
 if 'body' in m.name:
  for i,(x,y,z) in enumerate(m.p):
   if z>1190 and abs(x)>100:
    k='R' if x>0 else 'L'
    for b in ('arm'+k,'shoulder'+k,'chest'):
     votes[i,bones.index(b)]+=.035
 I=np.argsort(-votes)[:,:4]
 V=np.take_along_axis(votes,I,1)>0
 w=np.take_along_axis(W,I,1)*V;w/=w.sum(1,keepdims=True)
 target=1.89
 def apply():
  m.w=[{bones[j]:float(x) for j,x in zip(ids,r) if x>1e-7} for ids,r in zip(I,w)]
 for batch in range(24):
  apply()
  S=stretch(m,D)
  peak=S.max(0)
  print('tighten',batch,round(float(peak.max()),3),int(sum(peak>1.99)),flush=True)
  if peak.max()<1.99:break
  ids=np.where(peak>1.68)[0]
  if not batch:T=np.zeros((0,len(E)),int)
  T=np.vstack([T,S.argmax(0)])
  e=E[ids]
  M=np.concatenate([D[t[ids,None,None],I[e],:3,:] for t in T])
  B=np.einsum('eabcd,ead->eabc',M,np.tile(P[e],(len(T),1,1))).reshape(len(T),len(ids),2,4,3)
  for it in range(75):
   U=np.einsum('teabc,eab->teac',B,w[e])
   dv=U[:,:,0]-U[:,:,1];L=np.linalg.norm(dv,axis=2)
   t=L.argmax(0);ii=np.arange(len(e));l=L[t,ii]
   r=(l-m.edges[ids]*target)
   j=np.where(r>.00005)[0]
   if not len(j):break
   e1=e[j];k=t[j];G=B[k,j];dv1=dv[k,j]/l[j,None]
   g=-np.einsum('eabc,ec->eab',G,dv1)
   g[:,1]*=-1
   valid=V[e1];we=w[e1]
   for _ in range(3):
    gr=(g-(g*valid).sum(2,keepdims=True)/valid.sum(2,keepdims=True).clip(min=1))*valid
    valid=valid&((gr>=0)|(we>1e-6))
   delta=gr*(r[j]/(gr**2).sum((1,2)).clip(min=.01))[:,None,None]
   delta=np.maximum(delta,-we)
   x=(we+delta);x/=x.sum(2,keepdims=True)
   dw=np.zeros_like(w)
   np.add.at(dw,e1.ravel(),(x-we).reshape(-1,4))
   w+=.99*dw/np.maximum(np.bincount(e1.ravel(),minlength=N)[:,None],1)
 apply()
def adjust(models,cache=False):
 import hashlib
 n,t,D=motions()
 for m in models:
  path=Path('tmp/'+m.name+hashlib.sha256(m.p.tobytes()+str(m.w).encode()+Path('tailor.py').read_bytes()).hexdigest()[:10]+'.json')
  if path.exists():m.w=json.loads(path.read_text());continue
  tailor(m,D)
  path.write_text(json.dumps(m.w))
if __name__=='__main__':
 models=model();adjust(models)
