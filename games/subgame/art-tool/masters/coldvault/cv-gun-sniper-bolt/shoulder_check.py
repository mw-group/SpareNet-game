"""Check that the backs of both uniform sleeves stay out of the 65 degree frustum."""
from motion import GL,arms,bind,inv,frames,mats,C
import numpy as np

vm=GL('out/vm-sniper-bolt.glb')
slope=np.tan(np.deg2rad(32.5))
for k,mesh in zip([2,20],arms.j['meshes']):
 attr=mesh['primitives'][0]['attributes']
 xyz=arms.arr(attr['POSITION'])@C.T*1000
 # The shoulder opening and the proximal 60 mm of the sleeve.
 axis=bind[k+1,:3,3]-bind[k,:3,3];axis/=np.linalg.norm(axis)
 ids=((xyz-bind[k,:3,3])@axis)<60
 pts=xyz[ids];w=arms.arr(attr['WEIGHTS_0'])[ids];j=arms.arr(attr['JOINTS_0'])[ids]
 nearest=-1e6
 for n,length in frames.items():
  for f in range(length+1):
   transform=(mats(vm,n,f)@inv)[j]
   v=np.einsum('ijkm,ij,im->ik',transform,w,np.column_stack((pts,np.ones(len(pts)))))
   x,y,z=v[:,:3].T
   val=np.minimum.reduce([y-6,y*slope*16/9-abs(x),y*slope-abs(z)])
   nearest=max(nearest,val.max())
   assert not (val>=0).any(),(n,f,k)
 print(mesh['name'],len(pts),'shoulder vertices, frustum margin',round(-nearest,1),'mm')
