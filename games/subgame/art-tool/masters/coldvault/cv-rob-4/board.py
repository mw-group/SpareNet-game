import numpy as np
from PIL import Image
def build():
 def color(c):return np.array(c,np.float32)
 board=Image.new('RGB',(1600,2170))
 rng=np.random.default_rng(1977)
 def row(kind,width,height,groups,y,top,bot):
  yy,xx=np.mgrid[:height,:width];t=yy[:,:,None]/height
  bg=color(top)*(1-t)+color(bot)*t
  bg+=np.exp(-((xx/width-.5)**2*2.8+((yy/height-.67)*1.5)**2))[:,:,None]*20
  bg+=rng.normal(size=(height,width,1))*1.05
  items=[]
  for i,at in groups:
   im=Image.open('tmp/'+kind+str(i)+'.png').convert('RGBA')
   im=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
   items.append((im,at))
   if i==4 and kind!='pose':continue
   alpha=np.asarray(im)[:,:,3]
   bottom=np.nonzero(alpha>96)[0].max()
   for x in range(0,im.width,4):
    a=np.where(alpha[:,x:x+4]>96)[0]
    if not len(a):continue
    base=a.max()
    if bottom-base>15:continue
    X=x+at
    x0=max(0,X-140);x1=min(width,X+141);y0=max(0,bottom-35);y1=min(height,bottom+35)
    dx=xx[y0:y1,x0:x1]-X;dy=yy[y0:y1,x0:x1]-base
    sh=(.016*np.exp(-((dx/72)**2+(dy/9)**2))+.105*np.exp(-((dx/13)**2+(dy/2.4)**2)))*np.exp(-.073*(bottom-base))
    bg[y0:y1,x0:x1]*=1-sh[...,None]
  panel=Image.fromarray(np.uint8(np.clip(bg,0,255)))
  for im,at in items:panel.paste(im,(at,0),im)
  board.paste(panel,(0,y))
 for j,kind in enumerate(['light','flat']):
  row(kind,1168,640,[(0,4),(1,287),(2,576),(3,868)],j*640,(87,93,97) if not j else (117,120,122),(171,162,150) if not j else (183,177,166))
  im=Image.open('tmp/'+kind+'4.png').convert('RGBA').resize((432,640),Image.Resampling.LANCZOS)
  yy,xx=np.mgrid[:640,:432]
  bg=(color([91,79,73]) if not j else color([89,96,102]))+np.exp(-((xx-200)**2+(yy-356)**2)/137000)[:,:,None]*77+rng.normal(size=(640,432,1))*.87
  sub=Image.fromarray(np.uint8(bg));sub.paste(im,(0,0),im)
  board.paste(sub,(1168,640*j))
 for i in [0,1]:
  row('pose',1600,445,[(j+i*4,j*400) for j in range(4)],1280+i*445,(95,90,89),(165,151,135))
 board.save('out/sheet.png')
if __name__=='__main__':build()
