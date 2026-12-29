from playback import *
import form
from collections import defaultdict
def evaluate():
 for k,f in [('idle',0),('aim-idle',0),('look',24),('reload',21)]:
  depth=np.zeros((360,640));which=np.zeros((360,640),int)
  label=[];density=[];b=skeleton(k,f)
  for j,(a,i) in enumerate(list(arrays(view,V))+list(arrays(B,C))):
   v,n=pose(a,b);p=v[i].reshape(-1,3,3); t=a['TEXCOORD_0'][i].reshape(-1,3,2)*4096
   norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);ar=np.linalg.norm(norm,axis=1)
   q=p.mean(1);sel=((norm*q).sum(1)<0)&(abs(q[:,2])<q[:,1]*.84)&(abs(q[:,0])<q[:,1]*1.5)
   d=np.sqrt(abs(np.linalg.det(t[:,1:]-t[:,:1]))/np.maximum(ar,1e-12))*10
   u=p[:,:,[0,2]]*(180/.637)/np.maximum(.005,p[:,:,1:2])+[320,180]
   name=view['meshes'][j]['name'][4:] if j<len(view['meshes']) else 'arms'
   base=len(label)
   label+=[name]*len(p);density.extend(d)
   for h in np.where(sel)[0]:
    l=u[h];x0,y0=np.maximum(np.ceil(l.min(0)).astype(int),0);x1,y1=np.minimum(np.floor(l.max(0)).astype(int)+1,[640,360])
    if x0>=x1 or y0>=y1:continue
    (x,y),(a1,b1),(c,e)=l;A=a1-x;B1=b1-y;C1=c-x;E=e-y;det=A*E-C1*B1
    X=np.arange(x0,x1)[None,:]-x;Y=np.arange(y0,y1)[:,None]-y
    r=(X*E-Y*C1)/det;s=(Y*A-X*B1)/det
    z=(1-r-s)/p[h,0,1]+r/p[h,1,1]+s/p[h,2,1]
    area=depth[y0:y1,x0:x1];win=(r>=0)&(s>=0)&(r+s<=1)&(z>area)
    area[win]=z[win];which[y0:y1,x0:x1][win]=base+h
  label=np.array(label)[which[depth>0]];d=np.array(density)[which[depth>0]]
  print(k)
  for name in sorted(set(label)):
   m=d[label==name]
   if len(m)>100 and name!='arms':print(name,len(m),np.percentile(m,[5,50,95]).round(1),int(100*(m<60).mean()))
if __name__=='__main__':evaluate()
