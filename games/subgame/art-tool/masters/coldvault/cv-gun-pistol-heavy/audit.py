from motion import *
tracks=np.load('tmp/actions.npz')
for a in tracks:
 vals=tracks[a]; ang=np.rad2deg(np.arccos(np.clip(((vals[1:,:,:3,:3]*vals[:-1,:,:3,:3]).sum((2,3))-1)*.5,-1,1)))
 q=np.unravel_index(np.argmax(ang),ang.shape)
 print(a,'max joint',ang[q].round(1),g['nodes'][q[1]]['name'],q[0], 'origin drift',np.abs(vals[-1]-vals[0]).max().round(4), 'wrist stretch mm', ((np.max(np.linalg.norm(vals[:,:,:3,3][:,[4,22]],axis=2),0)-np.array([.2911,.2903]))*1e3).round(1))
