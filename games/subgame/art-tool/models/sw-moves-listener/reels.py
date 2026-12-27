"""Review reels. Orthographic at the wall, then a moving subject seen over
a 1.8 m player's head. The last pair checks recognition against the full slab."""
import os,sys
from motion import *
from draw import capture
from PIL import Image,ImageDraw,ImageFont
import numpy as np
# Third eye is behind the player at D=2.50 m. The sightline to the
# relief passes the player above 1.80 m. The player is not part of the GLB.
cams=[(0,0,(-170,609,1140),None,2660),(-90,0,(0,837,1140),None,2560),
      (-6,25,(-148,580,955),3420,3390)]
def still(m,p,w,h,cam,ss=1,sil=False,mask=False):
 a,b,c,d,span=cam
 im=Image.fromarray(capture(p,m.F,m.UV,m.ink,w*ss,h*ss,w*ss/span,a,b,c,sil,d,np.array([1-z.get('root',0) for z in m.W]) if mask else None))
 return im if ss==1 else im.resize((w,h),Image.Resampling.LANCZOS)
def paste(bg,im,x,y):bg.paste(im,(x,y),im)
def reels(m,source,folder,ss=1):
 os.makedirs(folder,exist_ok=True)
 w,h=235,244
 for name,L in clips.items():
  bg=Image.new('RGB',(12*w,3*h),(185,181,172))
  for i,t in enumerate(np.linspace(0,L,12)):
   p=source(name,t)
   for j,cam in enumerate(cams):
    if i%2: ImageDraw.Draw(bg).rectangle((w*i,j*h,w*(i+1)-1,(j+1)*h-1),fill=(197,193,184))
    paste(bg,still(m,p,w,h,cam,ss),i*w,j*h)
  bg.save(folder+'/'+name+'.jpg',quality=96)
  print(folder,name,flush=True)
 # Silhouette with slab, its exposed figure, and the hero view at six metres
 bg=Image.new('RGB',(1560,700),(227,224,218))
 for j,cam in enumerate([cams[0],(-5,12,(-150,500,1140),6000,2730)]):
  for i,t in enumerate((0,13.5,39.6,41.5,42)):
   paste(bg,still(m,source('knock',t),312,350,cam,ss,True),312*i,350*j)
 bg.save(folder+'/shapes.png')
if __name__=='__main__':
 from asset import Asset,path
 m=Asset(path).texture()
 reels(m,m.frame,sys.argv[1] if len(sys.argv)>1 else 'tmp/r3',2)
