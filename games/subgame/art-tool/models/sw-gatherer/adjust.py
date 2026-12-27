from form import *
def closest(p,tri):
 a,b,c=tri.transpose((1,0,2))
 A=p-a;B=b-a;C=c-a
 n=norm(np.cross(B,C))
 k=np.ones(len(a),bool)
 candidates=[]
 for s,t in ((a,b),(b,c),(c,a)):
  v=norm(t-s)
  k &= (np.cross(t-s,p-s)*n).sum(1)>0
  candidates.append(s+v*np.clip(((p-s)*v).sum(1),0,np.linalg.norm(t-s,axis=1))[:,None])
 proj=p-n*(A*n).sum(1)[:,None]
 candidates.append(np.where(k[:,None],proj,1000))
 delta=p-np.array(candidates);d2=(delta*delta).sum(2)
 i,j=np.unravel_index(d2.argmin(),d2.shape)
 return np.sqrt(d2[i,j])*np.sign(delta[i,j]@n[j]),n[j],p-delta[i,j]
def fix(m):
 # Light volume-preserving relaxation of the two shoulders & elbow folds
 P=np.array(m.p);F=np.array(m.f);parts=np.array(m.parts)
 adj=[set() for _ in P]
 for f in F:
  for i in f:adj[i].update(f)
 for k in ('L','R'):
  region=np.unique(F[parts=='arm'+k])
  for it in range(8):
   Q=P.copy()
   for i in region:
    j=(np.where(region==i)[0][0]//16)
    if j<5 or (k=='L' and 7<=j<=14):
     nbr=list(adj[i]-{i})
     avg=P[nbr].mean(0)
     Q[i]=mix(P[i],avg,.45 if j<5 else .62)
   P=Q
 m.p=list(P)
def fit(m):
 P=m.p
 # Project accessories to stand off the actual sculpt by the radius of their cord
 def target(name):
  return P[m.f[m.parts==name]]
 def verts(name):return np.unique(m.f[m.parts==name])
 def pocket(name):
  t=target(name)
  return lambda p:closest(p,t)
 surface=pocket('mantle')
 for j in range(5):
  ix=verts('pin'+str(j))
  a=P[ix[:5]].mean(0);d=unit(P[ix[5:10]].mean(0)-a)
  P[ix]+=d*[.158,.118,.058,.19,.163][j]
  for i in range(2):
   for h in ix[:5]:
    l,n,q=surface(P[h]);P[h]=q+n*.021
 # Set the four cord corners directly beneath the underside of the peg.
  ix=ix[21:25]
  pins=target('pin'+str(j))[:35]
  for h in ix:
   for _ in range(2):
    l,n,q=closest(P[h],pins);P[h]-=(l-.009)*n
 for j in range(6):
  ix=verts('tail'+str(j))
  fun=pocket('arm'+('R' if j<3 else 'L'))
  for k,r in enumerate([.074 if j==0 else .054,.064,.075,.08,.085,.08]):
   vs=ix[k*5:k*5+5];p=P[vs].mean(0)
   l,n,q=fun(p)
   if k==0 or l<r:P[vs]+=q+r*n-p
  P[ix[-2]]=P[ix[-7:-2]].mean(0);P[ix[-1]]=P[ix[:5]].mean(0)
 ix=verts('crown').reshape(-1,6)
 for i in range(3):
  for vs in ix:
   p=P[vs].mean(0);l,n,q=surface(p)
   if l<.142 or l>.171:P[vs]+=q+n*.15-p
 for j in range(2):
  ix=verts('wisp'+str(j))
  for k,r in enumerate([.056,.081,.09,.08,.078,.072]):
   vs=ix[k*5:k*5+5];p=P[vs].mean(0)
   l,n,q=surface(p)
   if k==0 or l<r:P[vs]+=q+n*r-p
  P[ix[-1]]=P[ix[:5]].mean(0)
 m.p[:,2]-=.255*np.maximum(0,m.p[:,2]-3.45)
 m.p=list(m.p);m.f=m.f.tolist();m.uv=list(m.uv);m.coord=list(m.coord);m.names=list(m.names);m.parts=list(m.parts)
 return m.finish()
