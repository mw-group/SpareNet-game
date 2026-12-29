from verify import *
arms=readglb('refs/arms-police.glb')
vm=readglb('out/vm-mg-belt.glb')
clip=dict(frames(*vm))
for side,(a,f) in enumerate(geometry(*arms)):
 v=a['POSITION'];joint=a['JOINTS_0'];w=a['WEIGHTS_0']
 upper=(2,20)[side]
 origin=rest[upper,:3,3];axis=rest[upper,:3,1]
 cap=((v-origin)@axis<0)&(joint[:,0]==upper)&(w[:,0]>.99)
 print('shoulder',names[upper],cap.sum())
 for name,seq in clip.items():
  x=(seq[:,upper]@np.linalg.inv(rest[upper]))[:,:3]
  points=v[cap]@x[:,:,:3].transpose(0,2,1)+x[:,None,:,3]
  z=points[:,:,2]*math.tan(math.radians(32.5))
  in_frame=(abs(points[:,:,0])<=z*16/9)&(abs(points[:,:,1])<=z)
  assert not in_frame.any(),(name,np.nonzero(in_frame)[0])
print('All shoulder ends clear.')
for act in ['aim-idle','aim-fire']:
 q=clip[act][0];print(act,'muzzle',q[47,:3,3].round(4),'port',q[48,:3,3].round(4))
