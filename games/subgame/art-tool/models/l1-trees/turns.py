from PIL import Image, ImageDraw
import numpy as np,sculpt,proof,sys
from math import *
def silhouette(s,a,W,eye):
 # radial views, and a second row actually projected from courier eye level
 P=np.asarray(s.p).copy(); P[:,2]=np.maximum(P[:,2],0)
 h=P[:,2].max();t=radians(a)
 R=np.array([[cos(t),-sin(t),0],[0,0,1],[sin(t),cos(t),0]])
 q=P@R.T
 if eye:
  dist=h*.94
  q[:,2]+=dist;q[:,1]-=1.6
  b=atan2(h*.55-1.6,dist)
  q[:,1:]=q[:,1:]@np.array([[cos(b),sin(b)],[-sin(b),cos(b)]])
  q[:,:2]/=q[:,2:]
 q=q[:,:2]*[1,-1]
 q=(q-(q.min(0)+q.max(0))*.5)*W*2.8/np.ptp(q,0).max()+W*1.5
 mask=Image.new('L',(W*3,W*3),255)
 d=ImageDraw.Draw(mask)
 for f in s.f:d.polygon([tuple(x) for x in q[list(f)]],fill=0)
 return mask.resize((W,W),Image.Resampling.LANCZOS)
if __name__=='__main__':
 ns=sys.argv[1:]
 W=192
 dst=Image.new('L',(W*8,len(ns)*2*W),255)
 for i,n in enumerate(ns):
  s=sculpt.build(n)
  for e in (0,1):
   for j in range(8):
    pic=silhouette(s,45*j,W,e)
    dst.paste(pic,(W*j,W*(2*i+e)))
 dst.save('tmp/profiles.png')
