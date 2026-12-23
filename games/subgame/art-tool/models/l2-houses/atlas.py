from PIL import Image,ImageFilter,ImageEnhance
import numpy as np
from trims import areas
def rgb(arr):return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
def grid(w,h):
 y,x=np.mgrid[:h,:w];return x/(w-1),y/(h-1)
def resize(a,w,h):return a.resize((w,h),Image.Resampling.LANCZOS)
def seamless(a,axis=1,n=24):
 v=np.asarray(a,float).swapaxes(0,axis).copy()
 avg=(v[:n]+v[:-n-1:-1])/2
 t=np.linspace(0,1,n)[:,None,None]**.75
 v[:n]=t*v[:n]+(1-t)*avg;v[:-n-1:-1]=t*v[:-n-1:-1]+(1-t)*avg
 return rgb(v.swapaxes(0,axis))
def fade(a,w=1,d=1,e=1,r=1,shade=(0,0,0)):
 x,y=grid(*a.size); f=(1-(1-w)*np.exp(-y*6)-(1-d)*np.exp((y-1)*6)-(1-e)*np.exp(-x*7)-(1-r)*np.exp((x-1)*7))[:,:,None]
 return rgb((np.asarray(a,float)-shade)*f+shade)
def tint(a,mult,bias=(0,0,0)):
 return rgb(np.asarray(a,float)*mult+bias)
def pack(sheet,k,im):
 x,y,w,h=areas[k];a=resize(im,w-10,h-10)
 a=a.filter(ImageFilter.UnsharpMask(.7,45,3))
 sheet.paste(rgb(np.pad(np.asarray(a),((5,5),(5,5),(0,0)),mode='edge')),(x,y))
def openimg(k):return Image.open(k+'.png').convert('RGB')
def generate():
 a,b,c,d=[openimg(k).crop for k in ['quarry','joinery','foundry','moor']]
 roof=a((2,3,625,618));roof=tint(roof,(.86,.98,1.06),(1,4,6))
 # soften the one sunward reflection
 x,y=grid(*roof.size);roof=rgb(np.asarray(roof)*(1-.43*np.exp(-x*16-y*7)-.12*np.exp(-x*18))[...,None])
 roof=seamless(roof,1,21)
 # Shadowed short spans and the shared reveal for the window bays.
 def plaster(patch,window):
  gridw=652
  x,y=grid(gridw,408)
  b=np.asarray(resize(patch,gridw,408),float)
  sides=np.exp(-7*np.minimum(x,1-x))**1.3
  b=b*(1-sides[...,None])+np.array([244,218,187])*sides[...,None]
  shade=.62*np.exp(-y*6.5)+.34*np.exp((y-1)*8)
  if window:
   def ao(dx,dy,sigma,power):
    a=np.maximum(0,abs(x-.517)-dx);b=np.maximum(0,abs(y-.589)-dy)
    return power*np.exp(-np.hypot(a,b)/sigma)
   shade+=ao(.129,.219,.036,.45)+ao(.202,.216,.032,.22)+ao(.148,.19,.115,.13)
  else:shade+=.108*sides
  return rgb((b-[47,30,42])*(1-shade[...,None])+[47,30,42])
 wall=plaster(a((707,9,1252,470)),True)
 wash=plaster(a((630,185,1240,623)),False)
 stone=a((2,630,624,1252));stone=tint(stone,(.9,.99,1.02),(0,2,4))
 rock=d((2,629,625,1252))
 ridgeblock=rock
 rock=rock.crop((89,0,621,622));pl=c((630,629,1252,1252))
 pl=seamless(tint(pl,(1.13,1.15,1.18),(10,6,6)),0,56)
 pl=fade(pl,.5,.64,.77,.82)
 oak=seamless(a((630,788,1250,941)),1,46)
 tar=tint(seamless(a((630,943,1250,1091)),1,48),(.66,.74,.88),(1,2,6))
 ridge=Image.new('RGB',(1500,235))
 for i in range(6):
  im=rock if i%3 else rock.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  ridge.paste(resize(ridgeblock if i in (0,3) else im,250,235),(250*i,0))
 base=fade(seamless(stone.crop((10,305,612,461)),1,32),.98,.49,shade=(18,22,14))
 pot=tint(c((633,479,1249,616)),(1.03,.62,.7))
 imgs=dict(roof=roof,stone=stone,copper=c((2,2,625,624)),rivet=c((630,2,1252,165)),iron=c((630,307,1252,464)),
  wall=wall,wash=wash,plank=pl,oak=oak,tar=tar,rope=c((630,185,1251,295)),brass=c((630,476,1251,615)),ridge=ridge,
  base=base,rock=rock,teal=b((2,2,509,1020)),rust=b((512,2,1020,1020)),barn=b((1026,491,1534,1022)),
  glass=b((1028,3,1532,480)),shutter=d((629,2,1251,625)),peat=fade(c((2,631,624,1252)),1,.55,.77,.86),
  flower=tint(d((3,2,625,625)),(.9,.96,1.07)),star=d((632,632,1240,1240)),post=fade(tint(oak,(.84,.88,.97)),.91,.87,.53,.59),
  pot=pot,lamp=tint(c((631,477,1251,610)),(1.5,1.62,1.6),(22,20,12)),deep=tint(rock,(.41,.39,.5)),
  deck=pl.transpose(Image.Transpose.ROTATE_90),slate=tint(rock,(.74,.79,.94)))
 sheet=Image.new('RGB',(1024,1024),(68,51,51))
 for k,im in imgs.items():pack(sheet,k,im)
 sheet.save('tmp/atlas.png'); save(sheet)
def save(sheet):
 sheet.save('tmp/set.jpg',quality=96,subsampling=0,optimize=True)
if __name__=='__main__':generate()
