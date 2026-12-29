"""Contact print of the exported asset. No retouching of character renders."""
import numpy as np
from PIL import Image
from pathlib import Path
rng=np.random.default_rng(1733)
def render(name):
 return Image.open(Path('tmp',name+'.png')).convert('RGBA')
def grad(w,h,style):
 Y,X=np.mgrid[:h,:w].astype('f')
 Y/=h;X=X/w-.5
 base,wash,glow=[([104,109,112],[55,53,49],28),([82,76,72],[52,45,41],33),([89,83,80],[69,61,51],21)][style]
 a=np.array(base)+Y[...,None]*np.array(wash)
 a=a+glow*np.exp(-X**2*3.7-((Y-.58)*2.1)**2)[...,None]
 a+=rng.normal(0,1.4,(h,w,1))
 return a
def shadow(bg,x,y,rx,ry,dark):
 y0=max(0,int(y-4*ry));y1=min(len(bg),int(y+4*ry)+1)
 x0=max(0,int(x-4*rx));x1=min(bg.shape[1],int(x+4*rx)+1)
 Y,X=np.mgrid[y0:y1,x0:x1]
 bg[y0:y1,x0:x1]*=1-dark*np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)[:,:,None]
def image(a):return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def scale(im,h):
 return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)
def turn(mode):
 h=776;w=1150;bg=grad(w,h,0)
 sprites=[]
 for i in range(4):
  im=render(mode+str(i));sprites.append(scale(im.crop(im.getbbox()),716))
 gap=(w-sum(im.width for im in sprites))/5;x=gap
 pieces=[]
 for i,im in enumerate(sprites):
  y=h-36
  xc=x+im.width/2
  shadow(bg,xc,y,im.width*.58,12,.31)
  band=np.asarray(im)[-7:,:,3].max(0)>40
  for seg in np.split(np.where(band)[0],np.where(np.diff(np.where(band)[0])>10)[0]+1):
   if len(seg):shadow(bg,x+seg.mean(),y-1,len(seg)*.65,4,.65)
  pieces.append((im,round(x),y-im.height));x+=im.width+gap
 canvas=image(bg)
 for im,x,y in pieces:canvas.paste(im,(x,y),im)
 right=image(grad(1600-w,h,1))
 face=scale(render(mode+'4'),h)
 right.paste(face,((1600-w-face.width)//2-(17 if mode=='key' else 0),0),face)
 row=Image.new('RGB',(1600,h));row.paste(canvas);row.paste(right,(w,0))
 return row
def poses(start):
 h=410;bg=grad(1600,h,2);sprites=[]
 for i in range(4):
  im=render('moment'+str(i+start));im=im.crop(im.getbbox())
  im=scale(im,min(356,round(365*im.height/im.width)))
  cx=400*i+200;y=h-31
  shadow(bg,cx,y+1,max(61,im.width*.49),8,.26)
  if start+i not in [0,5]:
   band=np.where(np.asarray(im)[-5:,:,3].max(0)>48)[0]
   if len(band):shadow(bg,cx-im.width/2+band.mean(),y-1,len(band)*.74,3,.5)
  sprites.append((im,cx-im.width//2,y-im.height-(12 if start+i==0 else 0)))
 row=image(bg)
 for im,x,y in sprites:row.paste(im,(x,y),im)
 return row
sheet=Image.new('RGB',(1600,2372))
for row,y in [(turn('key'),0),(turn('diffuse'),776),(poses(0),1552),(poses(4),1962)]:sheet.paste(row,(0,y))
sheet.save('out/sheet.png')
