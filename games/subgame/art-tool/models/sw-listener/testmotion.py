from flex import *
for n,length in [('listens',120),('uneasy',72),('draw',24)]:
 frames=[];prev=None;high=[]
 for i in range(length+1):
  tr=pose(n,i)
  p=skin(P,W,tr);frames.append(p)
  hits=overlap(p,F)
  if hits:
   print(n,i,len(hits),[names[k] for k in [*F[hits[0][0]],*F[hits[0][1]]]])
  if prev:
   j,r=max([(k, degrees(acos(np.clip((np.trace(tr[k][0]@prev[k][0].T)-1)/2,-1,1)))) for k in roles],key=lambda a:a[1])
   high.append((r,j,i))
  prev=tr
 print(n,'per frame',sorted(high)[-5:])
 print('max speed',np.linalg.norm(np.diff(frames,axis=0),axis=2).max(1).round().astype(int))
 print('floor',np.array(frames).min((0,1)))
