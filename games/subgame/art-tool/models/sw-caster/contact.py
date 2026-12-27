from tailor import *
import csv
n,t,D=motions()
data=list(csv.DictReader(open("tmp/audit.csv")))
def search(a,b,ta,tb):
 A=a[ta];B=b[tb]
 mi,ma=A.min(1),A.max(1);lo,hi=B.min(1),B.max(1)
 P=(mi[:,0,None]<=hi[None,:,0])&(ma[:,0,None]>=lo[None,:,0])
 for i in (1,2):
  P&=(mi[:,i,None]<=hi[None,:,i])&(ma[:,i,None]>=lo[None,:,i])
 I,J=np.where(P)
 if not len(I):return [],[]
 A=A[I];B=B[J]
 def dot(a,b):return np.einsum('...k,...k->...',a,b)
 def through(a,b):
  d=np.roll(a,1,axis=1)-a
  ad=a-b[:,0,None]
  u=b[:,1,None]-b[:,0,None];v=b[:,2,None]-b[:,0,None]
  h=np.cross(d,v)
  det=dot(u,h)
  q=np.cross(ad,u)
  r=dot(ad,h);s=dot(d,q);w=dot(v,q)
  good=(np.minimum.reduce([det*r,det*s,det*(det-r-s),det*w,det*(det-w)])>0).any(1)
  return good
 hit=through(A,B)|through(B,A)
 return I[hit],J[hit]
def test(ms,count=15,brief=False):
 h,b,a,l=ms
 top=np.argsort([-float(r['leg-mm']) for r in data])
 indices=[i for i in top if float(data[i]['leg-mm'])>0][:count]
 df=D[indices];df=np.linalg.inv(df[:,bones.index('hips')])[:,None]@df
 lb=l.f
 fb=b.f[np.isin(b.tags,'front back inset flyR flyL ventR ventL stormR stormL'.split())]
 L=deform(l.p,wmatrix(l),df)
 B=deform(b.p,wmatrix(b),df)
 ok=[];allhits=Counter();verts=Counter()
 for i,P,Q in zip(indices,L,B):
  I,J=search(P,Q,lb,fb)
  if len(I)==0:ok.append(i);continue
  li=np.unique(lb[I]);bi=np.unique(fb[J])
  verts.update(bi.tolist())
  for name,ii in [('hip',li[li<41]),('upper',li[(li>40)&((li-41)%253<48)]),('lower',li[(li>40)&((li-41)%253>=48)])]:
   if len(ii):allhits[name]+=1
  if not brief:
   print(n[i],i%8,int(float(data[i]['leg-mm'])),len(I),'pairs',li,bi)
   for pt in [li[0],li[-1]]:
    print('  leg',pt,l.p[pt].round().astype(int),P[pt].round().astype(int))
   for pt in [bi[0],bi[-1]]:
    print('  bdy',pt,b.p[pt].round().astype(int),Q[pt].round().astype(int))
 print(len(indices),len(ok),'fixed',allhits,verts.most_common(10),flush=True)
if __name__=='__main__':
 ms=model();adjust(ms);test(ms,15);test(ms,250,True)
