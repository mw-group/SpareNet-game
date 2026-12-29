import numpy as np,pickle
def relax(d):
 uv=d['uv']
 v,index=np.unique(uv.reshape(-1,2),axis=0,return_inverse=True)
 index=index.reshape(-1,3);start=v.copy()
 f=d['v'][d['f']]
 tri=np.linalg.norm(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]),axis=1)
 for k in range(600):
  x=v[index];a=x[:,1]-x[:,0];b=x[:,2]-x[:,0]
  error=(a[:,0]*b[:,1]-a[:,1]*b[:,0])+np.clip(tri*1.25,.008,.45)
  mask=np.where(error>0)[0]
  if len(mask)==0:break
  pts=x[mask];g=np.roll(pts,2,axis=1)-np.roll(pts,1,axis=1);g=g[:,:,::-1].copy();g[:,:,1]*=-1
  step=(error[mask]+.0015)/np.sum(g*g,(1,2))
  np.add.at(v,index[mask],g*step[:,None,None]*(-.73))
 if k:print(d['name'],k,len(mask),np.max(abs(v-start)))
 assert np.isfinite(v).all() and np.max(abs(v-start))<7
 d["uv"]=v[index]
def fixuv():
 P=pickle.load(open('tmp/world.pkl','rb'))
 for d in P:relax(d)
 pickle.dump(P,open('tmp/world.pkl','wb'),protocol=4)
if __name__=='__main__':fixuv()
