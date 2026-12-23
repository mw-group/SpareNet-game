from inspect_mesh import *
def check(name,fn):
 sh.start();fn()
 v=np.array(sh.verts);f=np.array([a for a,b in sh.tris])
 p=parts(v,f); c=np.zeros(len(v),int)
 for i,(points,_) in enumerate(p):
  S={tuple(x) for x in points}
  for j,x in enumerate(v.round(5)):
   if tuple(x) in S:c[j]=i
 print(name, 'volumes',end=' ')
 for l in range(len(p)):
  a,b,d=v[f[c[f[:,0]]==l]].transpose(1,0,2);print(round(float(((np.cross(a,b)*d).sum())/6),4),end=' ')
 print()
 T=v[f];e=np.array(list({tuple(sorted([a,b])) for t in f for a,b in zip(t,np.roll(t,-1))}));A,B=v[e].transpose(1,0,2)
 b,a=np.where(((T.min(1)[:,None]<=np.maximum(A,B)) & (T.max(1)[:,None]>=np.minimum(A,B))).all(-1))
 match=~np.any(f[b,:,None]==e[a,None,:],axis=(1,2));a=a[match];b=b[match]
 X,Y,Z=T[b].transpose(1,0,2);M=np.stack((B[a]-A[a],X-Y,X-Z),axis=-1)
 nz=abs(np.linalg.det(M))>1e-10;L=np.linalg.solve(M[nz],(X-A[a])[nz,:,None])[:,:,0]
 t,u,w=L.T; hit=np.minimum.reduce((t,1-t,u,w,1-u-w))>1e-5
 ai,bi=a[nz][hit],b[nz][hit]
 print(Counter((min(c[e[i,0]],c[f[j,0]]).item(),max(c[e[i,0]],c[f[j,0]]).item()) for i,j in zip(ai,bi)))
 for i,j in list(zip(ai,bi))[:5]:
  if c[e[i,0]]==c[f[j,0]]:print(j,[k[0] for k in sh.tris[j][1]][0],v[e[i]].round(2).tolist(),T[j].round(2).tolist())
if __name__=='__main__':
 for name in sys.argv[1:] or 'boat oar stake buoy roll trap tidepost net jetty wreck jetty_far wreck_far'.split():
  check(name,getattr(sh,name))
