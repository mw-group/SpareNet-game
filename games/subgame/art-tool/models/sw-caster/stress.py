from cut import *
def wmatrix(m):
 w=np.zeros((len(m.p),len(bones)))
 for i,ww in enumerate(m.w):
  for b,v in ww.items():w[i,bones.index(b)]=v
 return w
def deform(p,w,D):
 X=w[:,:,None]*np.c_[p,np.ones(len(p))][:,None,:]
 I=np.any(w>0,0)
 return ((D[:,I,:3,:].transpose(0,2,1,3).reshape(len(D)*3,-1)@X[:,I,:].reshape(len(p),-1).T).reshape(len(D),3,-1)).transpose(0,2,1)
def stretch(m,D,detail=False):
 e=m.E
 blocks=[]
 for d in np.array_split(D,16):
  P=deform(m.p,wmatrix(m),d)
  dif=P[:,e[:,0]]-P[:,e[:,1]]
  blocks.append(np.sqrt(np.einsum('ijk,ijk->ij',dif,dif))/m.edges)
 S=np.concatenate(blocks)
 if detail:
  q=S.max(0);print('over',sum(q>2),'/',len(e),'max',q.max())
  tags=defaultdict(list)
  for ii in np.argsort(-q):
   if q[ii]<=1.98:break
   a,b=e[ii];tag=str(m.tags[np.where((m.f==a).any(1)&(m.f==b).any(1))[0][0]])
   tags[tag].append((int(a),int(b),int(m.edges[ii]),round(float(q[ii]),2),str(n[S[:,ii].argmax()])))
  for k,v in tags.items():print(k,len(v),v[:4])
 return S
if __name__=='__main__':
 n,t,D=motions()
 for m in model():stretch(m,D,True)
