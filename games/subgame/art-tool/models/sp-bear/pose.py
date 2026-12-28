def motion(a):
 n=1+round(max(g['accessors'][s['input']]['max'][0] for s in a['samplers'])*30)
 ts=np.zeros((n,len(names),3))
 qs=np.zeros((n,len(names),4))
 ss=np.ones_like(ts)
 for i,node in enumerate(g['nodes']):
  ts[:,i]=node.get('translation',[0,0,0])
  qs[:,i]=node.get('rotation',[0,0,0,1])
 for c in a['channels']:
  s=a['samplers'][c['sampler']]
  tar=c['target'];v=acc(s['output']);t=acc(s['input'])[:,0]*30
  dest={'translation':ts,'rotation':qs,'scale':ss}[tar['path']][:,tar['node']]
  if len(t)==n: dest[:]=v
  else:
   for j in range(dest.shape[1]):dest[:,j]=np.interp(np.arange(n),t,v[:,j])
 x,y,z,w=np.moveaxis(qs/np.linalg.norm(qs,axis=2,keepdims=True),-1,0)
 mat=np.zeros((*x.shape,4,4))
 mat[...,0,0]=1-2*(y*y+z*z);mat[...,0,1]=2*(x*y-z*w);mat[...,0,2]=2*(x*z+y*w)
 mat[...,1,0]=2*(x*y+z*w);mat[...,1,1]=1-2*(x*x+z*z);mat[...,1,2]=2*(y*z-x*w)
 mat[...,2,0]=2*(x*z-y*w);mat[...,2,1]=2*(y*z+x*w);mat[...,2,2]=1-2*(x*x+y*y)
 mat[...,:3,3]=ts;mat[...,3,3]=1;mat[...,:3,:3]*=ss[...,None,:]
 def walk(i):
  for child in g['nodes'][i].get('children',[]):
   mat[:,child]=mat[:,i]@mat[:,child]
   walk(child)
 walk(41)
 return C@mat[:,skin['joints']]@inv@C.T
poses={a['name']:motion(a) for a in g['animations']}
