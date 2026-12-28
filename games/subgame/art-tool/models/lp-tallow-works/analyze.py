from inspectset import *
for key in names:
 o,t,g=load('out/p-'+key+'.glb')
 for ob,m,mat,v,tri,uv in o:
  p=v[tri];area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
  edges=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2)
  u=uv[tri];u0,u1=(u[:,1]-u[:,0]).T;v0,v1=(u[:,2]-u[:,0]).T;areaUV=np.abs(u0*v1-u1*v0)*1024*1024
  print(key,m,'edges <10',sum((edges<.00999).ravel()),round(edges.min()*1000,3),'flat',sum(area<1e-9),'badUV',sum(areaUV<.001))
  if ob=='hard':
   print('shortest',p[edges.min(1).argmin()].round(3).tolist())
