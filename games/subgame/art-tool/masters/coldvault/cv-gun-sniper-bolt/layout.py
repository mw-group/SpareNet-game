from shape import charts
import numpy as np
from collections import defaultdict
def packing(sizes,pool):
 free=pool[:];result={}
 for name,w,h in sorted(sizes,key=lambda r:-max(r[1:])):
  options=[]
  for x,y,a,b in free:
   if w<=a and h<=b:options.append((min(a-w,b-h),max(a-w,b-h),x,y,w,h,0))
   if h<=a and w<=b:options.append((min(a-h,b-w),max(a-h,b-w),x,y,h,w,1))
  if not options:return None
  _,_,X,Y,W,H,rot=min(options);result[name]=(X,Y,rot)
  fresh=[]
  for x,y,a,b in free:
   if x>=X+W or x+a<=X or y>=Y+H or y+b<=Y:fresh.append((x,y,a,b));continue
   if x<X:fresh.append((x,y,X-x,b))
   if y<Y:fresh.append((x,y,a,Y-y))
   if X+W<x+a:fresh.append((X+W,y,x+a-X-W,b))
   if Y+H<y+b:fresh.append((x,Y+H,a,y+b-Y-H))
  free=[i for i in set(fresh) if min(i[2:])>18 and not any(i!=q and q[0]<=i[0] and q[1]<=i[1] and q[0]+q[2]>=i[0]+i[2] and q[1]+q[3]>=i[1]+i[3] for q in fresh)]
 return result
def pack(sets):
 box=defaultdict(list)
 for parts in sets:
  for ob in parts:
   for k,uv in zip(ob.keys,ob.uv):box[k].append(uv)
 for name,u in box.items():
  a=np.concatenate(u);charts[name].update(lo=a.min(0),span=np.ptp(a,axis=0))
 # Nest narrow charts between the cut-in faces below the fore-end.
 # 61.2 px/cm from the thumb web through the fore-end, a shorter
 # longitudinal run on the less visible portion behind the thumb web.
 D=6.12
 h=int(np.ceil(147*D)+20);w=int(np.ceil((700-.30*188)*D))+20
 x=int(np.ceil((333-.30*188)*D))+20;g=int(102*D)
 pool=[(0,h*2,4096,4096-h*2),(w,0,4096-w,4096),(x,h-g,4096-x,g*2)]
 faces=['chassis.side0','chassis.side1']
 for f in np.arange(1.045,.7,-.005):
  sizes=[]
  for k,c in charts.items():
   if k in faces:continue
   d=c['d']
   if k=='magazine':d=6.32
   if k=='chassis.return0-2':d=6.12
   c['scale']=max(d*f,6.1 if d>=6 else 0)
   c['size']=np.ceil(c['span']*c['scale']).astype(int)+20
   sizes.append((k,*c['size']))
  rects=packing(sizes,pool)
  if rects:break
 assert rects is not None
 print('packing factor',f,len(sizes)+2)
 for k,c in charts.items():
  if k in faces:
   c.update(x=0,y=h*faces.index(k),rot=0,flip=k==faces[0],size=(w,h),scale=D)
   continue
  x,y,rot=rects[k];c.update(x=int(x),y=int(y),rot=rot)
 for parts in sets:
  for ob in parts:
   for i,(k,uv) in enumerate(zip(ob.keys,ob.uv)):
    c=charts[k];u=(uv-c['lo'])*c['scale']+10
    if k in faces:
     u[:,0]-=.30*np.minimum(uv[:,0]+293,188)*D
     if c['flip']:u[:,1]=h-u[:,1]
    if c['rot']:u=u[:,::-1]
    ob.uv[i]=u+[c['x'],c['y']]
