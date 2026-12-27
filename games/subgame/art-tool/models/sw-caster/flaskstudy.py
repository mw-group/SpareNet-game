from tailor import *
def sphere(m,D):
 # conservative spherical envelope of the belly of the flask
 n,t,_=motions()
 sel=m.f[np.isin(m.tags,['back','ventL','ventR','stormL','stormR','inset','front'])]
 ix,sub=np.unique(sel,return_inverse=True);sub=sub.reshape(-1,3)
 clips=[]
 for batch in np.array_split(np.arange(len(n)),35):
  G=np.linalg.inv(D[batch,-1:])@D[batch]
  P=deform(m.p[ix],wmatrix(m)[ix],G)-vec(-125,-178,905)
  p=P[:,sub]
  keep=np.all((p.min(2)<60)&(p.max(2)>-60),axis=2)
  if not np.any(keep):continue
  j,k=np.where(keep)
  a,b,c=p[j,k].transpose(1,0,2)
  def dot(a,b):return (a*b).sum(1)
  def edge(a,b):
   d=b-a;r=np.clip(-dot(a,d)/dot(d,d),0,1)
   return np.linalg.norm(a+r[:,None]*d,axis=1)
  N=np.cross(b-a,c-a)
  ok=(dot(N,np.cross(a,b))>=0)&(dot(N,np.cross(b,c))>=0)&(dot(N,np.cross(c,a))>=0)
  d=np.where(ok,abs(dot(a,N))/np.linalg.norm(N,axis=1),np.minimum(edge(a,b),np.minimum(edge(a,c),edge(b,c))))
  for h in np.where(d<57)[0]:clips.append((round(float(d[h]),1),str(n[batch[j[h]]]),int(batch[j[h]]%8),sel[k[h]].tolist()))
 return sorted(clips)
if __name__=='__main__':
 n,t,D=motions();m=model()[1];adjust([m]);res=sphere(m,D);print(len(res),Counter(s[1] for s in res));print(res[:10])
