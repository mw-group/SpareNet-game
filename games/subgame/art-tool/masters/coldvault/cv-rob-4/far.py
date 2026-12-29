from surface import *
from PIL import Image
def makefar():
 _,_,C,_,_=assemble()
 pack(C);D=distant(C)
 for n in ['color','normal','orm']:
  imgs=[Image.open('tmp/%s%d.jpg'%(n,m)) for m in [0,1]]
  out=Image.new('RGB',(1024,1024),{'normal':(128,128,255),'color':(77,47,37),'orm':(220,165,0)}[n])
  for a,b in zip(C,D):
   x,y,w,h=a['rect'];u,v,l,k=[i/4 for i in b['rect']]
   pic=imgs[a['material']].crop((x,4096-y-h,x+w,4096-y))
   xx=round(u);yy=round(1024-v-k)
   item=pic.resize((max(1,round(u+l)-xx),max(1,round(1024-v)-yy)),Image.Resampling.LANCZOS)
   tile=Image.fromarray(np.pad(np.asarray(item),((2,2),(2,2),(0,0)),mode='edge'))
   out.paste(tile,(xx-2,yy-2))
  out.save('tmp/%sfar.jpg'%n,quality=95,subsampling=0)
if __name__=='__main__':makefar()
