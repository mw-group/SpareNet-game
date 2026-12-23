"""Assemble the reusable trims and deterministic painted shade ramps from the source paintings."""
import numpy as np
from PIL import Image,ImageFilter
from trims import R
def im(a):
 return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def crop(I,box):return np.array(I.crop(box),float)
def grid(a):
 h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];return (x+.5)/w,(y+.5)/h
def mul(a,k):return a*np.array(k)[...,None]
def tint(a,s=.8,b=1,c=(0,0,0)):
 grey=a@np.array([.34,.5,.16]);return mul(a*s+grey[...,None]*(1-s),b)+np.array(c)
def clip(x):return np.clip(x,0,1)
def mix(a,b,k):return a+mul(b-a,k)
def put(k,a):
 l,t,r,b=R[k]
 p=im(a).resize((r-l-8,b-t-8),Image.Resampling.LANCZOS)
 p=p.filter(ImageFilter.UnsharpMask(1,52,3))
 sheet.paste(im(np.pad(np.asarray(p),((4,4),(4,4),(0,0)),mode='edge')),(l,t))
def save():
 sheet.save('tmp/atlas.jpg',quality=97,subsampling=0,optimize=True)
 Image.open('tmp/atlas.jpg').resize((512,512),Image.Resampling.LANCZOS).save('tmp/play.png')
def main():
 global sheet
 sheet=Image.new('RGB',(1024,1024),(146,99,68))
 m,r,b,w=[Image.open(i+'.png').convert('RGB') for i in 'mrbw']
 a=np.array(m,float);x,y=grid(a)
 # Cool the deeper planes and let individual stones differ in hue.
 aa=tint(a,.74,1-.16*y,(-1,-2,4))
 for j,(t,h,cols) in enumerate([(0,275,[0,318,630,973,1254]),(275,505,[0,237,603,924,1254]),(505,745,[0,357,736,1096,1254]),(745,986,[0,229,611,969,1254]),(986,1254,[0,342,677,1020,1254])]):
  for i,(l,rr) in enumerate(zip(cols,cols[1:])):
   reg=aa[t:h,l:rr];s,v=grid(reg)
   mask=clip(np.minimum(1-abs(2*s-1),1-abs(2*v-1))*8)
   k=[(-13,-7,1),(0,1,4),(-29,-13,-1),(2,3,3),(-6,-9,-4)][(i+2*j)%5]
   reg+=mul(np.array(k),mask)
 green=clip((a[:,:,1]-a[:,:,0]+23)*.05)
 put('wall',mix(aa,tint(a,.91,.82,(-17,1,11)),green))
 a=crop(r,(1,1,625,625));x,y=grid(a)
 crag=tint(a,.81,1.03-.11*y,(0,0,2))
 # Bring the flanks to one value at the curved seams, retain brush paint.
 def flank(q):
  X,Y=grid(q);t=clip((.22-np.minimum(X,1-X))*4.55)
  mean=np.array([224,185,137])+(np.array([-113,-99,-71]))*Y[...,None]**.67
  return mix(q,mean,t*.87)
 crag=flank(crag)
 crag=mul(crag,1-.28*clip((y-.69)/.28)**1.5)
 put('crag',crag)
 a=crop(r,(629,629,1253,1253));x,y=grid(a)
 bank=tint(a,.81,.97-.28*clip((y-.4)/.6),(-6,0,4))
 mossmask=clip((a[:,:,1]-a[:,:,0]+24)*.055)
 bank=mix(crag,bank,clip(mossmask+(.68-.68*y))*clip((np.minimum(x,1-x)-.035-.028*np.sin(23*y))/.14))
 put('bank',bank)
 a=crop(r,(629,1,1252,624));x,y=grid(a)
 glyph=tint(a,.82,.96-.14*y,(-4,-2,4))
 field=bank.copy()
 glyph=np.asarray(im(glyph).resize((624,295)),float)
 gy,gx=np.mgrid[0:295,0:624]
 feather=clip(np.minimum(np.minimum(gx,623-gx)/65,np.minimum(gy,294-gy)/56))
 feather=np.maximum(feather,clip((glyph[:,:,2]-glyph[:,:,0]+37)/66))
 field[147:442]=mix(field[147:442],glyph,feather)
 field=mix(field,np.array([124,189,221]),.26*clip((field[:,:,2]-field[:,:,0])*.026))
 put('horn',field)
 a=crop(r,(1,629,625,1253));put('moss',tint(a,.9,.93,(-14,1,11)))
 # Slab quadrant, worn lip along two exterior edges.
 a=crop(r,(689,956,1240,1252));x,y=grid(a);s=np.minimum(x,y)
 slab=tint(a,.74,1.04+.12*np.exp(-((s-.032)/.018)**2)-.18*np.exp(-s*60),(2,2,5))
 put('slab',mix(slab,np.array([218,178,132]),.54*clip((np.maximum(x,y)-.74)*4)))
 a=crop(b,(0,0,625,624));x,y=grid(a)
 a=tint(a,.67,.68,(18,6,17))
 a=mix(a,np.array([83,39,56]),.21)
 put('thicket',np.array(im(a[123:530]).filter(ImageFilter.GaussianBlur(1.43))))
 a=crop(b,(1,786,1252,940))[:,:624];x,y=grid(a)
 put('vine',tint(a,.81,1.12,(7,4,10)))
 a=crop(b,(628,1,1253,624));x,y=grid(a);rad=np.hypot(x-.5,y-.5)
 put('rose',tint(a,.71,1.08-.4*clip((rad-.37)*3),(12,-1,8)))
 a=crop(b,(629,629,1253,1253));put('leaf',tint(a,.89,1.1,(1,7,9)))
 # Leaf carved in relief on a sandstone ovolo.
 a=crop(r,(11,85,568,533));x,y=grid(a)
 t=clip(.97-y);d=.43*np.maximum(0,np.sin(np.pi*t**1.4))**.64-abs(x-.5)
 grad=1.18+.14*np.sin(5*x)-.27*y-.26*np.exp(-y*15)-.20*np.exp(-(1-y)*22)
 relief=.34*clip(.5+50*d)+.25*np.exp(-((d-.023)/.02)**2)-.20*np.exp(-((d+.009)/.02)**2)+.17*np.exp(-((x-.485)/.018)**2)-.14*np.exp(-((x-.528)/.019)**2)
 put('bud',tint(a,.78,.89*grad+relief,(6,3,-2)))
 x,y=grid(a);p=(x*7+.85*abs(2*y-1))%1
 blade=clip((np.sin(np.pi*p)-abs(2*y-1)*.79+.12)*13)
 f=mul(np.array([195,211,55]),(.34+.72*blade)*(.78+.18*np.sin(2*np.pi*p)+.25*x-.26*y))+(0,9,5)
 put('fern',mix(f,np.array([218,207,75]),clip((.07-abs(y-.49))*24)))
 # Endgrain
 x,y=grid(a);rad=np.hypot(x-.53,(y-.47)*.98);q=rad+.009*np.sin(13*x+23*y)+.019*np.sin(np.arctan2(y-.5,x-.5)*5)
 k=.91-.24*np.exp(-((q*9%1-.12)/.12)**2)+.29*np.exp(-((rad-.441)/.028)**2)-.28*clip((rad-.46)*21)
 put('end',mul(crop(w,(422,4,979,90)).mean(0)[None,:,:],k))
 a=crop(w,(1,1,1253,471));x,y=grid(a)
 for i,h in enumerate([.94,1,.88,.99,.92]):a[i*94:(i+1)*94]*=h
 put('deck',tint(a,.74,.98-.19*abs(2*x-1)**6,(3,2,3)))
 a=crop(w,(0,471,1254,615));x,y=grid(a)
 put('beam',tint(a,.77,1.01-.22*x**4,(3,1,3)))
 put('rail',tint(crop(w,(0,615,1254,748)),.8,1.13,(5,2,1)))
 a=crop(w,(0,1,1254,471));x,y=grid(a)
 a=tint(a,.73,.92-.42*clip((x-.73)*5),(-4,-3,0))
 put('edge',a[:,148:450].transpose(1,0,2))
 put('rope',tint(crop(w,(0,748,816,1009)),.74,1.03))
 a=crop(w,(125,1009,1129,1253));x,y=grid(a)
 put('letter',tint(a,.83,1.01-.24*np.exp(-np.minimum(y,1-y)*35)))
 a=crop(r,(636,977,1251,1128));x,y=grid(a)
 grad=np.interp(y,[0,.09,.25,.4,.61,.78,.87,1],[.82,1.24,1.11,1,.84,.62,.87,.57])
 put('rim',tint(a,.78,grad,(1,1,2)))
 a=crop(r,(668,942,1210,1253));x,y=grid(a)
 q=tint(a,.7,1.07-.33*np.exp(-y*13)-.28*y**4-.14*x+.1*np.sin(x*5),(-5,-1,4))
 put('shaft',mix(q,q.mean(1,keepdims=True),.65*clip(.98-6*np.minimum(x,1-x))))
 save()
if __name__=='__main__':main()
