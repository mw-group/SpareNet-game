import numpy as np,sys
for fn in sys.argv[1:]:
 a=np.load('tmp/'+fn+'.npz')
 for n in a:
  v=a[n].reshape(-1,3,12)
  p=v[:,:,:3]
  u=v[:,:,6:8]*4096
  du=u[:,1:]-u[:,:1]
  area=np.linalg.det(du);vis={}
  for j,t in enumerate(u.tolist()):
   for k in (0,1,2):
    edge=tuple(sorted((tuple(t[k]),tuple(t[k-1]))))
    if edge in vis:
     q=vis[edge]
     if area[j]*area[q]<0:print(n,j,q,area[j],area[q],str(p[j].mean(0).round(2)))
    vis[edge]=j
