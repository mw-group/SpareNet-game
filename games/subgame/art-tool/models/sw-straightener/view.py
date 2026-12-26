"""CPU rasterizer for flat unlit proofs, with a multisample z buffer."""
from tailor import *
def raster(points,faces,uv,tex,wh,ss=2,perspective=False):
 w,h=wh;w*=ss;h*=ss
 p=points[faces]*ss
 low=np.maximum(np.ceil(p[:,:,:2].min(1)-.5).astype(int),[0,0]);high=np.minimum(np.floor(p[:,:,:2].max(1)-.5).astype(int)+1,[w,h])
 wh=(high-low).clip(0);nm=wh.prod(1);nm[nm>3000000]=0
 z=np.full(w*h,-1.e9);uu=np.zeros((w*h,2))
 groups=nm.cumsum()//250000
 for g in range(groups[-1]+1):
  ids=np.where((nm>0)&(groups==g))[0]
  if not len(ids):continue
  n=nm[ids];r=np.repeat(ids,n)
  pos=np.arange(n.sum())-np.repeat(n.cumsum()-n,n)
  x=pos%wh[r,0]+low[r,0];y=pos//wh[r,0]+low[r,1]
  a=p[r,0];b=p[r,1]-a;c=p[r,2]-a
  det=b[:,0]*c[:,1]-c[:,0]*b[:,1]
  ok=abs(det)>1.e-8;det[~ok]=1
  dx=x+.5-a[:,0];dy=y+.5-a[:,1]
  t=(dx*c[:,1]-dy*c[:,0])/det;v=(dy*b[:,0]-dx*b[:,1])/det
  ok&=(t>=-1e-6)&(v>=-1e-6)&((v+t)<=1.000001)
  index=(x+y*w)[ok];Z=(a[:,2]+b[:,2]*t+c[:,2]*v)[ok]
  np.maximum.at(z,index,Z)
  keep=(Z>=z[index]);kt=r[ok][keep];u=uv[kt]
  b1,b2=t[ok][keep,None],v[ok][keep,None]
  if perspective:
   b1*=p[kt,1,2,None]/Z[keep,None]
   b2*=p[kt,2,2,None]/Z[keep,None]
  uu[index[keep]]=u[:,0]+(u[:,1]-u[:,0])*b1+(u[:,2]-u[:,0])*b2
 im=np.zeros((w*h,4),np.float32)
 sel=z>-1e8;u=uu[sel]-.5
 i,j=u.astype(int).T;f,g=(u-u.astype(int)).T
 im[sel,:3]=lerp(lerp(tex[j,i],tex[j,i+1],f[:,None]),lerp(tex[j+1,i],tex[j+1,i+1],f[:,None]),g[:,None])
 im[sel,3]=1
 return im.reshape(h//ss,ss,w//ss,ss,4).mean((1,3))
def draw(models,f,tex,w,h,angle=0,tilt=0,span=5.3,center=None,rule=True,ss=2,bg=(197,191,182),persp=None):
 rot=Rx(tilt)@Rz(-angle)
 points=[];faces=[];uv=[];i=0
 for m in models[:(2 if rule else 1)]:
  pts=m.pose(f);points.extend(pts);faces.append(m.F+i);uv.append(m.U);i+=len(pts)
 points=np.array(points)
 if center is None:center=(points.max(0)+points.min(0))*.5
 p=(points-center)@rot.T
 if persp is not None:p[:,[0,2]]*=persp/(persp+p[:,1,None])
 p=np.column_stack((p[:,0],-p[:,2],-p[:,1]))*h/span+np.array([w*.5,h*.5,0])
 im=raster(p,np.vstack(faces),np.vstack(uv),tex,(w,h),ss)
 if bg is None:return im
 return np.uint8(np.clip(im[:,:,:3]+(1-im[:,:,3:])*np.array(bg),0,255))
def preview(models,tex):
 idle=frame('idle',0);stand=frame('idle2',0)
 a=np.hstack([draw(models,idle if j==0 else stand,tex,320,880,angle,0,5.14,[.29 if j==0 else 0,0,2.475],bg=(201,196,187) if j!=4 else (15,15,15)) for j,angle in enumerate([0,45,90,135,180])])
 b=np.hstack([draw(models,stand,tex,400,500,j,0,.735,stand.p['head']+Z*.188,ss=2) for j in [0,42,90,143]])
 return np.vstack((a,b))
if __name__=='__main__':
 from PIL import Image
 models=build();tex=np.asarray(Image.open('tmp/ink.jpg'),np.float32)
 Image.fromarray(preview(models,tex)).save('tmp/review.png')
 Image.fromarray(np.hstack([draw(models,frame('walk',t),tex,330,685,65,-1,5.22,[.36,0,2.46]) for t in (0,8,14,19,28)])).save('tmp/gait.png')
