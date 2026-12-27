from reader import *
import gestures
gl=File('out/sw-moves-hands.glb')
m=gl.meshes[0]
tag=np.array(list(bones))[m['W'].argmax(1)]
start=gl.pose('receive',0)
normal=start.rot('handL').T@start.world['gripL']
for t in np.arange(24,37.5,.5):
 f=gestures.pose('receive',t,start)
 vtx=points(m,f)
 rel=(vtx-f.pos('gripL'))@f.rot('handL')@normal
 p=rel[(~np.isin(tag,['fingersL','handL'])) & (np.linalg.norm(rel,axis=1)<.34)]
 possible=[]
 for swing in range(101):
    q=p@lean(swing)
    z=np.maximum(np.linalg.norm(q[:,:2],axis=1)-.28,.068-q[:,2]).min()
    possible.append(z)
 print(t,'max margin',round(max(possible)*1000),'at',np.argmax(possible),'range',np.where(np.array(possible)>.008)[0].tolist()[::3])
