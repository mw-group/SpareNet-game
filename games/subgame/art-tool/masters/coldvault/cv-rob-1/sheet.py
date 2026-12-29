from PIL import Image
import numpy as np
rng=np.random.default_rng(891)
def background(w,h,top,mid,bottom):
 t=np.linspace(0,1,h)[:,None];x=np.linspace(-1,1,w)[None,:]
 f=(np.clip(t*1.53,0,1)*.87+.13*np.sin(t*3))[...,None]
 g=(1/(1+np.exp(-(t-.847)*24)))[...,None]
 a=(1-f)*np.array(top)+f*np.array(mid)
 a=a*(1-g)+g*np.array(bottom)
 return a-5*(x*x)[...,None]+rng.normal(0,1.1,(h,w,1))
def to_img(p):return Image.fromarray(np.clip(p,0,255).astype('uint8'))
canvas=Image.new('RGB',(1600,2320))
for j,k in enumerate(['hero','flat']):
 panel=background(1150,760,(96,104,109),(171,174,173),(141,139,135)) if j==0 else background(1150,760,(135,140,142),(192,193,190),(167,165,162))
 x,y=np.meshgrid(np.arange(1150),np.arange(760))
 xx=[163,444,700,991]
 for i,c in enumerate(xx):
  if i==1:c-=20
  for w,h,offset,amount in [(103,12,0,.31),(126,37,0,.11),(32,6,-64,.45),(32,6,64,.45)]:
   if i==1 and offset:offset=offset*.34
   if i==3 and offset:offset=offset*.81
   panel*=1-amount*np.exp(-((x-c-offset)/w)**2-((y-724)/h)**2)[...,None]
 bg=to_img(panel)
 portrait=to_img(background(450,760,*([(90,79,73),(178,157,136),(142,125,111)] if not j else [(90,101,109),(151,165,168),(122,134,142)])))
 for i,c in enumerate(xx):
  a=Image.open('tmp/'+k+str(i)+'.png').resize((380,760),Image.Resampling.LANCZOS)
  bg.paste(a,(c-190,0),a)
 a=Image.open('tmp/'+k+'4.png').resize((450,760),Image.Resampling.LANCZOS);portrait.paste(a,(0,0),a)
 canvas.paste(bg,(0,j*760));canvas.paste(portrait,(1150,j*760))
for row in range(2):
 a=background(1600,400,(90,84,81),(163,149,136),(137,127,119))
 x,y=np.meshgrid(np.arange(1600),np.arange(400))
 poses=[]
 for col in range(4):
  p=Image.open('tmp/act'+str(4*row+col)+'.png').resize((400,400),Image.Resampling.LANCZOS)
  poses.append(p)
  x1,y1,x2,y2=p.getbbox()
  a*=1-.34*np.exp(-((x-400*col-200)/(76+(x2-x1)*.16))**2-((y-y2+1)/9)**2)[...,None]
 bg=to_img(a)
 for i,p in enumerate(poses):bg.paste(p,(400*i,0),p)
 canvas.paste(bg,(0,1520+400*row))
canvas.save('out/sheet.png')
