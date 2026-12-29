from PIL import Image, ImageFilter
import numpy as np
def read(key):return Image.open('tmp/'+key+'.png').convert('RGBA')
def panel(w,h,col,delta=0,corner=0):
 x,y=np.meshgrid(np.linspace(-1,1,w),np.linspace(0,1,h))
 s=-delta*(y-.81)**2+3*np.sin(y*3)-corner*x*x
 bg=np.clip(np.array(col)[None,None]+s[:,:,None]+rng.normal(size=(h,w,1))*1.4,0,255)
 return Image.fromarray(bg.astype('uint8'))
def place(bg,im,x,y,shadow=True):
 w,h=im.size
 if shadow:
  # soft contact projection from the actual soles
  v=np.asarray(im)[:,:,3]/255.
  iy,ix=np.where(v>0)
  line=iy.max()
  mask=np.minimum(1,v[max(0,line-max(h//31,4)):line+1].sum(axis=0)*.21)
  offset=25
  shadow=Image.new('L',(w+offset*2,80),0)
  rows=np.arange(80)[:,None]
  src=np.exp(-((rows-40)/(h/252+1))**2)*mask[None,:]
  shadow.paste(Image.fromarray((src*255).astype(np.uint8)),(offset,0))
  for radius,k in [(13,.81),(4,.46),(1,.23)]:
   tone=shadow.filter(ImageFilter.GaussianBlur(radius)).point(lambda t:t*k)
   bg.paste((46,34,27),(x-offset,y+line-40,x+w+offset,y+line+40),tone)
 bg.paste(im,(x,y),im.getchannel('A'))
def build():
 out=Image.new('RGB',(1600,2360))
 for i,p in enumerate(('studio','albedo')):
  row=panel(1192,800,(172,173,171) if not i else (151,157,161),85,6)
  for j,cx in enumerate([174,451,717,1026]):
   im=read(p+str(j))
   im=im.resize((342,800),Image.Resampling.LANCZOS)
   place(row,im,cx-171,0)
  out.paste(row,(0,800*i))
  photo=panel(408,800,(148,132,116) if not i else (136,145,149),66,14)
  im=read(p+'4').resize(photo.size,Image.Resampling.LANCZOS)
  place(photo,im,0,0,False);out.paste(photo,(1192,800*i))
 for i in range(8):
  im=read('shot'+str(i)).resize((400,380),Image.Resampling.LANCZOS)
  tile=panel(400,380,(157,149,141) if (i%4+i//4)%2==0 else (141,143,144),62,7)
  place(tile,im,0,0,i not in (5,));out.paste(tile,(400*(i%4),1600+380*(i//4)))
 out.save('out/sheet.png')
rng=np.random.default_rng(47)
if __name__=='__main__':build()
