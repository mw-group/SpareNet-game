"""Flat, texture-only z-buffer views of the baked skin."""
from asset import *
from sheet import save,words,stroke,man,raster
paper=(232,227,214);cool=(212,213,202);iron=(32,38,38);oxide=(166,66,36)
def canvas(w,h,c):
 buf=np.empty((h,w,3),np.uint8);buf[:]=c;return buf
class Board:
 def __init__(self,src,texture):
  self.src=src;self.tex=texture
  m,r=src.meshes
  self.F=np.vstack((m.F,r.F+len(m.P)));self.U=np.vstack((m.U,r.U))
  self.cache={}
 def geo(self,n,t):
  key=(n,t)
  if key not in self.cache:
   ts=self.src.frames[n]
   j=np.clip(np.searchsorted(ts,t)-1,0,len(ts)-2)
   f=self.src.pose(n,(j,sat((t-ts[j])/(ts[j+1]-ts[j]))))
   self.cache[key]=np.vstack([m.pose(f) for m in self.src.meshes])
  return self.cache[key]
 def photo(self,im,x,y,w,h,n,t,ang=0,tilt=0,ss=2,sil=False,hero=False,span=0,dist=0,axis=False):
  r=Rx(tilt)@Rz(-ang);p=self.geo(n,t)@r.T
  pt=np.array([0,-2.5,0])@r.T;top=pt+1.8*r[:,2]
  if dist:
   den=np.maximum(.18,1+(p[:,1]+.3)/dist)
   p[:,[0,2]]/=den[:,None]
  q=np.column_stack([p[:,0],-p[:,2],-p[:,1]])
  a,b=q.min(0),q.max(0)
  if hero:
   a[:2]=np.minimum(a[:2],pt[[0,2]]*[1,-1]-.25);b[:2]=np.maximum(b[:2],pt[[0,2]]*[1,-1]+.25)
  cen=(a+b)/2
  z=min((w-9)/(b[0]-a[0]),(h-12)/(b[1]-a[1]))
  if span:z=min(z,h/span)
  dx=w*.5-z*cen[0];dy=h-6-z*b[1] if not hero else h*.5-z*cen[1]
  win=im[y:y+h,x:x+w]
  if axis:
   for j in range(int(dx%z),w,max(3,round(z))):
    stroke(win,j,h-3,j,h-7,(146,144,130),.8)
  rgba=raster(q*z+[dx,dy,0],self.F,self.U,self.tex,(w,h),ss)
  win[:]=np.clip((np.array([8,9,9])*rgba[:,:,3:] if sil else rgba[:,:,:3])+(1-rgba[:,:,3:])*win,0,255)
  if hero:man(win,dx+z*pt[0],dy-z*pt[2],z*1.8*r[2,2],oxide)
 def strips(self):
  for n,T in lengths.items():
   W,H=256,336
   im=canvas(W*12,H*3+54,paper)
   im[:54]=iron;im[54+H:54+2*H]=cool
   words(im,18,18,n.upper(),17,paper)
   for j,t in enumerate(np.linspace(0,T,12)):
    x=j*W
    if j:words(im,x+W-22,25,'%.2f'%(t/30),12,paper,1)
    for i,ang in enumerate([0,90,-17]):
     self.photo(im,x,54+i*H,W,H,n,t,ang,39 if i==2 else 0,ss=2,hero=i==2)
   save('tmp/'+n+'.png',im)
 def sheet(self):
  H=347;Y0=1890
  im=canvas(1600,Y0+H*len(lengths)+14,paper)
  im[:90]=iron
  words(im,33,26,'THE STRAIGHTENER',33,paper,bold=2.9)
  words(im,1566,38,'01    /    THE RULER      +      30 FPS',14,paper,1,1.58)
  for i,(a,txt) in enumerate([(0,'FRONT'),(90,'RIGHT'),(180,'BACK'),(40,'THREE QUARTER')]):
   self.photo(im,14+312*i,99,310,763,'notice',0,a,ss=3)
   words(im,169+312*i,881,txt,13,iron,.5)
  im[90:921,1268:]=cool
  self.photo(im,1274,123,320,344,'notice',52,24,-10,ss=3,dist=6)
  self.photo(im,1274,504,320,341,'up-plumb',0,33,-8,ss=3,dist=14)
  words(im,1434,478,'06 M',12,iron,.5)
  words(im,1434,881,'14 M',12,iron,.5)
  im[921:977]=iron
  words(im,26,941,'LOCKED POSES',15,paper)
  words(im,1574,941,'09 DEG    /    00 DEG',14,paper,1)
  poses=[(n,h,i) for n,hs in holds.items() for i,h in enumerate(hs)]
  for i,(n,t,j) in enumerate(poses):
   w=1600/len(poses);x=round(i*w)
   ang=-17 if 'level' in n else 24 if 'plumb' in n else 6
   self.photo(im,x,990,int(w),326,n,t,ang,12 if "level" in n else 9,ss=3,sil=True)
   words(im,x+.5*w,1340,n.upper(),10,iron,.5,1.24)
   words(im,x+.5*w,1367,'%.2f S'%(t/30),10,oxide,.5,1.2)
  im[1410:1464]=iron
  words(im,26,1429,'SIGHT AND CONTACT',15,paper)
  words(im,1574,1429,'HIT WINDOWS IN ORANGE    /    TIME IN SECONDS',13,paper,1)
  studies=[('notice',52,8,-4,[.32,-.37,3.89],1.02),
           ('rule',45,27,3,[-.05,-2.98,.96],2.13),
           ('level',35,17,7,[1.03,-.45,1.80],2.91),
           ('up-plumb',27.3,-33,5,[-.17,-1.25,2.16],2.92)]
  for j,(name,t,a,b,c,h) in enumerate(studies):
   x=j*400
   bg=im[1464:1834,x:x+400]
   bg[:]=[(192,192,181),(205,201,190),(194,195,185),(208,204,194)][j]
   p=(self.geo(name,t)-c)@(Rx(b)@Rz(-a)).T
   q=np.column_stack((p[:,0],-p[:,2],-p[:,1]))*370/h+[200,185,0]
   rgba=raster(q,self.F,self.U,self.tex,(400,370),3)
   bg[:]=np.clip(rgba[:,:,:3]+(1-rgba[:,:,3:])*bg,0,255)
   words(im,x+200,1856,name.upper()+'   /   %.2f S'%(t/30),12,iron,.5)
  for i,(n,N) in enumerate(lengths.items()):
   y=Y0+i*H;im[y:y+H]=paper if i%2==0 else cool
   im[y:y+49]=iron
   words(im,22,y+18,'%02d'%(i+1),13,(230,147,92))
   words(im,77,y+16,n.upper(),16,paper,bold=1.8)
   words(im,1575,y+18,'%.2f S'%(N/30),13,paper,1)
   x0=405;length=980
   stroke(im,x0,y+23,x0+length,y+23,(147,150,134),1)
   for b in range(0,N+1,3):
    x=x0+length*b/N
    stroke(im,x,y+22,x,y+(15 if not b%15 else 19),paper,.85)
   for b in events.get(n,[]):
    dt=9.6 if 'level' in n else 5.4 if 'plumb' in n else 3
    stroke(im,x0+length*b/N,y+23,x0+length*(b+dt)/N,y+23,(252,149,91),6)
   for j,t in enumerate(np.linspace(0,N,12)):
    x=round(1600*j/12)
    angle=6 if n=='notice' else (41 if n=='up-level2' else -41) if 'level' in n else 21 if 'plumb' in n else (-8 if n=='rule' else 18)
    self.photo(im,x,y+54,133,H-93,n,t,angle,17 if 'level' in n else 5,ss=3,axis=True)
    words(im,x+66,y+H-24,'%.2f'%(t/30),10,iron,.5,1.13)
  save('out/sheet.png',im)
