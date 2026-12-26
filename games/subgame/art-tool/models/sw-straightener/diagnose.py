from tailor import *
def hit(m,p=None,detail=False):
 if p is None:p=m.P
 t=p[m.F];lo=t.min(1);hi=t.max(1);A=[];J=[]
 for q in range(0,len(t),250):
  idx=(hi[q:q+250,None,0]>=lo[:,0])&(lo[q:q+250,None,0]<=hi[:,0])
  for j in [1,2]:
   idx&=(hi[q:q+250,None,j]>=lo[:,j])&(lo[q:q+250,None,j]<=hi[:,j])
  i,j=np.nonzero(idx);i+=q
  f=(j>i)&(~(m.F[i,:,None]==m.F[j,None,:]).any((1,2)))
  A.extend(i[f]);J.extend(j[f])
 a,b=t[A],t[J]
 def crosses(a,b):
  o=a-b[:,None,0];d=np.roll(a,1,axis=1)-a
  r,s=b[:,1]-b[:,0],b[:,2]-b[:,0]
  n=np.cross(r,s)
  def dot(v,w):return np.sum(v*w,axis=2)
  denom=dot(d,n[:,None]);f=-dot(o,n[:,None])/np.where(abs(denom)<1.e-12,1,denom)
  c=np.cross(d,o)
  u=dot(c,s[:,None])/np.where(abs(denom)<1.e-12,1,denom)
  v=-dot(c,r[:,None])/np.where(abs(denom)<1.e-12,1,denom)
  return ((abs(denom)>1.e-12)&(f>0)&(f<1)&(u>=0)&(v>=0)&(u+v<=1)).any(1)
 hits=np.nonzero(crosses(a,b)|crosses(b,a))[0]
 print('hits',Counter((m.tags[A[i]],m.tags[J[i]]) for i in hits))
 if detail:
  seen=Counter()
  for i in hits:
   x,y=A[i],J[i]
   pair=m.tags[x],m.tags[y]
   if seen[pair]<5:print(pair,m.F[x],m.F[y],t[x].mean(0).round(3))
   seen[pair]+=1
if __name__=='__main__':
 m,r=build()
 hit(m,detail=True)
 for pose in ['idle','walk','walk2']:
  f=frame(pose,0);hit(m,m.pose(f))
