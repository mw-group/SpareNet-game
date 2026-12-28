import numpy as np, struct,json
f=open('refs/hall3.glb','rb').read()
l=struct.unpack('<I',f[12:16])[0]
b=f[28+l:]
p,n,c=[np.frombuffer(b[i*493656:(i+1)*493656],'<f4').reshape(-1,3) for i in range(3)]
p=p[:,[0,2,1]].copy()
p[:,1]*=-1
t=np.frombuffer(b[1480968:],'<u2').reshape(-1,3)
tri=p[t]
a=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=-1)*.5
def color(col):return bytes((np.where(col<.00313,col*12.92,1.055*col**(1/2.4)-.055)*255+.5).astype('uint8')).hex()
if __name__=='__main__':
 print('colors',len(np.unique(c,axis=0)))
 for i in a.argsort()[::-1][:45]:
  print('%6.2f'%a[i],color(c[t[i,0]]), tri[i].min(0).round(4),tri[i].max(0).round(4))
def shells():
 v,idx=np.unique(p.round(5),return_inverse=True,axis=0)
 idx=idx.ravel()
 group=np.arange(len(v))
 for i,j,k in idx[t]:
  group[group==group[j]]=group[i]
  group[group==group[k]]=group[i]
 g=group[idx]
 for i in np.unique(g):
  x=p[g==i]
  yield x.min(0),x.max(0),color(c[g==i].mean(0)),x
