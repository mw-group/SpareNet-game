import numpy as np, bpy, os, math
from sculpt import *
def guide(name):
 im=bpy.data.images.load(os.path.abspath(name+'.png'))
 w,h=im.size
 data=np.empty(w*h*4,np.float32);im.pixels.foreach_get(data)
 col=data.reshape(h,w,4)[::-1,:,:3]
 col=col*255
 # continue pigment past each view's outline for bilinear filtering
 ok=(col[:,:,0]>col[:,:,2]*1.14+2)
 ok &= np.roll(ok,2,1)&np.roll(ok,-2,1)
 X=np.arange(w)[None,:]+0*ok
 L=np.maximum.accumulate(np.where(ok,X,-w),axis=1)
 R=np.minimum.accumulate(np.where(ok,X,w*2)[:,::-1],axis=1)[:,::-1]
 col=col[np.arange(h)[:,None],np.clip(np.where(X-L<R-X,L,R),0,w-1)]
 def lookup(x,y):
  x=np.clip(x-.5,0,w-1.01);y=np.clip(y-.5,0,h-1.01);i=x.astype(int);j=y.astype(int)
  return lerp(lerp(col[j,i],col[j,i+1],x-i),lerp(col[j+1,i],col[j+1,i+1],x-i),y-j)
 return lookup
def lerp(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0,1)
 return t*t*(3-2*t)
def bake():
 global close,full,cloth
 close=guide('portrait'); full=guide('concept');cloth=guide('tailoring')
 pigment=np.zeros((1024,1024,3))
 filled=np.zeros((1024,1024),bool)
 for k in dict.fromkeys(PART):
  blocks=[]
  for f,key in enumerate(PART):
   if key!=k:continue
   uv=np.array(UV[f])
   l,t=np.floor(uv.min(0)).astype(int);r,b=np.ceil(uv.max(0)).astype(int)
   if abs(np.linalg.det(uv[1:]-uv[0]))<.00001: print('bad UV',k,f);continue
   xx,yy=np.meshgrid(np.arange(l,r),np.arange(t,b))
   xs=xx.ravel();ys=yy.ravel()
   bar=(np.stack([xs+.5,ys+.5],axis=-1)-uv[0])@np.linalg.inv(uv[1:]-uv[0])
   bar=np.column_stack((1-bar.sum(1),bar))
   valid=bar.min(1)>=-1e-6
   if not valid.any():continue
   x=xs[valid];y=ys[valid]
   p=bar[valid]@np.array(P[f])
   blocks.append(np.column_stack((x,y,p)))
  if not blocks:continue
  x,y,*p=np.concatenate(blocks).T;x=x.astype(int);y=y.astype(int)
  C=color(k,*p)
  pigment[y,x]=C;filled[y,x]=True
 print('atlas coverage',round(filled.mean()*100,2))
 for i in range(12):
  new=filled.copy()
  for ax,d in [(0,-1),(1,1),(1,-1),(0,1)]:
   m=(~new)&np.roll(filled,d,axis=ax)
   pigment[m]=np.roll(pigment,d,axis=ax)[m];new|=m
  filled=new
 pigment[~filled]=[74,39,30]
 raw=np.clip(pigment[::-1]/255,0,1)
 pixels=np.ones((1024,1024,4),np.float32)
 pixels[:,:,:3]=np.where(raw<.04045,raw/12.92,((raw+.055)/1.055)**2.4)
 im=bpy.data.images.new('Tallow',width=1024,height=1024,alpha=False,float_buffer=True)
 im.pixels.foreach_set(pixels.ravel());im.update()
 sc=bpy.context.scene
 sc.render.image_settings.file_format='JPEG'
 sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.quality=98
 im.save_render(os.path.abspath('paint.jpg'),scene=sc)
 sc.render.image_settings.file_format='PNG'
 return bpy.data.images.load(os.path.abspath('paint.jpg'))
def color(k,*p):
 if k=='candle':
  a,t,v=p
  res=close(269+np.sin(a)*np.interp(t,[20,31,60,72,175,214,256],[4,8,7,49,55,67,101]),np.where(t>=59,np.maximum(t,79),t))
  res=lerp(res,close(269+np.sin(a)*36,np.zeros_like(a)+80),smooth(57,61,t)*smooth(80,62,t))
  pool=lerp(np.array([137.,68.,25.]),np.array([255.,232.,162.]),smooth(39,69,v))
  pool+=np.cos(a)[:,None]*np.array([0.,13.,18.])
  res=lerp(res,pool,smooth(41,47,v)*smooth(105,79,v))
  return lerp(res,color('head',a/np.pi,108*np.sin(a)-5,765+108*np.cos(a)+32*np.maximum(np.cos(a),0),t),smooth(185,254,t))
 if k=="coal":return [105,52,22]
 if k=='head':
  a,x,d,t=p
  bound=np.interp(t,[190,212,240,256,302,380,425,465,526,590,645,676],[55,62,80,91,131,150,176,186,146,169,140,100])
  X=np.clip(x,-bound,bound)
  f=close(275+X,t)
  s=close(np.maximum(d,600+np.maximum(359-t,0)*.65) * smooth(396,310,t)+d*smooth(310,396,t),t)
  b=close(1275-X,t)
  u=np.abs((a+1)%2-1)
  result=lerp(lerp(f,s,smooth(.375,.54,u)),b,smooth(.61,.79,u))
  result=lerp(result,close(275+X,np.maximum(t,645)),smooth(891,847,d)*smooth(584,610,t)*smooth(.42,.25,u))
  # warm bloom under the eyelids
  light=np.exp(-((np.abs(x)-48)**2+(t-424)**2)/126.)
  return result+light[:,None]*np.array([81.,62.,47.])
 if k=='coat':
  a,x,t,q=p
  f=full(327.5+x,t)
  b=full(1209+x,t)
  # a simple side falloff for the shadow under the arms
  u=np.abs((a+1)%2-1)
  coat=lerp(f,b,smooth(.44,.56,u))
  side=smooth(.31,.5,u)*smooth(.69,.50,u)
  coat*= (1-side*.21*smooth(291,367,t))[:,None]
  f=close(275+2.61*x,q)
  b=close(1275+2.61*x,q)
  neck=lerp(f,b,smooth(.38,.61,u))
  result=lerp(neck,coat,smooth(258,277,t))
  return result+np.exp(-((u-.48)/.047)**2)[:,None]*smooth(364,527,t)[:,None]*np.array([22,11,5])
 if k=='legs':
  s,a,t,xx,d=p
  u=np.abs(a)/pi
  q=np.interp(t,[531,555,593,664,687,705,722,754,816,843,855,866,872,880,901,916,930,936,956,961,970],[112,152,226,363,415,447,482,565,666,706,731,766,781,802,848,881,899,915,948,956,974])
  r=np.interp(q,[100,200,300,415,437,482,535,701,738,765,785,850,885,930,977],[54,50,47,40,43,37,44,30,35,27,59,51,52,61,63])
  x0=np.interp(q,[100,350,435,550,700,769,782,850,939],[892,906,906,900,912,912,941,941,941])
  fx=-np.clip(xx,-.89,.89)*r
  front=cloth(x0+fx,q)
  depth=np.interp(q,[100,330,420,525,700,780,880],[1290,1279,1268,1244,1251,1253,1253])
  sx=depth+d*np.interp(q,[100,350,502,754,802,880,923],[.76,.82,.78,.82,.83,.80,.87])
  side=cloth(np.clip(sx,1189,1451),q)
  back=full(1208-s*(np.interp(t,[531,684,866,969],[37,44,45,45])+np.clip(xx,-.73,.73)*np.interp(t,[531,696,858,879,910,970],[35,26,22,25,22,26])),t)
  mid=lerp(lerp(front,side,smooth(.16,.41,u)),back,smooth(.60,.91,u))
  # Slender lights follow the outside of the breeches into the boot welt.
  rim=(.3+.7*np.sin(q*.029)**2)*np.exp(-((u-.46)/.093)**2)*smooth(.4,1,xx)
  mid+=rim[:,None]*np.array([39,21,10])
  mid+=np.exp(-((u-.75)/.055)**2)[:,None]*np.array([8,5,6])
  return mid*(1.045-.25*smooth(-.18,-1,xx)-.43*smooth(590,531,t))[:,None]
 if k=='sole':
  x,y=p
  return np.array([37.,20.,16.])*(.6+.5*(x*x+y*y))[:,None]
 if k=='sleeve':
  s,a,x,t,r,h=p
  sn=np.sin(a);cs=np.cos(a)
  u=np.arccos(cs)/np.pi
  q=np.interp(h,np.arange(13),[76,213,373,456,521,570,651,776,799,870,888,900,964])
  edge=np.interp((a/np.pi+.5)*7,np.arange(15),[345,333,321,291,200,93,80,69,76,88,172,265,302,321,345])
  q+=(-28*sn+np.maximum(-sn,0)*96)*smooth(2.7,0,h)
  q=lerp(q[:,None],edge[:,None],smooth(1.45,0,h))[:,0]
  q=np.maximum(70,q)
  width=np.interp(q,[70,124,156,280,389,530,620,767,802,876,895,901,970],[44,77,87,77,66,78,72,67,83,85,73,42,40])
  mid=np.interp(q,[100,400,500,800,960],[227,224,225,218,218])
  x=mid+sn*width
  f=cloth(x,q)
  b=cloth(mid-sn*width,q)
  side=cloth(580-cs*width*.95,q)
  frontback=lerp(f,b,smooth(-.5,-.91,cs))
  result=lerp(frontback,side,smooth(.12,.53,sn))
  # carry the mantle's paint across the armscye
  idx=(a/np.pi+.5)*7
  edgeX=np.interp(idx,np.arange(15),[72,70,68,70,80,72,86,92,86,72,80,70,68,70,72])
  edgeY=np.interp(idx,np.arange(15),[347,347,347,333,306,279,272,270,272,279,306,333,347,347,347])
  edgeU=np.interp(idx,np.arange(15),[6,5,4,4,4,4,5,6,7,8,8,8,8,7,6])/12
  target=color('coat',s*edgeU,s*edgeX,edgeY,(edgeY-256)/.37+660)
  result=lerp(result,target,smooth(.57,.01,h))
  shade=1-.21*np.clip(-sn,0,1)**3
  rim=(.5+.5*np.cos(q*.021)**2)*np.exp(-((sn-.97)/.12)**2)
  sleeve=result*shade[:,None]+rim[:,None]*np.array([34.,19.,9.])*smooth(210,394,q)[:,None]
  return lerp(sleeve,color('hand',s,(a/np.pi+.5)*.5,h*0),smooth(11.34,12.,h))
 if k=='hand':
  s,p,l=p
  a=(p-.25)*2*np.pi
  x=196+l*.232+np.sin(a)*np.interp(l,[0,28,59,92],[12,17,20,17])*.9
  t=497+l*.49-np.sin(a)*np.interp(l,[0,28,59,92],[7,10,10,8])
  f=full(327.5+s*x,t)
  b=full(1209-s*x,t)
  C=lerp(f,b,smooth(.19,-.2,np.cos(a)))*(1-.24*np.sin(a)**4)[:,None]
  C=lerp(C,np.array([185.,105.,45.]),smooth(79,94,l)*.75)
  return C
 if k=='finger':
  a,j,t=p
  l=np.cos((a-.168)*2*np.pi)
  shade=.925+.14*l+.11*np.sin(t*7+j*.32)-.32*(1-t)**4
  shade+=.28*np.maximum(0,l)**4*np.exp(-((t-.70)/.17)**2)
  shade-=.135*np.exp(-((t-.48-.04*l)/.037)**2)*np.maximum(l,0)
  shade+=.145*np.exp(-((t-.33+.06*l)/.08)**2)*np.maximum(0,-l)
  shade+=.17*np.exp(-((t-.78)/.13)**2-(np.sin((a-.12)*2*np.pi)/.43)**2)
  pigment=np.array([222,138,54])[None]*shade[:,None]
  return pigment+np.exp(-((t-.87)/.065)**2-((l-.87)/.19)**2)[:,None]*np.array([33,34,25])
