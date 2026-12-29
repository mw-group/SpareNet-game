from render import *
for k,n in enumerate(names):
 g=readglb('out/vm-nade-'+n+'.glb')
 ms=frames(g,'pull',13/60);base=ms[38]@np.linalg.inv(np.array(rest[38]))@np.array(G.to_4x4()) if False else ms[38]@np.array(G.to_4x4())@np.array(M.Translation(rest[38].translation))
 for nm,d,f,mat in parts(ref):
  js=d['JOINTS_0'];w=d['WEIGHTS_0'];a=(ms[js,:,:]*w[:,:,None,None]).sum(1)
  p=np.einsum('ijk,ik->ij',a[:,:3,:3],d['POSITION'])+a[:,:3,3]
  p=(p-base[:3,3])@base[:3,:3]*1000
  ii=js[np.arange(len(js)),w.argmax(1)]
  print(n,nm)
  for idx in np.unique(ii):
   if idx not in [5,6,7,19,*range(22,38)]:continue
   sel=p[ii==idx];r=np.linalg.norm(sel[:,:2],axis=1)
   print(nodes[idx]['name'],sel.mean(0).round(1),'min rad',round(min(r),1),'mean',round(r.mean(),1))
